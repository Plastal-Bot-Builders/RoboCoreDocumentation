"""F1-P2R-core step 7: (a) what Stage 19 changed in the clip box (after - before, before - after) for both robots;
(b) the fix: re-cut relief cylinders at the P2 axis, x 17.4..18.9, r 3.5 / 2.0 / 1.8; volume removed, and the screw
vs material afterwards (overlap, distances)."""
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.gp import gp_Trsf

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/F1-P2R-core/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
Y0, Z0 = 64.9, 59.0


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value()


def bb(s):
    b = s.BoundingBox(); return 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


for a, b in (('bc_after', 'bc_before'), ('s18_after', 's18g2')):
    A = cq.Shape.importBrep(OUT + 'clip_%s.brep' % a); B = cq.Shape.importBrep(OUT + 'clip_%s.brep' % b)
    for nm, d in (('%s - %s' % (a, b), A.cut(B)), ('%s - %s' % (b, a), B.cut(A))):
        sols = [s for s in d.Solids() if s.Volume() > 0.01]
        print('%s: %d solids > 0.01 mm3, total %.2f mm3' % (nm, len(sols), sum(s.Volume() for s in sols)))
        for s in sols:
            print('    %.2f mm3  %s  dist to P2R axis region %.2f' % (s.Volume(), bb(s), dist(s, cq.Solid.makeCylinder(1.5, 14, cq.Vector(18, Y0, Z0), cq.Vector(1, 0, 0)))))
scr = cq.importers.importStep(HWD + 'Screw_ISO7380_M3x14_button.step').val()
t = gp_Trsf(); t.SetValues(0, 0, 1, 32.0, 0, 1, 0, Y0, -1, 0, 0, Z0)
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
screw = cq.Shape.cast(BRepBuilderAPI_Transform(scr.wrapped, t, True).Shape())
nut = cq.importers.importStep(HWD + 'Nut_ISO10511_M3_nyloc.step').val()
tn = gp_Trsf(); tn.SetValues(0, 0, -1, 23.5, 0, 1, 0, Y0, 1, 0, 0, Z0)
nutS = cq.Shape.cast(BRepBuilderAPI_Transform(nut.wrapped, tn, True).Shape())
core = cq.Solid.makeCylinder(1.2, 13.8, cq.Vector(18.1, Y0, Z0), cq.Vector(1, 0, 0))
for v in ('bc_after', 's18_after'):
    C = cq.Shape.importBrep(OUT + 'clip_%s.brep' % v)
    print('== %s: screw x material %.3f mm3, min distance screw-material %.3f' % (v, C.intersect(screw).Volume(), dist(C, screw)))
    for r in (3.5, 2.0, 1.8):
        tool = cq.Solid.makeCylinder(r, 1.5, cq.Vector(17.4, Y0, Z0), cq.Vector(1, 0, 0))
        removed = C.intersect(tool).Volume()
        F = C.cut(tool)
        ov = F.intersect(screw).Volume()
        ovc = F.intersect(core).Volume()
        # clearances after the fix: tip to the pocket floor, shank radial, nut to strut
        tip = cq.Solid.makeCylinder(1.5, 0.75, cq.Vector(18.0, Y0, Z0), cq.Vector(1, 0, 0))
        print('  fix r %.1f (d%.1f) x 17.4..18.9: removes %.2f mm3; screw overlap %.4f, core %.4f; screw-material %.3f; tip-zone-material %.3f; nut-material %.3f'
              % (r, 2 * r, removed, ov, ovc, dist(F, screw), dist(F, tip), dist(F, nutS)))
        # remaining strut at the notch: material in x 14.75..17.4 within r 3.6 of the axis
        rem = F.intersect(cq.Solid.makeCylinder(3.6, 2.65, cq.Vector(14.75, Y0, Z0), cq.Vector(1, 0, 0))).Volume()
        print('        strut material left behind the notch (x 14.75..17.4, r 3.6): %.2f mm3' % rem)
