"""F7 verify, part 3: independent check by sections at x = 23.0, 25.5, 27.45 (YZ planes) through the frame crops and arm R.
Lists circular edges within 6 mm of P1 (y 64, z 77). Robot coordinates mm."""
import json
import math
import cadquery as cq
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

W = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/F7-armR-tray-gap/'
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def circles(shape, x):
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0)))
    sec.Build()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    out = {}
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current()))
        if c.GetType() == GeomAbs_Circle:
            ci = c.Circle()
            o = ci.Location()
            if math.hypot(o.Y() - 64.0, o.Z() - 77.0) < 6.0:
                span = abs(c.LastParameter() - c.FirstParameter())
                k = (round(ci.Radius(), 3), round(o.Y(), 3), round(o.Z(), 3))
                out[k] = out.get(k, 0.0) + math.degrees(span)
        ex.Next()
    return sorted(out.items())


TA = json.load(open(PC + 'pc_after_transforms.json'))
TB = json.load(open(PC + 'pc_transforms.json'))
arms = {
    'arm_R after': cq.Shape.cast(BRepBuilderAPI_Transform(cq.importers.importStep(PC + 'step_after/arm_R_native.step').val().wrapped, trsf_from(TA['arm_R']['world'], 225.6, 0.0), True).Shape()),
    'arm_R before': cq.Shape.cast(BRepBuilderAPI_Transform(cq.importers.importStep(PC + 'step/arm_R_native.step').val().wrapped, trsf_from(TB['arm_R']['world'], 225.6, 0.0), True).Shape()),
}
frames = {}
for nm in ('crop_bc_after.step', 'crop_bc_before.step', 'crop_s18_after.step', 'crop_s18_before_frame18g_native.step', 'crop_s18_before_frame18g2_native.step'):
    try:
        frames[nm] = cq.importers.importStep(W + nm).val()
    except Exception as ex:
        print(nm, 'not readable', ex)
for x in (23.0, 23.6, 25.5, 27.45, 27.7, 28.5, 30.0):
    print('--- section x = %.2f (circles centred within 6 mm of P1: r, y, z, arc deg)' % x)
    for nm, s in list(arms.items()) + list(frames.items()):
        cs = circles(s, x)
        print('  %-40s %s' % (nm, ', '.join('r %.3f @(%.3f,%.3f) %.0f deg' % (k[0], k[1], k[2], v) for k, v in cs) if cs else '-'))
