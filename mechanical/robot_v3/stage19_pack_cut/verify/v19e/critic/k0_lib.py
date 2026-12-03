"""Stage 19e critic (independent): helpers. Robot coordinates in mm, transform exactly as pc_check.trsf_from():
p_robot = R * p_native + 10 * t + (DX, 0, DZ); DX, DZ = 225.6, 0 (bc) and 676.8, 4.5 (s18).
Read-only on every input; everything written goes to this folder."""
import json
import math
import os
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Vec, gp_Dir, gp_Ax1
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_OUT, TopAbs_ON
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/v19e/critic/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
DXZ = {'bc': (225.6, 0.0), 's18': (676.8, 4.5)}


def state_paths(state, robot):
    """state 'after' | 'before' -> (step dir, transforms json, hw json)"""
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


def native_box(t, b):
    inv = t.Inverted()
    pts = []
    for x in (b[0], b[1]):
        for y in (b[2], b[3]):
            for z in (b[4], b[5]):
                p = gp_Pnt(x, y, z).Transformed(inv)
                pts.append((p.X(), p.Y(), p.Z()))
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return BRepPrimAPI_MakeBox(gp_Pnt(*lo), gp_Pnt(*hi)).Shape()


def save_brep(s, fn):
    BRepTools.Write_s(s.wrapped, fn)


def read_brep(fn):
    sh = TopoDS_Shape()
    BRepTools.Read_s(sh, fn, BRep_Builder())
    return cq.Shape.cast(sh)


def common(a, b):
    c = BRepAlgoAPI_Common(a.wrapped if hasattr(a, 'wrapped') else a, b.wrapped if hasattr(b, 'wrapped') else b)
    c.Build()
    return cq.Shape.cast(c.Shape())


def cut(a, b):
    c = BRepAlgoAPI_Cut(a.wrapped if hasattr(a, 'wrapped') else a, b.wrapped if hasattr(b, 'wrapped') else b)
    c.Build()
    return cq.Shape.cast(c.Shape())


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped if hasattr(a, 'wrapped') else a, b.wrapped if hasattr(b, 'wrapped') else b)
    d.Perform()
    if d.NbSolution() < 1:
        return float('nan'), None, None
    p, q = d.PointOnShape1(1), d.PointOnShape2(1)
    return d.Value(), (p.X(), p.Y(), p.Z()), (q.X(), q.Y(), q.Z())


def box(x0, x1, y0, y1, z0, z1):
    return cq.Shape.cast(BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape())


class Inside:
    """point membership by BRepClass3d_SolidClassifier over every solid of a shape (ON counts as its own state)."""

    def __init__(self, shape, tol=1e-7):
        sols = shape.Solids() if hasattr(shape, 'Solids') else []
        self.cls = [BRepClass3d_SolidClassifier(s.wrapped) for s in sols] if sols else [BRepClass3d_SolidClassifier(shape.wrapped)]
        self.tol = tol

    def state(self, p):
        st = 'OUT'
        for c in self.cls:
            c.Perform(gp_Pnt(*p), self.tol)
            s = c.State()
            if s == TopAbs_IN:
                return 'IN'
            if s == TopAbs_ON:
                st = 'ON'
        return st

    def __call__(self, p):
        return self.state(p) == 'IN'


def bbs(b):
    return 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
