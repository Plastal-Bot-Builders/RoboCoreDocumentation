"""F7 verify: closest points between arm_R and the frame (bc tray / s18 frame18), after and before Stage 19.
Robot coordinates mm. Usage: uv run ... python -u -I f7_closest.py [case ...]
cases: bc_after bc_before s18_after s18_before
"""
import json
import math
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Torus, GeomAbs_BSplineSurface
from OCP.TopoDS import TopoDS
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
S18 = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s18/step/'
OUT = PC + 'verify/F7-armR-tray-gap/'


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load(path):
    vals = cq.importers.importStep(path).vals()
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)


def shift(dx, dy=0.0, dz=0.0):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, dy, dz))
    return t


def face_desc(f):
    s = BRepAdaptor_Surface(f)
    ty = s.GetType()
    bb = Bnd_Box()
    BRepBndLib.Add_s(f, bb)
    x0, y0, z0, x1, y1, z1 = bb.Get()
    g = GProp_GProps()
    BRepGProp.SurfaceProperties_s(f, g)
    area = g.Mass()
    bbs = 'bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f area %.2f' % (x0, x1, y0, y1, z0, z1, area)
    if ty == GeomAbs_Plane:
        p = s.Plane()
        n = p.Axis().Direction()
        o = p.Location()
        return 'PLANE n(%.3f,%.3f,%.3f) through (%.3f,%.3f,%.3f) %s' % (n.X(), n.Y(), n.Z(), o.X(), o.Y(), o.Z(), bbs)
    if ty == GeomAbs_Cylinder:
        c = s.Cylinder()
        a = c.Axis()
        d, o = a.Direction(), a.Location()
        return 'CYL r %.3f (d %.3f) axis (%.3f,%.3f,%.3f) through (%.3f,%.3f,%.3f) %s' % (c.Radius(), 2 * c.Radius(), d.X(), d.Y(), d.Z(), o.X(), o.Y(), o.Z(), bbs)
    if ty == GeomAbs_Cone:
        c = s.Cone()
        a = c.Axis()
        d, o = a.Direction(), a.Location()
        return 'CONE r0 %.3f half-angle %.2f deg axis (%.3f,%.3f,%.3f) through (%.3f,%.3f,%.3f) %s' % (c.RefRadius(), math.degrees(c.SemiAngle()), d.X(), d.Y(), d.Z(), o.X(), o.Y(), o.Z(), bbs)
    if ty == GeomAbs_Torus:
        c = s.Torus()
        return 'TORUS R %.3f r %.3f %s' % (c.MajorRadius(), c.MinorRadius(), bbs)
    return 'surface type %s %s' % (ty, bbs)


def edge_desc(e):
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    from OCP.GeomAbs import GeomAbs_Line, GeomAbs_Circle
    c = BRepAdaptor_Curve(e)
    ty = c.GetType()
    p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
    s = 'from (%.3f,%.3f,%.3f) to (%.3f,%.3f,%.3f)' % (p0.X(), p0.Y(), p0.Z(), p1.X(), p1.Y(), p1.Z())
    if ty == GeomAbs_Line:
        return 'LINE ' + s
    if ty == GeomAbs_Circle:
        ci = c.Circle()
        o, d = ci.Location(), ci.Axis().Direction()
        return 'CIRCLE r %.3f centre (%.3f,%.3f,%.3f) axis (%.3f,%.3f,%.3f) %s' % (ci.Radius(), o.X(), o.Y(), o.Z(), d.X(), d.Y(), d.Z(), s)
    return 'curve type %s %s' % (ty, s)


def support_desc(d, i, first):
    ty = d.SupportTypeShape1(i) if first else d.SupportTypeShape2(i)
    sh = d.SupportOnShape1(i) if first else d.SupportOnShape2(i)
    name = {0: 'VERTEX', 1: 'EDGE', 2: 'FACE'}.get(int(ty), str(ty))
    if int(ty) == 2:
        return 'FACE ' + face_desc(TopoDS.Face_s(sh))
    if int(ty) == 1:
        return 'EDGE ' + edge_desc(TopoDS.Edge_s(sh))
    return name


