"""F5 verify: lower jaw stub screws (7380 M3x10 @ (+-10, 141.8, 84.8)), head overlap 0.208 mm3 and 1.9 mm thread.
Robot coordinates mm. Read-only on the pc/ data; writes nothing outside this folder.
"""
import json
import math
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Pln, gp_Dir, gp_Ax3
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line, GeomAbs_Cylinder, GeomAbs_Plane

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load(path, m, dx, dz):
    vals = cq.importers.importStep(path).vals()
    s = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    return apply(s, trsf_from(m, dx, dz))


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def vol(s):
    try:
        return s.Volume()
    except Exception:
        return 0.0


def bb(s):
    b = s.BoundingBox()
    return '(%.3f..%.3f, %.3f..%.3f, %.3f..%.3f)' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def section_circles(shape, z, cx, cy, rmax=5.0):
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1)))
    sec.Build()
    out = []
    for e in cq.Shape.cast(sec.Shape()).Edges():
        c = BRepAdaptor_Curve(e.wrapped)
        if c.GetType() == GeomAbs_Circle:
            ci = c.Circle()
            p = ci.Location()
            if math.hypot(p.X() - cx, p.Y() - cy) < 1.0 and ci.Radius() <= rmax:
                out.append((round(2 * ci.Radius(), 3), round(p.X(), 3), round(p.Y(), 3)))
    return sorted(set(out))


def local_faces(shape, cx, cy, rad=4.0):
    """horizontal planes and z-axis cylinders of a shape near the axis (cx, cy)."""
    planes, cyls = set(), set()
    for f in shape.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        b = f.BoundingBox()
        if b.xmax < cx - rad or b.xmin > cx + rad or b.ymax < cy - rad or b.ymin > cy + rad:
            continue
        if ad.GetType() == GeomAbs_Plane:
            n = ad.Plane().Axis().Direction()
            if abs(abs(n.Z()) - 1) < 1e-6:
                planes.add(round(b.zmin, 4))
        elif ad.GetType() == GeomAbs_Cylinder:
            cy_ = ad.Cylinder()
            d = cy_.Axis().Direction()
            l = cy_.Axis().Location()
            if abs(abs(d.Z()) - 1) < 1e-6 and math.hypot(l.X() - cx, l.Y() - cy) < 0.5:
                cyls.add((round(2 * cy_.Radius(), 3), round(b.zmin, 4), round(b.zmax, 4)))
    return sorted(planes), sorted(cyls)


def ring(r0, r1, z0, z1, cx, cy):
    o = cq.Solid.makeCylinder(r1, z1 - z0, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1))
    if r0 <= 0:
        return o
    return o.cut(cq.Solid.makeCylinder(r0, z1 - z0 + 0.2, cq.Vector(cx, cy, z0 - 0.1), cq.Vector(0, 0, 1)))


# ---------------------------------------------------------------- screw (native) geometry
SCREW = 'Screw_ISO7380_M3x10_button.step'
s_nat = cq.importers.importStep(HWD + SCREW).val()
b = s_nat.BoundingBox()
print('== screw %s native bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f, vol %.2f' % (SCREW, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, s_nat.Volume()))
for z in (0.001, 0.2, 0.5, 1.0, 1.4, 1.6, -0.001, -0.3, -1.0, -5.0, -9.5, -9.95):
    print('   native z %+6.3f: section circles (dia, cx, cy) %s' % (z, section_circles(s_nat, z, 0, 0, 10)))
pl, cyl = local_faces(s_nat, 0, 0, 5)
print('   horizontal planes z', pl)
print('   z-cylinders (dia, z0, z1)', cyl)
head_nat = s_nat.intersect(cq.Solid.makeBox(20, 20, b.zmax + 1, cq.Vector(-10, -10, 0)))
shank_nat = s_nat.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
print('   head part (z>=0) vol %.3f bbox %s; shank (z<0) vol %.3f bbox %s' % (vol(head_nat), bb(head_nat), vol(shank_nat), bb(shank_nat)))
brg_nat = cq.importers.importStep(HWD + 'Bearing_683ZZ_3x7x3.step').val()
print('== 683ZZ native bbox', bb(brg_nat))
for z in (0.05, 1.5, 2.95):
    print('   bearing native z %.2f: circles %s' % (z, section_circles(brg_nat, z, 0, 0, 10)))

