"""List the solids of the MG90S servo model (native) and every small cylindrical face parallel to native z (tab holes)."""
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
c = cq.importers.importStep(D + 'step_after/servo_lift_native.step').val()
sols = c.Solids()
print('solids', len(sols))
for i, s in enumerate(sols):
    b = s.BoundingBox()
    print('solid %d vol %9.2f bbox x %7.2f..%7.2f y %6.2f..%6.2f z %6.2f..%6.2f faces %d' % (i, s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, len(s.Faces())))
print('-- cylinders axis || z, r < 2.5, near |x| > 11')
for i, s in enumerate(sols):
    for f in s.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() != GeomAbs_Cylinder:
            continue
        cy = a.Cylinder(); ax = cy.Axis(); p = ax.Location(); d = ax.Direction()
        if abs(abs(d.Z()) - 1) > 1e-6 or cy.Radius() > 2.5:
            continue
        bb = f.BoundingBox()
        if abs(p.X()) < 10:
            continue
        print('  solid %d r %.4f (d %.3f) centre x %.4f y %.4f  z %.3f..%.3f  area %.3f' % (i, cy.Radius(), 2 * cy.Radius(), p.X(), p.Y(), bb.zmin, bb.zmax, f.Area()))
print('-- planes normal || z within |x| > 11 (tab faces)')
for i, s in enumerate(sols):
    for f in s.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() != GeomAbs_Plane:
            continue
        n = a.Plane().Axis().Direction()
        if abs(abs(n.Z()) - 1) > 1e-6:
            continue
        bb = f.BoundingBox()
        if bb.xmax < 11 and bb.xmin > -11:
            continue
        print('  solid %d plane z %.4f n %+.0f bb x %.2f..%.2f y %.2f..%.2f area %.3f' % (i, bb.zmin, n.Z() * (1 if f.wrapped.Orientation() == 0 else -1), bb.xmin, bb.xmax, bb.ymin, bb.ymax, f.Area()))