def crop(big, ref, m):
    b = ref.BoundingBox()
    bx = cq.Solid.makeBox(b.xlen + 2 * m, b.ylen + 2 * m, b.zlen + 2 * m, cq.Vector(b.xmin - m, b.ymin - m, b.zmin - m))
    return big.intersect(bx)


def report(tag, arm, frame, margin=3.0, nmax=12):
    fc = crop(frame, arm, margin)
    d = BRepExtrema_DistShapeShape(arm.wrapped, fc.wrapped)
    d.Perform()
    print('== %s: min distance arm_R x frame = %.4f mm, %d solution(s)' % (tag, d.Value(), d.NbSolution()), flush=True)
    seen = set()
    for i in range(1, d.NbSolution() + 1):
        pa, pb = d.PointOnShape1(i), d.PointOnShape2(i)
        key = (round(pa.X(), 2), round(pa.Y(), 2), round(pa.Z(), 2))
        if key in seen:
            continue
        seen.add(key)
        if len(seen) > nmax:
            print('   ... more', flush=True)
            break
        print('  #%d arm pt (%.3f, %.3f, %.3f) r_P1 %.3f | frame pt (%.3f, %.3f, %.3f) r_P1 %.3f' % (
            i, pa.X(), pa.Y(), pa.Z(), math.hypot(pa.Y() - 64.0, pa.Z() - 77.0), pb.X(), pb.Y(), pb.Z(), math.hypot(pb.Y() - 64.0, pb.Z() - 77.0)), flush=True)
        print('     arm  : ' + support_desc(d, i, True), flush=True)
        print('     frame: ' + support_desc(d, i, False), flush=True)
    return d.Value(), fc


if __name__ == '__main__':
    CASES = sys.argv[1:] or ['bc_after', 'bc_before', 's18_after', 's18_before']
    TA = json.load(open(PC + 'pc_after_transforms.json'))
    TB = json.load(open(PC + 'pc_transforms.json'))
    TS = json.load(open(PC + 'pc_after_transforms_s18.json'))
    arm_after = apply(load(PC + 'step_after/arm_R_native.step'), trsf_from(TA['arm_R']['world'], 225.6, 0.0))
    arm_before = apply(load(PC + 'step/arm_R_native.step'), trsf_from(TB['arm_R']['world'], 225.6, 0.0))
    for nm, a in (('arm_R after', arm_after), ('arm_R before', arm_before)):
        b = a.BoundingBox()
        print('%s vol %.2f bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (nm, a.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)
    # s18 arm (after) should be the same in robot coordinates
    arm_after_s18 = apply(load(PC + 'step_after_s18/arm_R_native.step'), trsf_from(TS['arm_R']['world'], 676.8, 4.5))
    b = arm_after_s18.BoundingBox()
    print('arm_R after (s18 placement) bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)

    for case in CASES:
        if case == 'bc_after':
            fr = apply(load(PC + 'step_after/tray_native.step'), trsf_from(TA['tray']['world'], 225.6, 0.0))
            v, fc = report(case, arm_after, fr)
            cq.exporters.export(fc, OUT + 'crop_bc_after.step')
        elif case == 'bc_before':
            fr = apply(load(PC + 'step/tray_copy_native.step'), trsf_from(TB['tray_copy']['world'], 225.6, 0.0))
            v, fc = report(case, arm_before, fr)
            cq.exporters.export(fc, OUT + 'crop_bc_before.step')
            # cross: new arm vs old tray, old arm vs new tray (which change matters)
            report('bc: arm_R AFTER x tray BEFORE', arm_after, fc, margin=0.5)
        elif case == 's18_after':
            fr = apply(load(PC + 'step_after_s18/frame18_native.step'), trsf_from(TS['frame18']['world'], 676.8, 4.5))
            v, fc = report(case, arm_after_s18, fr)
            cq.exporters.export(fc, OUT + 'crop_s18_after.step')
        elif case == 's18_before':
            for fn in ('frame18g_native.step', 'frame18g2_native.step'):
                fr = apply(load(S18 + fn), shift(225.6))
                b = fr.BoundingBox()
                print('%s bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (fn, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)
                v, fc = report('s18_before ' + fn, arm_before, fr)
                cq.exporters.export(fc, OUT + 'crop_s18_before_%s' % fn)
    print('done', flush=True)
