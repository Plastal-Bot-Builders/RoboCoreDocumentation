"""critic c5b (fast version of c5): lift-servo post extensions, before vs after, on small crops (x 12..24, y 38..78,
z 60..88). '#' frame, 'S' MG90S model, 'X' both (overlap), '.' empty. Robot mm. Usage: c5b_posts.py bc|s18"""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt
from common import crop, load_part, common

ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
FK = 'tray' if ROBOT == 'bc' else 'frame18'
BOX = (12.0, 24.0, 38.0, 78.0, 60.0, 88.0)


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


sb = cq.Solid.makeBox(BOX[1] - BOX[0], BOX[3] - BOX[2], BOX[5] - BOX[4], cq.Vector(BOX[0], BOX[2], BOX[4]))
servo = solids(common(load_part(ROBOT + '_after', 'servo_lift'), sb))


def grid(frs, plane, fixed, ur, vr, su, sv, title):
    print('  %s [%s at %.2f; u %.2f..%.2f step %.2f, v %.2f..%.2f step %.2f]' % (title, plane, fixed, ur[0], ur[1], su, vr[0], vr[1], sv))
    us = fr(ur[0], ur[1], su)
    print('         ' + ''.join('|' if abs(u - round(u)) < 1e-6 else ' ' for u in us))
    for v in reversed(fr(vr[0], vr[1], sv)):
        row = []
        for u in us:
            p = (u, v, fixed) if plane == 'XY' else (u, fixed, v)
            a, b = inside(frs, p), inside(servo, p)
            row.append('X' if a and b else '#' if a else 'S' if b else '.')
        print('  %6.2f %s' % (v, ''.join(row)), flush=True)
    print('         ("|" at whole mm; first column u = %.2f)' % ur[0])


for st in (ROBOT + '_before', ROBOT + '_after'):
    print('=== %s %s' % (st, FK), flush=True)
    f = solids(crop(st, FK, 'posts', BOX))
    grid(f, 'XY', 77.0, (17.0, 22.5), (68.5, 71.5), 0.25, 0.25, 'rear post plan at z 77 (u = x, v = y)')
    for y, nm in ((72.7, 'rear'), (43.75, 'front')):
        grid(f, 'XZ', y, (13.0, 22.5), (62.0, 87.0), 0.5, 1.0, '%s post side view (u = x, v = z)' % nm)
    # lowest material below the extension at a few x (overhang start)
    for y, nm in ((72.7, 'rear'), (43.75, 'front')):
        cols = []
        for x in (18.5, 18.9, 19.5, 20.0, 20.5, 21.0):
            zs = [z for z in fr(60.0, 86.0, 0.1) if inside(f, (x, y, z))]
            cols.append('x %.1f: z %s' % (x, ('%.1f..%.1f' % (min(zs), max(zs))) if zs else 'none'))
        print('  %s post, material z-range per x at y %.2f: %s' % (nm, y, '; '.join(cols)), flush=True)
print('done')
