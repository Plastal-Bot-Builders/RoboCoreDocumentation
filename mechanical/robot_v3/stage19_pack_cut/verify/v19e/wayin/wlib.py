"""shared helpers for the servo way-in check (robot coordinates, mm)."""
import math, time
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.TopoDS import TopoDS_Shape, TopoDS, TopoDS_Compound
from OCP.BRepExtrema import BRepExtrema_DistShapeShape, BRepExtrema_IsVertex, BRepExtrema_IsOnEdge, BRepExtrema_IsInFace
from OCP.gp import gp_Trsf, gp_Vec, gp_Pnt
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_IN, TopAbs_OUT, TopAbs_ON
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps as GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepLProp import BRepLProp_SLProps
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_BSplineSurface, GeomAbs_Torus, GeomAbs_Sphere
from OCP.TopAbs import TopAbs_REVERSED

W = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin/'
SERVO_GROUPS = {'case+tabs': [1], 'spline': [0], 'label_bottom': [2, 3, 4, 5], 'label_top': [10, 11, 12, 13], 'cable': [6, 7, 8, 9, 14, 15]}


def read_brep(fn):
    s = TopoDS_Shape()
    BRepTools.Read_s(s, fn, BRep_Builder())
    return s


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
    BRepBndLib.Add_s(s, b)
    return b.Get()


def dist(a, b):
    d = BRepExtrema_DistShapeShape()
    d.LoadS1(a)
    d.LoadS2(b)
    d.Perform()
    if not d.IsDone():
        return float('nan'), d
    return d.Value(), d


def volume(s):
    p = GProps()
    BRepGProp.VolumeProperties_s(s, p)
    return p.Mass()


def common_vol(a, b):
    try:
        op = BRepAlgoAPI_Common(a, b)
        if not op.IsDone():
            return float('nan')
        return volume(op.Shape())
    except Exception:
        return float('nan')


def classify(solid, p, tol=1e-4):
    c = BRepClass3d_SolidClassifier(solid, gp_Pnt(*p), tol)
    st = c.State()
    return 'IN' if st == TopAbs_IN else 'OUT' if st == TopAbs_OUT else 'ON' if st == TopAbs_ON else '?'


def face_normal(face, u, v):
    """outward normal of a face (respects orientation) at (u, v)."""
    f = TopoDS.Face_s(face)
    s = BRepAdaptor_Surface(f)
    pr = BRepLProp_SLProps(s, u, v, 1, 1e-6)
    if not pr.IsNormalDefined():
        return None
    n = pr.Normal()
    sgn = -1.0 if f.Orientation() == TopAbs_REVERSED else 1.0
    return (sgn * n.X(), sgn * n.Y(), sgn * n.Z())


SURF = {GeomAbs_Plane: 'plane', GeomAbs_Cylinder: 'cylinder', GeomAbs_Cone: 'cone', GeomAbs_BSplineSurface: 'bspline', GeomAbs_Torus: 'torus', GeomAbs_Sphere: 'sphere'}


def surf_type(face):
    s = BRepAdaptor_Surface(TopoDS.Face_s(face))
    return SURF.get(s.GetType(), str(s.GetType()))


def describe_solutions(d, maxn=12):
    """list of (point on S1, point on S2, support kind 1, kind 2, normal1, normal2, surf1, surf2)."""
    out = []
    n = d.NbSolution()
    for i in range(1, min(n, maxn) + 1):
        p1, p2 = d.PointOnShape1(i), d.PointOnShape2(i)
        rec = {'p1': (p1.X(), p1.Y(), p1.Z()), 'p2': (p2.X(), p2.Y(), p2.Z())}
        for k, (st, sup, par) in enumerate(((d.SupportTypeShape1(i), d.SupportOnShape1(i), d.ParOnFaceS1),
                                              (d.SupportTypeShape2(i), d.SupportOnShape2(i), d.ParOnFaceS2)), 1):
            if st == BRepExtrema_IsInFace:
                u, v = par(i)
                rec['k%d' % k] = 'face'
                rec['n%d' % k] = face_normal(sup, u, v)
                rec['s%d' % k] = surf_type(sup)
            elif st == BRepExtrema_IsOnEdge:
                rec['k%d' % k] = 'edge'
            elif st == BRepExtrema_IsVertex:
                rec['k%d' % k] = 'vertex'
            else:
                rec['k%d' % k] = str(st)
        out.append(rec)
    return n, out
