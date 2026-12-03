"""Shared helpers for the Stage 19e regression check (offline, CadQuery/OCP only).
Robot coordinates: p_robot = R * p_native + 10 * t + (DX, 0, DZ); bc: DX, DZ = 225.6, 0; s18: 676.8, 4.5."""
import json
import math
import time

import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Vec, gp_Dir, gp_Ax1, gp_Ax2
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform, BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeBox
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_EDGE, TopAbs_VERTEX, TopAbs_SHELL, TopAbs_IN, TopAbs_OUT, TopAbs_ON
from OCP.TopoDS import TopoDS
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepClass3d import BRepClass3d_SolidClassifier

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/v19e/regress/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
STATE_DIR = {'19d': PC + 'before_19e/', '19e': PC}
ROBOT = {'bc': dict(step='step_after', tjson='pc_after_transforms.json', DX=225.6, DZ=0.0),
         's18': dict(step='step_after_s18', tjson='pc_after_transforms_s18.json', DX=676.8, DZ=4.5)}
TARGETS = [('bc', 'tray'), ('s18', 'frame18'), ('bc', 'upper_bridge')]


def transforms(state, robot):
    return json.load(open(STATE_DIR[state] + ROBOT[robot]['tjson']))


def step_path(state, robot, key):
    return STATE_DIR[state] + '%s/%s_native.step' % (ROBOT[robot]['step'], key)


def trsf_from(m, robot):
    dx, dz = ROBOT[robot]['DX'], ROBOT[robot]['DZ']
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def read_step(path):
    r = STEPControl_Reader()
    if r.ReadFile(path) != IFSelect_RetDone:
        raise ValueError('STEP not readable: ' + path)
    r.TransferRoots()
    return r.OneShape()


def apply(shape, t):
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def load_robot_part(state, robot, key):
    """native STEP -> robot coordinates (TopoDS_Shape)."""
    T = transforms(state, robot)
    s = read_step(step_path(state, robot, key))
    if s.IsNull() or count(s, TopAbs_FACE) == 0:      # e.g. the jaw pads: Fusion wrote a STEP without geometry
        return None
    return apply(s, trsf_from(T[key]['world'], robot))


def count(shape, kind):
    n = 0
    e = TopExp_Explorer(shape, kind)
    while e.More():
        n += 1
        e.Next()
    return n


def items(shape, kind):
    out = []
    e = TopExp_Explorer(shape, kind)
    while e.More():
        out.append(e.Current())
        e.Next()
    return out


def volume(shape):
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, p)
    return p.Mass()


def vol_centroid(shape):
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, p)
    c = p.CentreOfMass()
    return p.Mass(), (c.X(), c.Y(), c.Z())


def area(shape):
    p = GProp_GProps()
    BRepGProp.SurfaceProperties_s(shape, p)
    return p.Mass()


def bbox(shape, optimal=True):
    b = Bnd_Box()
    if optimal:
        BRepBndLib.AddOptimal_s(shape, b, False, False)
    else:
        BRepBndLib.Add_s(shape, b, False)
    if b.IsVoid():
        return None
    x0, y0, z0, x1, y1, z1 = b.Get()
    return (x0, x1, y0, y1, z0, z1)


def fmt_bb(bb):
    if bb is None:
        return 'void'
    return 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % bb


def props(shape):
    return dict(volume=volume(shape), area=area(shape), bbox=bbox(shape), solids=count(shape, TopAbs_SOLID),
                shells=count(shape, TopAbs_SHELL), faces=count(shape, TopAbs_FACE), edges=count(shape, TopAbs_EDGE),
                vertices=count(shape, TopAbs_VERTEX))


