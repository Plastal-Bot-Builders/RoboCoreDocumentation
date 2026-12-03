"""Stage 19e critic 2 (independent): helpers. Robot coordinates in mm, transform exactly as pc_check.trsf_from():
p_robot = R * p_native + 10 * t + (DX, 0, DZ); DX, DZ = 225.6, 0 (bc) and 676.8, 4.5 (s18).
Read-only on every input; everything written goes to this folder (critic2/)."""
import json
import math
import os
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Vec, gp_Dir, gp_Ax1, gp_Pln, gp_Ax3
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Section
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_OUT, TopAbs_ON, TopAbs_FACE, TopAbs_EDGE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Shape
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Line, GeomAbs_Circle
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepLProp import BRepLProp_SLProps

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/v19e/critic2/'
CRIT1 = PC + 'verify/v19e/critic/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
DXZ = {'bc': (225.6, 0.0), 's18': (676.8, 4.5)}
FRAME = {'bc': 'tray', 's18': 'frame18'}


def state_paths(state, robot):
    """state 'after' (19e) | 'before' (19d) -> (step dir, transforms json, hw json)"""
    base = PC if state == 'after' else PC + 'before_19e/'
    suf = '' if robot == 'bc' else '_s18'
    return base + 'step_after%s/' % suf, base + 'pc_after_transforms%s.json' % suf, base + 'pc_hw%s.json' % suf


def trsf_from(m, robot):
    dx, dz = DXZ[robot]
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    w = shape.wrapped if hasattr(shape, 'wrapped') else shape
    return cq.Shape.cast(BRepBuilderAPI_Transform(w, t, True).Shape())


def load_native(path):
    vals = cq.importers.importStep(path).vals()
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)


def part(state, robot, key):
    d, tj, _ = state_paths(state, robot)
    T = json.load(open(tj))
    return apply(load_native(d + '%s_native.step' % key), trsf_from(T[key]['world'], robot))


def save_brep(s, fn):
    BRepTools.Write_s(s.wrapped if hasattr(s, 'wrapped') else s, fn)


def read_brep(fn):
    sh = TopoDS_Shape()
    BRepTools.Read_s(sh, fn, BRep_Builder())
    return cq.Shape.cast(sh)


def wrap(a):
    return a.wrapped if hasattr(a, 'wrapped') else a


def common(a, b):
    c = BRepAlgoAPI_Common(wrap(a), wrap(b))
    c.Build()
    return cq.Shape.cast(c.Shape())


def cut(a, b):
    c = BRepAlgoAPI_Cut(wrap(a), wrap(b))
    c.Build()
    return cq.Shape.cast(c.Shape())


def dist(a, b):
    d = BRepExtrema_DistShapeShape(wrap(a), wrap(b))
    d.Perform()
    if d.NbSolution() < 1:
        return float('nan'), None, None
    p, q = d.PointOnShape1(1), d.PointOnShape2(1)
    return d.Value(), (p.X(), p.Y(), p.Z()), (q.X(), q.Y(), q.Z())


def box(x0, x1, y0, y1, z0, z1):
    return cq.Shape.cast(BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape())


def seg(p, q):
    return cq.Shape.cast(BRepBuilderAPI_MakeEdge(gp_Pnt(*p), gp_Pnt(*q)).Edge())


def vtx(p):
    return cq.Shape.cast(BRepBuilderAPI_MakeVertex(gp_Pnt(*p)).Vertex())


class Inside:
    """point membership by BRepClass3d_SolidClassifier over every solid of a shape (ON is its own state)."""

    def __init__(self, shape, tol=1e-7):
        sols = shape.Solids() if hasattr(shape, 'Solids') else []
        self.cls = [(s.BoundingBox(), BRepClass3d_SolidClassifier(s.wrapped)) for s in sols] if sols else \
            [(shape.BoundingBox(), BRepClass3d_SolidClassifier(shape.wrapped))]
        self.tol = tol

    def state(self, p):
        st = 'OUT'
        for b, c in self.cls:
            if not (b.xmin - 1e-3 <= p[0] <= b.xmax + 1e-3 and b.ymin - 1e-3 <= p[1] <= b.ymax + 1e-3 and b.zmin - 1e-3 <= p[2] <= b.zmax + 1e-3):
                continue
            c.Perform(gp_Pnt(*p), self.tol)
            s = c.State()
            if s == TopAbs_IN:
                return 'IN'
            if s == TopAbs_ON:
                st = 'ON'
        return st

    def __call__(self, p):
        return self.state(p) == 'IN'


