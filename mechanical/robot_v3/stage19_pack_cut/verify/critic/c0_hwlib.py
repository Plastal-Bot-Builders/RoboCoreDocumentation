"""critic c0: what the hardware STEP models look like (solids, radial/axial extents of faces) - read-only."""
import cadquery as cq
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Cone, GeomAbs_Torus
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
for fn in ('Bearing_683ZZ_3x7x3.step', 'Screw_ISO7380_M3x14_button.step', 'Screw_ISO7380_M3x10_button.step', 'Nut_ISO10511_M3_nyloc.step',
           'Insert_heatset_M3_OD4.0_L5.0.step', 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step', 'Screw_MG90S_kit_horn_PM2.5x4_pan.step',
           'Screw_ISO7045_M2x6_pan.step', 'Ball_steel_12.7_half_inch.step'):
    w = cq.importers.importStep(HWD + fn)
    vals = w.vals()
    print('==', fn, 'objects', len(vals))
    for i, v in enumerate(vals):
        sols = []
        e = TopExp_Explorer(v.wrapped, TopAbs_SOLID)
        while e.More():
            sols.append(cq.Solid(TopoDS.Solid_s(e.Current())))
            e.Next()
        for j, s in enumerate(sols):
            b = s.BoundingBox()
            print('  solid %d.%d vol %.3f bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (i, j, s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
            cyl, pl = set(), set()
            e2 = TopExp_Explorer(s.wrapped, TopAbs_FACE)
            while e2.More():
                f = TopoDS.Face_s(e2.Current())
                a = BRepAdaptor_Surface(f)
                fb = cq.Face(f).BoundingBox()
                if a.GetType() == GeomAbs_Cylinder:
                    cyl.add((round(a.Cylinder().Radius(), 3), round(fb.zmin, 3), round(fb.zmax, 3)))
                elif a.GetType() == GeomAbs_Plane:
                    n = a.Plane().Axis().Direction()
                    if abs(n.Z()) > 0.99:
                        r_in = None
                        pl.add((round(fb.zmin, 3), round(max(fb.xmax, fb.ymax), 3)))
                e2.Next()
            print('     cylinders (r, z0, z1):', sorted(cyl))
            print('     z-planes (z, r_out):', sorted(pl))
