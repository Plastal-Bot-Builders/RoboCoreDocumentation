"""wayin2 helpers (independent re-check of the lift-servo way-in, robot coordinates, mm)."""
import json, math, time
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.TopoDS import TopoDS_Shape, TopoDS, TopoDS_Compound
from OCP.BRepExtrema import (BRepExtrema_DistShapeShape, BRepExtrema_IsVertex, BRepExtrema_IsOnEdge,
                             BRepExtrema_IsInFace)
from OCP.gp import gp_Trsf, gp_Vec, gp_Pnt
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_EDGE, TopAbs_VERTEX, TopAbs_IN, TopAbs_OUT, TopAbs_ON, TopAbs_REVERSED
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepLProp import BRepLProp_SLProps
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_BSplineSurface, GeomAbs_Torus, GeomAbs_Sphere
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopExp import TopExp

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
W2 = PC + 'verify/v19e/wayin2/'
# robot -> (step dir, transforms json, frame key, DX, DZ)
CASES = {
    'bc_19e': (PC + 'step_after/', PC + 'pc_after_transforms.json', 'tray', 225.6, 0.0),
    's18_19e': (PC + 'step_after_s18/', PC + 'pc_after_transforms_s18.json', 'frame18', 676.8, 4.5),
    'bc_19d': (PC + 'before_19e/step_after/', PC + 'before_19e/pc_after_transforms.json', 'tray', 225.6, 0.0),
    's18_19d': (PC + 'before_19e/step_after_s18/', PC + 'before_19e/pc_after_transforms_s18.json', 'frame18', 676.8, 4.5),
}
# servo solid index -> feature group (from the solid survey: 0 spline, 1 case+tabs, 2-5 bottom label, 10-13 top label, rest cable)
GROUP_OF = {0: 'spline', 1: 'case', 2: 'label_bot', 3: 'label_bot', 4: 'label_bot', 5: 'label_bot',
            10: 'label_top', 11: 'label_top', 12: 'label_top', 13: 'label_top'}
for _i in (6, 7, 8, 9, 14, 15):
    GROUP_OF[_i] = 'cable'
GROUPS = ['case', 'spline', 'label_bot', 'label_top', 'cable']


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def read_brep(fn):
    s = TopoDS_Shape()
    BRepTools.Read_s(s, fn, BRep_Builder())
    return s


def write_brep(s, fn):
    BRepTools.Write_s(s, fn)


def subshapes(s, kind):
    out = []
    e = TopExp_Explorer(s, kind)
    while e.More():
        out.append(e.Current())
        e.Next()
    return out


def compound(shapes):
    b = BRep_Builder()
    c = TopoDS_Compound()
    b.MakeCompound(c)
    for s in shapes:
        b.Add(c, s)
    return c


def moved(shape, dx, dy, dz):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, dy, dz))
    return shape.Moved(TopLoc_Location(t))


def bbox(s):
    b = Bnd_Box()
    BRepBndLib.Add_s(s, b, False)
    return b.Get()


def volume(s):
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(s, p)
    return p.Mass()


def area(s):
    p = GProp_GProps()
    BRepGProp.SurfaceProperties_s(s, p)
    return p.Mass()


def dist(a, b, multi=False):
    d = BRepExtrema_DistShapeShape()
    d.LoadS1(a)
    d.LoadS2(b)
    if multi:
        try:
            d.SetMultiThread(True)
        except Exception:
            pass
    d.Perform()
    if not d.IsDone():
        return float('nan'), d
    return d.Value(), d


def classify(solid, p, tol=1e-7):
    c = BRepClass3d_SolidClassifier(solid, gp_Pnt(*p), tol)
    st = c.State()
    return 'IN' if st == TopAbs_IN else 'OUT' if st == TopAbs_OUT else 'ON' if st == TopAbs_ON else '?'


SURF = {GeomAbs_Plane: 'plane', GeomAbs_Cylinder: 'cyl', GeomAbs_Cone: 'cone', GeomAbs_BSplineSurface: 'bspl',
        GeomAbs_Torus: 'torus', GeomAbs_Sphere: 'sphere'}


