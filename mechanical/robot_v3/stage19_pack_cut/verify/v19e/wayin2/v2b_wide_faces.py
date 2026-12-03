"""v2b: faces of the wide crop (x -34..34) that lie at x < -8, to see what is on the servo's -x side."""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *
def obb(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False); return b.Get()
for case in ('bc_19e', 's18_19e'):
    C = read_brep(W2 + 'wide_crop_%s.brep' % case)
    print('== wide crop %s faces with xmin < -8' % case)
    rows = []
    for f in subshapes(C, TopAbs_FACE):
        b = obb(f)
        if b[0] < -8:
            rows.append('%-58s area %8.3f  x %8.3f..%8.3f y %8.3f..%8.3f z %8.3f..%8.3f' % (face_info(f), area(f), b[0], b[3], b[1], b[4], b[2], b[5]))
    for r in sorted(rows):
        print('  ' + r.replace('-0.000', '0.000'))
