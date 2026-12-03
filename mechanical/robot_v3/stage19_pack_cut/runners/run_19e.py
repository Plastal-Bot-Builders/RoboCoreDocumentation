import adsk.core, adsk.fusion, traceback
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19e_log.txt'

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        g = {}
        exec(open(PC + 'pc_fusion_lib.py', encoding='utf-8').read(), g)
        for key, label in (('tray', 'Stage 19d tray copy: P2 right d4 tip relief in the merged cradle strut (M3x14 can clamp the 683ZZ)'),
                           ('frame18', 'Stage 19d Stage 18 frame: P2 right d4 tip relief in the merged cradle strut (M3x14 can clamp the 683ZZ)')):
            w(g['step_tools']('cut_e', key))
            w(g['step_combine'](key, 'cut', label))
        app, des, root = g['ctx']()
        tl = des.timeline
        w('timeline %d marker %d pending %s; tail warnings %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot,
          [(i, tl.item(i).name[:34], tl.item(i).healthState) for i in range(tl.count - 8, tl.count) if tl.item(i).healthState in (1, 2)]))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
