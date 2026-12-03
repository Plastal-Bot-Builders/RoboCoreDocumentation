"""Sanity: the same box-intersect on the tray finds the right upright (x 23.5..27.5) around the P1 axis, and nothing
outboard on the driver line; also what the tray holds outboard at all near the P1 axis height."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
Y0, Z0 = 64.0, 77.0
T = json.load(open(D + 'pc_after_transforms.json'))
v = cq.importers.importStep(D + 'step_after/tray_native.step').vals()
m = T['tray']['world']
t = gp_Trsf()
t.SetValues(m[0], m[1], m[2], m[3] * 10 + 225.6, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
s = cq.Shape.cast(BRepBuilderAPI_Transform((v[0] if len(v) == 1 else cq.Compound.makeCompound(v)).wrapped, t, True).Shape())
for (x0, x1, y0, y1, z0, z1) in ((22, 31, 59, 69, 72, 82), (31, 141, 59, 69, 72, 82), (31, 141, 54, 74, 67, 87), (31, 80, 0, 90, 60, 90)):
    bx = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    try:
        n = s.intersect(bx)
        vv = n.Volume()
        bb = n.BoundingBox() if vv > 1e-4 else None
    except Exception as ex:
        vv, bb = float('nan'), None
        print('err', ex)
    print('tray in box x %g..%g y %g..%g z %g..%g: %.2f mm3 %s' % (x0, x1, y0, y1, z0, z1, vv, ('bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)) if bb else ''))
