"""Branding zones on the lift robot: largest clean rectangle on each candidate face (face-parameter test, so windows and
holes are excluded) and a quick line-of-sight check along the face normal. The lift is parked at 0 for the run."""
import json
import math
import adsk.core
import adsk.fusion

XC = -225.6
# name, part key, approx normal, approx centroid (xr, y, z), grid step mm, what it suits
CANDS = [
    ('Z1 handle, rear face', 'handle', (0, -1, 0), (0, -35.5, 51.2), 1.0),
    ('Z2 handle, front face', 'handle', (0, 1, 0), (0, -31.5, 59.3), 1.0),
    ('Z3 sonar brow (sloped, above the eyes)', 'tray', (0, 0.825, 0.565), (0, 79.25, 48.0), 0.75),
    ('Z4 sonar front face', 'tray', (0, 1, 0), None, 1.0),
    ('Z5 battery cradle, rear wall', 'cradle', (0, -1, 0), (0, -63.0, 23.75), 1.0),
    ('Z6 front bumper strip', 'fbridge', (0, 1, 0), (0, 82.0, 18.25), 0.5),
    ('Z7 frame underside (print-bed face)', 'tray', (0, 0, -1), (0, -12.1, 10.5), 2.5),
    ('Z8L head front cheek, left', 'head', (0, 1, 0), (-24.4, 145.0, 72.7), 0.75),
    ('Z8R head front cheek, right', 'head', (0, 1, 0), (24.65, 145.0, 71.7), 0.75),
    ('Z9L jaw L outer face', 'jawL', (-1, 0, 0), (-21.0, 176.0, 67.6), 1.0),
    ('Z9R jaw R outer face', 'jawR', (1, 0, 0), (21.0, 176.0, 67.6), 1.0),
    ('Z10 rear saddle, rear face', 'saddle', (0, -1, 0), (0, -91.5, 19.75), 0.5),
    ('Z11L upright, outer face left', 'tray', (-1, 0, 0), (-27.5, 58.3, 44.6), 1.0),
    ('Z11R upright, outer face right', 'tray', (1, 0, 0), (27.5, 58.1, 44.1), 1.0),
    ('Z12 front tower, rear slope', 'tray', (0, -0.805, 0.593), (-0.84, 43.7, 59.6), 1.0),
    ('Z13 wheel hub, outer face (shared part)', 'wheelR', (1, 0, 0), (66.6, 0.0, 28.0), 0.75),
    ('Z14L head side plate, left', 'head', (-1, 0, 0), (-27.6, 134.5, 73.8), 1.0),
    ('Z15 handle grip, top', 'handle', (0, 0, 1), (0, -33.9, 82.0), 0.5),
]
PARTS = {'tray': (None, 'Ultrasonic housing(Mirror)'), 'head': ('Stage 10', 'Stage 10 Gripper head'), 'jawL': ('Stage 10', 'Stage 10 Jaw L'),
         'jawR': ('Stage 10', 'Stage 10 Jaw R'), 'cradle': ('Stage 11', 'Stage 11 Battery cradle'), 'handle': ('Stage 11', 'Stage 11 Upper bridge'),
         'fbridge': ('Stage 12', 'Stage 12 Front caster bridge'), 'saddle': ('Stage 12', 'Stage 12 Rear caster saddle'), 'wheelR': ('Stage 12', 'Wheel (3)')}


def V(*a):
    return adsk.core.Vector3D.create(*a)


def max_rect(grid):
    """Largest all-True axis-aligned rectangle in a 2D bool grid (rows = v, cols = u). Returns (r0, c0, r1, c1) inclusive."""
    if not grid:
        return None
    nc = len(grid[0]); h = [0] * nc; best = (0, None)
    for r, row in enumerate(grid):
        for c in range(nc):
            h[c] = h[c] + 1 if row[c] else 0
        st = []
        for c in range(nc + 1):
            cur = h[c] if c < nc else 0
            start = c
            while st and st[-1][1] >= cur:
                s, hh = st.pop()
                area = hh * (c - s)
                if area > best[0]:
                    best = (area, (r - hh + 1, s, r, c - 1))
                start = s
            st.append((start, cur))
    return best[1]


