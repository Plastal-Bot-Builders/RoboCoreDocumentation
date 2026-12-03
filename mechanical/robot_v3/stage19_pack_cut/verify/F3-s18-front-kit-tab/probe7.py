"""F3-s18-front-kit-tab: narrow down which tool / face interaction makes BRepAlgoAPI_Common return empty on the
s18 front post crop (vs the identical bc crop). Short r1.0 cylinders on the tab axis (y 44.7, z 77) over x ranges
around the post face (x 14.75) and the old-pilot remnant bottom (x 14.9); tool seam rotated about its axis."""
import math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

V = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/F3-s18-front-kit-tab/'


def vol_common(a, b):
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    op.Build()
    return cq.Shape.cast(op.Shape()).Volume()


def rot_about_axis(shape, deg):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0, 44.7, 77.0), gp_Dir(1, 0, 0)), math.radians(deg))
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


crops = {k: cq.importers.importStep(V + 'crop_%s_front.step' % n).val() for k, n in (('s18', 'frame18_after'), ('bc', 'tray_after'))}
cases = [(12.0, 14.70), (12.0, 14.80), (12.0, 14.95), (14.70, 14.80), (14.80, 14.88), (14.80, 14.95), (14.85, 15.50),
         (14.92, 15.50), (14.70, 16.0), (12.0, 19.0)]
print('%-14s %-6s %10s %10s' % ('x range', 'r', 's18', 'bc'))
for r in (1.0, 0.95, 0.9):
    for a, b in cases:
        tool = cq.Solid.makeCylinder(r, b - a, cq.Vector(a, 44.7, 77.0), cq.Vector(1, 0, 0))
        print('x %5.2f..%5.2f r %.2f %10.4f %10.4f' % (a, b, r, vol_common(crops['s18'], tool), vol_common(crops['bc'], tool)))
print('\nseam rotation of the r1.0 x 12..19 tool about its own axis:')
tool = cq.Solid.makeCylinder(1.0, 7.0, cq.Vector(12.0, 44.7, 77.0), cq.Vector(1, 0, 0))
for deg in (0, 15, 37, 90, 133, 180, 270):
    tr = rot_about_axis(tool, deg)
    print('  %3d deg: s18 %.4f  bc %.4f' % (deg, vol_common(crops['s18'], tr), vol_common(crops['bc'], tr)))
print('\ncrop rotated 180 deg about the tab axis, then common with the r1.0 x 12..19 tool, rotated back by symmetry:')
for k in ('s18', 'bc'):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0, 44.7, 77.0), gp_Dir(1, 0, 0)), math.pi)
    c2 = cq.Shape.cast(BRepBuilderAPI_Transform(crops[k].wrapped, t, True).Shape())
    print('  %s: %.4f' % (k, vol_common(c2, tool)))
