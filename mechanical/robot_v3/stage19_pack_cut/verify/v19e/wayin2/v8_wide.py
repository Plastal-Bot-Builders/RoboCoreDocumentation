"""v8: the -x side. Descent at larger -x offsets against the WIDE crop (x -34..34, reaches the left upright), coarse dz
grid, all servo groups; plus the face subset of the full frame (no boolean) as a cross-check at every pose.
usage: v8_wide.py <case>"""
import sys, time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *

case = sys.argv[1]
S = read_brep(W2 + 'servo_%s.brep' % case)
sols = subshapes(S, TopAbs_SOLID)
grp = {g: compound([s for i, s in enumerate(sols) if GROUP_OF[i] == g]) for g in GROUPS}
C = subshapes(read_brep(W2 + 'wide_crop_%s.brep' % case), TopAbs_SOLID)[0]
Fs = read_brep(W2 + 'wide_faces_%s.brep' % case)
cidx = FaceIndex(C)


def fdesc(sub, kind, unmove):
    s0 = sub.Moved(unmove)
    if kind == 'face':
        return face_info(s0)
    b = bbox(s0)
    return '%s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (kind, b[0], b[3], b[1], b[4], b[2], b[5])


DXS = [-2.7, -3.5, -4.0, -5.0, -6.0, -7.4, -7.5, -8.0, -10.0, -12.0, -14.0, -16.0, -16.9694, -17.1]
DZS = [25.0, 15.0, 12.0, 10.0, 8.5, 6.0, 4.0, 2.3, 1.0, 0.5, 0.3, 0.0]
T0 = time.time()
for dx in DXS:
    worst = None
    for dz in DZS:
        L = TopLoc_Location(translation(-dx, 0, -dz))
        Cm = C.Moved(L)
        un = L.Inverted()
        best = None
        for g in GROUPS:
            d, D = dist(grp[g], Cm)
            n, sl = solutions(D, 1)
            fd = fdesc(sl[0]['sub2'], sl[0]['kind2'], un) if sl else '-'
            if best is None or d < best[0]:
                best = (d, g, fd, (sl[0]['p1'][0] + dx, sl[0]['p1'][1], sl[0]['p1'][2] + dz) if sl else None)
        dfs = dist(S, Fs.Moved(L))[0]
        print('dx %+8.4f dz %5.2f: min %.4f %-9s vs frame %-40s at servo point (%.3f %.3f %.3f) | face subset %.4f  (%.0f s)' % (
            dx, dz, best[0], best[1], best[2][:40], *(best[3] or (0, 0, 0)), dfs, time.time() - T0), flush=True)
        if dz > 0.25 and (worst is None or best[0] < worst[0]):
            worst = (best[0], dz, best[1], best[2])
    print('  -> dx %+.4f: smallest gap above the landing (dz >= 0.3): %.4f at dz %.2f, %s vs %s' % (dx, worst[0], worst[1], worst[2], worst[3]), flush=True)
print('done', flush=True)
