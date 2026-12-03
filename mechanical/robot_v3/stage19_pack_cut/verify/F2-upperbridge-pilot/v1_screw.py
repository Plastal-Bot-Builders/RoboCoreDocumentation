"""F2 verify, step 1: the M3x10 button screw model (native: axis +Z, seat z=0, head z>=0, shank z<0)."""
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Line, GeomAbs_Circle

HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
for fn in ('Screw_ISO7380_M3x10_button.step', 'Screw_ISO7380_M3x8_button.step'):
    s = cq.importers.importStep(HWD + fn).val()
    b = s.BoundingBox()
    print(fn, 'vol %.2f bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    # radius of the shank vs z: section with planes z = const
    for z in (-0.05, -0.5, -2, -5, -8, -9.5, -9.8, -9.95):
        sec = BRepAlgoAPI_Section(s.wrapped, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1)), False)
        sec.Build()
        sh = cq.Shape.cast(sec.Shape())
        bb = sh.BoundingBox() if sh.Edges() else None
        print('   z %6.2f: section %s' % (z, ('x %.3f..%.3f y %.3f..%.3f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax)) if bb else 'empty'))
    # profile: section with the plane y = 0
    sec = BRepAlgoAPI_Section(s.wrapped, gp_Pln(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)), False)
    sec.Build()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    segs = []
    while ex.More():
        c = BRepAdaptor_Curve(ex.Current())
        p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        if p0.X() >= -1e-6 or p1.X() >= -1e-6:
            segs.append((c.GetType(), round(p0.X(), 3), round(p0.Z(), 3), round(p1.X(), 3), round(p1.Z(), 3)))
        ex.Next()
    print('   y=0 profile (x>=0) edges:', len(segs))
    for sg in sorted(segs, key=lambda t: min(t[2], t[4])):
        print('     type %s  (x %.3f, z %.3f) -> (x %.3f, z %.3f)' % sg)
