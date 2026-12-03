import math, sys
import cadquery as cq
src = open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage15_vwheels/s15_make_parts.py').read().split("export('front_bracket_R'")[0]
src = src.replace("OUT = sys.argv[1]", "OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/step'")
g = {}
exec(compile(src, 's15_defs', 'exec'), g)
s = g['m5_button'](25.0)
cq.exporters.export(s, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/step/screw_ISO7380_M5x25.step', 'STEP')
b = s.val().BoundingBox()
print('M5x25 bbox', round(b.xmin,2), round(b.xmax,2), round(b.ymin,2), round(b.ymax,2), round(b.zmin,2), round(b.zmax,2), 'vol', round(s.val().Volume(),1))
