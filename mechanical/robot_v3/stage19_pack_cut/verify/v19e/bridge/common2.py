"""Ray / classifier / fit helpers (same code as in s1_bridge.py), for the tray and cross-check scripts."""
import math
from common import *
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder


class Cls:
    def __init__(self, shape):
        sols = shape.Solids()
        self.cls = [BRepClass3d_SolidClassifier(s.wrapped) for s in sols]

    def inside(self, p, tol=1e-7):
        g = gp_Pnt(*p)
        for c in self.cls:
            c.Perform(g, tol)
            if c.State() == TopAbs_IN:
                return True
        return False


class Ray:
    def __init__(self, shape):
        self.ints = IntCurvesFace_ShapeIntersector()
        self.ints.Load(shape.wrapped, 1e-7)
        self.cl = Cls(shape)

    def intervals(self, P, d, w0, w1):
        self.ints.Perform(gp_Lin(gp_Pnt(*P), gp_Dir(*d)), w0, w1)
        ws = sorted(set(round(self.ints.WParameter(i), 7) for i in range(1, self.ints.NbPnt() + 1)))
        pts = [w0] + [w for w in ws if w0 < w < w1] + [w1]
        out = []
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            if b - a < 1e-6:
                continue
            wm = 0.5 * (a + b)
            if self.cl.inside(tuple(P[k] + wm * d[k] for k in range(3))):
                if out and abs(out[-1][1] - a) < 1e-6:
                    out[-1] = (out[-1][0], b)
                else:
                    out.append((a, b))
        return out


def clip_len(iv, a, b):
    return sum(max(0.0, min(y, b) - max(x, a)) for x, y in iv)


def clip_area(iv, r0, r1):
    s = 0.0
    for x, y in iv:
        x2, y2 = max(x, r0), min(y, r1)
        if y2 > x2:
            s += 0.5 * (y2 * y2 - x2 * x2)
    return s


def circle_fit(pts):
    n = len(pts)
    if n < 5:
        return None
    S = [[0.0] * 3 for _ in range(3)]
    v = [0.0] * 3
    for a, b in pts:
        row = (a, b, 1.0)
        rhs = -(a * a + b * b)
        for i in range(3):
            v[i] += row[i] * rhs
            for j in range(3):
                S[i][j] += row[i] * row[j]
    M = [S[i] + [v[i]] for i in range(3)]
    for c in range(3):
        p = max(range(c, 3), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(4):
                    M[r][k] -= f * M[c][k]
    D, E, F = (M[i][3] / M[i][i] for i in range(3))
    ca, cb = -D / 2, -E / 2
    R = math.sqrt(max(0.0, ca * ca + cb * cb - F))
    rms = math.sqrt(sum((math.hypot(a - ca, b - cb) - R) ** 2 for a, b in pts) / n)
    return ca, cb, R, rms


def surf(f):
    a = BRepAdaptor_Surface(f.wrapped)
    return a, a.GetType()


def fdesc(f):
    a, ty = surf(f)
    b = f.BoundingBox()
    bb = 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
    if ty == GeomAbs_Cylinder:
        c = a.Cylinder()
        l, d = c.Axis().Location(), c.Axis().Direction()
        return 'cyl r%.4f axis(%.4f,%.4f,%.4f)/(%.3f,%.3f,%.3f) %s' % (c.Radius(), l.X(), l.Y(), l.Z(), d.X(), d.Y(), d.Z(), bb)
    if ty == GeomAbs_Plane:
        n = a.Plane().Axis().Direction()
        l = a.Plane().Location()
        return 'plane n(%.3f,%.3f,%.3f) through (%.4f,%.4f,%.4f) %s' % (n.X(), n.Y(), n.Z(), l.X(), l.Y(), l.Z(), bb)
    return 'type %s %s' % (ty, bb)


def compound(shapes):
    comp = TopoDS_Compound()
    bld = BRep_Builder()
    bld.MakeCompound(comp)
    for s in shapes:
        bld.Add(comp, s.wrapped)
    return cq.Shape.cast(comp)
