import adsk.core, adsk.fusion
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19a2_log.txt'

def run(_context: str):
    g = {}
    exec(open(LIB, encoding='utf-8').read(), g)
    log = []
    log.append(g['step_tools']('join', 'tray'))
    log.append(g['step_combine']('tray', 'join', 'Stage 19a tray copy: P1 left MR85ZZ pocket filled + d5 boss, lift servo posts extended, old pilots filled'))
    log.append(g['step_tools']('cut', 'tray'))
    log.append(g['step_combine']('tray', 'cut', 'Stage 19a tray copy: P1 left d3.4 (M3x14 + nyloc), servo tab pilots d1.7 6 deep, line sensor M3x10 at xr 25.8, cradle screw clearance d3.4'))
    log.append(g['step_tools']('cut', 'caster_bridge'))
    log.append(g['step_combine']('caster_bridge', 'cut', 'Stage 19a front caster bridge: d3.4 through the cap above each insert (M3x10 tips)'))
    log.append(g['step_tools']('cut', 'upper_bridge'))
    log.append(g['step_combine']('upper_bridge', 'cut', 'Stage 19a upper bridge: d2.2 tip room under the PCB rear tabs (M2x6)'))
    app, des, root = g['ctx']()
    tl = des.timeline
    bad = [(i, tl.item(i).name[:50], tl.item(i).healthState) for i in range(3420, tl.count) if tl.item(i).healthState not in (0, 5)]
    log.append('timeline %d, unhealthy %s' % (tl.count, bad))
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
