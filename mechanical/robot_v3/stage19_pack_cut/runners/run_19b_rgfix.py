import adsk.core, adsk.fusion, traceback, math
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_rgfix_log.txt'
LIFT = 'Stage 10 Lift + gripper (tray copy):1'
RENAME = {'RG Stage 10 chassis': 'RG Stage 10 chassis (tray copy, lift servo, P1 left + P2 screws, servo kit tab screws)',
          'RG Stage 10 arms': 'RG Stage 10 arms (lift arms L+R)',
          'RG Stage 10 head': 'RG Stage 10 head (gripper head, gripper servo, H1/H2 hardware)',
          'RG Stage 10 jawR': 'RG Stage 10 jawR (jaw R, pad, gripper horn)'}
TARGETS = ('RG Stage 10 chassis', 'RG Stage 10 arms', 'RG Stage 10 head', 'RG Stage 10 jawR', 'RG Stage 12 chassis',
           'RG Stage 17 V-wheel version', 'RG Stage 18 iteration')

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        tl = des.timeline
        w('RigidGroup.setOccurrences available: %s' % hasattr(adsk.fusion.RigidGroup, 'setOccurrences'))
        lift = root.occurrences.itemByName(LIFT)
        def at(pref, x, y, z):
            for c in lift.childOccurrences:
                if c.component.name.startswith(pref):
                    t = c.transform2.translation
                    if math.dist((t.x * 10 + 225.6, t.y * 10, t.z * 10), (x, y, z)) < 0.05:
                        return c
            return None
        extras = [at('Screw ISO 7380 M3x14 button', -32.0, 64.0, 77.0), at('Nut ISO 10511 M3 nyloc', -23.5, 64.0, 77.0),
                  at('Screw MG90S kit tab', 12.0, 44.7, 77.0), at('Screw MG90S kit tab', 12.0, 72.5, 77.0)]
        w('chassis extras found: %s' % [e.name[-30:] if e else None for e in extras])
        # 1. empty position captures (no positions left for current components): no-ops, delete
        for i in range(tl.count - 1, -1, -1):
            it = tl.item(i)
            if it.name in ('Position20', 'Position45') and it.healthState == 1 and 'no positions' in (it.errorOrWarningMessage or ''):
                w('delete %d %s: %s' % (i, it.name, it.entity.deleteMe()))
        # 2. rigid groups whose deleted operands give the warning: same valid members (+ the new chassis hardware)
        items = [(i, tl.item(i)) for i in range(tl.count) if tl.item(i).healthState == 1 and tl.item(i).name.startswith(TARGETS)]
        w('warned rigid groups: %s' % [(i, it.name[:40]) for i, it in items])
        for i, it in items:
            rg = adsk.fusion.RigidGroup.cast(it.entity)
            if rg is None:
                w('  %d not a rigid group' % i)
                continue
            mem = [o for o in rg.occurrences]
            add = [e for e in extras if e] if it.name.startswith('RG Stage 10 chassis') else []
            coll = adsk.core.ObjectCollection.create()
            for o in mem + add:
                coll.add(o)
            ok = rg.setOccurrences(coll, False)
            key = next((k for k in RENAME if it.name.startswith(k)), None)
            if key:
                rg.name = RENAME[key]
            w('  %d %s: %d members (+%d) set %s -> health %d' % (i, rg.name[:60], len(mem), len(add), ok, rg.timelineObject.healthState))
        bad = [(i, tl.item(i).name[:50], tl.item(i).healthState) for i in range(tl.count) if tl.item(i).healthState in (1, 2)]
        w('timeline %d; warnings/errors now: %s' % (tl.count, bad))
        w('pending %s; modified %s' % (des.snapshots.hasPendingSnapshot, app.activeDocument.isModified))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    print(open(OUT).read())
