"""Probe the MG90S servo_lift model (after, bc and s18) around the output spline on the P1 axis (y 64, z 77), and the
arm R socket. Robot coordinates (mm). Read-only on pc/; outputs stay in verify/F4-kit-horn-engagement/."""
import json, math, sys
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Cone

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
SUF = '' if ROBOT == 'bc' else '_s18'
DX, DZ = (225.6, 0.0) if ROBOT == 'bc' else (676.8, 4.5)
T = json.load(open(D + 'pc_after_transforms%s.json' % SUF))
Y0, Z0 = 64.0, 77.0


def trsf_from(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + DZ)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load(key):
    vals = cq.importers.importStep(D + 'step_after%s/%s_native.step' % (SUF, key)).vals()
    t = trsf_from(T[key]['world'])
    return [apply(v, t) for v in vals]


print('robot', ROBOT, 'servo_lift world', [round(v, 4) for v in T['servo_lift']['world']])
print('robot', ROBOT, 'arm_R world', [round(v, 4) for v in T['arm_R']['world']])
servo = load('servo_lift')
print('servo solids:', len(servo))
near = []
for i, s in enumerate(servo):
    for so in s.Solids():
        b = so.BoundingBox()
        tag = ''
        if b.ymin < Y0 + 3 and b.ymax > Y0 - 3 and b.zmin < Z0 + 3 and b.zmax > Z0 - 3 and b.xmax > 15:
            tag = '  <-- near P1 axis'
            near.append(so)
        print('  solid %d vol %9.3f bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f%s' % (i, so.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, tag))

# faces of the near-axis solids that are cylinders/planes with axis along x, near the P1 axis
print('--- faces near the P1 axis (x > 15), cylinders about x and planes normal to x')
for k, so in enumerate(near):
    rows = []
    for f in so.Faces():
        fb = f.BoundingBox()
        if fb.xmax < 15:
            continue
        a = BRepAdaptor_Surface(f.wrapped)
        t = a.GetType()
        if t == GeomAbs_Cylinder:
            c = a.Cylinder()
            ax = c.Axis()
            d = ax.Direction()
            l = ax.Location()
            rows.append('cyl r %.3f axis dir (%.2f,%.2f,%.2f) loc y %.3f z %.3f | x %.3f..%.3f' % (c.Radius(), d.X(), d.Y(), d.Z(), l.Y(), l.Z(), fb.xmin, fb.xmax))
        elif t == GeomAbs_Plane:
            n = a.Plane().Axis().Direction()
            if abs(n.X()) > 0.99:
                rows.append('plane x=%.3f  y %.2f..%.2f z %.2f..%.2f' % (fb.xmin, fb.ymin, fb.ymax, fb.zmin, fb.zmax))
        elif t == GeomAbs_Cone:
            rows.append('cone x %.3f..%.3f y %.2f..%.2f z %.2f..%.2f' % (fb.xmin, fb.xmax, fb.ymin, fb.ymax, fb.zmin, fb.zmax))
        else:
            rows.append('type %d x %.3f..%.3f y %.2f..%.2f z %.2f..%.2f' % (int(t), fb.xmin, fb.xmax, fb.ymin, fb.ymax, fb.zmin, fb.zmax))
    print('  near solid %d: %d faces with x > 15' % (k, len(rows)))
    from collections import Counter
    for r, n in sorted(Counter(rows).items()):
        print('     %s  x%d' % (r, n))

# radial profile: for slabs at several x, intersect each near solid with a thin slab around the axis and report the
# area and the radial extent of what is there (min r, max r from the axis) using the slab's vertices.
print('--- slabs (0.05 mm thick, 16x16 around the axis): area of servo material, min/max radius from the axis')
cut_box = cq.Solid.makeBox(16, 16, 16, cq.Vector(14, Y0 - 8, Z0 - 8))
near_c = cq.Compound.makeCompound(near).intersect(cut_box)
for x in (26.15, 26.1, 26.0, 25.8, 25.5, 25.0, 24.5, 24.0, 23.5, 23.0, 22.5, 22.0, 21.5, 21.0, 20.5, 20.0, 19.0, 18.0):
    slab = cq.Solid.makeBox(0.05, 16, 16, cq.Vector(x - 0.025, Y0 - 8, Z0 - 8))
    sec = near_c.intersect(slab)
    try:
        v = sec.Volume()
    except Exception:
        v = 0.0
    if v < 1e-6:
        print('  x %6.2f: nothing' % x)
        continue
    rs = []
    for vtx in sec.Vertices():
        p = vtx.toTuple()
        rs.append(math.hypot(p[1] - Y0, p[2] - Z0))
    # inner radius probe: material inside r?
    inner = None
    for r in [i * 0.05 for i in range(1, 60)]:
        cyl = cq.Solid.makeCylinder(r, 0.05, cq.Vector(x - 0.025, Y0, Z0), cq.Vector(1, 0, 0))
        try:
            vv = near_c.intersect(cyl).Volume()
        except Exception:
            vv = 0
        if vv > 1e-5:
            inner = r
            break
    print('  x %6.2f: area %7.3f mm2  r_vertices %.3f..%.3f  first material at r <= %s' % (x, v / 0.05, min(rs) if rs else -1, max(rs) if rs else -1, ('%.2f' % inner) if inner else 'none'))
