"""Jaw R (current pose, ball-caster robot coords): horn screw pilots and hub bore; head bottom-plate holes."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T = json.load(open(D + 'pc_transforms.json'))
def load(key, dx=225.6):
    s = cq.importers.importStep(D + 'step/%s_native.step' % key).val()
    m = T[key]['world']; t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())
for key in ('jaw_R', 'jaw_L'):
    s = load(key)
    out = set()
    for f in s.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        r = ad.Cylinder().Radius(); d = ad.Cylinder().Axis().Direction(); l = ad.Cylinder().Axis().Location()
        if r > 4.0 or abs(abs(d.Z()) - 1) > 1e-3:
            continue
        bb = f.BoundingBox()
        out.add((round(2 * r, 2), round(l.X(), 2), round(l.Y(), 2), round(bb.zmin, 2), round(bb.zmax, 2)))
    print('==', key)
    for h in sorted(out):
        print('   dia %.2f axis at xr %.2f y %.2f  z %.2f..%.2f' % h)
