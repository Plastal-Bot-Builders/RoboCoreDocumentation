import adsk.core, adsk.fusion, traceback
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_rgfix3_log.txt'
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
        mems = [[o for o in rg.occurrences] for it, rg, new in todo]
        w('members read at the end: %s' % [len(m) for m in mems])
        for (it, rg, new), mem in zip(todo, mems):
            it.rollTo(True)
            coll = adsk.core.ObjectCollection.create()
            for o in mem:
                coll.add(o)
            ok = rg.setOccurrences(coll, False)
            if new:
                rg.name = new
            w('%s: %d members, set %s (marker %d)' % (rg.name[:60], len(mem), ok, tl.markerPosition))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    finally:
        tl.moveToEnd()
        w('moved to end: marker %d count %d' % (tl.markerPosition, tl.count))
    try:
        for i, pref, new in PLAN:
            it = tl.item(i)
            w('  %d %s health %d %s' % (i, it.name[:60], it.healthState, (it.errorOrWarningMessage or '')[:60]))
        w('pending %s; modified %s' % (des.snapshots.hasPendingSnapshot, app.activeDocument.isModified))
    except Exception:
        w('FAILED (after) ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