def make_box(x0, x1, y0, y1, z0, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()


# ---- cut_g regions --------------------------------------------------------------------------------------------
def offset_convex_polygon(pts, d):
    """outward offset of a convex polygon (counter-clockwise or clockwise) by d (negative = inward)."""
    n = len(pts)
    sgn = 1.0 if sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0 else -1.0
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        L = math.hypot(ex, ey)
        nx, ny = sgn * ey / L, -sgn * ex / L          # outward normal
        lines.append((x0 + nx * d, y0 + ny * d, ex, ey))
    out = []
    for i in range(n):
        ax, ay, aex, aey = lines[i - 1]
        bx, by, bex, bey = lines[i]
        den = aex * bey - aey * bex
        tpar = ((bx - ax) * bey - (by - ay) * bex) / den
        out.append((ax + aex * tpar, ay + aey * tpar))
    return out


def region_solid(f, grow=0.0):
    """the cut_g region in robot coordinates as an OCC solid; grow > 0 enlarges it by that distance (approximately for
    the polygon corners, exactly for faces), grow < 0 shrinks it."""
    if f['plane'] == 'XZ':
        pts = f['loops'][0]['pts']
        if grow:
            pts = offset_convex_polygon(pts, grow)
        a, b = f['a'] - grow, f['b'] + grow
        poly = BRepBuilderAPI_MakePolygon()
        for (x, z) in pts:
            poly.Add(gp_Pnt(x, a, z))
        poly.Close()
        face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
        return BRepPrimAPI_MakePrism(face, gp_Vec(0, b - a, 0)).Shape()
    if f['plane'] == 'YZ':
        lp = f['loops'][0]
        (cy, cz), r = lp['c'], lp['r'] + grow
        a, b = f['a'] - grow, f['b'] + grow
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(a, cy, cz), gp_Dir(1, 0, 0)), r, b - a).Shape()
    raise ValueError(f['plane'])


def region_solid_rot(f, deg):
    """YZ cylinder turned about its own axis (other seam position) for the seam cross-check."""
    s = region_solid(f)
    if f['plane'] != 'YZ':
        return s
    (cy, cz) = f['loops'][0]['c']
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0, cy, cz), gp_Dir(1, 0, 0)), math.radians(deg))
    return apply(s, t)


def seg_dist(px, py, ax, ay, bx, by):
    ex, ey = bx - ax, by - ay
    L2 = ex * ex + ey * ey
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * ex + (py - ay) * ey) / L2))
    return math.hypot(px - (ax + t * ex), py - (ay + t * ey))


def point_in_convex(px, py, pts):
    n = len(pts)
    sgn = None
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        c = (x1 - x0) * (py - y0) - (y1 - y0) * (px - x0)
        if c == 0:
            continue
        s = c > 0
        if sgn is None:
            sgn = s
        elif s != sgn:
            return False
    return True


def region_dist(f, p):
    """exact Euclidean distance from point p (robot mm) to the cut_g region (0 inside); and signed depth inside
    (positive = distance to the region boundary for an inside point)."""
    x, y, z = p
    if f['plane'] == 'XZ':
        pts = f['loops'][0]['pts']
        inside2 = point_in_convex(x, z, pts)
        d2 = min(seg_dist(x, z, *pts[i], *pts[(i + 1) % len(pts)]) for i in range(len(pts)))
        dax = max(0.0, f['a'] - y, y - f['b'])
        if inside2 and dax == 0.0:
            return 0.0, min(d2, y - f['a'], f['b'] - y)
        return math.hypot(0.0 if inside2 else d2, dax), -1.0
    lp = f['loops'][0]
    (cy, cz), r = lp['c'], lp['r']
    rr = math.hypot(y - cy, z - cz)
    dr = max(0.0, rr - r)
    dax = max(0.0, f['a'] - x, x - f['b'])
    if dr == 0.0 and dax == 0.0:
        return 0.0, min(r - rr, x - f['a'], f['b'] - x)
    return math.hypot(dr, dax), -1.0


def region_bbox(f):
    if f['plane'] == 'XZ':
        pts = f['loops'][0]['pts']
        xs, zs = [p[0] for p in pts], [p[1] for p in pts]
        return (min(xs), max(xs), f['a'], f['b'], min(zs), max(zs))
    (cy, cz), r = f['loops'][0]['c'], f['loops'][0]['r']
    return (f['a'], f['b'], cy - r, cy + r, cz - r, cz + r)


def region_volume(f):
    if f['plane'] == 'XZ':
        pts = f['loops'][0]['pts']
        n = len(pts)
        A = abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2
        return A * (f['b'] - f['a'])
    r = f['loops'][0]['r']
    return math.pi * r * r * (f['b'] - f['a'])


def cut_g(target):
    F = json.load(open(PC + 'pc_features.json'))
    return [f for f in F if f['group'] == 'cut_g' and f['target'] == target]


class Classifier:
    def __init__(self, shape, tol=1e-7):
        self.c = BRepClass3d_SolidClassifier(shape)
        self.tol = tol

    def state(self, p):
        self.c.Perform(gp_Pnt(*p), self.tol)
        return self.c.State()


class Log:
    def __init__(self, name):
        self.fn = OUT + name
        self.f = open(self.fn, 'w')
        self.t0 = time.time()

    def __call__(self, *a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        self.f.write(s + '\n')
        self.f.flush()

    def t(self):
        return '%.1fs' % (time.time() - self.t0)
