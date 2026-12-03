"""2D search for the tail fix in the section through the insert pocket (x = +-10). Shapely, mm, (y, z).
Parameters: f = forward shift of the front edge (both front profile points), s / t = window scale about its centroid and
shift along the tail axis. Walls: pocket+clearance to the outside >= 2.0, window to pocket+clearance >= 1.5,
window to the outside >= 1.8. Smallest f first, then the window closest to the original."""
import math, itertools
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.affinity import scale, translate

FLOOR = 34.5; TIP = (-55.0, 6.0, 4.0); cz = TIP[1] + TIP[2]


def rounded(pts, radii, res=24):
    """rounded polygon like rc_lib.rounded_poly (tangent arcs), as a shapely polygon"""
    n = len(pts); out = []
    if not isinstance(radii, (list, tuple)): radii = [radii] * n
    for i in range(n):
        V, Pp, Nn, r = np.array(pts[i]), np.array(pts[i - 1]), np.array(pts[(i + 1) % n]), radii[i]
        u1 = (Pp - V) / np.linalg.norm(Pp - V); u2 = (Nn - V) / np.linalg.norm(Nn - V)
        half = math.acos(np.clip(u1 @ u2, -1, 1)) / 2
        b = (u1 + u2) / np.linalg.norm(u1 + u2); C = V + b * r / math.sin(half)
        T1 = V + u1 * r / math.tan(half); T2 = V + u2 * r / math.tan(half)
        a1 = math.atan2(*(T1 - C)[::-1]); a2 = math.atan2(*(T2 - C)[::-1])
        d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        out += [tuple(C + r * np.array([math.cos(a1 + d * k / res), math.sin(a1 + d * k / res)])) for k in range(res + 1)]
    return Polygon(out)


def section(f, s, t):
    prof = [(-38.5 + f, FLOOR), (-47.5, FLOOR), (TIP[0] - TIP[2] + 0.3, cz + 1.0), (TIP[0] + 0.5, TIP[1] + 0.2),
            (TIP[0] + TIP[2] * 0.9, cz - 1.0), (-42.0 + f, 24.0)]
    solid = rounded(prof, [1.2, 1.2, 2.0, 1.5, 2.0, 3.0]).union(Point(TIP[0], cz).buffer(TIP[2], 64))
    win0 = [(-44.2, 30.0), (-50.0, 16.5), (-43.0, 25.0)]
    c = np.mean(win0, axis=0); ax = np.array([-12.0, -19.5]) / math.hypot(12, 19.5)
    win = [tuple(c + s * (np.array(p) - c) + t * ax) for p in win0]
    w = rounded(win, 1.0)
    holes = box(-45.0, 29.5, -41.0, FLOOR + 1).union(box(-44.5, 26.9, -41.5, 29.6))      # insert pocket + screw-tip clearance
    out = solid.exterior
    return dict(d_win_hole=w.distance(holes), d_win_out=w.distance(out), area=w.area, win=win, prof=prof, solid=solid, w=w, holes=holes)


def pocket_wall(sec):
    # wall from the pocket/clearance to the outside; the pocket mouth on the top face (z = FLOOR) is open by design,
    # so the top face is left out of the outside boundary
    out = sec['solid'].exterior.intersection(box(-100, -100, 100, FLOOR - 0.05))
    return sec['holes'].distance(out)


base = section(0.0, 1.0, 0.0)
print('as designed: pocket/clearance to outside %.2f, window to pocket/clearance %.2f, window to outside %.2f, window area %.1f' % (
    pocket_wall(base), base['d_win_hole'], base['d_win_out'], base['area']))
best = None
for f, s, t in itertools.product(np.arange(0, 3.01, 0.25), np.arange(0.70, 1.001, 0.05), np.arange(0, 6.01, 0.25)):
    sec = section(f, s, t)
    pw = pocket_wall(sec)
    if pw >= 2.0 and sec['d_win_hole'] >= 1.5 and sec['d_win_out'] >= 1.8:
        key = (round(f, 2), -round(s, 2), round(t, 2))
        if best is None or key < best[0]:
            best = (key, f, s, t, pw, sec)
_, f, s, t, pw, sec = best
print('chosen: front edge +%.2f mm, window scale %.2f, shifted %.2f mm down the tail' % (f, s, t))
print('  walls: pocket/clearance to outside %.2f, window to pocket/clearance %.2f, window to outside %.2f, window area %.1f (was %.1f)' % (
    pw, sec['d_win_hole'], sec['d_win_out'], sec['area'], base['area']))
print('  window corners:', [tuple(round(v, 2) for v in p) for p in sec['win']])
print('  front points:', sec['prof'][0], sec['prof'][5])
import json; json.dump({'front_shift': f, 'win': sec['win']}, open('tail_fix.json', 'w'), indent=1)