RESULTS = {}
for robot in ('bc', 's18'):
    suf = '' if robot == 'bc' else '_s18'
    dx, dz = (225.6, 0.0) if robot == 'bc' else (676.8, 4.5)
    T = json.load(open(PC + 'pc_after_transforms%s.json' % suf))
    HWJ = json.load(open(PC + 'pc_hw%s.json' % suf))
    head = load(PC + 'step_after%s/head_native.step' % suf, T['head']['world'], dx, dz)
    jawL = load(PC + 'step_after%s/jaw_L_native.step' % suf, T['jaw_L']['world'], dx, dz)
    jawR = load(PC + 'step_after%s/jaw_R_native.step' % suf, T['jaw_R']['world'], dx, dz)
    print('\n######## robot %s: head vol %.2f bbox %s' % (robot, head.Volume(), bb(head)))
    if robot == 'bc':
        T0 = json.load(open(PC + 'pc_transforms.json'))
        head0 = load(PC + 'step/head_native.step', T0['head']['world'], dx, dz)
        jawL0 = load(PC + 'step/jaw_L_native.step', T0['jaw_L']['world'], dx, dz)
        jawR0 = load(PC + 'step/jaw_R_native.step', T0['jaw_R']['world'], dx, dz)
        print('   BEFORE head vol %.2f bbox %s' % (head0.Volume(), bb(head0)))
    hw = {h['label']: h for h in HWJ['hw']}
    for side, x0, jaw in (('L', -10.0, jawL), ('R', 10.0, jawR)):
        lab = '7380 M3x10 button @(%.1f,141.8,84.8)' % x0
        h = hw[lab]
        t = trsf_from(h['world'], dx, dz)
        scr = apply(s_nat, t)
        shd = apply(head_nat, t)
        ssh = apply(shank_nat, t)
        o = gp_Pnt(0, 0, 0).Transformed(t)
        ax = gp_Pnt(0, 0, 1).Transformed(t)
        cx, cy, zs = o.X(), o.Y(), o.Z()
        print('\n== %s stub %s: seating face at (%.4f, %.4f, %.4f), +Z native -> (%.3f, %.3f, %.3f); screw bbox %s' % (
            robot, side, cx, cy, zs, ax.X() - cx, ax.Y() - cy, ax.Z() - zs, bb(scr)))
        loc = head.intersect(cq.Solid.makeBox(14, 14, 8, cq.Vector(cx - 7, cy - 7, 82.5)))
        pl, cyl = local_faces(loc, cx, cy, 4.0)
        print('   AFTER head local: horizontal planes z %s' % pl)
        print('   AFTER head local: z-cylinders on the axis (dia, z0, z1) %s' % cyl)
        for z in (83.10, 84.00, 84.70, 84.81, 84.83, 84.843, 84.846, 84.90, 85.80, 86.50, 86.60, 86.79, 86.793):
            print('      z %.3f  after circles %s' % (z, section_circles(loc, z, cx, cy)))
        if robot == 'bc':
            loc0 = head0.intersect(cq.Solid.makeBox(14, 14, 8, cq.Vector(cx - 7, cy - 7, 82.5)))
            pl0, cyl0 = local_faces(loc0, cx, cy, 4.0)
            print('   BEFORE head local: horizontal planes z %s' % pl0)
            print('   BEFORE head local: z-cylinders on the axis (dia, z0, z1) %s' % cyl0)
            for z in (83.10, 84.00, 84.81, 84.843, 84.846, 85.80, 86.60):
                print('      z %.3f  before circles %s' % (z, section_circles(loc0, z, cx, cy)))
        # 1) head overlap
        hi = shd.intersect(head)
        vh = vol(hi)
        print('   HEAD x head (after): %.4f mm3, bbox %s' % (vh, bb(hi) if vh > 0 else '-'))
        for nm, r0, r1, z0, z1 in (('r<1.25 (pilot)', 0, 1.25, 80, 84.9), ('r 1.25..1.75 (Stage19 fill ring)', 1.25, 1.75, 80, 84.9),
                                   ('r 1.75..3.2 (outside fill, inside cbore)', 1.75, 3.2, 80, 84.9),
                                   ('z 84.800..84.840', 0, 3.2, 84.800, 84.840), ('z 84.840..84.850', 0, 3.2, 84.840, 84.850),
                                   ('z < 84.800', 0, 3.2, 80, 84.800)):
            print('      part of it in %-42s %.4f' % (nm, vol(hi.intersect(ring(r0, r1, z0, z1, cx, cy))) if vh > 0 else 0.0))
        print('      expected sliver pi*(1.75^2-1.25^2)*(%.4f-84.800) = %.4f' % (zs, math.pi * (1.75 ** 2 - 1.25 ** 2) * (zs - 84.8)))
        print('   head-to-counterbore wall: min dist head solid vs head part, excluding the ceiling sliver: radial gap = %.3f' % (
            dist(shd.intersect(cq.Solid.makeBox(20, 20, 1.5, cq.Vector(cx - 10, cy - 10, zs - 1.6))), head)))
        print('   head bottom (dome tip) z %.4f vs plate bottom face' % shd.BoundingBox().zmin)
        # 2) thread
        ti = ssh.intersect(head)
        vt = vol(ti)
        tb = ti.BoundingBox() if vt > 0 else None
        ringA = math.pi * (1.5 ** 2 - 1.25 ** 2)
        print('   SHANK x head (after): %.3f mm3, z %.4f..%.4f -> %.3f mm engaged (vol/ring %.3f)' % (vt, tb.zmin, tb.zmax, tb.zmax - tb.zmin, vt / ringA))
        print('   shank radius check: shank bbox %s' % bb(ssh))
        if robot == 'bc':
            hi0 = shd.intersect(head0)
            ti0 = ssh.intersect(head0)
            print('   BEFORE: HEAD x head %.4f mm3; SHANK x head %.4f mm3; min dist shank-head %.3f (d3.3 clearance -> 0 thread)' % (
                vol(hi0), vol(ti0), dist(ssh, head0)))
        # 3) clearances to the moving jaw and the bearing
        brg_lab = '683ZZ bearing 3x7x3 @(%.1f,141.8,86.8)' % x0
        brg = apply(brg_nat, trsf_from(hw[brg_lab]['world'], dx, dz))
        above = ssh.intersect(cq.Solid.makeBox(10, 10, 20, cq.Vector(cx - 5, cy - 5, 89.9)))
        print('   bearing bbox %s; bearing vs head part %.3f; bearing vs screw %.3f (overlap %.4f)' % (bb(brg), dist(brg, head), dist(brg, scr), vol(brg.intersect(scr))))
        print('   screw vs jaw %s: min dist %.3f; shank above the bearing (z>89.9) vs jaw %.3f; jaw vs head %.3f' % (
            side, dist(scr, jaw), dist(above, jaw), dist(jaw, head)))
        print('   screw tip z %.3f' % ssh.BoundingBox().zmax)
        RESULTS['%s_%s' % (robot, side)] = dict(head_overlap=vh, thread_len=tb.zmax - tb.zmin, thread_vol=vt, seat=zs)

# ---------------------------------------------------------------- floor clearance for a proud head (fix option)
ball = cq.importers.importStep(HWD + 'Ball_steel_12.7_half_inch.step').val()
print('\n== ball native bbox %s (robot z of its origin = 0 for the front ball -> ground)' % bb(ball))
th0 = math.radians(27.078631779497524)
for nm, zg, lim in (('bc', 0.0, -50.0), ('s18', 4.5, -44.0)):
    for proud in (0.0, 0.75, 1.65):
        zb = 83.044 - proud
        s = math.sin(th0) - (zb - zg) / 66.0
        thc = math.degrees(math.asin(s))
        zlim = zb + 66.0 * (math.sin(math.radians(lim)) - math.sin(th0)) - zg
        print('   %s ground z %.1f: head proud %.2f mm -> lowest point z %.3f (pose), floor contact at %.2f deg, clearance at limit %.0f deg %.2f mm'
              % (nm, zg, proud, zb, thc, lim, zlim))
print(json.dumps(RESULTS, indent=1))
print('done')
