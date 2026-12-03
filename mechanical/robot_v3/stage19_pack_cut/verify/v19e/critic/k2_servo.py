"""k2: the lift servo (MG90S) in robot coordinates (bc after; the servo is unchanged by 19e): solids, tabs, case top,
output boss radius about P1 (y 64, z 77) by point sampling, and the tab screw (PWA 2.0x8) geometry."""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic/')
from k0_lib import *

t0 = time.time()
for robot in ('bc', 's18'):
    d, tj, hj = state_paths('after', robot)
    T = json.load(open(tj))
    print(robot, 'servo_lift world', T['servo_lift']['world'][:12])
servo = part('after', 'bc', 'servo_lift')
sols = servo.Solids()
print('servo solids %d, volume %.1f, %s  [%.0f s]' % (len(sols), servo.Volume(), bbs(servo.BoundingBox()), time.time() - t0), flush=True)
for i, s in enumerate(sols):
    print('  solid %2d vol %8.2f %s' % (i, s.Volume(), bbs(s.BoundingBox())), flush=True)
save_brep(servo, OUT + 'k2_servo_lift_bc.brep')
cls = [(s.BoundingBox(), BRepClass3d_SolidClassifier(s.wrapped)) for s in sols]


def ins(p):
    for b, c in cls:
        if b.xmin - 1e-6 <= p[0] <= b.xmax + 1e-6 and b.ymin - 1e-6 <= p[1] <= b.ymax + 1e-6 and b.zmin - 1e-6 <= p[2] <= b.zmax + 1e-6:
            c.Perform(gp_Pnt(*p), 1e-7)
            if c.State() == TopAbs_IN:
                return True
    return False


# radial extent about P1 toward +y (the y 72.5 post side) and in all directions, per x station
print('--- servo material about P1 (y 64, z 77): max radius per x (0.02 mm steps), and max y', flush=True)
for x in [14.0, 15.0, 16.0, 17.0, 17.5, 18.0, 18.5, 18.7, 19.0, 19.5, 20.0, 20.5, 21.0, 21.2, 21.5, 22.0, 22.5, 23.0, 24.0, 25.0, 26.0]:
    rmax, ymax, worst = 0.0, -1e9, None
    for k in range(48):
        a = 2 * math.pi * k / 48
        r = 9.0
        while r > 0.0:
            p = (x, 64.0 + r * math.cos(a), 77.0 + r * math.sin(a))
            if ins(p):
                break
            r -= 0.02
        if r > rmax:
            rmax, worst = r, a
        ymax = max(ymax, 64.0 + r * math.cos(a)) if r > 0 else ymax
    print('  x %5.2f: max r %.2f (at %.0f deg), max y of material within r<9 about P1 %.2f' % (x, rmax, math.degrees(worst) if worst is not None else -1, ymax), flush=True)

# max y of servo material for z bands near the post, x 17..22 (excluding the tab, y < 71.5)
print('--- max y of servo material at y < 71.6, x 14.0..23.0, by z band', flush=True)
for z0 in (70.8, 72.0, 74.0, 76.0, 77.0, 78.0, 80.0, 82.0, 83.2):
    best = (-1e9, None)
    for i in range(46):
        x = 14.0 + 0.2 * i
        y = 71.6
        while y > 60.0:
            if ins((x, y, z0)):
                break
            y -= 0.02
        if y > best[0]:
            best = (y, x)
    print('  z %5.1f: max y %.2f at x %.1f' % (z0, best[0], best[1]), flush=True)

# tab (y > 71.6) extents near the y 72.55 hole
print('--- servo tab near y 72.55: x extent along the hole axis, sampled at (y 73.6, z 77)', flush=True)
xs = [round(-8 + 0.02 * i, 2) for i in range(1800) if ins((-8 + 0.02 * i, 73.6, 77.0))]
if xs:
    runs, s0 = [], xs[0]
    for a, b in zip(xs, xs[1:]):
        if b - a > 0.03:
            runs.append((s0, a))
            s0 = b
    runs.append((s0, xs[-1]))
    print('  runs in x:', runs)
print('done %.0f s' % (time.time() - t0), flush=True)
