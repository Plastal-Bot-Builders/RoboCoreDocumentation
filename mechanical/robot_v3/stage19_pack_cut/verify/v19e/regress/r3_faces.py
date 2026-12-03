"""Stage 19e regression, part 3 (whole part, no booleans): face-by-face comparison of 19d and 19e for the three changed
parts. Signature per face = surface type, area, centroid, diagonal of the inertia matrix (about the origin); faces are
matched one to one (type equal, |d area| <= 1e-6 mm2 + 1e-9 rel, centroid within 1e-5 mm, inertia within 1e-6 rel).
Every face that is not matched must touch a cut_g region of that part (distance <= 0.01 mm); the union box of the
unmatched faces is written to r3_faces.json (the crop box for the local booleans in r4 / r5).
Output: r3_faces_out.txt, r3_faces.json"""
import json
import math
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/regress/')
from common import *  # noqa
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Sphere, GeomAbs_Torus, GeomAbs_BSplineSurface

L = Log('r3_faces_out.txt')
TYPES = {GeomAbs_Plane: 'plane', GeomAbs_Cylinder: 'cylinder', GeomAbs_Cone: 'cone', GeomAbs_Sphere: 'sphere',
         GeomAbs_Torus: 'torus', GeomAbs_BSplineSurface: 'bspline'}


def sig(f):
    p = GProp_GProps()
    BRepGProp.SurfaceProperties_s(f, p)
    c = p.CentreOfMass()
    m = p.MatrixOfInertia()
    t = BRepAdaptor_Surface(TopoDS.Face_s(f)).GetType()
    return dict(type=TYPES.get(t, str(t)), area=p.Mass(), c=(c.X(), c.Y(), c.Z()), I=(m.Value(1, 1), m.Value(2, 2), m.Value(3, 3)))


def same(a, b):
    if a['type'] != b['type']:
        return False
    if abs(a['area'] - b['area']) > 1e-6 + 1e-9 * abs(a['area']):
        return False
    if math.dist(a['c'], b['c']) > 1e-5:
        return False
    return all(abs(x - y) <= 1e-6 * max(1.0, abs(x), abs(y)) for x, y in zip(a['I'], b['I']))


def cell(c, h=0.01):
    return tuple(int(math.floor(v / h)) for v in c)


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a, b)
    d.Perform()
    return d.Value() if d.IsDone() else float('nan'), (d.InnerSolution() if d.IsDone() else None)


res = {}
for robot, key in TARGETS:
    regs = cut_g(key)
    RS = [region_solid(f) for f in regs]
    shapes = {st: cq.Shape.importBrep(OUT + 'brep/%s_%s_%s.brep' % (robot, key, st)).wrapped for st in ('19d', '19e')}
    faces = {st: items(shapes[st], TopAbs_FACE) for st in shapes}
    sigs = {st: [sig(f) for f in faces[st]] for st in shapes}
    grid = {}
    for j, s in enumerate(sigs['19e']):
        grid.setdefault(cell(s['c']), []).append(j)
    used = set()
    unmatched_d = []
    for i, s in enumerate(sigs['19d']):
        cx, cy, cz = cell(s['c'])
        hit = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in grid.get((cx + dx, cy + dy, cz + dz), ()):
                        if j not in used and same(s, sigs['19e'][j]):
                            hit = j
                            break
                    if hit is not None:
                        break
                if hit is not None:
                    break
            if hit is not None:
                break
        if hit is None:
            unmatched_d.append(i)
        else:
            used.add(hit)
    unmatched_e = [j for j in range(len(sigs['19e'])) if j not in used]
    L('=== %s %s: faces 19d %d, 19e %d; matched %d; only in 19d %d; only in 19e %d' % (
        robot, key, len(faces['19d']), len(faces['19e']), len(used), len(unmatched_d), len(unmatched_e)))
    ub = None
    worst = 0.0
    rows = []
    for st, lst in (('19d', unmatched_d), ('19e', unmatched_e)):
        a_sum = 0.0
        for i in lst:
            f, s = faces[st][i], sigs[st][i]
            bb = bbox(f)
            ub = bb if ub is None else (min(ub[0], bb[0]), max(ub[1], bb[1]), min(ub[2], bb[2]), max(ub[3], bb[3]), min(ub[4], bb[4]), max(ub[5], bb[5]))
            ds = [dist(f, R) for R in RS]
            dmin = min(d for d, _ in ds)
            worst = max(worst, dmin)
            a_sum += s['area']
            rows.append(dict(state=st, type=s['type'], area=s['area'], c=s['c'], bbox=bb, dist=[d for d, _ in ds]))
            L('  only in %s: %-8s area %9.4f  centroid (%.3f, %.3f, %.3f)  bbox %s  dist to cut_g region(s) %s' % (
                st, s['type'], s['area'], *s['c'], fmt_bb(bb), ', '.join('%.4f%s' % (d, ' (inner)' if inn else '') for d, inn in ds)))
        L('  sum of areas only in %s: %.4f mm2' % (st, a_sum))
    L('  union box of the unmatched faces: %s' % fmt_bb(ub))
    L('  largest distance of an unmatched face from the nearest cut_g region: %.5f mm -> %s' % (
        worst, 'all touch a cut_g region (<= 0.01)' if worst <= 0.01 else 'SOME CHANGED FACE IS AWAY FROM THE CUT_G REGIONS'))
    for f in regs:
        L('  cut_g region %s: %s, box %s, volume %.4f mm3' % (f['name'][:60], f['plane'], fmt_bb(region_bbox(f)), region_volume(f)))
    res['%s/%s' % (robot, key)] = dict(unmatched_box=ub, worst=worst, n_d=len(unmatched_d), n_e=len(unmatched_e), rows=rows,
                                       faces_d=len(faces['19d']), faces_e=len(faces['19e']), matched=len(used))
json.dump(res, open(OUT + 'r3_faces.json', 'w'), indent=1)
L('done', L.t())
