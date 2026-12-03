import adsk.core, adsk.fusion, traceback
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_rgfix4_log.txt'
PLAN = [(2319, 'RG Stage 10 chassis'), (2320, 'RG Stage 10 arms'), (2322, 'RG Stage 10 head'), (2323, 'RG Stage 10 jawR'),
        (2688, 'RG Stage 12 chassis'), (2988, 'RG Stage 17 V-wheel version'), (3090, 'RG Stage 18 iteration')]

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def top_level(occs):
    paths = [o.fullPathName for o in occs]
    return [o for o, p in zip(occs, paths) if not any(p != q and p.startswith(q + '+') for q in paths)]

def run(_context: str):
    open(OUT, 'w').write('')
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    tl = des.timeline
    w('timeline %d marker %d' % (tl.count, tl.markerPosition))
    try:
        todo = []
        for i, pref in PLAN:
            it = tl.item(i)
            if not it.name.startswith(pref):
                w('index %d is %s, not %s: stop' % (i, it.name[:40], pref))
                return
            rg = adsk.fusion.RigidGroup.cast(it.entity)
            mem = [o for o in rg.occurrences]
            top = top_level(mem)
            todo.append((it, rg, top))
            w('%s: %d listed -> %d top-level: %s' % (rg.name[:50], len(mem), len(top), [o.fullPathName[-46:] for o in top][:40]))
        for it, rg, top in todo:
            it.rollTo(True)
            coll = adsk.core.ObjectCollection.create()
            for o in top:
                coll.add(o)
            ok = rg.setOccurrences(coll, True)
            w('  set %s: %d top-level, includeChildren True -> %s' % (rg.name[:40], len(top), ok))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    finally:
        tl.moveToEnd()
        w('moved to end: marker %d count %d' % (tl.markerPosition, tl.count))
    try:
        for i, pref in PLAN:
            it = tl.item(i)
            rg = adsk.fusion.RigidGroup.cast(it.entity)
            w('  %d %s health %d, listed now %d' % (i, it.name[:50], it.healthState, rg.occurrences.count))
        for i in range(tl.count - 12, tl.count):
            it = tl.item(i)
            if it.name.startswith('Position'):
                w('  %d %s health %d %s' % (i, it.name, it.healthState, (it.errorOrWarningMessage or '')[:80]))
        badj = []
        nj = 0
        for comp in des.allComponents:
            for coll in (comp.joints, comp.asBuiltJoints):
                for j in coll:
                    nj += 1
                    if j.healthState != 0:
                        badj.append((comp.name[:30], j.name[:50], j.healthState, (j.errorOrWarningMessage or '')[:80]))
        w('joints %d, unhealthy %s' % (nj, badj))
        w('pending %s; modified %s' % (des.snapshots.hasPendingSnapshot, app.activeDocument.isModified))
    except Exception:
        w('FAILED (after) ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
