"""Fusion runner, Stage 19c: the pack-cut frame features on the Stage 18 iteration frame (same features as the
ball-caster tray copy in 19a: P1 left 683ZZ seat + d3.4, lift servo posts for the MG90S kit tab screws). No save."""
import adsk.core, adsk.fusion, traceback

LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19c_log.txt'


def run(_context: str):
    log = []
    try:
        g = {}
        exec(open(LIB, encoding='utf-8').read(), g)
        log.append(g['step_tools']('join', 'frame18'))
        log.append(g['step_combine']('frame18', 'join', 'Stage 19c Stage 18 frame: P1 left MR85ZZ pocket filled + d5 boss, lift servo posts extended to x 21.2, old pilots filled'))
        log.append(g['step_tools']('cut', 'frame18'))
        log.append(g['step_combine']('frame18', 'cut', 'Stage 19c Stage 18 frame: P1 left d3.4 (M3x14 + nyloc), lift servo tab pilots d1.7 6.4 deep'))
        app, des, root = g['ctx']()
        tl = des.timeline
        log.append('timeline %d unhealthy %s' % (tl.count, [(i, tl.item(i).name[:40], tl.item(i).healthState) for i in range(tl.count - 30, tl.count)
                                                            if tl.item(i).healthState not in (0, 5)]))
        occ = g['proxy'](root, 'frame18')
        log.append('frame18 bodies %d: %s' % (occ.component.bRepBodies.count, [(b.name[:30], round(b.volume * 1000, 1)) for b in occ.component.bRepBodies]))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
