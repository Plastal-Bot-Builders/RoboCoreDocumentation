"""q11: cross-check of the q3 wall numbers against the WHOLE frame solid (not the crop): for each x station and each
ray angle, the exit radius that q3 implies from the section geometry is tested with points 0.01 mm inside and outside
(BRepClass3d_SolidClassifier on the whole tray / frame18 from the STEP export).
19d model: front face y 70.31 (x < 18.6), d13 relief r 6.5 about (64, 77) for x 18.6..21.3, extension face y 69.6 (x 18.7..21.2)
19e model: front face y 70.31 (x < 18.7, with the 19d relief in x 18.6..18.7), y 70.5 for x 18.7..21.2.
usage: q11_wall_whole.py robot"""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *

robot = sys.argv[1]
key = FRAME[robot]
YC, ZC = 72.554, 76.996
t0 = time.time()


def model_exit(state, x, a):
    """exit radius from the pilot axis along angle a (deg, 180 = -y) predicted by the section model."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    best = 99.0
    if state == 'after' and x >= 18.7:
        faces = [70.5]
    elif x >= 18.7:
        faces = [69.6]
    else:
        faces = [70.31]
    for yf in faces:
        if c < -1e-9:
            best = min(best, (yf - YC) / c)
    if 18.6 <= x <= 21.3 and not (state == 'after' and x >= 18.7):
        # ray vs circle r 6.5 about (64, 77): |P0 + t d - C|^2 = 42.25, first t > 0 from inside material (outside circle)
        px, pz = YC - 64.0, ZC - 77.0
        bq = 2 * (px * c + pz * s)
        cq_ = px * px + pz * pz - 42.25
        disc = bq * bq - 4 * cq_
        if disc >= 0:
            t1 = (-bq - math.sqrt(disc)) / 2
            if t1 > 0:
                best = min(best, t1)
    return best


for state in ('before', 'after'):
    W = Inside(part(state, robot, key))
    print('=' * 10, robot, key, '19d' if state == 'before' else '19e', '[%.0f s]' % (time.time() - t0), flush=True)
    bad = 0
    n = 0
    for x in (15.5, 18.3, 18.65, 18.72, 19.2, 20.0, 20.8, 21.05):
        line = []
        for a in (135.0, 150.0, 165.0, 180.0, 195.0, 210.0, 225.0):
            r = model_exit(state, x, a)
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            pin = (x, YC + (r - 0.01) * c, ZC + (r - 0.01) * s)
            pout = (x, YC + (r + 0.01) * c, ZC + (r + 0.01) * s)
            ok = W(pin) and not W(pout)
            n += 1
            bad += not ok
            line.append('%.0f:%.4f%s' % (a, r - 0.85, '' if ok else '(MISMATCH)'))
        print('  x %.2f wall from pilot by angle: %s' % (x, '  '.join(line)), flush=True)
    print('  %d checks, %d mismatches  [%.0f s]' % (n, bad, time.time() - t0), flush=True)
print('done', flush=True)
