"""F5 extra: radial head clearance in the counterbore, old Stage 13 M3x8 jaw R stub vs the before parts, and the proud-head
fix variants checked against the jaws (jaw swing) in robot coordinates (bc)."""
import json
import math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
DX, DZ = 225.6, 0.0


def trsf_from(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + DZ)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load(path, m):
    return apply(cq.importers.importStep(path).val(), trsf_from(m))


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def vol(s):
    try:
        return s.Volume()
    except Exception:
        return 0.0


T = json.load(open(PC + 'pc_after_transforms.json'))
T0 = json.load(open(PC + 'pc_transforms.json'))
HWJ = json.load(open(PC + 'pc_hw.json'))
hw = {h['label']: h for h in HWJ['hw']}
head = load(PC + 'step_after/head_native.step', T['head']['world'])
head0 = load(PC + 'step/head_native.step', T0['head']['world'])
jawR0 = load(PC + 'step/jaw_R_native.step', T0['jaw_R']['world'])
jawL0 = load(PC + 'step/jaw_L_native.step', T0['jaw_L']['world'])
jawR = load(PC + 'step_after/jaw_R_native.step', T['jaw_R']['world'])
jawL = load(PC + 'step_after/jaw_L_native.step', T['jaw_L']['world'])

s10 = cq.importers.importStep(HWD + 'Screw_ISO7380_M3x10_button.step').val()
s8 = cq.importers.importStep(HWD + 'Screw_ISO7380_M3x8_button.step').val()
print('M3x8 native bbox z %.3f..%.3f' % (s8.BoundingBox().zmin, s8.BoundingBox().zmax))
for x0, jaw, jaw0, nm in ((-10.0, jawL, jawL0, 'L'), (10.0, jawR, jawR0, 'R')):
    t = trsf_from(hw['7380 M3x10 button @(%.1f,141.8,84.8)' % x0]['world'])
    cx, cy = gp_Pnt(0, 0, 0).Transformed(t).X(), gp_Pnt(0, 0, 0).Transformed(t).Y()
    # head cylinder part (native z 0..0.35, d5.7) vs the counterbore wall region only (z 83.1..84.7, outside r 2.9)
    hcyl = apply(s10.intersect(cq.Solid.makeBox(20, 20, 0.35, cq.Vector(-10, -10, 0.0))), t)
    wall = head.intersect(cq.Solid.makeCylinder(5, 1.6, cq.Vector(cx, cy, 83.1), cq.Vector(0, 0, 1)).cut(
        cq.Solid.makeCylinder(2.9, 1.8, cq.Vector(cx, cy, 83.0), cq.Vector(0, 0, 1))))
    print('stub %s: head d5.7 band vs counterbore wall: radial gap %.3f mm' % (nm, dist(hcyl, wall)))
    # old Stage 13 M3x8 jaw R stub at the same seat (and, for jaw L, the screw seat of the old M3x40)
    o8 = apply(s8, t)
    sh8 = apply(s8.intersect(cq.Solid.makeBox(20, 20, 9, cq.Vector(-10, -10, -9))), t)
    print('   old M3x8 at the same seat: tip z %.3f; shank x head(before) %.4f mm3 (min dist %.3f); x jaw %s before %.4f (dist %.3f)' % (
        o8.BoundingBox().zmax, vol(sh8.intersect(head0)), dist(sh8, head0), nm, vol(o8.intersect(jaw0)), dist(o8, jaw0)))
    # proud-head fix variants: counterbore depth c (0 = no counterbore); head would sit lower by (1.8 - c)
    for c in (0.0, 0.6, 0.75, 0.9):
        drop = 1.8 - c
        moved = apply(s10, t).translate(cq.Vector(0, 0, -drop))
        zb = moved.BoundingBox().zmin
        dmin = 1e9
        for phi in (-20, -10, 0, 8, 15):
            a = gp_Trsf()
            a.SetRotation(gp_Ax1(gp_Pnt(cx, cy, 0), gp_Dir(0, 0, 1)), math.radians(phi if nm == 'R' else -phi))
            dmin = min(dmin, dist(moved, apply(jaw, a)))
        print('   fix counterbore depth %.2f: seat z %.3f, thread %.3f mm, head bottom z %.3f (proud %.3f below 83.044); screw vs %s over jaw -20..+15 deg: min %.3f mm' % (
            c, 83.044 + c, 86.790 - (83.044 + c), zb, 83.044 - zb, nm, dmin))
print('done')
