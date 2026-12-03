import adsk.core, adsk.fusion, traceback
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19e_dedup_log.txt'

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        g = {}
        exec(open(PC + 'pc_fusion_lib.py', encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        tl = des.timeline
        w('timeline %d marker %d' % (tl.count, tl.markerPosition))
        names = [tl.item(i).name for i in range(3582, tl.count)]
        for i, n in zip(range(3582, tl.count), names):
            w('  %d %s' % (i, n[:90]))
        first = [n for n in names[:6]]
        dup = names[6:12]
        if tl.count == 3594 and first == dup:
            vt = g['main_body'](g['proxy'](root, 'tray').component).volume * 1000
            vf = g['main_body'](g['proxy'](root, 'frame18').component).volume * 1000
            for i in range(tl.count - 1, 3587, -1):
                it = tl.item(i)
                e = it.entity
                w('delete %d %s: %s' % (i, it.name[:60], e.deleteMe() if e else 'no entity'))
            vt2 = g['main_body'](g['proxy'](root, 'tray').component).volume * 1000
            vf2 = g['main_body'](g['proxy'](root, 'frame18').component).volume * 1000
            w('tray %.1f -> %.1f, frame18 %.1f -> %.1f' % (vt, vt2, vf, vf2))
        else:
            w('not the expected duplicate pattern; nothing deleted')
        w('timeline %d marker %d pending %s; tail warnings %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot,
          [(i, tl.item(i).name[:34], tl.item(i).healthState) for i in range(tl.count - 8, tl.count) if tl.item(i).healthState in (1, 2)]))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
