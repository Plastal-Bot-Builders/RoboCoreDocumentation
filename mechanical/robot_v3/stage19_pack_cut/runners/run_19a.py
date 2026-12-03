import adsk.core, adsk.fusion
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19a_log.txt'

def run(_context: str):
    g = {}
    exec(open(LIB, encoding='utf-8').read(), g)
    log = []
    log.append(g['step_combine']('arm_L', 'cut', 'Stage 19a arm L: 683ZZ pocket d7.1 x 3.0 + d5.6 web at P1 (replaces the MR85ZZ + dowel)'))
    log.append(g['step_tools']('cut', 'arm_R'))
    log.append(g['step_combine']('arm_R', 'cut', 'Stage 19a arm R: d5.2 counterbore + d2.8 for the MG90S kit M2.5x4 horn screw (about 3 mm in the spline)'))
    log.append(g['step_tools']('cut', 'jaw_R'))
    log.append(g['step_combine']('jaw_R', 'cut', 'Stage 19a jaw R: horn screw pilots d1.5 -> d1.7 (salvaged 2 mm self-tappers)'))
    log.append(g['step_tools']('join', 'head'))
    log.append(g['step_combine']('head', 'join', 'Stage 19a head: jaw stub holes and the jaw L nut pocket filled, gripper servo tab bosses'))
    log.append(g['step_tools']('cut', 'head'))
    log.append(g['step_combine']('head', 'cut', 'Stage 19a head: d2.5 pilots for three M3x10 jaw stubs (jaw L top counterbore), d1.7 gripper tab pilots 6 deep'))
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