def faces_of(shape):
    out = []
    ex = TopExp_Explorer(wrap(shape), TopAbs_FACE)
    while ex.More():
        out.append(TopoDS.Face_s(ex.Current()))
        ex.Next()
    return out


def edges_of(shape):
    out = []
    ex = TopExp_Explorer(wrap(shape), TopAbs_EDGE)
    while ex.More():
        out.append(TopoDS.Edge_s(ex.Current()))
        ex.Next()
    return out


def face_info(f):
    """(type, params, bbox, area)"""
    a = BRepAdaptor_Surface(f)
    t = a.GetType()
    b = cq.Shape.cast(f).BoundingBox()
    g = GProp_GProps()
    BRepGProp.SurfaceProperties_s(f, g)
    area = g.Mass()
    if t == GeomAbs_Plane:
        pl = a.Plane()
        n = pl.Axis().Direction()
        o = pl.Location()
        rev = f.Orientation() == 1   # TopAbs_REVERSED
        nn = (-n.X(), -n.Y(), -n.Z()) if rev else (n.X(), n.Y(), n.Z())
        return 'plane', dict(n=nn, o=(o.X(), o.Y(), o.Z())), b, area
    if t == GeomAbs_Cylinder:
        cy = a.Cylinder()
        ax = cy.Axis()
        return 'cyl', dict(r=cy.Radius(), loc=(ax.Location().X(), ax.Location().Y(), ax.Location().Z()),
                           dir=(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z())), b, area
    return 'other%d' % int(t), {}, b, area


def face_normal_samples(f, n=7):
    """outward normals (respecting face orientation) on an n x n parameter grid; returns list of (p, nvec)."""
    a = BRepAdaptor_Surface(f)
    u0, u1, v0, v1 = a.FirstUParameter(), a.LastUParameter(), a.FirstVParameter(), a.LastVParameter()
    from OCP.BRepTopAdaptor import BRepTopAdaptor_FClass2d
    from OCP.gp import gp_Pnt2d
    fc = BRepTopAdaptor_FClass2d(f, 1e-7)
    res = []
    rev = f.Orientation() == 1
    for i in range(n):
        for j in range(n):
            u = u0 + (u1 - u0) * (i + 0.5) / n
            v = v0 + (v1 - v0) * (j + 0.5) / n
            if fc.Perform(gp_Pnt2d(u, v)) != TopAbs_IN:
                continue
            pr = BRepLProp_SLProps(a, u, v, 1, 1e-7)
            if not pr.IsNormalDefined():
                continue
            nn = pr.Normal()
            p = pr.Value()
            s = -1.0 if rev else 1.0
            res.append(((p.X(), p.Y(), p.Z()), (s * nn.X(), s * nn.Y(), s * nn.Z())))
    return res


def bbs(b):
    return 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def section_edges(shape, plane_origin, plane_normal):
    pl = gp_Pln(gp_Pnt(*plane_origin), gp_Dir(*plane_normal))
    s = BRepAlgoAPI_Section(wrap(shape), pl, False)
    s.ComputePCurveOn1(True)
    s.Approximation(False)
    s.Build()
    res = []
    for e in edges_of(s.Shape()):
        c = BRepAdaptor_Curve(e)
        t = c.GetType()
        p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        if t == GeomAbs_Line:
            res.append(('LINE', (p0.X(), p0.Y(), p0.Z()), (p1.X(), p1.Y(), p1.Z()), None))
        elif t == GeomAbs_Circle:
            ci = c.Circle()
            l = ci.Location()
            arc = math.degrees(c.LastParameter() - c.FirstParameter())
            res.append(('CIRC', (p0.X(), p0.Y(), p0.Z()), (p1.X(), p1.Y(), p1.Z()), (ci.Radius(), (l.X(), l.Y(), l.Z()), arc)))
        else:
            res.append(('CURVE%d' % int(t), (p0.X(), p0.Y(), p0.Z()), (p1.X(), p1.Y(), p1.Z()), None))
    return res
