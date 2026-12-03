"""v11: complete near-pair table at key poses (not only the minimum): every servo face against every crop face whose
bounding boxes come within 0.7 mm, exact face-to-face BRepExtrema distance, pairs under 0.6 mm grouped by
(servo solid group + face geometry, frame face geometry). This shows the secondary gaps that a group minimum hides
(e.g. gear boss over the U floor at the seat, gear boss to the +y post) and cross-checks the group minima by a different
enumeration.
usage: v11_pairs.py <case>"""
import sys, time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *

case = sys.argv[1]
S = read_brep(W2 + 'servo_%s.brep' % case)
sols = subshapes(S, TopAbs_SOLID)
C = subshapes(read_brep(W2 + 'crop_%s.brep' % case), TopAbs_SOLID)[0]
cf = [(f, bbox(f), face_info(f)) for f in subshapes(C, TopAbs_FACE)]
sf = []
for si, so in enumerate(sols):
    for f in subshapes(so, TopAbs_FACE):
        sf.append((si, f, bbox(f), face_info(f)))
print('%s: %d servo faces, %d crop faces' % (case, len(sf), len(cf)), flush=True)


def bgap(a, b):
    dx = max(0.0, max(a[0], b[0]) - min(a[3], b[3]))
    dy = max(0.0, max(a[1], b[1]) - min(a[4], b[4]))
    dz = max(0.0, max(a[2], b[2]) - min(a[5], b[5]))
    return (dx * dx + dy * dy + dz * dz) ** 0.5


def sname(si, d):
    g = GROUP_OF[si]
    return '%s %s' % (g, d)


POSES = [(-2.7, 0.0), (-1.0, 0.0), (0.0, 0.0), (-1.0, 0.5), (0.0, 0.5),
         (-2.7, 0.3), (-2.7, 2.3), (-2.7, 5.0), (-2.7, 8.5), (-2.7, 10.4), (-2.7, 11.0), (-2.7, 12.0),
         (-3.5, 5.0), (-3.5, 0.0), (-2.9, 5.0)]
for dx, dz in POSES:
    t0 = time.time()
    rows = {}
    npairs = 0
    for si, f, b, d in sf:
        bm = (b[0] + dx, b[1], b[2] + dz, b[3] + dx, b[4], b[5] + dz)
        fm = None
        for f2, b2, d2 in cf:
            if bgap(bm, b2) > 0.7:
                continue
            if fm is None:
                fm = moved(f, dx, 0, dz)
            npairs += 1
            dd = dist(fm, f2)[0]
            if dd < 0.6:
                k = (sname(si, d), d2)
                if k not in rows or dd < rows[k]:
                    rows[k] = dd
    print('== %s pose dx %+.2f dz %.2f: %d face pairs tested (%.0f s); pairs under 0.6 mm:' % (case, dx, dz, npairs, time.time() - t0), flush=True)
    for (a, b), v in sorted(rows.items(), key=lambda kv: kv[1]):
        print('   %.4f  %-58s | %s' % (v, a[:58], b), flush=True)
print('done', flush=True)
