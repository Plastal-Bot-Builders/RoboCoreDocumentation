"""F4: kit horn screw M2.5x4 in the lift servo spline. Robot coordinates mm. Usage: p3_engage.py bc|s18
(a) reproduce the check's shank x servo overlap, (b) split it into x slabs, (c) per-mm overlap of a d2.5 plain cylinder that
is fully inside the modelled internal thread (reference), (d) core clear?, (e) old M2x10 (pre Stage 19) vs the same thread,
(f) arm R radial structure on the P1 axis (after; before for bc), (g) axial gaps arm R <-> servo."""
import json, math, sys
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
SUF = '' if ROBOT == 'bc' else '_s18'
DX, DZ = (225.6, 0.0) if ROBOT == 'bc' else (676.8, 4.5)
T = json.load(open(D + 'pc_after_transforms%s.json' % SUF))
HWJ = json.load(open(D + 'pc_hw%s.json' % SUF))
Y0, Z0 = 64.0, 77.0


def trsf_from(m, dx=DX, dz=DZ):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def vol(s):
    try:
        return s.Volume()
    except Exception:
        return 0.0


def cyl_x(r, x0, x1):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, Y0, Z0), cq.Vector(1, 0, 0))


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


vals = cq.importers.importStep(D + 'step_after%s/servo_lift_native.step' % SUF).vals()
servo = apply(vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals), trsf_from(T['servo_lift']['world']))
win = cq.Solid.makeBox(20, 14, 14, cq.Vector(12, Y0 - 7, Z0 - 7))
sv = servo.intersect(win)          # servo material in a window around the spline
print('robot %s: servo material in window x 12..32, %.3f mm3' % (ROBOT, vol(sv)))

# the screw exactly as the check places it
h = next(h for h in HWJ['hw'] if h['label'].startswith('MG90S kit horn screw'))
scr = cq.importers.importStep(HWD + h['step']).val()
b = scr.BoundingBox()
shank_n = scr.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
t = trsf_from(h['world'])
shank = apply(shank_n, t)
sb = shank.BoundingBox()
print('screw %s: shank x %.3f..%.3f, y %.3f..%.3f, z %.3f..%.3f (axis y %.2f z %.2f)' % (h['step'], sb.xmin, sb.xmax, sb.ymin, sb.ymax, sb.zmin, sb.zmax, (sb.ymin + sb.ymax) / 2, (sb.zmin + sb.zmax) / 2))
ov = sv.intersect(shank)
print('(a) shank x servo overlap %.3f mm3 (check: 2.39); x %.3f..%.3f' % (vol(ov), ov.BoundingBox().xmin, ov.BoundingBox().xmax))
print('    finding\'s reading: /(pi 1.25^2) = %.2f mm "length"' % (vol(ov) / (math.pi * 1.25 ** 2)))
print('(b) overlap per 0.25 mm slab of x (mm3 per mm):')
x = 23.25
while x < 26.5:
    sl = cq.Solid.makeBox(0.25, 10, 10, cq.Vector(x, Y0 - 5, Z0 - 5))
    v = vol(ov.intersect(sl))
    print('    x %.2f..%.2f  %.3f mm3  (%.3f /mm)' % (x, x + 0.25, v, v / 0.25))
    x += 0.25
# (c) reference: a plain d2.5 cylinder 1 mm long, fully inside the thread, and a 2 mm one
for x0, x1 in ((24.0, 25.0), (23.5, 25.5), (21.0, 26.0)):
    v = vol(sv.intersect(cyl_x(1.25, x0, x1)))
    print('(c) d2.50 plain cylinder x %.1f..%.1f in the thread: %.3f mm3 = %.3f mm3 per mm' % (x0, x1, v, v / (x1 - x0)))
v = vol(sv.intersect(cyl_x(1.25, 23.6, 26.169)))
print('    d2.50 cylinder x 23.60..26.169 (full-diameter part of the shank inside the spline): %.3f mm3' % v)
# radial fill of the thread band: annulus between r_minor and 1.25 filled by internal-thread material
ring = math.pi * (1.25 ** 2 - 1.035 ** 2)
print('    annulus r 1.035..1.25 = %.3f mm2 -> fill %.0f %%' % (ring, 100 * vol(sv.intersect(cyl_x(1.25, 24.0, 25.0))) / ring))
# (d) core of the hole: is it open to the minor diameter, how deep?
for r in (0.95, 1.0, 1.02, 1.05, 1.1, 1.2, 1.26, 1.3):
    print('(d) r %.2f cylinder x 20.3..26.1 x servo: %.4f mm3' % (r, vol(sv.intersect(cyl_x(r, 20.3, 26.1)))))
for x0 in (26.0, 24.0, 22.0, 21.0, 20.4, 20.2, 20.0, 19.8, 19.6, 19.4):
    print('    r 0.90 slice x %.2f..%.2f: %.4f mm3' % (x0, x0 + 0.1, vol(sv.intersect(cyl_x(0.9, x0, x0 + 0.1)))))