def face_info(face):
    """short geometric description of a face (type + defining parameters + outward normal for planes)."""
    f = TopoDS.Face_s(face)
    s = BRepAdaptor_Surface(f)
    t = s.GetType()
    rev = f.Orientation() == TopAbs_REVERSED
    if t == GeomAbs_Plane:
        pl = s.Plane()
        n = pl.Axis().Direction()
        sg = -1 if rev else 1
        nn = (sg * n.X(), sg * n.Y(), sg * n.Z())
        o = pl.Location()
        # plane offset along its normal axis, if axis-aligned
        k = max(range(3), key=lambda i: abs(nn[i]))
        if abs(abs(nn[k]) - 1) < 1e-6:
            c = (o.X(), o.Y(), o.Z())[k]
            return 'plane %s=%.4f n%s%s' % ('xyz'[k], c, '+' if nn[k] > 0 else '-', 'xyz'[k])
        return 'plane n(%.3f %.3f %.3f) through (%.3f %.3f %.3f)' % (nn + (o.X(), o.Y(), o.Z()))
    if t == GeomAbs_Cylinder:
        c = s.Cylinder()
        a = c.Axis()
        l, d = a.Location(), a.Direction()
        k = max(range(3), key=lambda i: abs((d.X(), d.Y(), d.Z())[i]))
        others = [i for i in range(3) if i != k]
        lc = (l.X(), l.Y(), l.Z())
        return 'cyl r%.4f axis %s at (%s %.4f, %s %.4f)%s' % (c.Radius(), 'xyz'[k], 'xyz'[others[0]], lc[others[0]],
                                                            'xyz'[others[1]], lc[others[1]], ' (hole)' if rev else '')
    return SURF.get(t, str(t))


def face_normal_at(face, u, v):
    f = TopoDS.Face_s(face)
    s = BRepAdaptor_Surface(f)
    pr = BRepLProp_SLProps(s, u, v, 1, 1e-6)
    if not pr.IsNormalDefined():
        return None
    n = pr.Normal()
    sg = -1.0 if f.Orientation() == TopAbs_REVERSED else 1.0
    return (sg * n.X(), sg * n.Y(), sg * n.Z())


class FaceIndex:
    """map sub-shapes (faces / edges / vertices) of a shape to their owning solid index and face index."""

    def __init__(self, shape, solids=None):
        self.fmap = TopTools_IndexedMapOfShape()
        TopExp.MapShapes_s(shape, TopAbs_FACE, self.fmap)
        self.emap = TopTools_IndexedMapOfShape()
        TopExp.MapShapes_s(shape, TopAbs_EDGE, self.emap)
        self.vmap = TopTools_IndexedMapOfShape()
        TopExp.MapShapes_s(shape, TopAbs_VERTEX, self.vmap)
        self.solid_of_face = {}
        self.solid_of_edge = {}
        self.solid_of_vertex = {}
        if solids is not None:
            for si, so in enumerate(solids):
                for f in subshapes(so, TopAbs_FACE):
                    self.solid_of_face[self.fmap.FindIndex(f)] = si
                for e in subshapes(so, TopAbs_EDGE):
                    self.solid_of_edge[self.emap.FindIndex(e)] = si
                for v in subshapes(so, TopAbs_VERTEX):
                    self.solid_of_vertex[self.vmap.FindIndex(v)] = si

    def ident(self, sub, kind, unmove=None):
        """kind in face/edge/vertex -> (solid index or None, 'f12' style id; 'f0' = not found).
        unmove: the TopLoc_Location that undoes the move applied to the whole shape before the distance call (the
        Inverted() of the very location object used for the move, so that TopLoc cancels it exactly; None = not moved)."""
        s0 = sub if unmove is None else sub.Moved(unmove)
        if kind == 'face':
            i = self.fmap.FindIndex(s0)
            return self.solid_of_face.get(i), 'f%d' % i
        if kind == 'edge':
            i = self.emap.FindIndex(s0)
            return self.solid_of_edge.get(i), 'e%d' % i
        i = self.vmap.FindIndex(s0)
        return self.solid_of_vertex.get(i), 'v%d' % i


def translation(dx, dy, dz):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, dy, dz))
    return t


def solutions(d, maxn=8):
    """list of dicts: p1, p2, kind1, kind2, sub1, sub2 (sub-shapes), normals for faces."""
    out = []
    n = d.NbSolution()
    for i in range(1, min(n, maxn) + 1):
        p1, p2 = d.PointOnShape1(i), d.PointOnShape2(i)
        rec = {'p1': (p1.X(), p1.Y(), p1.Z()), 'p2': (p2.X(), p2.Y(), p2.Z())}
        for k, (st, sup, par) in enumerate(((d.SupportTypeShape1(i), d.SupportOnShape1(i), d.ParOnFaceS1),
                                             (d.SupportTypeShape2(i), d.SupportOnShape2(i), d.ParOnFaceS2)), 1):
            rec['sub%d' % k] = sup
            if st == BRepExtrema_IsInFace:
                u, v = par(i)
                rec['kind%d' % k] = 'face'
                rec['n%d' % k] = face_normal_at(sup, u, v)
            elif st == BRepExtrema_IsOnEdge:
                rec['kind%d' % k] = 'edge'
            elif st == BRepExtrema_IsVertex:
                rec['kind%d' % k] = 'vertex'
            else:
                rec['kind%d' % k] = str(st)
        out.append(rec)
    return n, out
