"""Survey the MG90S servo model (native) and the kit tab screw model."""
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Cone
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'

def faces_summary(s, label, maxr=3.0):
    out = []
    for f in s.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        t = a.GetType()
        if t == GeomAbs_Cylinder:
            c = a.Cylinder()
            ax = c.Axis()
            p, d = ax.Location(), ax.Direction()
            bb = f.BoundingBox()
            if c.Radius() <= maxr:
                out.append(('CYL', round(c.Radius(), 4), (round(p.X(), 3), round(p.Y(), 3), round(p.Z(), 3)), (round(d.X(), 3), round(d.Y(), 3), round(d.Z(), 3)),
                            'bb x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax), round(f.Area(), 3)))
        elif t == GeomAbs_Cone:
            c = a.Cone()
            ax = c.Axis()
            p, d = ax.Location(), ax.Direction()
            bb = f.BoundingBox()
            out.append(('CONE', round(c.RefRadius(), 4), round(c.SemiAngle(), 4), (round(p.X(), 3), round(p.Y(), 3), round(p.Z(), 3)), (round(d.X(), 3), round(d.Y(), 3), round(d.Z(), 3)),
                        'bb x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)))
    return out

for key in ['servo_lift']:
    vals = cq.importers.importStep(D + 'step_after/%s_native.step' % key).vals()
    print(key, 'solids', len(vals))
    for i, v in enumerate(vals):
        b = v.BoundingBox()
        print(' solid %d type %s vol %.2f bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f nfaces %d' % (i, v.ShapeType(), v.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, len(v.Faces())))
print()
s = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step')
vals = s.vals()
print('tab screw solids', len(vals))
for v in vals:
    b = v.BoundingBox()
    print(' vol %.3f bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f nfaces %d' % (v.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, len(v.Faces())))
    for r in faces_summary(v, 'screw', maxr=10):
        print('   ', r)
    for f in v.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() == GeomAbs_Plane:
            pl = a.Plane(); n = pl.Axis().Direction(); p = pl.Location(); bb = f.BoundingBox()
            print('    PLANE n (%.2f,%.2f,%.2f) at z %.3f bb x %.2f..%.2f area %.3f' % (n.X(), n.Y(), n.Z(), p.Z(), bb.xmin, bb.xmax, f.Area()))
    # slices of radius vs z
    import math
    for z in [1.5, 1.2, 1.0, 0.8, 0.5, 0.3, 0.1, 0.02, -0.02, -0.1, -0.5, -1, -2, -3, -4, -5, -6, -7, -7.5, -7.9]:
        sl = v.intersect(cq.Solid.makeBox(20, 20, 0.02, cq.Vector(-10, -10, z - 0.01)))
        try:
            a = sl.Volume() / 0.02
            bb = sl.BoundingBox()
            print('   z %+.2f area %.3f -> eq r %.3f  bbox r %.3f' % (z, a, math.sqrt(a / math.pi), (bb.xmax - bb.xmin) / 2))
        except Exception as ex:
            print('   z %+.2f empty' % z)
s2 = cq.importers.importStep(HWD + 'Screw_MG90S_kit_horn_PM2.5x4_pan.step').val()
b = s2.BoundingBox()
print('horn screw vol %.3f bbox x %.3f..%.3f z %.3f..%.3f' % (s2.Volume(), b.xmin, b.xmax, b.zmin, b.zmax))
