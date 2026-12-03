"""critic helpers: load parts / hardware in robot coordinates (mm), crop big frames by robot-space boxes (cached as BREP
in this folder). Read-only on every input. Transform convention exactly as pc_check.trsf_from()."""
import json
import math
import os
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Ax1, gp_Dir, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
S18 = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s18/step/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
OUT = PC + 'verify/critic/'
TA = json.load(open(PC + 'pc_after_transforms.json'))
TS = json.load(open(PC + 'pc_after_transforms_s18.json'))
TB = json.load(open(PC + 'pc_transforms.json'))
HWA = json.load(open(PC + 'pc_hw.json'))
HWS = json.load(open(PC + 'pc_hw_s18.json'))
DXZ = {'bc': (225.6, 0.0), 's18': (676.8, 4.5)}
P1, P2, L = (64.0, 77.0), (64.9, 59.0), 66.0
TH0 = HWA['pose']['p1_deg']


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def shift(dx, dy, dz):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, dy, dz))
    return t


def apply(shape, t):
    w = shape.wrapped if hasattr(shape, 'wrapped') else shape
    return cq.Shape.cast(BRepBuilderAPI_Transform(w, t, True).Shape())


def load_native(path):
    vals = cq.importers.importStep(path).vals()
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)


def part_src(state, key):
    """(step path, transform) for state in bc_after, bc_before, s18_after, s18_before (18g2/18g frame only)."""
    if state == 'bc_after':
        return PC + 'step_after/%s_native.step' % key, trsf_from(TA[key]['world'], *DXZ['bc'])
    if state == 's18_after':
        return PC + 'step_after_s18/%s_native.step' % key, trsf_from(TS[key]['world'], *DXZ['s18'])
    if state == 'bc_before':
        kb = {'tray': 'tray_copy', 'caster_bridge': 'caster_bridge_bc', 'upper_bridge': 'upper_bridge_bc'}.get(key, key)
        if kb in TB:
            return PC + 'step/%s_native.step' % kb, trsf_from(TB[kb]['world'], *DXZ['bc'])
        return part_src('bc_after', key)          # servos / horn: not exported before; unchanged components
    if state == 's18_before':
        if key == 'frame18':
            fn = S18 + ('frame18g2_native.step' if os.path.exists(S18 + 'frame18g2_native.step') else 'frame18g_native.step')
            return fn, shift(225.6, 0.0, 0.0)     # x_native = xr - 225.6, z native = robot z
        return part_src('bc_before', key) if key not in ('servo_lift', 'servo_grip', 'horn_shoulder') else part_src('s18_after', key)
    raise KeyError(state)


_NATIVE = {}


def load_part(state, key):
    path, t = part_src(state, key)
    if path not in _NATIVE:
        _NATIVE[path] = load_native(path)
    return apply(_NATIVE[path], t)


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


def crop(state, key, name, b):
    """frame part cropped to robot box b = (x0, x1, y0, y1, z0, z1); cached."""
    path, t = part_src(state, key)
    fn = OUT + 'crop_%s_%s_%s_m%d.brep' % (state, key, name, int(os.path.getmtime(path)))     # keyed on the export's mtime
    if os.path.exists(fn):
        return read_brep(fn)
    if path not in _NATIVE:
        _NATIVE[path] = load_native(path)
    c = BRepAlgoAPI_Common(_NATIVE[path].wrapped, native_box(t, b))
    c.Build()
    s = apply(cq.Shape.cast(c.Shape()), t)
    save_brep(s, fn)
    return s


def dist(a, b):
    try:
        d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
        d.Perform()
        return d.Value()
    except Exception:
        return float('nan')


def dist_pts(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    out = []
    for i in range(1, d.NbSolution() + 1):
        p, q = d.PointOnShape1(i), d.PointOnShape2(i)
        out.append(((p.X(), p.Y(), p.Z()), (q.X(), q.Y(), q.Z())))
    return d.Value(), out


def common(a, b):
    c = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    c.Build()
    return cq.Shape.cast(c.Shape())


def overlap(a, b):
    """(volume, bbox of the common part) - bbox prefilter."""
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
        return 0.0, None
    try:
        r = common(a, b)
        v = r.Volume()
        return v, (r.BoundingBox() if v > 1e-6 else None)
    except Exception as ex:
        return float('nan'), str(ex)[:60]


def hw_items(robot):
    H = HWA if robot == 'bc' else HWS
    dx, dz = DXZ[robot]
    out = []
    for h in H['hw']:
        s = load_native(HWD + h['step'])
        t = trsf_from(h['world'], dx, dz)
        out.append(dict(h, shape=apply(s, t), t=t))
    return out


def rot_x(angle_deg, y, z):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0, y, z), gp_Dir(1, 0, 0)), math.radians(angle_deg))
    return t


def rot_z(angle_deg, x, y):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(x, y, 0), gp_Dir(0, 0, 1)), math.radians(angle_deg))
    return t


def pose_trsf(grp, theta, phi, jaw_y=141.8, th0=None, phi0=0.0):
    """same kinematics as pc_check.pose_items(): arm about P1, link about P2, head translates, jaws turn (L opposite)."""
    th0 = TH0 if th0 is None else th0
    dth = theta - th0
    dy = L * (math.cos(math.radians(theta)) - math.cos(math.radians(th0)))
    dz = L * (math.sin(math.radians(theta)) - math.sin(math.radians(th0)))
    dph = phi - phi0
    if grp == 'arm':
        return rot_x(dth, *P1)
    if grp == 'link':
        return rot_x(dth, *P2)
    if grp in ('head', 'jawL', 'jawR'):
        t = shift(0, dy, dz)
        if grp == 'jawR':
            r = rot_z(dph, 10.0, jaw_y + dy)
            r.Multiply(t)
            return r
        if grp == 'jawL':
            r = rot_z(-dph, -10.0, jaw_y + dy)
            r.Multiply(t)
            return r
        return t
    return gp_Trsf()


def bbs(b):
    return 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax) if b is not None and not isinstance(b, str) else str(b)
