import json
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
exec(open('trim_test.py').read().split("T = json.load")[0])
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T0 = json.load(open(PC + 'pc_transforms.json'))
T = json.load(open(PC + 'pc_after_transforms.json'))
T18 = json.load(open(PC + 'pc_after_transforms_s18.json'))
old = box_clip(load(PC + 'step/tray_copy_native.step', T0['tray_copy']['world'], 225.6))
new = box_clip(load(PC + 'step_after/tray_native.step', T['tray']['world'], 225.6))
f18 = box_clip(load(PC + 'step_after_s18/frame18_native.step', T18['frame18']['world'], 676.8, 4.5))
servo = box_clip(load(PC + 'step_after/servo_lift_native.step', T['servo_lift']['world'], 225.6))
for r in (6.5, 6.6, 6.75):
    for rot in (0.0, 17.0):
        cyl = cq.Solid.makeCylinder(r, 2.7, cq.Vector(18.6, 64.0, 77.0), cq.Vector(1, 0, 0))
        if rot:
            cyl = cyl.rotate(cq.Vector(0, 64, 77), cq.Vector(1, 64, 77), rot)
        o_rm = old.intersect(cyl).Volume()
        n_rm = new.intersect(cyl).Volume()
        f_rm = f18.intersect(cyl).Volume()
        tr = new.cut(cyl)
        ov = tr.intersect(servo).Volume()
        d = BRepExtrema_DistShapeShape(tr.wrapped, servo.wrapped); d.Perform()
        print('r %.2f rot %4.1f: removes old %.4f | tray now %.2f | frame18 now %.2f mm3 | servo overlap after %.4f, gap %.3f' % (r, rot, o_rm, n_rm, f_rm, ov, d.Value()))
