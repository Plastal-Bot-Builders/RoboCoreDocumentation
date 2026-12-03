"""Stage 01A: proposed open-frame floor layout for the RoboCore tray (mm, robot frame). Shared by the drawing and the
Fusion reference sketch. Openings are defined; everything else in the floor stays. No cut is made by this module."""
G, R = 5.0, 2.0      # 45-degree gusset at every square opening corner, fillet radius at the remaining vertices
SPINE = (28.0, 41.5)  # longitudinal spines: motor-wall roots + 3 mm inboard, each side (|x|)
SIDE_OUT = 54.0       # side openings' outer edge (6 mm inside the arch floor edge at x 60)
# openings as (name, polygon) in robot x/y; rectangles get 45-deg gussets on their corners
def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def chamfered(pts, g=G):
    """cut g x g off every corner of a convex polygon whose edges are axis-aligned or nearly so (45-degree gussets)"""
    out = []; n = len(pts)
    for i in range(n):
        p, v, q = pts[i - 1], pts[i], pts[(i + 1) % n]
        a = (p[0] - v[0], p[1] - v[1]); b = (q[0] - v[0], q[1] - v[1])
        la, lb = (a[0]**2 + a[1]**2) ** 0.5, (b[0]**2 + b[1]**2) ** 0.5
        out.append((v[0] + a[0] / la * g, v[1] + a[1] / la * g)); out.append((v[0] + b[0] / lb * g, v[1] + b[1] / lb * g))
    return out
OPENINGS = [
    ('B1 rear bay', chamfered(rect(-SPINE[0], -70.0, SPINE[0], -52.0))),
    ('B2 mid bay', chamfered(rect(-SPINE[0], -46.0, SPINE[0], -3.0))),
    ('B3 front bay', chamfered(rect(-SPINE[0], 3.0, SPINE[0], 20.0))),
    ('S1 R', chamfered(rect(SPINE[1], -46.0, SIDE_OUT, -3.0))), ('S1 L', chamfered(rect(-SIDE_OUT, -46.0, -SPINE[1], -3.0))),
    ('S2 R', chamfered(rect(SPINE[1], 3.0, SIDE_OUT, 20.0))), ('S2 L', chamfered(rect(-SIDE_OUT, 3.0, -SPINE[1], 20.0))),
    ('S3 R', chamfered([(SPINE[1], 26.0), (55.5, 26.0), (55.5, 40.0), (50.5, 48.0), (SPINE[1], 48.0)], 3.0)),
    ('S3 L', chamfered([(-SPINE[1], 26.0), (-SPINE[1], 48.0), (-50.5, 48.0), (-55.5, 40.0), (-55.5, 26.0)], 3.0)),
]
MEMBERS = {   # kept regions, for the drawing and the write-up (name: (x0, y0, x1, y1) or polygon)
    'C0 rear band + corner islands': rect(-56.0, -81.5, 56.0, -70.0),
    'C1 crossmember (motor-wall rear ends)': rect(-54.0, -52.0, 54.0, -46.0),
    'C2 crossmember (axle line)': rect(-54.0, -3.0, 54.0, 3.0),
    'C3 crossmember (front of bay)': rect(-54.0, 20.0, 54.0, 26.0),
    'L spine R (motor-wall root, truss chord root)': rect(SPINE[0], -70.0, SPINE[1], 53.0),
    'L spine L': rect(-SPINE[1], -70.0, -SPINE[0], 53.0),
    'N nose island (line sensor, housing edge)': rect(-31.0, 26.0, 31.0, 60.0),
    'tie zone R (chord to wall)': rect(21.0, 35.0, 41.5, 45.0), 'tie zone L': rect(-41.5, 35.0, -21.0, 45.0),
}
def area(poly):
    s = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % len(poly)]; s += x0 * y1 - x1 * y0
    return abs(s) / 2
if __name__ == '__main__':
    tot = sum(area(p) for _, p in OPENINGS)
    for n, p in OPENINGS: print('%-12s %6.0f mm2' % (n, area(p)))
    print('total %.0f mm2 -> %.1f cm3 (%.0f g PETG solid) of the 108.8 cm3 tray = %.0f %%' % (tot, tot * 4 / 1000, tot * 4 / 1000 * 1.27, tot * 4 / 1000 / 108.8 * 100))
