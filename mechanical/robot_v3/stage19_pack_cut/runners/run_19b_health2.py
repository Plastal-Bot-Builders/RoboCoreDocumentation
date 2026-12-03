import adsk.core, adsk.fusion, traceback
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_health2_log.txt'

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        tl = des.timeline
        n = tl.count
        w('timeline %d' % n)
        pos_ok = 0
        for i in range(n):
            it = tl.item(i)
            h = it.healthState
            nm = it.name
            if nm.startswith('Position') and h == 0:
                pos_ok += 1
            if h in (1, 2):
                w('  %d %s state %d | %s' % (i, nm[:60], h, (it.errorOrWarningMessage or '')[:110]))
        w('healthy Position items: %d' % pos_ok)
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
