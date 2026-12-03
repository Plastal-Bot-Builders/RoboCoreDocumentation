import cadquery as cq, sys
D='/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/step_after_s18/'
for k in ('arm_L','arm_R','link_L','link_R','servo_lift','head','servo_grip','jaw_L','jaw_R','horn_shoulder'):
    try:
        v=cq.importers.importStep(D+k+'_native.step').vals(); print(k,'ok',len(v))
    except Exception as e:
        print(k,'FAIL',e)
