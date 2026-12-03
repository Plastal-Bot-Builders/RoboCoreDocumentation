import os
src = open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage14_branding/s14_make_tools.py', encoding='utf-8').read().split('TOP = 1.0')[0]
src = src.replace("OUT = sys.argv[1]", "OUT = '/tmp'")
g = {'__name__': 'tools_R'}
exec(compile(src, 's14_defs', 'exec'), g)
import cadquery as cq
r, w = g['mark']('lockup', 10.5, 0.0, 0.0, -0.6, 1.0)
cq.exporters.export(r, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/step/tool_R_rear_face_lockup.step', 'STEP')
bb = r.val().BoundingBox()
print('tool_R lockup %.1f x 10.5 mm, bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, solids %d' % (w, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, len(r.val().Solids())))
