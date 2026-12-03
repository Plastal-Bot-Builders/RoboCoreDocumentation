"""q9: what 19e removed from the frame (bc; s18 has the same sections) - random-point estimate in the strip box
x 18.6..21.4, y 69.4..70.6, z 68.0..85.7 (19d IN and 19e OUT = removed), split by region (old post / strut x < 18.75,
extension x >= 18.75); plus the extension's YZ section area at x 20.0 (0.1 mm grid) in 19d and 19e, and the bond area
between the extension and the post/strut (points on x 18.76 and x 18.74 both in material, 0.1 mm grid).
usage: q9_removed.py robot N"""
import random
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *

robot, N = sys.argv[1], int(sys.argv[2])
key = FRAME[robot]
t0 = time.time()
I = {s: Inside(read_brep(CRIT1 + 'k1_%s_%s_%s_servo.brep' % (robot, key, s))) for s in ('before', 'after')}
bx = (18.6, 21.4, 69.4, 70.6, 68.0, 85.7)
V = (bx[1] - bx[0]) * (bx[3] - bx[2]) * (bx[5] - bx[4])
rng = random.Random(77)
cnt = dict(rem=0, add=0, rem_post=0, rem_strut=0, rem_ext=0, keep=0)
for i in range(N):
    p = (rng.uniform(bx[0], bx[1]), rng.uniform(bx[2], bx[3]), rng.uniform(bx[4], bx[5]))
    a, b = I['before'](p), I['after'](p)
    if a and not b:
        cnt['rem'] += 1
        if p[0] < 18.75:
            cnt['rem_strut' if p[2] < 70.7 else 'rem_post'] += 1
        else:
            cnt['rem_ext'] += 1
    elif b and not a:
        cnt['add'] += 1
    elif a and b:
        cnt['keep'] += 1
print('%s: %d random points in %s (%.2f mm3)  [%.0f s]' % (robot, N, bx, V, time.time() - t0), flush=True)
for k, v in cnt.items():
    print('   %-10s %5d -> %.2f mm3 (+- %.2f)' % (k, v, v / N * V, math.sqrt(max(v, 1)) / N * V), flush=True)

for state in ('before', 'after'):
    n = nb = 0
    h = 0.1
    ys = [69.0 + h * (i + 0.5) for i in range(int(7.5 / h))]
    zs = [68.0 + h * (j + 0.5) for j in range(int(18.0 / h))]
    sy = sz = syy = szz = 0.0
    for y in ys:
        for z in zs:
            if I[state]((20.0, y, z)):
                n += 1
                sy += y
                sz += z
                syy += y * y
                szz += z * z
            if I[state]((18.76, y, z)) and I[state]((18.74, y, z)):
                nb += 1
    A = n * h * h
    cy, cz = sy / n, sz / n
    Iz = (syy / n - cy * cy) * A      # second moment about the centroidal z axis (bending with y displacement)
    Iy = (szz / n - cz * cz) * A
    print('  %s x 20.0: section area %.2f mm2, centroid y %.3f z %.3f, I_about_z %.1f mm4, I_about_y %.1f mm4 | bond area at x 18.75: %.2f mm2  [%.0f s]' % (
        state, A, cy, cz, Iz, Iy, nb * h * h, time.time() - t0), flush=True)
print('done %.0f s' % (time.time() - t0), flush=True)
