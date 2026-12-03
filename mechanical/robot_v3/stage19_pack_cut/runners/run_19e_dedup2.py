import adsk.core, adsk.fusion, traceback
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19e_dedup2_log.txt'
PREF = ('PC cut_e: P2 right', 'Stage 19d tray copy: P2 right', 'Stage 19d Stage 18 frame: P2 right')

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
        ok = tl.count == 3594 and all(tl.item(i).name.startswith(PREF) for i in range(3588, 3594))
        w('timeline %d, duplicate set at 3588..3593 recognised: %s' % (tl.count, ok))
        if ok:
            vt = g['main_body'](g['proxy'](root, 'tray').component).volume * 1000
            vf = g['main_body'](g['proxy'](root, 'frame18').component).volume * 1000
            for i in range(3593, 3587, -1):
                it = tl.item(i)
                e = it.entity
                w('delete %d %s: %s' % (i, it.name[:70], e.deleteMe() if e else 'no entity'))
            vt2 = g['main_body'](g['proxy'](root, 'tray').component).volume * 1000
            vf2 = g['main_body'](g['proxy'](root, 'frame18').component).volume * 1000
            w('tray %.1f -> %.1f, frame18 %.1f -> %.1f; bodies %d / %d' % (vt, vt2, vf, vf2, g['proxy'](root, 'tray').component.bRepBodies.count, g['proxy'](root, 'frame18').component.bRepBodies.count))
        w('timeline %d marker %d pending %s; tail %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot,
          [(i, tl.item(i).name[:40], tl.item(i).healthState) for i in range(tl.count - 7, tl.count)]))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
