"""F4 reference: the kit horn model (horn_shoulder) on the gripper servo (servo_grip): how thick is the kit horn's web
over the spline end, i.e. how deep would the same kit M2.5x4 go into the spline with the horn it is made for?"""
import json, math
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
DX, DZ = 225.6, 0.0
T = json.load(open(D + 'pc_after_transforms.json'))


def trsf_from(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + DZ)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def vol(s):
    try:
        return s.Volume()
    except Exception:
        return 0.0


def load(key):
    v = cq.importers.importStep(D + 'step_after/%s_native.step' % key).vals()
    s = v[0] if len(v) == 1 else cq.Compound.makeCompound(v)
    return apply(s, trsf_from(T[key]['world']))


sg = load('servo_grip')
hz = load('horn_shoulder')
print('servo_grip world', [round(v, 4) for v in T['servo_grip']['world']])
print('horn world', [round(v, 4) for v in T['horn_shoulder']['world']])
# spline axis from the r 2.45 / 1.035 cylinders of the servo shaft
ax = None
for f in sg.Faces():
    a = BRepAdaptor_Surface(f.wrapped)
    if a.GetType() == GeomAbs_Cylinder and abs(a.Cylinder().Radius() - 2.45) < 0.01:
        c = a.Cylinder().Axis()
        ax = (c.Location().X(), c.Location().Y(), c.Direction().X(), c.Direction().Y(), c.Direction().Z())
        break
print('servo_grip spline axis (x, y, dir):', [round(v, 4) for v in ax])
X0, Y0 = ax[0], ax[1]
zs_sg = sorted(set(round(f.BoundingBox().zmin, 3) for f in sg.Faces() if BRepAdaptor_Surface(f.wrapped).GetType() == GeomAbs_Plane
                   and f.BoundingBox().zlen < 1e-3 and math.hypot((f.BoundingBox().xmin + f.BoundingBox().xmax) / 2 - X0, (f.BoundingBox().ymin + f.BoundingBox().ymax) / 2 - Y0) < 3))
print('servo_grip planes normal to z near the axis: z =', zs_sg)
hb = hz.BoundingBox()
print('horn bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f vol %.2f' % (hb.xmin, hb.xmax, hb.ymin, hb.ymax, hb.zmin, hb.zmax, hz.Volume()))
cyl = []
for f in hz.Faces():
    a = BRepAdaptor_Surface(f.wrapped)
    fb = f.BoundingBox()
    if a.GetType() == GeomAbs_Cylinder:
        c = a.Cylinder()
        l = c.Axis().Location()
        if math.hypot(l.X() - X0, l.Y() - Y0) < 0.2:
            cyl.append((round(c.Radius(), 3), round(fb.zmin, 3), round(fb.zmax, 3)))
    elif a.GetType() == GeomAbs_Plane and fb.zlen < 1e-3 and math.hypot((fb.xmin + fb.xmax) / 2 - X0, (fb.ymin + fb.ymax) / 2 - Y0) < 3:
        cyl.append(('plane', round(fb.zmin, 3), round(fb.zmin, 3)))
from collections import Counter
for k, n in sorted(Counter(cyl).items(), key=lambda kv: (str(kv[0][0]), kv[0][1])):
    print('   horn face on the axis: %s z %.3f..%.3f x%d' % (k[0], k[1], k[2], n))


def first_r(part, z):
    for k in range(1, 80):
        r = 0.1 * k
        s = cq.Solid.makeCylinder(r, 0.04, cq.Vector(X0, Y0, z - 0.02), cq.Vector(0, 0, 1))
        if vol(part.intersect(s)) > 1e-5:
            return r
    return None


print('horn radial profile (first material radius from the axis):')
z = hb.zmin + 0.05
while z < hb.zmax:
    r = first_r(hz, z)
    print('   z %.2f: %s' % (z, ('r <= %.1f' % r) if r else 'none'))
    z += 0.25
d = BRepExtrema_DistShapeShape(hz.wrapped, sg.wrapped)
d.Perform()
print('horn to servo_grip distance %.3f; overlap %.3f mm3' % (d.Value(), vol(hz.intersect(sg))))
# spline tip of the gripper servo
spl = sg.intersect(cq.Solid.makeCylinder(2.6, 6, cq.Vector(X0, Y0, hb.zmin - 1), cq.Vector(0, 0, 1)))
sb = spl.BoundingBox()
print('servo_grip shaft material r<2.6 in z %.3f..%.3f: z %.3f..%.3f' % (hb.zmin - 1, hb.zmin + 5, sb.zmin, sb.zmax))
