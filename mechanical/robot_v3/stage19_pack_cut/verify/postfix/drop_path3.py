"""Stage 19e re-check of the lift servo's way in, boolean-free, for one robot (argv[1] = bc | s18; default bc).
Like drop_path2.py, on the after-19e exports:
  1. point grid in the trimmed strip x 18.7..21.3, y 69.5..70.5, z 68..86 (0.1 mm): frame material left, split into
     above / below the cut's chamfer line z = 68.25 + (x - 18.7) (the 19e cut only removes material above it);
  2. the servo boss's max y at x 19.0;
  3. min distance (BRepExtrema) servo vs frame along the drop at x -2.7 (Stage 10 rev 4 order), dz 0..20 mm;
  4. min distance along the slide into place at the seat height: x -2.7 -> 0, dz 0 and 0.5.
Robot coordinates, mm. Prints only; read-only on every input."""
import json
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Vec, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
SUF, FRAME, DX, DZ = ('', 'tray', 225.6, 0.0) if ROBOT == 'bc' else ('_s18', 'frame18', 676.8, 4.5)


def load(path, m):
    vals = cq.importers.importStep(path).vals()
    s = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + DZ)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


def moved(shape, dx, dz):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, 0, dz))
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def mindist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    p1, p2 = d.PointOnShape1(1), d.PointOnShape2(1)
    return d.Value(), (p1.X(), p1.Y(), p1.Z()), (p2.X(), p2.Y(), p2.Z())


T = json.load(open(PC + 'pc_after_transforms%s.json' % SUF))
print('robot %s: frame %s (%s), servo %s' % (ROBOT, FRAME, T[FRAME]['component'], T['servo_lift']['path']), flush=True)
frame = load(PC + 'step_after%s/%s_native.step' % (SUF, FRAME), T[FRAME]['world'])
solid = frame.Solids()[0] if frame.Solids() else frame
print('frame volume %.1f mm3, %d solid(s)' % (frame.Volume(), len(frame.Solids())), flush=True)
servo = load(PC + 'step_after%s/servo_lift_native.step' % SUF, T['servo_lift']['world'])

# 1. strip grid
cls = BRepClass3d_SolidClassifier(solid.wrapped)
above, below, pts = 0, 0, []
for i in range(27):
    x = 18.7 + 0.1 * i
    for j in range(11):
        y = 69.5 + 0.1 * j
        for k in range(181):
            z = 68.0 + 0.1 * k
            cls.Perform(gp_Pnt(x, y, z), 1e-6)
            if cls.State() == TopAbs_IN:
                if z > 68.25 + (x - 18.7) + 1e-9:
                    above += 1
                    pts.append((x, y, z))
                else:
                    below += 1
print('1. strip grid: %d points inside above the chamfer line (removed by 19e: should be ~0, only y = 70.5 face points), %d below it'
      % (above, below), flush=True)
if pts:
    xs, ys, zs = zip(*pts)
    print('   above-line points: x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    print('   above-line points with y < 70.45: %d' % sum(1 for p in pts if p[1] < 70.45))

# 2. servo boss max y at x 19.0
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
print('2. servo boss at x 19.0: max y %.2f' % (ymax if ymax is not None else -1), flush=True)

# 3. drop at x -2.7
worst = None
for dz in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 14.0, 16.0, 20.0):
    v, p1, p2 = mindist(moved(servo, -2.7, dz), frame)
    worst = v if worst is None or v < worst else worst
    print('3. drop dz %5.1f: min dist %.3f at servo (%.2f, %.2f, %.2f) frame (%.2f, %.2f, %.2f)' % ((dz, v) + p1 + p2), flush=True)
print('3. drop: smallest %.3f mm' % worst, flush=True)

# 4. slide into place
for dz in (0.0, 0.5):
    for i in range(10):
        dx = -2.7 + 0.3 * i
        v, p1, p2 = mindist(moved(servo, dx, dz), frame)
        print('4. slide dz %.1f dx %5.2f: min dist %.3f at servo (%.2f, %.2f, %.2f) frame (%.2f, %.2f, %.2f)' % ((dz, dx, v) + p1 + p2), flush=True)
v, p1, p2 = mindist(servo, frame)
print('4. seated (dx 0, dz 0): min dist %.3f at servo (%.2f, %.2f, %.2f) frame (%.2f, %.2f, %.2f)' % ((v,) + p1 + p2), flush=True)
print('done', flush=True)
