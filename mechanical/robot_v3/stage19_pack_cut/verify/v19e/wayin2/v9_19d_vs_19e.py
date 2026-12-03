"""v9: what the 19e cut changed on the way in: case+tabs group (gear boss) distance to the 19d and the 19e crop at a few
descent poses at dx -2.7, and full-frame point classification at the boss's +y side beside the +y post (x 19.0)."""
import sys, time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *

for rob in ('bc', 's18'):
    S = read_brep(W2 + 'servo_%s_19e.brep' % rob)
    case_solid = subshapes(S, TopAbs_SOLID)[1]
    for st in ('19d', '19e'):
        C = subshapes(read_brep(W2 + 'crop_%s_%s.brep' % (rob, st)), TopAbs_SOLID)[0]
        F = subshapes(read_brep(W2 + 'frame_full_%s_%s.brep' % (rob, st)), TopAbs_SOLID)[0]
        for dz in (0.0, 1.0, 1.5, 3.0, 5.0, 8.0, 10.0, 11.0):
            d = dist(case_solid, C.Moved(TopLoc_Location(translation(2.7, 0, -dz))))[0]
            # boss +y side points beside the post (boss axis y 64.0041 z 76.9959+dz, r 6)
            pts = [(19.0, 64.0041 + 6.0 - 0.1, 76.9959 + dz), (19.3, 64.0041 + 5.9, 76.9959 + dz + 0.8),
                   (19.3, 64.0041 + 5.6, 76.9959 + dz + 2.1)]
            cls = [classify(F, p) for p in pts]
            print('%s %s dx -2.7 dz %5.2f: case+tabs to crop %.4f | boss +y points %s in the FULL frame: %s' % (
                rob, st, dz, d, ['(%.2f %.3f %.3f)' % p for p in pts], cls), flush=True)
print('done')
