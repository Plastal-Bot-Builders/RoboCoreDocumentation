"""q5: upper bridge (Stage 11 Upper bridge + carry handle, tray copy), 19d vs 19e, robot coordinates (bc transform).
19e cut d2.5 pilots on the front M3x10 axes (y -25.1, z 44.5), |x| 27.5..34.1. Checks:
 1. plane sections around the pilot (YZ planes at several |x|);
 2. classifier rays from the screw axis every 7.5 deg at several |x|: wall beyond r 1.25 (pilot) and r 1.5 (thread major),
    open arc (breakout) at r 1.26 / 1.4 / 1.5;
 3. exact distances (BRepExtrema) from the screw axis to the faces that are not the pilot's own: PCB tip room, front
    face, inner cavity ...;
 4. thread ring r 1.25..1.5 and core r < 1.2 over the pad (|x| 28..34): fraction of points in material;
 5. skin gone? lip between the old (y -25.0) and new (y -25.1) bores near the mouth.
usage: q5_bridge.py"""
import random
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *

YC, ZC, RP, RM = -25.1, 44.5, 1.25, 1.5
t0 = time.time()
B = {s: part(s, 'bc', 'upper_bridge') for s in ('before', 'after')}
for s, b in B.items():
    print('%s: vol %.3f solids %d %s' % (s, b.Volume(), len(b.Solids()), bbs(b.BoundingBox())), flush=True)
I = {s: Inside(b) for s, b in B.items()}


def f3(p):
    return '(%.3f, %.3f, %.3f)' % p


# 1. sections
for s in ('before', 'after'):
    print('=' * 12, '1. sections', s, flush=True)
    for x in (27.6, 27.9, 28.2, 30.85, 33.25, 33.6, 33.9, -27.9, -30.95, -33.25, -33.75):
        es = section_edges(B[s], (x, 0, 0), (1, 0, 0))
        es = [e for e in es if any(-29.0 <= p[1] <= -23.5 and 40.0 <= p[2] <= 49.0 for p in (e[1], e[2]))]
        print('  x = %+.2f: %d edges' % (x, len(es)), flush=True)
        for kind, p0, p1, ex in sorted(es, key=lambda e: (e[0], e[1][1], e[1][2])):
            if kind == 'CIRC':
                print('     CIRC r %.4f c %s arc %.1f  %s -> %s' % (ex[0], f3(ex[1]), ex[2], f3(p0), f3(p1)))
            else:
                print('     %s %s -> %s' % (kind, f3(p0), f3(p1)))


# 2. rays
def exit_r(Ii, x, a, r0):
    cy, sz = math.cos(math.radians(a)), math.sin(math.radians(a))
    r = r0
    if not Ii((x, YC + r * cy, ZC + r * sz)):
        return None
    while r < 8.0:
        r2 = r + 0.05
        if not Ii((x, YC + r2 * cy, ZC + r2 * sz)):
            lo, hi = r, r2
            while hi - lo > 0.0005:
                m = 0.5 * (lo + hi)
                if Ii((x, YC + m * cy, ZC + m * sz)):
                    lo = m
                else:
                    hi = m
            return 0.5 * (lo + hi)
        r = r2
    return 8.0


ANG = [i * 7.5 for i in range(48)]       # 0 = +y (front face side), 90 = +z (up, toward the PCB tip room)
for s in ('before', 'after'):
    print('=' * 12, '2. rays from the screw axis (y -25.1, z 44.5)', s, flush=True)
    for x in (27.8, 28.5, 29.5, 30.85, 31.5, 32.5, 33.3, 33.7, 33.95, -27.8, -28.5, -30.95, -32.5, -33.3, -33.7, -33.95):
        core = I[s]((x, YC, ZC))
        res = {}
        for a in ANG:
            res[a] = exit_r(I[s], x, a, RP + 0.01)
        openarc = {rr: sum(7.5 for a in ANG if not I[s]((x, YC + rr * math.cos(math.radians(a)), ZC + rr * math.sin(math.radians(a))))) for rr in (1.26, 1.4, 1.5)}
        solid = [(a, r) for a, r in res.items() if r is not None]
        amin = min(solid, key=lambda t: t[1]) if solid else (None, None)
        up = res[90.0]
        print('  x %+6.2f core(axis) %s | open arc deg at r1.26 %.0f, r1.40 %.0f, r1.50 %.0f | min wall beyond r1.25: %s | wall up (90): %s | 60/120: %s %s | down (270): %s' % (
            x, 'MATERIAL' if core else 'open', openarc[1.26], openarc[1.4], openarc[1.5],
            ('%.4f at %.1f deg (from thread major %.4f)' % (amin[1] - RP, amin[0], amin[1] - RM)) if amin[0] is not None else '-',
            ('%.4f' % (up - RP)) if up else 'open', ('%.4f' % (res[60.0] - RP)) if res[60.0] else 'open', ('%.4f' % (res[120.0] - RP)) if res[120.0] else 'open',
            ('%.4f' % (res[270.0] - RP)) if res[270.0] else 'open'), flush=True)

