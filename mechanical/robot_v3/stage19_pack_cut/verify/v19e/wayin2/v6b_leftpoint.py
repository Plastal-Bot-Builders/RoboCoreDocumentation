"""v6b: the one bc test point of v6 that was placed on the wrong side of the left upright's inner face (x -23.5, normal
+x: material is at x < -23.5). Classify both sides against the FULL bc frame."""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *
for case in ('bc_19e',):
    F = subshapes(read_brep(W2 + 'frame_full_%s.brep' % case), TopAbs_SOLID)[0]
    for p in ((-23.45, 58.0, 77.0), (-23.55, 58.0, 77.0)):
        print(case, p, classify(F, p))
