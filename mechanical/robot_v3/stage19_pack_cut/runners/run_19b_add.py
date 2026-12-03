import adsk.core, adsk.fusion
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_add_log.txt'

def run(_context: str):
    g = {}
    exec(open(LIB, encoding='utf-8').read(), g)
    s = g['step_hw_lift_add']() + '\n' + g['step_hw_bc_add']()
    open(OUT, 'w').write(s)
    print(s)