# (e) pre Stage 19: M2x10 from the washer face x 32.8 to x 22.8 (s10_rev4.py), plain d2.0 shank
old = cq.importers.importStep(HWD + 'Screw_ISO7045_M2x10_pan.step').val()
ob = old.BoundingBox()
old_sh = old.intersect(cq.Solid.makeBox(20, 20, -ob.zmin + 1, cq.Vector(-10, -10, ob.zmin - 1)))
to = gp_Trsf()
to.SetValues(0, 0, 1, 32.8, 0, 1, 0, Y0, -1, 0, 0, Z0)     # native +z -> robot +x, seat at x 32.8
osh = apply(old_sh, to)
print('(e) old M2x10 shank x %.2f..%.2f: overlap with the servo %.4f mm3 (an M2 in the M2.5 hole: no thread)' % (osh.BoundingBox().xmin, osh.BoundingBox().xmax, vol(sv.intersect(osh))))


# (f) arm R on the P1 axis: radius of the first material from the axis at each x, after and (bc) before
def radial_profile(part, label, xs):
    print('(f) %s: first material radius from the P1 axis' % label)
    for xx in xs:
        r_in = None
        for k in range(1, 70):
            r = 0.1 * k
            ring_s = cq.Solid.makeCylinder(r, 0.04, cq.Vector(xx - 0.02, Y0, Z0), cq.Vector(1, 0, 0))
            if vol(part.intersect(ring_s)) > 1e-5:
                r_in = r
                break
        print('    x %6.2f: material from r <= %s' % (xx, ('%.1f' % r_in) if r_in else '> 6.9 (none)'))


def load_part(path, m, dx, dz):
    v = cq.importers.importStep(path).vals()
    s = v[0] if len(v) == 1 else cq.Compound.makeCompound(v)
    return apply(s, trsf_from(m, dx, dz))


XS = (22.45, 22.55, 23.0, 24.0, 25.0, 26.0, 26.35, 26.45, 26.9, 27.35, 27.45, 28.0, 30.0, 31.95, 32.05)
armR = load_part(D + 'step_after%s/arm_R_native.step' % SUF, T['arm_R']['world'], DX, DZ)
ab = armR.BoundingBox()
print('arm R after bbox x %.3f..%.3f' % (ab.xmin, ab.xmax))
radial_profile(armR, 'arm R after', XS)
# planes of arm R normal to x near the axis
pl = sorted(set(round(f.BoundingBox().xmin, 3) for f in armR.Faces() if BRepAdaptor_Surface(f.wrapped).GetType() == GeomAbs_Plane
                and f.BoundingBox().xlen < 1e-3 and abs((f.BoundingBox().ymin + f.BoundingBox().ymax) / 2 - Y0) < 6 and abs((f.BoundingBox().zmin + f.BoundingBox().zmax) / 2 - Z0) < 6))
print('    arm R after: planes normal to x near the axis at x =', pl)
if ROBOT == 'bc':
    TB = json.load(open(D + 'pc_transforms.json'))
    armRb = load_part(D + 'step/arm_R_native.step', TB['arm_R']['world'], 225.6, 0.0)
    print('    arm R world before', [round(v, 4) for v in TB['arm_R']['world']])
    print('    arm R world after ', [round(v, 4) for v in T['arm_R']['world']])
    radial_profile(armRb, 'arm R before (Stage 18 state)', XS)
# (g) axial gaps: web underside vs spline top; boss inner face vs servo case face
web = armR.intersect(cyl_x(2.2, 26.0, 27.6))
spl = sv.intersect(cyl_x(2.6, 25.5, 26.5))
print('(g) arm R web (r<2.2, x 26..27.6) to the spline top: %.3f mm' % dist(web, spl))
boss = armR.intersect(cq.Solid.makeBox(1.0, 14, 14, cq.Vector(22.4, Y0 - 7, Z0 - 7)))
case = sv.intersect(cq.Solid.makeBox(1.0, 14, 14, cq.Vector(21.3, Y0 - 7, Z0 - 7)))
print('    arm R inner end (x 22.4..23.4) to the servo case top (x 21.3..22.3): %.3f mm' % dist(boss, case))
print('    press fit: arm R x servo spline overlap %.3f mm3' % vol(armR.intersect(sv)))
# screw seat: head underside vs counterbore floor
head_n = scr.intersect(cq.Solid.makeBox(20, 20, b.zmax + 1, cq.Vector(-10, -10, 0)))
head = apply(head_n, t)
print('    screw head to arm R: %.3f mm, overlap %.4f mm3; shank to arm R: %.3f mm' % (dist(head, armR), vol(head.intersect(armR)), dist(shank, armR)))
print('done')