def run_zones(path):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    J = {j.name: j for j in root.asBuiltJoints}
    p1 = J['Stage 10 joint P1 (lift arms - tray, servo axis)']
    saved = p1.jointMotion.rotationValue
    p1.jointMotion.rotationValue = 0.0
    zones = []
    try:
        tops = {' '.join(o.component.name.split(' ')[:2]): o for o in root.occurrences if o.component.name.startswith('Stage 1')}
        bodies = {}
        for k, (parent, prefix) in PARTS.items():
            if parent is None:
                occ = next(o for o in root.occurrences if o.component.name.startswith(prefix))
            else:
                cands = [o for o in tops[parent].childOccurrences if o.component.name.startswith(prefix)]
                if k == 'wheelR':
                    cands = [o for o in cands if o.boundingBox.minPoint.x * 10 - XC > 0]
                occ = cands[0]
            bodies[k] = occ.bRepBodies.item(0)
        others = []
        tray = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
        def walk(o):
            if not o.isLightBulbOn:
                return
            for b in o.bRepBodies:
                if b.isLightBulbOn:
                    others.append((o.component.name.split(' (')[0][:28], b))
            for c in o.childOccurrences:
                walk(c)
        walk(tray)
        for t in tops.values():
            walk(t)
        for name, key, napx, capx, step in CANDS:
            b = bodies[key]
            n0 = V(*napx); n0.normalize()
            best = None
            for f in b.faces:
                if not isinstance(f.geometry, adsk.core.Plane):
                    continue
                n = f.evaluator.getNormalAtPoint(f.pointOnFace)[1]
                if n.dotProduct(n0) < 0.99:
                    continue
                c = f.centroid
                if capx is None:
                    if c.y * 10 < 75:
                        continue
                    score = -f.area
                else:
                    score = math.dist((c.x * 10 - XC, c.y * 10, c.z * 10), capx) - f.area * 1e-4
                if best is None or score < best[0]:
                    best = (score, f, n)
            if best is None:
                zones.append({'name': name, 'error': 'face not found'}); continue
            f, n = best[1], best[2]
            u = V(0, 1, 0) if abs(n.x) > 0.9 else V(1, 0, 0)
            v = n.crossProduct(u); v.normalize()
            if abs(n.x) > 0.9 and v.z < 0:
                v.scaleBy(-1)
            if abs(n.x) <= 0.9 and v.z < -1e-6:
                v.scaleBy(-1)
            if abs(n.z) > 0.9:                  # horizontal faces: v along +y
                v = V(0, 1, 0)
            o0 = f.centroid
            fb = f.boundingBox
            cs = [adsk.core.Point3D.create(x, y, z) for x in (fb.minPoint.x, fb.maxPoint.x) for y in (fb.minPoint.y, fb.maxPoint.y) for z in (fb.minPoint.z, fb.maxPoint.z)]
            us = [o0.vectorTo(p).dotProduct(u) * 10 for p in cs]; vs = [o0.vectorTo(p).dotProduct(v) * 10 for p in cs]
            u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
            nu = int((u1 - u0) / step) + 1; nv = int((v1 - v0) / step) + 1
            occ = f.assemblyContext                 # nested proxies: test in the part's own coordinates
            if occ is not None:
                Minv = occ.transform2.copy(); Minv.invert()
                ev = f.nativeObject.evaluator
            else:
                Minv = adsk.core.Matrix3D.create()
                ev = f.evaluator
            grid = []
            for i in range(nv):
                row = []
                for j in range(nu):
                    a = u0 + (j + 0.5) * step; bb = v0 + (i + 0.5) * step
                    p = adsk.core.Point3D.create(o0.x + (u.x * a + v.x * bb) / 10, o0.y + (u.y * a + v.y * bb) / 10, o0.z + (u.z * a + v.z * bb) / 10)
                    p.transformBy(Minv)
                    ok, prm = ev.getParameterAtPoint(p)
                    row.append(bool(ok and ev.isParameterOnFace(prm)))
                grid.append(row)
            r = max_rect(grid)
            if r is None:
                zones.append({'name': name, 'error': 'no clean area'}); continue
            r0, c0, r1, c1 = r
            m = 1.0                              # 1 mm margin
            a0, a1 = u0 + c0 * step + m, u0 + (c1 + 1) * step - m
            b0, b1 = v0 + r0 * step + m, v0 + (r1 + 1) * step - m

            def W(a, bb):
                return adsk.core.Point3D.create(o0.x + (u.x * a + v.x * bb) / 10, o0.y + (u.y * a + v.y * bb) / 10, o0.z + (u.z * a + v.z * bb) / 10)
            corners = [W(a0, b0), W(a1, b0), W(a1, b1), W(a0, b1)]
            cen = W((a0 + a1) / 2, (b0 + b1) / 2)
            # line of sight along the normal (points: centre, corners, edge mids)
            pts = [cen] + corners + [W((a0 + a1) / 2, b0), W((a0 + a1) / 2, b1), W(a0, (b0 + b1) / 2), W(a1, (b0 + b1) / 2)]
            hidden = {}
            for p in pts:
                for d in (2.0, 8.0, 20.0, 40.0):
                    q = adsk.core.Point3D.create(p.x + n.x * d / 10, p.y + n.y * d / 10, p.z + n.z * d / 10)
                    for tag, ob in others:
                        if ob is b:
                            continue
                        if not ob.boundingBox.contains(q):
                            continue
                        if ob.pointContainment(q) == adsk.fusion.PointContainment.PointInsidePointContainment:
                            hidden[tag] = hidden.get(tag, 0) + 1
                            break
            zones.append({'name': name, 'part': key, 'n': [round(n.x, 3), round(n.y, 3), round(n.z, 3)],
                          'w': round(a1 - a0, 1), 'h': round(b1 - b0, 1), 'face_area': round(f.area * 100, 1),
                          'centre': [round(cen.x * 10 - XC, 2), round(cen.y * 10, 2), round(cen.z * 10, 2)],
                          'corners_world_cm': [[p.x, p.y, p.z] for p in corners], 'centre_world_cm': [cen.x, cen.y, cen.z],
                          'u': [u.x, u.y, u.z], 'v': [v.x, v.y, v.z],
                          'line_of_sight': {k: '%d/36' % c for k, c in hidden.items()}})
    finally:
        p1.jointMotion.rotationValue = saved
    json.dump(zones, open(path, 'w'), indent=1)
    out = []
    for z in zones:
        if 'error' in z:
            out.append('%-42s %s' % (z['name'], z['error'])); continue
        out.append('%-42s %5.1f x %4.1f mm  centre %-24s n%-22s sight-blocked %s' % (z['name'], z['w'], z['h'], z['centre'], z['n'], z['line_of_sight'] or 'clear'))
    return '\n'.join(out)
