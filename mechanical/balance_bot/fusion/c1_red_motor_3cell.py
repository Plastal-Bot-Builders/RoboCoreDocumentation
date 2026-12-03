"""C1 (Fred 2026-11-09: "Use the red motors instead", "use the 3 cell battery pack in the folder").
Red motor = robot/vendor/sparkfun_DG01D-E/DG01D-E_positioned_for_RoboCore.step (holes 20.0 behind the shaft, +-8.88);
pack = robot/export/components/Battery_holder_3x18650.step (78.5 x 61.5, 3 cells side by side).
All chassis changes are appended features; superseded parts (old motors, 2-cell cradle, REF cells) are removed."""
import traceback, time, os
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
BB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot'
LOG = BB + '/fusion/logs/c1.log'
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
X0 = 31.65                     # red motor local z = 0 plane |x|: its gearbox boss face (local z 8.4) lands at 23.25
TZ = 47.53                     # red shaft axis (local y 7.53) on the axle z 40
HY, HZ = 8.88, TZ + 12.48      # red gearbox holes: world y +-8.88, z 60.01
PAD = 23.05                    # pad faces (B4 trim)
SEAT = X0 + 10.2 + 0.2         # 42.05 screw head seat, 0.2 off the outboard boss face
POSTS2 = [(38.5, 22.0), (-38.5, 22.0), (38.5, -27.5), (-38.5, -27.5)]
TRAY_Z0, TRAY_T = 148.0, 4.0   # 32.5 mm above the board top: room for the XT30 plug and its leads
HOLDER_Z0 = TRAY_Z0 + TRAY_T + 0.9   # holder local y -0.9 (base underside) on the tray top

