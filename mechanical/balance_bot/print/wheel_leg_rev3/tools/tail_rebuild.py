"""Offline replica of the R3z tail skid (fusion_wl2/r3z_skid_tail.py), in body coordinates (mm), at full precision.
Why: the only Fusion export of the tail is a low-refinement URDF mesh, and it shows a real fault - the two M3 insert
pockets (d4 at x +-10) touch the side faces of the 24 mm wide tail (half width 12): zero wall, the inserts would burst
out of the sides. The fix is HALF_W 12 -> 14 (2 mm wall round each pocket; nothing else changes: the screws, the body
floor holes, the profile and the tip stay where they are).
Second fault found by walls.py: the screw-tip clearance (d3, z 26.9..29.6) opens into the triangular window and the insert
pocket has 0.44 mm of wall to the sloped front face. tail_fix2d.py found the smallest fix: front edge +1.75 mm, window
same size moved 2.5 mm down the tail (tail_fix.json) -> walls 2.08 / 1.54 / 2.61 mm.
Run: uv run --no-project --python 3.12 --with cadquery python tail_rebuild.py  -> work/_tail_replica_hw12.stl (check),
     work/_tail_hw14_body_coords.stl and work/_tail_fixed_body_coords.stl + ../step/Tail_skid_fixed_body_coords.step
     (the corrected tail for printing and for the Fusion master, body coordinates)."""
import math
import os
import cadquery as cq

OUT = os.path.join(os.path.dirname(__file__), 'work')
FLOOR_Z0 = 34.5
TIP_Y, TIP_Z, TIP_R = -55.0, 6.0, 4.0
SKID_SCREWS = [(10.0, -43.0), (-10.0, -43.0)]
INS_D = 4.0


def rounded_wire(pts, radii, x):
    """same construction as rc_lib.rounded_poly (tangent arc of radius r at each vertex), in the plane x = const."""
    n = len(pts)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    unit = lambda v: (v[0] / math.hypot(*v), v[1] / math.hypot(*v))
    corners = []
    for i in range(n):
        V, Pp, Nn, r = pts[i], pts[i - 1], pts[(i + 1) % n], radii[i]
        u1 = unit((Pp[0] - V[0], Pp[1] - V[1]))
        u2 = unit((Nn[0] - V[0], Nn[1] - V[1]))
        half = math.acos(max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1]))) / 2.0
        t = r / math.tan(half)
        T1 = (V[0] + u1[0] * t, V[1] + u1[1] * t)
        T2 = (V[0] + u2[0] * t, V[1] + u2[1] * t)
        b = unit((u1[0] + u2[0], u1[1] + u2[1]))
        dc = r / math.sin(half)
        C = (V[0] + b[0] * dc, V[1] + b[1] * dc)
        vm = unit(((T1[0] + T2[0]) / 2 - C[0], (T1[1] + T2[1]) / 2 - C[1]))
        M = (C[0] + vm[0] * r, C[1] + vm[1] * r)
        corners.append((T1, M, T2))
    P3 = lambda p: cq.Vector(x, p[0], p[1])
    edges = []
    for i in range(n):
        T1, M, T2 = corners[i]
        edges.append(cq.Edge.makeThreePointArc(P3(T1), P3(M), P3(T2)))
        nT1 = corners[(i + 1) % n][0]
        edges.append(cq.Edge.makeLine(P3(T2), P3(nT1)))
    return cq.Wire.assembleEdges(edges)


def prism(pts, radii, x0, x1):
    w = rounded_wire(pts, radii, x0)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(x1 - x0, 0, 0))


def tail(half_w, front_shift=0.0, win=None):
    """front_shift moves the two front profile points forward (+y); win replaces the window triangle."""
    cz = TIP_Z + TIP_R
    f = front_shift
    prof = [(-38.5 + f, FLOOR_Z0), (-47.5, FLOOR_Z0), (TIP_Y - TIP_R + 0.3, cz + 1.0), (TIP_Y + 0.5, TIP_Z + 0.2),
            (TIP_Y + TIP_R * 0.9, cz - 1.0), (-42.0 + f, 24.0)]
    s = prism(prof, [1.2, 1.2, 2.0, 1.5, 2.0, 3.0], -half_w, half_w)
    tip = cq.Solid.makeCylinder(TIP_R, 2 * half_w, cq.Vector(-half_w, TIP_Y, cz), cq.Vector(1, 0, 0))
    s = s.fuse(tip)
    win = win or [(-44.2, 30.0), (-50.0, 16.5), (-43.0, 25.0)]
    s = s.cut(prism(win, 1.0, -half_w - 0.1, half_w + 0.1))
    for x, y in SKID_SCREWS:
        s = s.cut(cq.Solid.makeCylinder(INS_D / 2, 5.1, cq.Vector(x, y, FLOOR_Z0 - 5.0), cq.Vector(0, 0, 1)))   # insert pocket z 29.5..34.6
        s = s.cut(cq.Solid.makeCylinder(1.5, 2.7, cq.Vector(x, y, FLOOR_Z0 - 7.6), cq.Vector(0, 0, 1)))       # screw tip clearance z 26.9..29.6
    return s.clean()


if __name__ == '__main__':
    import json
    os.makedirs(OUT, exist_ok=True)
    fx = json.load(open(os.path.join(os.path.dirname(__file__), 'tail_fix.json')))
    for args, fn in (((12.0,), '_tail_replica_hw12.stl'), ((14.0,), '_tail_hw14_body_coords.stl'),
                     ((14.0, fx['front_shift'], [tuple(p) for p in fx['win']]), '_tail_fixed_body_coords.stl')):
        hw = args[0]
        t = tail(*args)
        if fn.startswith('_tail_fixed'):
            cq.exporters.export(cq.Workplane().add(t), os.path.join(os.path.dirname(__file__), '..', 'step', 'Tail_skid_fixed_body_coords.step'))
        bb = t.BoundingBox()
        print('half width %.0f: volume %.1f mm3, box x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, solids %d, valid %s' % (
            hw, t.Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, len(t.Solids()), t.isValid()))
        cq.exporters.export(cq.Workplane().add(t), os.path.join(OUT, fn), tolerance=0.01, angularTolerance=0.1)
