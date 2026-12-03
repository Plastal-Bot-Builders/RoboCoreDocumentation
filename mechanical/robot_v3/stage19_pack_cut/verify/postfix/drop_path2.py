"""Boolean-free re-check of the lift servo insertion: min distance (BRepExtrema) servo vs the frame's post region along the
drop at x -2.7, plus a point-grid estimate of the extension material inside y 69.5..70.5 (classifier, no booleans)."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Vec, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN
exec(open('trim_test.py').read().split("T = json.load")[0])
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T = json.load(open(PC + 'pc_after_transforms.json'))
frame_full = load(PC + 'step_after/tray_native.step', T['tray']['world'], 225.6)
solid = frame_full.Solids()[0] if frame_full.Solids() else frame_full
servo = load(PC + 'step_after/servo_lift_native.step', T['servo_lift']['world'], 225.6)
# 1. point grid in the strip x 18.7..21.3, y 69.5..70.5, z 68..86 (0.1 mm): how much frame material is there
cls = BRepClass3d_SolidClassifier(solid.wrapped)
n_in, pts_in = 0, []
for i in range(27):
    x = 18.7 + 0.1 * i
    for j in range(11):
        y = 69.5 + 0.1 * j
        for k in range(181):
            z = 68.0 + 0.1 * k
            cls.Perform(gp_Pnt(x, y, z), 1e-6)
            if cls.State() == TopAbs_IN:
                n_in += 1
                pts_in.append((x, y, z))
print('strip grid: %d points inside the frame (each 0.001 mm3)' % n_in)
if pts_in:
    xs, ys, zs = zip(*pts_in)
    print('   inside x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
# 2. servo boss extent near the post (classifier on servo solids)
ss = servo.Solids()
def in_servo(p):
    for s in ss:
        c = BRepClass3d_SolidClassifier(s.wrapped)
        c.Perform(gp_Pnt(*p), 1e-6)
        if c.State() == TopAbs_IN:
            return True
    return False
ymax = None
for k in range(-30, 31):
    z = 77.0 + 0.1 * k
    for j in range(80):
        y = 71.0 - 0.05 * j
        if in_servo((19.0, y, z)):
            ymax = y if ymax is None or y > ymax else ymax
            break
print('servo boss at x 19.0: max y %.2f' % (ymax if ymax is not None else -1))
# 3. min distance along the drop (x -2.7): servo vs a frame crop around the posts (no booleans)
crop = frame_full  # distance on the full frame is fine for a few positions
for dz in (0.0, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(-2.7, 0, dz))
    sv = cq.Shape.cast(BRepBuilderAPI_Transform(servo.wrapped, t, True).Shape())
    d = BRepExtrema_DistShapeShape(sv.wrapped, crop.wrapped); d.Perform()
    p1, p2 = d.PointOnShape1(1), d.PointOnShape2(1)
    print('dz %5.1f: min dist %.3f at servo (%.2f, %.2f, %.2f) frame (%.2f, %.2f, %.2f)' % (dz, d.Value(), p1.X(), p1.Y(), p1.Z(), p2.X(), p2.Y(), p2.Z()), flush=True)
