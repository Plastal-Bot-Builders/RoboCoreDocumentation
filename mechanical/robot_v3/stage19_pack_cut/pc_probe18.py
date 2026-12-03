"""Stage 18 frame (18g export, x_comp = xr - 225.6): holes at P1 left and the lift servo posts, compared with the tray copy."""
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
S18 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/../stage18_refinement/step/'
fr = cq.importers.importStep(S18 + 'frame18g2_native.step').val().translate(cq.Vector(225.6, 0, 0))
zone = fr.intersect(cq.Solid.makeBox(60, 50, 40, cq.Vector(-35, 35, 55)))
def holes(shape, near, rad, label):
    out = set()
    for f in shape.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        r = ad.Cylinder().Radius(); d = ad.Cylinder().Axis().Direction()
        bb = f.BoundingBox()
        c = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
        if r > 6 or sum((c[i] - near[i]) ** 2 for i in range(3)) ** 0.5 > rad:
            continue
        ax = 'x' if abs(d.X()) > 0.99 else 'y' if abs(d.Y()) > 0.99 else 'z' if abs(d.Z()) > 0.99 else 'tilt'
        out.add((ax, round(2 * r, 2), round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2), round(bb.zmax, 2)))
    print('--', label)
    for h in sorted(out):
        print('   %s dia %.2f x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % h)
holes(zone, (-26, 64, 77), 8, 'frame18 P1 left')
holes(zone, (25, 64, 77), 8, 'frame18 P1 right')
holes(zone, (16.8, 44.6, 77), 6, 'frame18 lift servo post front')
holes(zone, (16.8, 72.5, 77), 6, 'frame18 lift servo post rear')
b = zone.BoundingBox()
print('zone bbox', round(b.xmin, 1), round(b.xmax, 1), round(b.ymin, 1), round(b.ymax, 1), round(b.zmin, 1), round(b.zmax, 1))
