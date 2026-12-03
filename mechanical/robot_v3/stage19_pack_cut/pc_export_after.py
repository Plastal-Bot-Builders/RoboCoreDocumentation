"""Fusion runner (read-only + STEP export): after the pack-cut CAD steps, export the ball-caster lift robot parts that the
check needs (native STEP per component, world matrix in pc_after_transforms.json) and dump every fastener / bearing /
nut / insert occurrence in the whole design with its world matrix and parent path (pc_hw_dump.json). pc_hw_build.py
turns the dump into pc_hw.json for pc_check.py; the per-robot metal-part counts for the report come from the same dump.
Never raises (log in pc_export_after_log.txt)."""
import adsk.core, adsk.fusion, json, os, traceback

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
LIFT = 'Stage 10 Lift + gripper (tray copy):1'
S11 = 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1'
S12 = 'Stage 12 Running gear + sensors (tray copy):1'
HW_WORDS = ('Screw', 'Nut', 'Washer', 'Bearing', 'Dowel', 'Insert', 'Heat-set', 'Ball steel', 'Magnet', 'Bolt', 'Axle', 'Spring', 'V-slot wheel')


def mat(o):
    m = o.transform2
    return [m.getCell(r, c) for r in range(4) for c in range(4)]


def run(_context: str):
    log = []
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        em = des.exportManager
        occs = list(root.allOccurrences)
        IT = 'RoboCore V3 \u2013 Stage 18 iteration (V-wheel version):1'
        for robot, out_dir, tjson in (('bc', 'step_after', 'pc_after_transforms.json'), ('s18', 'step_after_s18', 'pc_after_transforms_s18.json')):
            os.makedirs(OUT + out_dir, exist_ok=True)
            if robot == 'bc':
                lift = root.occurrences.itemByName(LIFT)
                frame = ('tray', lambda o: o.fullPathName == 'Ultrasonic housing(Mirror):1')
            else:
                lift = next((o for o in occs if o.fullPathName.startswith(IT + '+') and o.component.name == 'Stage 10 Lift + gripper (tray copy)'), None)
                frame = ('frame18', lambda o: o.fullPathName.startswith(IT + '+Stage 18 Frame'))
            if lift is None:
                log.append('%s: lift occurrence NOT FOUND' % robot)
                continue
            lp = lift.fullPathName + '+'
            pref = {
                frame[0]: frame[1],
                'arm_L': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Lift arm L'),
                'arm_R': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Lift arm R'),
                'link_L': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Lift link L'),
                'link_R': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Lift link R'),
                'head': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Gripper head'),
                'jaw_L': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Jaw L'),
                'jaw_R': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Jaw R'),
                'pad_L': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Jaw pad L'),
                'pad_R': lambda o: o.fullPathName.startswith(lp + 'Stage 10 Jaw pad R'),
            }
            if robot == 'bc':
                pref['caster_bridge'] = lambda o: o.fullPathName.startswith(S12 + '+Stage 12 Front caster bridge')
                pref['upper_bridge'] = lambda o: o.fullPathName.startswith(S11 + '+Stage 11 Upper bridge')
            found = {k: next((o for o in occs if p(o)), None) for k, p in pref.items()}
            # servos and the gripper horn ('Shoulder horn'): direct children of the lift (sub-assembly exported as one STEP)
            for c in lift.childOccurrences:
                n = c.component.name
                if n.startswith('MG90S') or n.startswith('Shoulder horn'):
                    y = c.transform2.translation.y * 10
                    key = 'horn_shoulder' if n.startswith('Shoulder') else ('servo_lift' if y < 100 else 'servo_grip')
                    while key in found:
                        key += '_b'
                    found[key] = c
            info = {}
            for key, o in found.items():
                if o is None:
                    log.append('%s: NOT FOUND %s' % (robot, key))
                    continue
                comp = o.component
                vol = sum(b.volume for b in comp.bRepBodies) * 1000
                info[key] = {'path': o.fullPathName, 'component': comp.name, 'world': mat(o), 'bodies': comp.bRepBodies.count,
                             'children': comp.occurrences.count, 'volume_mm3': vol}
                fn = OUT + '%s/%s_native.step' % (out_dir, key)
                ok = os.path.exists(fn) and robot == 's18' and key not in (frame[0],) and os.path.exists(OUT + 'step_after/%s_native.step' % key)
                if ok:    # same shared component as the ball-caster export: copy instead of a second export
                    import shutil
                    shutil.copyfile(OUT + 'step_after/%s_native.step' % key, fn)
                else:
                    ok = em.execute(em.createSTEPExportOptions(fn, comp))
                log.append('%s %-14s %s %-56s bodies %d children %d vol %.1f' % (robot, key, ok, comp.name[:56], comp.bRepBodies.count, comp.occurrences.count, vol))
            json.dump(info, open(OUT + tjson, 'w'), indent=1)
        hw = []
        for o in occs:
            n = o.component.name
            if not any(n.startswith(w) for w in HW_WORDS):
                continue
            if o.component.occurrences.count and not n.startswith('V-slot wheel'):      # an assembly that happens to start with the word
                continue
            hw.append({'path': o.fullPathName, 'component': n, 'world': mat(o), 'visible': o.isVisible})
        json.dump(hw, open(OUT + 'pc_hw_dump.json', 'w'), indent=0)
        log.append('hardware occurrences %d; timeline %d; modified %s' % (len(hw), des.timeline.count, app.activeDocument.isModified))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    s = '\n'.join(log)
    open(OUT + 'pc_export_after_log.txt', 'w').write(s)
    print(s)
