"""Ball-caster tray copy: floor holes under the battery cradle and rear saddle screws (M3x10 from below)."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T = json.load(open(D + 'pc_transforms.json'))
s = cq.importers.importStep(D + 'step/tray_copy_native.step').val()
m = T['tray_copy']['world']; t = gp_Trsf()
t.SetValues(m[0], m[1], m[2], m[3] * 10 + 225.6, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
tr = cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())
for (x, y) in ((10, -57.5), (-10, -57.5), (10, 22.5), (-10, 22.5), (17, -78.5), (-17, -78.5)):
    z = tr.intersect(cq.Solid.makeBox(8, 8, 8, cq.Vector(x - 4, y - 4, 10.0)))
    out = set()
    for f in z.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        r = ad.Cylinder().Radius(); l = ad.Cylinder().Axis().Location(); bb = f.BoundingBox()
        out.add((round(2 * r, 2), round(l.X(), 2), round(l.Y(), 2), round(bb.zmin, 2), round(bb.zmax, 2)))
    print('(%+.0f, %.1f):' % (x, y), sorted(out))
