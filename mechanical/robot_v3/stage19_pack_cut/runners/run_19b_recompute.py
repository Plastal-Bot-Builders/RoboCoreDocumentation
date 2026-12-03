import adsk.core, adsk.fusion, traceback
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_recompute_log.txt'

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
        it = tl.item(2331)
        w('roll before %d %s' % (2331, it.name))
        if it.name.startswith('Stage 10 jaw gears'):
            it.rollTo(True)
            w('marker %d' % tl.markerPosition)
    except Exception:
        w('FAILED ' + traceback.format_exc())
    finally:
        tl.moveToEnd()
        w('moved to end: marker %d count %d' % (tl.markerPosition, tl.count))
    try:
        bad, pos_ok = [], 0
        for i in range(2300, tl.count):
            t = tl.item(i)
            h = t.healthState
            if t.name.startswith('Position') and h == 0:
                pos_ok += 1
            if h in (1, 2):
                bad.append('  %d %s state %d | %s' % (i, t.name[:60], h, (t.errorOrWarningMessage or '')[:90]))
        w('items 2300..%d: %d warnings/errors, healthy Position items %d' % (tl.count - 1, len(bad), pos_ok))
        for b in bad:
            w(b)
        w('pending %s modified %s' % (des.snapshots.hasPendingSnapshot, app.activeDocument.isModified))
    except Exception:
        w('FAILED (scan) ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
