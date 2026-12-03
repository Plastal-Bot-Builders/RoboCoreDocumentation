"""w4: list the frame crop's faces (type, bbox, plane normal) and the servo case's outer faces near the frame, for orientation."""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin/')
from wlib import *
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def farea(f):
    p = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, p); return p.Mass()
for case in sys.argv[1:]:
    crop = read_brep(W + 'frame_crop_%s.brep' % case)
    print('== frame crop %s' % case)
    for i, f in enumerate(subshapes(crop, TopAbs_FACE)):
        b = bbox(f)
        st = surf_type(f)
        s = BRepAdaptor_Surface(TopoDS.Face_s(f))
        u = (s.FirstUParameter() + s.LastUParameter()) / 2; v = (s.FirstVParameter() + s.LastVParameter()) / 2
        n = face_normal(f, u, v) if st == 'plane' else None
        extra = ''
        if st == 'cylinder':
            c = s.Cylinder(); a = c.Axis(); extra = 'axis (%.3f %.3f %.3f) dir (%.2f %.2f %.2f) r %.3f' % (a.Location().X(), a.Location().Y(), a.Location().Z(), a.Direction().X(), a.Direction().Y(), a.Direction().Z(), c.Radius())
        print('  f%02d %-9s area %8.3f x %7.3f..%7.3f y %7.3f..%7.3f z %7.3f..%7.3f %s %s' % (
            i, st, farea(f), b[0], b[3], b[1], b[4], b[2], b[5], ('n (%+.3f %+.3f %+.3f)' % n) if n else '', extra))
if '--servo' in sys.argv[1:] or True:
    servo = read_brep(W + 'servo_robot_bc_19e.brep')
    sols = subshapes(servo, TopAbs_SOLID)
    for si in (0, 1):
        print('== servo solid %d faces (bbox, type, normal for planes)' % si)
        for i, f in enumerate(subshapes(sols[si], TopAbs_FACE)):
            b = bbox(f)
            st = surf_type(f)
            s = BRepAdaptor_Surface(TopoDS.Face_s(f))
            u = (s.FirstUParameter() + s.LastUParameter()) / 2; v = (s.FirstVParameter() + s.LastVParameter()) / 2
            n = face_normal(f, u, v) if st == 'plane' else None
            extra = ''
            if st == 'cylinder':
                c = s.Cylinder(); a = c.Axis(); extra = 'axis (%.3f %.3f %.3f) dir (%.2f %.2f %.2f) r %.3f' % (a.Location().X(), a.Location().Y(), a.Location().Z(), a.Direction().X(), a.Direction().Y(), a.Direction().Z(), c.Radius())
            ar = farea(f)
            if si == 1 and ar < 0.5:
                continue
            print('  s%d f%03d %-9s area %8.3f x %7.3f..%7.3f y %7.3f..%7.3f z %7.3f..%7.3f %s %s' % (
                si, i, st, ar, b[0], b[3], b[1], b[4], b[2], b[5], ('n (%+.3f %+.3f %+.3f)' % n) if n else '', extra))
