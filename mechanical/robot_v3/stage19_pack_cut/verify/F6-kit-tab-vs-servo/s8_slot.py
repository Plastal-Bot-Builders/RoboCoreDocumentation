"""F6: width of the open slot from each MG90S-model tab hole to the tab end (lift servo, robot coordinates)."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T = json.load(open(D + 'pc_after_transforms.json'))
m = T['servo_lift']['world']
t = gp_Trsf(); t.SetValues(m[0], m[1], m[2], m[3] * 10 + 225.6, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
v = cq.importers.importStep(D + 'step_after/servo_lift_native.step').vals()
S = cq.Shape.cast(BRepBuilderAPI_Transform((v[0] if len(v) == 1 else cq.Compound.makeCompound(v)).wrapped, t, True).Shape())
for yc, sg in ((44.5541, -1), (72.5541, 1)):
    tab = S.intersect(cq.Solid.makeBox(2.6, 4.0, 14.0, cq.Vector(12.02, yc - 2.0 if sg > 0 else yc - 2.0, 70.0)))
    print('tab around hole y %.4f (tab end side %s):' % (yc, '+y' if sg > 0 else '-y'))
    for f in tab.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() == GeomAbs_Plane:
            n = a.Plane().Axis().Direction()
            if abs(abs(n.Z()) - 1) < 1e-6:
                b = f.BoundingBox()
                print('   slot/side face z %.4f  y %.3f..%.3f' % (b.zmin, b.ymin, b.ymax))
print('done')
