"""Rear lift-servo post extension trim (y 69.5..70.5): how much it removes from the current tray / frame18 and from the
pre-Stage-19 tray (must be ~0 there), and the servo-boss overlap before / after the trim."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
S18 = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s18/step/'


def load(path, m, dx, dz=0.0):
    vals = cq.importers.importStep(path).vals()
    s = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


def tool():
    # XZ polygon of the extension, slightly oversize in x/z, extruded over y 69.5..70.5 (robot coordinates)
    pts = [(18.65, 68.25), (21.3, 70.9), (21.3, 85.6), (18.65, 85.6)]
    w = cq.Workplane('XZ', origin=(0, 70.5, 0)).polyline(pts).close().extrude(1.0)     # XZ normal is -y: 70.5 -> 69.5
    return w.val()


def box_clip(s):
    return s.intersect(cq.Solid.makeBox(20, 20, 25, cq.Vector(8, 62, 66)))


T = json.load(open(PC + 'pc_after_transforms.json'))
T18 = json.load(open(PC + 'pc_after_transforms_s18.json'))
T0 = json.load(open(PC + 'pc_transforms.json'))
tl = tool()
b = tl.BoundingBox()
print('tool bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f vol %.2f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, tl.Volume()))
servo = box_clip(load(PC + 'step_after/servo_lift_native.step', T['servo_lift']['world'], 225.6))
for label, path, m, dx, dz in (('tray now', PC + 'step_after/tray_native.step', T['tray']['world'], 225.6, 0.0),
                               ('frame18 now', PC + 'step_after_s18/frame18_native.step', T18['frame18']['world'], 676.8, 4.5),
                               ('tray before Stage 19', PC + 'step/tray_copy_native.step', T0['tray_copy']['world'], 225.6, 0.0)):
    fr = box_clip(load(path, m, dx, dz))
    rem = fr.intersect(tl).Volume()
    ov_before = fr.intersect(servo).Volume()
    trimmed = fr.cut(tl)
    ov_after = trimmed.intersect(servo).Volume()
    d = BRepExtrema_DistShapeShape(trimmed.wrapped, servo.wrapped); d.Perform()
    print('%-22s removes %.2f mm3 | frame x servo overlap %.3f -> %.3f mm3, gap after %.3f' % (label, rem, ov_before, ov_after, d.Value()))
