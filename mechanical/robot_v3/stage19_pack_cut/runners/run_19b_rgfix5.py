import adsk.core, adsk.fusion, traceback
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_rgfix5_log.txt'

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tl = des.timeline
    try:
        it = tl.item(tl.count - 1)
        w('last item %d %s' % (tl.count - 1, it.name))
        if it.name.startswith('RG Stage 19 chassis hardware'):
            w('delete: %s' % it.entity.deleteMe())
        p48 = tl.item(3514)
        w('item 3514 %s' % p48.name)
        if p48.name == 'Position48':
            p48.rollTo(True)
    except Exception:
        w('FAILED ' + traceback.format_exc())
    finally:
        tl.moveToEnd()
        w('moved to end: marker %d count %d' % (tl.markerPosition, tl.count))
    try:
        for i in range(tl.count - 11, tl.count):
            it = tl.item(i)
            w('  %d %s health %d %s' % (i, it.name[:60], it.healthState, (it.errorOrWarningMessage or '')[:70]))
        badj, nj = [], 0
        for comp in des.allComponents:
            for j in comp.joints:
                nj += 1
                if j.healthState != 0:
                    badj.append((comp.name[:30], j.name[:50], j.healthState, (j.errorOrWarningMessage or '')[:80]))
            for j in comp.asBuiltJoints:
                nj += 1
                t = j.timelineObject
                if t and t.healthState != 0:
                    badj.append((comp.name[:30], j.name[:50], t.healthState, (t.errorOrWarningMessage or '')[:80]))
        w('joints %d, unhealthy %s' % (nj, badj))
        w('pending %s; modified %s' % (des.snapshots.hasPendingSnapshot, app.activeDocument.isModified))
    except Exception:
        w('FAILED (after) ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