# 3. exact distances from the screw-axis segment to non-pilot faces
for s in ('before', 'after'):
    print('=' * 12, '3. BRepExtrema: screw axis segment to faces that are not the pilot bore', s, flush=True)
    fl = []
    for f in faces_of(B[s]):
        t, prm, b, area = face_info(f)
        if t == 'cyl' and abs(prm['r'] - RP) < 1e-3 and abs(abs(prm['dir'][0]) - 1) < 1e-6 and abs(prm['loc'][2] - ZC) < 1e-3 and abs(prm['loc'][1] - YC) < 0.15:
            print('   pilot bore face: r %.3f loc y %.3f z %.3f, x %.3f..%.3f' % (prm['r'], prm['loc'][1], prm['loc'][2], b.xmin, b.xmax), flush=True)
            continue
        if b.ymin > -21.0 or b.ymax < -30.0 or b.zmin > 50.0 or b.zmax < 39.0 or (b.xmin > -26.0 and b.xmax < 26.0):
            continue
        fl.append((f, t, prm, b, area))
    for side, (xa, xb) in (('+x', (28.05, 33.95)), ('-x', (-33.95, -28.05))):
        sg = seg((xa, YC, ZC), (xb, YC, ZC))
        res = []
        for f, t, prm, b, area in fl:
            if (side == '+x' and b.xmax < 26.0) or (side == '-x' and b.xmin > -26.0):
                continue
            d, p, q = dist(sg, cq.Shape.cast(f))
            res.append((d, t, prm, b, q))
        res.sort(key=lambda r: r[0])
        print('  %s side, axis |x| 28.05..33.95: nearest faces' % side, flush=True)
        for d, t, prm, b, q in res[:9]:
            desc = ('plane n (%.3f %.3f %.3f)' % prm['n']) if t == 'plane' else (('cyl r %.3f axis (%.2f %.2f %.2f) loc (%.3f %.3f %.3f)' % ((prm['r'],) + prm['dir'] + prm['loc'])) if t == 'cyl' else t)
            print('     d %.4f: wall from pilot %+.4f, from thread major %+.4f | %-70s | at %s | face %s' % (d, d - RP, d - RM, desc[:70], f3(q), bbs(b)), flush=True)

# 4. thread ring / core sampling over the pad
rng = random.Random(5)
for s in ('before', 'after'):
    print('=' * 12, '4. ring / core sampling', s, flush=True)
    for side in (1, -1):
        for lo, hi in ((28.0, 34.0), (28.0, 33.5), (33.5, 34.0)):
            nr = nri = nc = nci = 0
            for i in range(3000):
                x = side * rng.uniform(lo, hi)
                a = rng.uniform(0, 2 * math.pi)
                r = math.sqrt(rng.uniform(RP ** 2, RM ** 2))
                nr += 1
                nri += I[s]((x, YC + r * math.cos(a), ZC + r * math.sin(a)))
                rc = 1.2 * math.sqrt(rng.uniform(0, 1))
                nc += 1
                nci += I[s]((x, YC + rc * math.cos(a), ZC + rc * math.sin(a)))
            print('  side %+d |x| %.1f..%.1f: thread ring r1.25..1.5 in material %.1f %% (%.2f of %.2f mm3); core r<1.2 in material %.1f %%' % (
                side, lo, hi, 100.0 * nri / nr, nri / nr * math.pi * (RM ** 2 - RP ** 2) * (hi - lo), math.pi * (RM ** 2 - RP ** 2) * (hi - lo), 100.0 * nci / nc), flush=True)

# 5. lip between the old (y -25.0) and the new (y -25.1) bore near the mouth: radius where material starts, per angle
for s in ('after',):
    print('=' * 12, '5. bore radius from the screw axis (first material) at |x| 33.75 (former skin) vs 33.25 (old bore)', flush=True)
    for side in (1, -1):
        rows = []
        for a in ANG:
            out = []
            for x in (33.75 * side, 33.25 * side):
                cy, sz = math.cos(math.radians(a)), math.sin(math.radians(a))
                r = 1.0
                while r < 2.0 and not I[s]((x, YC + r * cy, ZC + r * sz)):
                    r += 0.002
                out.append(r)
            rows.append((a, out[0], out[1]))
        mx = max(rows, key=lambda t: t[2] - t[1])
        print('  side %+d: max (r at 33.25) - (r at 33.75) = %.3f mm at %.1f deg; r at 33.75 range %.3f..%.3f' % (
            side, mx[2] - mx[1], mx[0], min(t[1] for t in rows), max(t[1] for t in rows if t[1] < 2.0)), flush=True)
print('done %.0f s' % (time.time() - t0), flush=True)
