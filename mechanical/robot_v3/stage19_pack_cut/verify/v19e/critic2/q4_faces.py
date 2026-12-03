"""q4: faces of the frame around the 19e strip, 19d vs 19e (critic-1's validated 'servo' crops, robot coordinates):
 - which faces are new / trimmed by 19e (a face of 19e whose sample points are not all on the 19d boundary);
 - print-support check (frames print floor-down, z up): outward normal z-component per face; a downward-facing face
   flatter than 45 deg from vertical (n_z < -0.7071) would need support;
 - thin material: from sample points on every new/trimmed face, march inward (against the outward normal) to the first
   exit from material; also the same for the 19d faces in the same window, for comparison.
usage: q4_faces.py robot"""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *

robot = sys.argv[1]
key = FRAME[robot]
WINB = (18.0, 21.8, 68.9, 71.2, 67.0, 86.0)      # x, y, z window around the strip (y 69.5..70.5) and the post face
t0 = time.time()
crops = {s: read_brep(CRIT1 + 'k1_%s_%s_%s_servo.brep' % (robot, key, s)) for s in ('before', 'after')}
ins = {s: Inside(c) for s, c in crops.items()}


def in_win(b):
    return not (b.xmax < WINB[0] or b.xmin > WINB[1] or b.ymax < WINB[2] or b.ymin > WINB[3] or b.zmax < WINB[4] or b.zmin > WINB[5])


def thickness(I, p, n, maxd=8.0):
    """march from p against the outward normal n (into material) to the first OUT point."""
    d = 0.01
    if not I((p[0] - d * n[0], p[1] - d * n[1], p[2] - d * n[2])):
        return 0.0
    while d < maxd:
        d2 = d + 0.05
        if not I((p[0] - d2 * n[0], p[1] - d2 * n[1], p[2] - d2 * n[2])):
            lo, hi = d, d2
            while hi - lo > 0.001:
                m = 0.5 * (lo + hi)
                if I((p[0] - m * n[0], p[1] - m * n[1], p[2] - m * n[2])):
                    lo = m
                else:
                    hi = m
            return 0.5 * (lo + hi)
        d = d2
    return maxd


bnd_before = crops['before']
for state in ('before', 'after'):
    print('=' * 16, robot, key, state, '(19d)' if state == 'before' else '(19e)', '[%.0f s]' % (time.time() - t0), flush=True)
    rows = []
    for f in faces_of(crops[state]):
        t, prm, b, area = face_info(f)
        if not in_win(b):
            continue
        smp = face_normal_samples(f, 6)
        if not smp:
            continue
        # new/trimmed vs 19d: are the sample points on the 19d boundary?
        if state == 'after':
            offs = [dist(vtx(p), bnd_before)[0] for p, n in smp[:12]]
            status = 'same-as-19d' if max(offs) < 1e-4 else ('NEW' if min(offs) > 1e-4 else 'partly-new')
        else:
            status = '19d'
        nz = [n[2] for p, n in smp]
        th = [thickness(ins[state], p, n) for p, n in smp[:16]]
        desc = ('plane n (%.3f %.3f %.3f)' % prm['n']) if t == 'plane' else (('cyl r %.3f axis (%.2f %.2f %.2f) loc (%.3f %.3f %.3f)' % ((prm['r'],) + prm['dir'] + prm['loc'])) if t == 'cyl' else t)
        rows.append((status, desc, b, area, min(nz), max(nz), min(th), sum(th) / len(th)))
    rows.sort(key=lambda r: (r[0], r[2].xmin, r[2].ymin, r[2].zmin))
    print('  status | face | bbox | area mm2 | n_z min..max (support if < -0.7071) | thickness behind the face: min / mean', flush=True)
    for st, desc, b, area, nz0, nz1, tmin, tmean in rows:
        flag = '  <-- DOWNWARD >45deg' if nz0 < -0.7071 else ('  (down-facing, <=45 deg from vertical)' if nz0 < -0.01 else '')
        thin = '  <-- THIN' if tmin < 0.8 else ''
        print('  %-11s | %-62s | %s | %8.3f | %+.3f..%+.3f%s | %.3f / %.3f%s' % (st, desc[:62], bbs(b), area, nz0, nz1, flag, tmin, tmean, thin), flush=True)
print('done %.0f s' % (time.time() - t0), flush=True)
