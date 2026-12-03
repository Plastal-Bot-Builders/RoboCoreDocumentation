"""critic c5: the lift-servo post extensions (Stage 19 'lift servo post front/rear extended to x 21.2'), before vs after:
occupancy grids ('#' frame, 'S' MG90S model, 'X' both = overlap, '.' empty), robot mm.
 * XY at z 77 (servo axis height): post y-extent against the MG90S output dome;
 * XZ through each post (y 43.75 front, 72.7 rear): 45-deg underside, what it starts from (print floor-down, z up);
 * dome radius of the MG90S model about the P1 axis (y 64, z 77) at x 19..21.
Usage: c5_posts.py bc|s18"""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import math
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt
from common import crop, load_part

ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
FK = 'tray' if ROBOT == 'bc' else 'frame18'
FRONT = (-40.0, 40.0, 36.0, 90.0, 2.0, 92.0)


def solids(s):
    out = []
    e = TopExp_Explorer(s.wrapped, TopAbs_SOLID)
    while e.More():
        out.append(TopoDS.Solid_s(e.Current()))
        e.Next()
    return out


def inside(sols, p):
    for so in sols:
        c = BRepClass3d_SolidClassifier(so, gp_Pnt(*p), 1e-6)
        if c.State() in (TopAbs_IN, TopAbs_ON):
            return True
    return False


def fr(a, b, s):
    n = int(round((b - a) / s))
    return [a + i * s for i in range(n + 1)]


servo = solids(load_part(ROBOT + '_after', 'servo_lift'))


def grid(frs, plane, fixed, ur, vr, st, title):
    print('  %s [%s at %.2f; u %.1f..%.1f, v %.1f..%.1f, step %.2f]' % (title, plane, fixed, ur[0], ur[1], vr[0], vr[1], st))
    us = fr(ur[0], ur[1], st)
    print('         ' + ''.join('|' if abs(u - round(u)) < 1e-6 else ' ' for u in us))
    for v in reversed(fr(vr[0], vr[1], st)):
        row = []
        for u in us:
            p = (u, v, fixed) if plane == 'XY' else (u, fixed, v) if plane == 'XZ' else (fixed, u, v)
            a, b = inside(frs, p), inside(servo, p)
            row.append('X' if a and b else '#' if a else 'S' if b else '.')
        print('  %6.2f %s' % (v, ''.join(row)))
    print('         u: "|" at whole mm, first column u = %.1f' % ur[0])


for st in (ROBOT + '_before', ROBOT + '_after'):
    print('=== %s %s' % (st, FK), flush=True)
    f = solids(crop(st, FK, 'front', FRONT))
    grid(f, 'XY', 77.0, (13.0, 23.0), (66.0, 77.0), 0.25, 'rear post, plan at the axis height (u = x, v = y)')
    grid(f, 'XY', 77.0, (13.0, 23.0), (39.0, 49.0), 0.25, 'front post, plan at the axis height (u = x, v = y)')
    grid(f, 'XZ', 72.7, (13.0, 23.0), (62.0, 87.0), 0.5, 'rear post, side view through y 72.7 (u = x, v = z)')
    grid(f, 'XZ', 43.75, (13.0, 23.0), (62.0, 87.0), 0.5, 'front post, side view through y 43.75 (u = x, v = z)')

print('=== MG90S model: radial extent about the P1 axis (y 64, z 77) at x 19..21, every 15 deg')
for x in (19.0, 20.0, 21.0, 22.0):
    rs = []
    for k in range(24):
        a = math.radians(15 * k)
        r = 0.0
        for i in range(0, 900):
            rr = i * 0.01
            if not inside(servo, (x, 64.0 + rr * math.cos(a), 77.0 + rr * math.sin(a))):
                break
            r = rr
        rs.append(r)
    print('  x %.1f: r_max %.2f, r at +y %.2f, r min %.2f' % (x, max(rs), rs[0], min(rs)))
print('done')
