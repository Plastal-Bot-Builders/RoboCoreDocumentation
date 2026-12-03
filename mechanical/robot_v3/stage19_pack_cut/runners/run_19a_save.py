import adsk.core, adsk.fusion
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'

def run(_context: str):
    g = {}
    exec(open(LIB, encoding='utf-8').read(), g)
    print(g['step_save']('Stage 19a: pack cut, geometry - lift arm L 683ZZ pocket at P1, arm R counterbore for the MG90S kit horn screw, head jaw-stub pilots and gripper tab bosses, jaw R pilots d1.7; ball-caster tray copy P1 left boss + M3x14 hole, servo posts 6 mm pilots, line sensor M3x10 at xr 25.8, cradle screw clearance; caster bridge and upper bridge tip room.'))
