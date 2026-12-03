"""q3: wall around the lift servo's rear tab pilot (MG90S kit tab self-tapper 2.0x8 @ y 72.554, z 76.996; pilot d1.7,
thread major d2.0, axis along x) in the frames, 19d vs 19e, both robots. Two independent methods:
 A. classifier rays: from the pilot axis, in the YZ plane, every 7.5 deg, at several x stations: first exit from material
    beyond r 0.85 (coarse 0.05 mm steps then bisection to 0.0005 mm). wall = r_exit - 0.85 (pilot) and r_exit - 1.0
    (thread major). Also checks that the ring r 0.86..1.05 is fully material (no break-in from the strip).
 B. BRepExtrema: distance from the pilot axis segment pieces to every crop face except the pilot's own faces.
usage: q3_wall.py robot"""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *

robot = sys.argv[1]
key = FRAME[robot]
YC, ZC, RP, RM = 72.554, 76.996, 0.85, 1.0
XS = [14.8, 15.5, 16.5, 17.5, 18.3, 18.65, 18.72, 18.8, 19.2, 19.6, 20.0, 20.4, 20.8, 21.05]
ANG = [i * 7.5 for i in range(48)]          # deg; 0 = +y (rear), 90 = +z (up), 180 = -y (toward the strip / servo boss)
t0 = time.time()


def exit_r(I, x, a):
    cy, sz = math.cos(math.radians(a)), math.sin(math.radians(a))
    r = RP + 0.003
    if not I((x, YC + r * cy, ZC + r * sz)):
        return RP          # open right at the pilot wall
    while r < 6.0:
        r2 = r + 0.05
        if not I((x, YC + r2 * cy, ZC + r2 * sz)):
            lo, hi = r, r2
            while hi - lo > 0.0005:
                m = 0.5 * (lo + hi)
                if I((x, YC + m * cy, ZC + m * sz)):
                    lo = m
                else:
                    hi = m
            return 0.5 * (lo + hi)
        r = r2
    return 6.0


for state in ('before', 'after'):
    crop = read_brep(CRIT1 + 'k1_%s_%s_%s_servo.brep' % (robot, key, state))
    I = Inside(crop)
    print('=' * 16, robot, key, state, '(19d)' if state == 'before' else '(19e)', 'crop vol %.3f  [%.0f s]' % (crop.Volume(), time.time() - t0), flush=True)
    print('  A. rays: x | open at pilot wall? ring r0.86..1.05 all material? | min wall from pilot (deg) | from thread major | wall toward -y (180) | +-15 | +-30 | +-45 deg', flush=True)
    for x in XS:
        rs = {a: exit_r(I, x, a) for a in ANG}
        inner_open = I((x, YC, ZC)) is False and all(not I((x, YC + 0.8 * math.cos(math.radians(a)), ZC + 0.8 * math.sin(math.radians(a)))) for a in ANG[::4])
        ring = all(I((x, YC + rr * math.cos(math.radians(a)), ZC + rr * math.sin(math.radians(a)))) for a in ANG for rr in (0.86, 0.95, 1.05))
        amin = min(rs, key=lambda a: rs[a])
        print('  x %6.2f | pilot open %s | ring solid %s | min %.4f at %5.1f | major %.4f | 180: %.4f | 165/195: %.4f %.4f | 150/210: %.4f %.4f | 135/225: %.4f %.4f' % (
            x, inner_open, ring, rs[amin] - RP, amin, rs[amin] - RM, rs[180.0] - RP, rs[165.0] - RP, rs[195.0] - RP, rs[150.0] - RP,
            rs[210.0] - RP, rs[135.0] - RP, rs[225.0] - RP), flush=True)
    # B. exact distances (BRepExtrema) from axis pieces to faces other than the pilot's own
    fl = faces_of(crop)
    pil, others = [], []
    for f in fl:
        t, prm, b, area = face_info(f)
        if t == 'cyl' and abs(prm['r'] - RP) < 1e-3 and abs(abs(prm['dir'][0]) - 1) < 1e-6 and abs(prm['loc'][1] - YC) < 1e-3 and abs(prm['loc'][2] - ZC) < 1e-3:
            pil.append(f)
            continue
        if t == 'plane' and abs(abs(prm['n'][0]) - 1) < 1e-9 and b.ymin > YC - RP - 1e-3 and b.ymax < YC + RP + 1e-3 and b.zmin > ZC - RP - 1e-3 and b.zmax < ZC + RP + 1e-3:
            pil.append(f)        # pilot bottom disc
            continue
        if b.xmax < 14.0 or b.xmin > 21.6 or b.ymax < 66.0 or b.ymin > 79.0 or b.zmax < 70.0 or b.zmin > 84.0:
            continue
        others.append((f, t, prm, b, area))
    print('  B. pilot faces found: %d; candidate faces near the post: %d' % (len(pil), len(others)), flush=True)
    for xa, xb in ((15.0, 18.6), (18.6, 18.7), (18.7, 21.0)):
        s = seg((xa, YC, ZC), (xb, YC, ZC))
        res = []
        for f, t, prm, b, area in others:
            d, p, q = dist(s, cq.Shape.cast(f))
            res.append((d, t, prm, b, q))
        res.sort(key=lambda r: r[0])
        print('   axis x %.2f..%.2f: nearest faces:' % (xa, xb), flush=True)
        for d, t, prm, b, q in res[:4]:
            desc = ('plane n (%.3f %.3f %.3f)' % prm['n']) if t == 'plane' else (('cyl r %.3f loc (%.3f %.3f %.3f)' % ((prm['r'],) + prm['loc'])) if t == 'cyl' else t)
            print('      d %.4f -> wall from pilot %.4f, from thread major %.4f | %s | at (%.3f %.3f %.3f) | face %s' % (
                d, d - RP, d - RM, desc, q[0], q[1], q[2], bbs(b)), flush=True)
print('done %.0f s' % (time.time() - t0), flush=True)
