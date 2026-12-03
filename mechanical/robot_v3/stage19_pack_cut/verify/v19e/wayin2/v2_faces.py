"""v2: describe the frame crop faces (exact surface parameters, optimal bboxes, areas) for both robots and check that the
two crops are the same geometry; list the servo case faces with their exact parameters."""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *


def obb(s):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(s, b, False, False)
    return b.Get()


def desc(f):
    b = obb(f)
    return '%-58s area %8.3f  x %8.3f..%8.3f y %8.3f..%8.3f z %8.3f..%8.3f' % (face_info(f), area(f), b[0], b[3], b[1], b[4], b[2], b[5])


rows = {}
for case in ('bc_19e', 's18_19e'):
    C = read_brep(W2 + 'crop_%s.brep' % case)
    fl = subshapes(C, TopAbs_FACE)
    rows[case] = sorted(desc(f) for f in fl)
    if case == 'bc_19e':
        print('== crop faces %s (%d), sorted by description' % (case, len(fl)))
        for r in rows[case]:
            print('  ' + r)
same = rows['bc_19e'] == rows['s18_19e']
print('crop face lists identical (bc vs s18, description incl. area and bbox to 1e-3): %s' % same)
if not same:
    a, b = set(rows['bc_19e']), set(rows['s18_19e'])
    for r in sorted(a - b):
        print('  only bc : ' + r)
    for r in sorted(b - a):
        print('  only s18: ' + r)
S = read_brep(W2 + 'servo_bc_19e.brep')
sols = subshapes(S, TopAbs_SOLID)
for si in (1, 0):
    print('== servo solid %d (%s) faces with area >= 0.5 mm2 (spline: only planes and r>=2.4 cylinders)' % (si, GROUP_OF[si]))
    for i, f in enumerate(subshapes(sols[si], TopAbs_FACE)):
        a = area(f)
        d = face_info(f)
        if a < 0.5:
            continue
        if si == 0 and not (d.startswith('plane x') or 'r2.4' in d or 'r2.5' in d):
            continue
        print('  s%d f%03d %s' % (si, i, desc(f)))
