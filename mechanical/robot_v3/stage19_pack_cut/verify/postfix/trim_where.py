import json
import cadquery as cq
exec(open('trim_test.py').read().split("T = json.load")[0])
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T0 = json.load(open(PC + 'pc_transforms.json'))
T = json.load(open(PC + 'pc_after_transforms.json'))
old = box_clip(load(PC + 'step/tray_copy_native.step', T0['tray_copy']['world'], 225.6))
new = box_clip(load(PC + 'step_after/tray_native.step', T['tray']['world'], 225.6))
servo = box_clip(load(PC + 'step_after/servo_lift_native.step', T['servo_lift']['world'], 225.6))
for xmin in (18.65, 18.70, 18.75, 18.80):
    pts = [(xmin, 68.25 + (xmin - 18.65)), (21.3, 70.9), (21.3, 85.6), (xmin, 85.6)]
    tl = cq.Workplane('XZ', origin=(0, 70.5, 0)).polyline(pts).close().extrude(1.0).val()
    io = old.intersect(tl)
    bb = io.BoundingBox() if io.Volume() > 1e-6 else None
    tr = new.cut(tl)
    print('xmin %.2f: removes old %.3f mm3 %s | new %.2f mm3 | servo overlap after %.4f' % (
        xmin, io.Volume(), ('at x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)) if bb else '',
        new.intersect(tl).Volume(), tr.intersect(servo).Volume()))
