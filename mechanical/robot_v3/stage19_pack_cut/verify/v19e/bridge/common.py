"""Shared helpers for the independent Stage 19e upper-bridge screw check (bc robot).
Robot coordinates: p_robot = R*p_native + 10*t + (DX, 0, DZ), DX, DZ = 225.6, 0 for bc.
States: '19d' = pc/before_19e/..., '19e' = pc/... (after)."""
import json
import math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Dir, gp_Lin, gp_Ax1, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform, BRepBuilderAPI_MakeVertex
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_OUT, TopAbs_ON
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/v19e/bridge/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
DX, DZ = 225.6, 0.0
STATE_DIR = {'19d': PC + 'before_19e/', '19e': PC}


def tf_json(state):
    return json.load(open(STATE_DIR[state] + 'pc_after_transforms.json'))


def hw_json(state):
    return json.load(open(STATE_DIR[state] + 'pc_hw.json'))


def trsf_from(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + DZ)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load_part(state, key):
    T = tf_json(state)
    vals = cq.importers.importStep(STATE_DIR[state] + 'step_after/%s_native.step' % key).vals()
    s = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    return apply(s, trsf_from(T[key]['world'])), T[key]


LABELS = ['7380 M3x10 button @(-37.8,-33.0,44.5)', '7380 M3x10 button @(-37.8,-25.1,44.5)',
          '7380 M3x10 button @(37.8,-33.0,44.5)', '7380 M3x10 button @(37.8,-25.1,44.5)']


def screws(state):
    H = hw_json(state)
    out = []
    for lab in LABELS:
        hs = [h for h in H['hw'] if h['label'] == lab]
        assert len(hs) == 1, (lab, len(hs))
        out.append(hs[0])
    return out


def axis_of(h):
    """seat point S (native origin, robot mm), shank direction u (= -native z), and two unit vectors e1, e2 normal to u."""
    m = h['world']
    S = (m[3] * 10 + DX, m[7] * 10, m[11] * 10 + DZ)
    head = (m[2], m[6], m[10])
    u = tuple(-c for c in head)
    # e1 = +y, e2 = u x e1 normalised (for axes along +-x: e2 = +-z)
    e1 = (0.0, 1.0, 0.0)
    e2 = (u[1] * e1[2] - u[2] * e1[1], u[2] * e1[0] - u[0] * e1[2], u[0] * e1[1] - u[1] * e1[0])
    n = math.sqrt(sum(c * c for c in e2))
    e2 = tuple(c / n for c in e2)
    return S, u, e1, e2


def pt(S, u, e1, e2, t, r, a_deg):
    ca, sa = math.cos(math.radians(a_deg)), math.sin(math.radians(a_deg))
    return tuple(S[i] + t * u[i] + r * (ca * e1[i] + sa * e2[i]) for i in range(3))


def box_solid(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def crop(s, x0, x1, y0, y1, z0, z1):
    r = s.intersect(box_solid(x0, x1, y0, y1, z0, z1))
    sols = r.Solids()
    if len(sols) == 1:
        return sols[0]
    return cq.Compound.makeCompound(sols)


def screw_box(S, u, rad=7.0, t0=-4.0, t1=13.0):
    """axis-aligned box around a screw whose axis is along +-x."""
    xs = sorted([S[0] + t0 * u[0], S[0] + t1 * u[0]])
    return xs[0], xs[1], S[1] - rad, S[1] + rad, S[2] - rad, S[2] + rad


class Classifier:
    def __init__(self, shape, tol=1e-6):
        self.shape = shape.wrapped if hasattr(shape, 'wrapped') else shape
        self.tol = tol

    def inside(self, p):
        c = BRepClass3d_SolidClassifier(self.shape, gp_Pnt(*p), self.tol)
        return c.State() == TopAbs_IN

    def state(self, p):
        c = BRepClass3d_SolidClassifier(self.shape, gp_Pnt(*p), self.tol)
        return c.State()


class Rays:
    """line / shape intersections; material intervals along a line by midpoint classification."""
    def __init__(self, shape, tol=1e-7):
        self.shape = shape
        self.ints = IntCurvesFace_ShapeIntersector()
        self.ints.Load(shape.wrapped, tol)
        self.cl = Classifier(shape)

    def intervals(self, P, d, w0, w1):
        n = math.sqrt(sum(c * c for c in d))
        d = tuple(c / n for c in d)
        self.ints.Perform(gp_Lin(gp_Pnt(*P), gp_Dir(*d)), w0, w1)
        ws = sorted(set(round(self.ints.WParameter(i), 7) for i in range(1, self.ints.NbPnt() + 1)))
        pts = [w0] + [w for w in ws if w0 < w < w1] + [w1]
        out = []
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            if b - a < 1e-6:
                continue
            wm = 0.5 * (a + b)
            q = tuple(P[k] + wm * d[k] for k in range(3))
            if self.cl.inside(q):
                if out and abs(out[-1][1] - a) < 1e-6:
                    out[-1] = (out[-1][0], b)
                else:
                    out.append((a, b))
        return out


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped if hasattr(a, 'wrapped') else a, b.wrapped if hasattr(b, 'wrapped') else b)
    d.Perform()
    return d.Value() if d.IsDone() else float('nan')


def dist_pts(a, b):
    """distance and the closest point pair."""
    d = BRepExtrema_DistShapeShape(a.wrapped if hasattr(a, 'wrapped') else a, b.wrapped if hasattr(b, 'wrapped') else b)
    d.Perform()
    if not d.IsDone() or d.NbSolution() < 1:
        return float('nan'), None, None
    p1, p2 = d.PointOnShape1(1), d.PointOnShape2(1)
    return d.Value(), (p1.X(), p1.Y(), p1.Z()), (p2.X(), p2.Y(), p2.Z())


def vertex(p):
    return BRepBuilderAPI_MakeVertex(gp_Pnt(*p)).Vertex()


def cyl_along(S, u, r, t0, t1, rot_deg=0.0):
    """solid cylinder of radius r about the screw axis, t0..t1; rot_deg turns it about its own axis (moves the seam)."""
    base = tuple(S[i] + t0 * u[i] for i in range(3))
    c = cq.Solid.makeCylinder(r, t1 - t0, cq.Vector(*base), cq.Vector(*u))
    if rot_deg:
        t = gp_Trsf()
        t.SetRotation(gp_Ax1(gp_Pnt(*base), gp_Dir(*u)), math.radians(rot_deg))
        c = apply(c, t)
    return c


def ring_along(S, u, r0, r1, t0, t1, rot_deg=0.0):
    return cyl_along(S, u, r1, t0, t1, rot_deg).cut(cyl_along(S, u, r0, t0 - 0.5, t1 + 0.5, rot_deg))


def common_vol(a, b):
    try:
        r = a.intersect(b)
        return r.Volume()
    except Exception:
        return float('nan')