def motor_m(s): return mat((s * X0, 0.0, TZ), (0, s, 0), (0, 0, -1), (-s, 0, 0))

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        if occ('Battery tray'): raise RuntimeError('C1 already built')
        def coll(lst):
            c = adsk.core.ObjectCollection.create()
            for o in lst: c.add(o)
            return c
        def tz(o): return o.transform2.translation.z * 10
        def tx(o): return o.transform2.translation.x * 10
        # ---- 1. remove joints, chassis group and superseded occurrences
        for i in range(r.asBuiltJoints.count - 1, -1, -1): r.asBuiltJoints.item(i).deleteMe()
        for i in range(r.rigidGroups.count - 1, -1, -1):
            if r.rigidGroups.item(i).name.startswith('RG chassis'): r.rigidGroups.item(i).deleteMe()
        old_motors = [o for o in occs('XRP motor') if not o.name.startswith('XRP motor red')]
        ins = occs('Heat-set insert M3')
        motor_ins = [o for o in ins if abs(abs(tx(o)) - PAD) < 0.05]
        post_ins = [o for o in ins if abs(tz(o) - 140.0) < 0.05]
        cr_screws = [o for o in occs('Screw ISO 7380 M3x10') if abs(tz(o) - 142.5) < 0.05]
        gone = old_motors + occs('Screw ISO 7380 M3x25') + motor_ins + post_ins + cr_screws + [occ('Battery cradle'), occ('18650 cells')]
        log('removing %d occurrences: motors %d, M3x25 %d, motor inserts %d, post inserts %d, cradle screws %d, cradle + cells' % (len(gone), len(old_motors), len(occs('Screw ISO 7380 M3x25')), len(motor_ins), len(post_ins), len(cr_screws)))
        for o in gone:
            if o: o.deleteMe()
        # ---- 2. red motors at creation
        src = occ('XRP motor red'); comp = src.component
        if abs(tx(src)) + abs(tz(src)) > 1e-6: raise RuntimeError('red motor source not at identity')
        mR = r.occurrences.addExistingComponent(comp, motor_m(+1)); mL = r.occurrences.addExistingComponent(comp, motor_m(-1))
        src.deleteMe()
        log('red motors: R t (%.2f, %.2f, %.2f), L t (%.2f, %.2f, %.2f)' % (tx(mR), mR.transform2.translation.y * 10, tz(mR), tx(mL), mL.transform2.translation.y * 10, tz(mL)))
        save('C1a: red motors placed; old motors, motor hardware, 2-cell cradle removed')
        # ---- 3. frame: holes moved to the red motor's, encoder-cover slot
        fo = occ('Frame'); fc = fo.component; fb = big(fc)
        for s in (1, -1):
            sd = 'R' if s > 0 else 'L'
            for dy in (HOLE_Y, -HOLE_Y):
                cyl_x(fc, s * 17.8, s * (PAD - 0.05), dy, HOLE_Z, 4.1, JOIN, [fb], 'C1 fill the old motor pocket %s y%+.1f' % (sd, dy)); fb = big(fc)
                cyl_x(fc, s * 16.5, s * 18.0, dy, HOLE_Z, 3.5, JOIN, [fb], 'C1 fill the old tip hole %s y%+.1f' % (sd, dy)); fb = big(fc)
            for dy in (HY, -HY):
                cyl_x(fc, s * (PAD + 0.1), s * (PAD - 5.25), dy, HZ, 4.0, CUT, [fb], 'C1 M3 insert pocket 4x5.25 at the red motor hole %s y%+.2f' % (sd, dy)); fb = big(fc)
                cyl_x(fc, s * (PAD - 5.15), s * (PLATE_IN - 0.1), dy, HZ, 3.4, CUT, [fb], 'C1 screw tip clearance %s y%+.2f' % (sd, dy)); fb = big(fc)
            box(fc, s * (PLATE_IN - 0.5), -8.0, AXLE_Z + 63.3, s * (PLATE_OUT + 0.5), 8.0, DECK_Z + 0.1, CUT, [fb], 'C1 slot through the plate top for the red motor encoder cover %s' % sd); fb = big(fc)
        log('frame: %d body, %.2f cm3' % (fc.bRepBodies.count, fb.volume))
        # ---- 4. deck posts raised to the tray
        do = occ('Deck'); dc = do.component; db = big(dc)
        cyl_z(dc, POSTS2, 4.1, CRADLE_Z - 5.1, CRADLE_Z + 0.1, JOIN, [db], 'C1 fill the old post-top insert pockets'); db = big(dc)
        cyl_z(dc, POSTS2, 3.5, CRADLE_Z - 8.1, CRADLE_Z - 4.9, JOIN, [db], 'C1 fill the old tip clearances'); db = big(dc)
        cyl_z(dc, POSTS2, 8.0, CRADLE_Z - 0.1, TRAY_Z0, JOIN, [db], 'C1 posts raised to %.0f (XT30 plug clearance)' % TRAY_Z0); db = big(dc)
        cyl_z(dc, POSTS2, 4.0, TRAY_Z0 - 5.0, TRAY_Z0 + 0.1, CUT, [db], 'C1 M3 insert pockets 4x5 in the raised post tops'); db = big(dc)
        cyl_z(dc, POSTS2, 3.4, TRAY_Z0 - 8.5, TRAY_Z0 - 4.9, CUT, [db], 'C1 tray screw tip clearance'); db = big(dc)
        log('deck: %d body, %.2f cm3, box %s' % (dc.bRepBodies.count, db.volume, bbox(db)))
        save('C1b: frame holes moved to the red motor, encoder-cover slots, posts raised')
        # ---- 5. battery tray for the 3x18650 holder
        to = L.new_component('Battery tray (printed PETG)'); tc = to.component
        z0, z1 = TRAY_Z0, TRAY_Z0 + TRAY_T
        f = box(tc, -42.5, -33.5, z0, 42.5, 33.5, z1, NEW, None, 'C1 tray plate'); tb = f.bodies.item(0); tb.name = 'Battery tray'
        cyl_z(tc, POSTS2, 3.4, z0 - 0.1, z1 + 0.1, CUT, [tb], 'C1 tray screw holes 3.4'); tb = big(tc)
        cyl_z(tc, POSTS2, 6.4, z1 - 2.0, z1 + 0.1, CUT, [tb], 'C1 counterbores 6.4 x 2 (heads flush under the holder)'); tb = big(tc)
        for sx in (1, -1):
            for sy in (1, -1):
                box(tc, sx * 39.65, sy * 25.0, z1 - 0.1, sx * 41.65, sy * 33.15, z1 + 5.0, JOIN, [tb], 'C1 corner stop x%+d y%+d (end)' % (sx, sy)); tb = big(tc)
                box(tc, sx * 33.0, sy * 31.15, z1 - 0.1, sx * 41.65, sy * 33.15, z1 + 5.0, JOIN, [tb], 'C1 corner stop x%+d y%+d (side)' % (sx, sy)); tb = big(tc)
            box(tc, sx * 12.0, 31.4, z0 - 0.1, sx * 24.0, 33.2, z1 + 0.1, CUT, [tb], 'C1 strap slot front x%+d' % sx); tb = big(tc)
            box(tc, sx * 12.0, -33.2, z0 - 0.1, sx * 24.0, -31.4, z1 + 0.1, CUT, [tb], 'C1 strap slot rear x%+d' % sx); tb = big(tc)
        cyl_z(tc, [(28.25, 10.0), (28.25, -10.0), (-28.25, 10.0), (-28.25, -10.0)], 3.4, z0 - 0.1, z1 + 0.1, CUT, [tb], 'C1 holes under the holder floor holes (optional bolt-down)'); tb = big(tc)
        try: L.paint(tb, L.appearance('Frame grey (PETG)', (150, 160, 170)))
        except Exception as e: log('paint: %s' % str(e)[:60])
        log('tray: %d body, %.2f cm3, box %s' % (tc.bRepBodies.count, tb.volume, bbox(tb)))
        hsrc = occ('Battery holder 3x18650'); hcomp = hsrc.component
        if abs(tx(hsrc)) + abs(tz(hsrc)) > 1e-6: raise RuntimeError('holder source not at identity')
        holder = r.occurrences.addExistingComponent(hcomp, mat((0, 0, HOLDER_Z0), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
        hsrc.deleteMe()
        save('C1c: battery tray and 3x18650 holder')
        # ---- 6. hardware: motor screws (fresh import), motor inserts, post inserts, tray screws
        before = set(r.occurrences.item(i).entityToken for i in range(r.occurrences.count))
        opts = app().importManager.createSTEPImportOptions(HW + '/Screw_ISO7380_M3x25_button.step'); opts.isViewFit = False
        try: app().importManager.importToTarget(opts, r)
        except Exception: pass
        s25 = [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).entityToken not in before and r.occurrences.item(i).component.bRepBodies.count > 0][0]
        s25.component.name = 'Screw ISO 7380 M3x25 button (STEP; motor gearbox to frame inserts)'
        for q in range(s25.component.bRepBodies.count): L.paint(s25.component.bRepBodies.item(q), L.appearance('Hardware steel (STEP)', (205, 205, 210)))
        hw = []
        for s in (1, -1):
            for dy in (HY, -HY): hw.append(r.occurrences.addExistingComponent(s25.component, mat((s * SEAT, dy, HZ), (0, s, 0), (0, 0, 1), (s, 0, 0))))
        s25.deleteMe()
        def place(comp, m):
            o = r.occurrences.addExistingComponent(comp, m)
            if not all(abs(o.transform2.getCell(i, j) - m.getCell(i, j)) < 1e-6 for i in range(3) for j in range(4)):
                raise RuntimeError('matrix did not hold for %s' % comp.name)
            return o
        icomp = occs('Heat-set insert M3')[0].component
        for s in (1, -1):
            for dy in (HY, -HY): hw.append(place(icomp, mat((s * PAD, dy, HZ), (0, s, 0), (0, 0, 1), (s, 0, 0))))
        for (x, y) in POSTS2: hw.append(place(icomp, mat((x, y, TRAY_Z0))))
        c10 = occs('Screw ISO 7380 M3x10')[0].component
        for (x, y) in POSTS2: hw.append(place(c10, mat((x, y, TRAY_Z0 + TRAY_T - 2.0))))
        log('hardware placed: %d' % len(hw))
        # ---- 7. joints and groups
        fo.isGrounded = True
        chassis = [fo, do, to, holder, occ('RoboCore V2'), mR, mL] + occs('Screw ISO') + occs('Heat-set insert')
        g = r.rigidGroups.add(coll(chassis), True); g.name = 'RG chassis (frame grounded; deck, battery tray + holder, board, red motors, fasteners)'
        wheels = sorted(occs('Wheel 80'), key=lambda o: -big(o.component).createForAssemblyContext(o).boundingBox.maxPoint.x)
        for w, m_, side in zip(wheels, (mR, mL), ('right', 'left')):
            wb = big(w.component).createForAssemblyContext(w)
            hub = max((f for f in wb.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.radius * 10 - 7.0) < 0.05), key=lambda f: f.area)
            ji = r.asBuiltJoints.createInput(m_, w, adsk.fusion.JointGeometry.createByNonPlanarFace(hub, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint))
            ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
            j = r.asBuiltJoints.add(ji); j.name = 'Wheel %s revolute (on the red motor shaft)' % side
        save('C1d: red-motor hardware, tray hardware, chassis group, wheel joints')
        log('done in %.0f s; timeline %d; joints %d; groups %d' % (time.time() - t0, d.timeline.count, r.asBuiltJoints.count, r.rigidGroups.count))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
