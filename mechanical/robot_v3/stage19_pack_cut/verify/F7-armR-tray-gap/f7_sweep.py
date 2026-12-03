"""F7 verify, part 2: is anything else of arm_R near the frame (masked by the 0.20 journal)?
Splits arm_R into the P1 boss (r <= 4.6 about P1, x 22.4..27.99) and the rest; sweeps the lift -50..+40 deg about P1;
reports min distance boss x frame, rest x frame, arm x lift-servo posts (x 14..21.5), plus per-face list at the pose.
Usage: uv run ... python -u -I f7_sweep.py case   (bc_after | bc_before | s18_after | s18_before)
"""
import json
import math
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Vec, gp_Ax1, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS

sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/F7-armR-tray-gap')
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
S18 = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s18/step/'
P1 = (64.0, 77.0)


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load(path):
    vals = cq.importers.importStep(path).vals()
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)


def rot_x(a):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0, P1[0], P1[1]), gp_Dir(1, 0, 0)), math.radians(a))
    return t


def shift(dx):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, 0, 0))
    return t


def dsol(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    if d.NbSolution() == 0:
        return float('nan'), None, None
    return d.Value(), d.PointOnShape1(1), d.PointOnShape2(1)


def crop(big, ref, m):
    b = ref.BoundingBox()
    return big.intersect(cq.Solid.makeBox(b.xlen + 2 * m, b.ylen + 2 * m, b.zlen + 2 * m, cq.Vector(b.xmin - m, b.ymin - m, b.zmin - m)))


def faces(s):
    ex = TopExp_Explorer(s.wrapped, TopAbs_FACE)
    while ex.More():
        yield cq.Face(TopoDS.Face_s(ex.Current()))
        ex.Next()


case = sys.argv[1]
TA = json.load(open(PC + 'pc_after_transforms.json'))
TB = json.load(open(PC + 'pc_transforms.json'))
TS = json.load(open(PC + 'pc_after_transforms_s18.json'))
TH0 = json.load(open(PC + 'pc_hw.json'))['pose']['p1_deg']
if case == 'bc_after':
    arm = apply(load(PC + 'step_after/arm_R_native.step'), trsf_from(TA['arm_R']['world'], 225.6, 0.0))
    frame = apply(load(PC + 'step_after/tray_native.step'), trsf_from(TA['tray']['world'], 225.6, 0.0))
elif case == 'bc_before':
    arm = apply(load(PC + 'step/arm_R_native.step'), trsf_from(TB['arm_R']['world'], 225.6, 0.0))
    frame = apply(load(PC + 'step/tray_copy_native.step'), trsf_from(TB['tray_copy']['world'], 225.6, 0.0))
elif case == 's18_after':
    arm = apply(load(PC + 'step_after_s18/arm_R_native.step'), trsf_from(TS['arm_R']['world'], 676.8, 4.5))
    frame = apply(load(PC + 'step_after_s18/frame18_native.step'), trsf_from(TS['frame18']['world'], 676.8, 4.5))
elif case == 's18_before':
    arm = apply(load(PC + 'step/arm_R_native.step'), trsf_from(TB['arm_R']['world'], 225.6, 0.0))
    frame = apply(load(S18 + 'frame18g2_native.step'), shift(225.6))
print('case %s, pose TH0 %.4f deg' % (case, TH0), flush=True)

cyl = cq.Solid.makeCylinder(4.6, 27.99 - 22.4, cq.Vector(22.4, P1[0], P1[1]), cq.Vector(1, 0, 0))
boss = arm.intersect(cyl)
rest = arm.cut(cyl)
print('boss vol %.2f, rest vol %.2f, sum %.2f vs arm %.2f' % (boss.Volume(), rest.Volume(), boss.Volume() + rest.Volume(), arm.Volume()), flush=True)

# frame material of the lift-servo posts (x 14..21.5, both posts) - fixed, crop once
posts = frame.intersect(cq.Solid.makeBox(21.6 - 14.0, 80.0 - 38.0, 88.0 - 66.0, cq.Vector(14.0, 38.0, 66.0)))
pb = posts.BoundingBox()
print('posts crop vol %.2f bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (posts.Volume(), pb.xmin, pb.xmax, pb.ymin, pb.ymax, pb.zmin, pb.zmax), flush=True)

for th in (-50, -40, -30, -25, -20, -10, 0, 10, 20, TH0, 30, 40):
    t = rot_x(th - TH0)
    a, bo, re = apply(arm, t), apply(boss, t), apply(rest, t)
    fc = crop(frame, a, 1.5) if abs(th - TH0) < 1e-6 else None     # crop only for the per-face list
    db, pa, pb_ = dsol(bo, frame)                                     # full frame: no boolean crop (a crop failed at -10)
    dr, ra, rb = dsol(re, frame)
    dp, qa, qb = dsol(a, posts)
    print('lift %+7.2f: boss x frame %.4f | rest x frame %.4f at arm (%.2f,%.2f,%.2f) frame (%.2f,%.2f,%.2f) | arm x posts %.3f at arm (%.2f,%.2f,%.2f) post (%.2f,%.2f,%.2f)' % (
        th, db, dr, ra.X(), ra.Y(), ra.Z(), rb.X(), rb.Y(), rb.Z(), dp, qa.X(), qa.Y(), qa.Z(), qb.X(), qb.Y(), qb.Z()), flush=True)
    if abs(th - TH0) < 1e-6:
        from f7_closest import face_desc
        print('  per-face (arm faces within 1.0 mm of the frame at the pose):', flush=True)
        for f in faces(a):
            d, p, q = dsol(f, fc)
            if d < 1.0:
                print('   %.4f  arm %s' % (d, face_desc(f.wrapped)), flush=True)
                print('           frame pt (%.3f,%.3f,%.3f)' % (q.X(), q.Y(), q.Z()), flush=True)
        print('  per-face (frame faces within 1.0 mm of arm_R at the pose):', flush=True)
        for f in faces(fc):
            d, p, q = dsol(f, a)
            if d < 1.0:
                print('   %.4f  frame %s' % (d, face_desc(f.wrapped)), flush=True)
print('done', flush=True)
