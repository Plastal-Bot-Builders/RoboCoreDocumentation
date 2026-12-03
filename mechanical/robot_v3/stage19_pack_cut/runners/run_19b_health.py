import adsk.core, adsk.fusion, traceback
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_health_log.txt'

def run(_context: str):
    log = []
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        tl = des.timeline
        bad = []
        for i in range(tl.count):
            it = tl.item(i)
            if it.healthState != 0:
                bad.append((i, it.name, it.healthState, (it.errorOrWarningMessage or '')[:160], it.isSuppressed, it.isRolledBack))
        log.append('timeline %d, not healthy: %d' % (tl.count, len(bad)))
        for b in bad:
            log.append('  %d %s state %d supp %s rb %s | %s' % (b[0], b[1][:60], b[2], b[4], b[5], b[3]))
        it = tl.item(3518)
        log.append('item 3518: %s state %d' % (it.name, it.healthState))
        if it.name == 'Position50' and it.healthState != 0:
            e = it.entity
            log.append('delete Position50: %s' % (e.deleteMe() if e else 'no entity'))
            log.append('timeline now %d; pending %s' % (tl.count, des.snapshots.hasPendingSnapshot))
            for i in range(tl.count - 12, tl.count):
                log.append('  %d %s %d' % (i, tl.item(i).name[:60], tl.item(i).healthState))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
