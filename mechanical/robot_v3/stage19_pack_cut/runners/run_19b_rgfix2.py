import adsk.core, adsk.fusion, traceback, math
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_rgfix2_log.txt'
LIFT = 'Stage 10 Lift + gripper (tray copy):1'
PLAN = [(2319, 'RG Stage 10 chassis', 'RG Stage 10 chassis (tray copy, lift servo, P2 screws)'),
        (2320, 'RG Stage 10 arms', 'RG Stage 10 arms (lift arms L+R)'),
        (2322, 'RG Stage 10 head', 'RG Stage 10 head (gripper head, gripper servo, H1/H2 hardware)'),
        (2323, 'RG Stage 10 jawR', 'RG Stage 10 jawR (jaw R, pad, gripper horn)'),
        (2688, 'RG Stage 12 chassis', None),
        (2988, 'RG Stage 17 V-wheel version', None),
        (3090, 'RG Stage 18 iteration', None)]

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tl = des.timeline
    w('timeline %d marker %d' % (tl.count, tl.markerPosition))
    try:
        todo = []
        for i, pref, new in PLAN:
            it = tl.item(i)
            if not it.name.startswith(pref):
                w('index %d is %s, not %s: stop' % (i, it.name[:40], pref))
                return
            todo.append((it, adsk.fusion.RigidGroup.cast(it.entity), new))
        for it, rg, new in todo:
            it.rollTo(False)
            mem = [o for o in rg.occurrences]
            coll = adsk.core.ObjectCollection.create()
            for o in mem:
                coll.add(o)
            ok = rg.setOccurrences(coll, False)
            if new:
                rg.name = new
            w('%s: %d members, set %s, health %d (marker %d)' % (rg.name[:60], len(mem), ok, it.healthState, tl.markerPosition))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    finally:
        tl.moveToEnd()
        w('moved to end: marker %d count %d' % (tl.markerPosition, tl.count))
    try:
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
        tray = root.occurrences.itemByName('Ultrasonic housing(Mirror):1')
        if all(extras) and tray:
            coll = adsk.core.ObjectCollection.create()
            for o in [tray] + extras:
                coll.add(o)
            r = root.rigidGroups.add(coll, False)
            r.name = 'RG Stage 19 chassis hardware (P1 left M3x14 + nyloc, lift servo kit tab screws)'
            w('%s: %d members' % (r.name, r.occurrences.count))
        for i, pref, new in PLAN:
            it = tl.item(i)
            w('  %d %s health %d' % (i, it.name[:60], it.healthState))
        w('pending %s; modified %s; timeline %d marker %d' % (des.snapshots.hasPendingSnapshot, app.activeDocument.isModified, tl.count, tl.markerPosition))
    except Exception:
        w('FAILED (after) ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
