"""Lift servo insertion (Stage 10 rev 4: dropped in 2.7 mm left of its place, then slid right until the spline enters
the d9.4 hole). Overlap of the servo with the frame along the drop (x -2.7, z +dz) and along the slide (x -2.7..0, dz 0),
for the current frame (after 19d) and with a planned strip trim of the post extension (x 18.75..21.3, y 69.5..70.5)."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
exec(open('trim_test.py').read().split("T = json.load")[0])
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T = json.load(open(PC + 'pc_after_transforms.json'))
T0 = json.load(open(PC + 'pc_transforms.json'))


def clip(s):
    return s.intersect(cq.Solid.makeBox(50, 60, 45, cq.Vector(-15, 35, 60)))


frame = clip(load(PC + 'step_after/tray_native.step', T['tray']['world'], 225.6))
old = clip(load(PC + 'step/tray_copy_native.step', T0['tray_copy']['world'], 225.6))
servo = load(PC + 'step_after/servo_lift_native.step', T['servo_lift']['world'], 225.6)
pts = [(18.75, 68.2), (21.3, 70.75), (21.3, 85.6), (18.75, 85.6)]
strip = cq.Workplane('XZ', origin=(0, 70.5, 0)).polyline(pts).close().extrude(1.0).val()
trimmed = frame.cut(strip)
print('strip removes: now %.2f mm3, from the pre-Stage-19 frame %.3f mm3' % (frame.intersect(strip).Volume(), old.intersect(strip).Volume()), flush=True)


def moved(dx, dz):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, 0, dz))
    return cq.Shape.cast(BRepBuilderAPI_Transform(servo.wrapped, t, True).Shape())


for label, fr in (('before 19 (old posts)', old), ('now (19d)', frame), ('now + strip trim', trimmed)):
    worst = []
    for dz in [x * 0.5 for x in range(0, 41)]:
        v = fr.intersect(moved(-2.7, dz)).Volume()
        if v > 0.005:
            worst.append((dz, round(v, 3)))
    slide = []
    for dx in [-2.7 + 0.3 * k for k in range(10)]:
        v = fr.intersect(moved(dx, 0.0)).Volume()
        if v > 0.005:
            slide.append((round(dx, 2), round(v, 3)))
    print('%-22s drop (x -2.7) overlaps at dz: %s | slide overlaps: %s' % (label, worst[:12] if worst else 'none', slide if slide else 'none'), flush=True)
