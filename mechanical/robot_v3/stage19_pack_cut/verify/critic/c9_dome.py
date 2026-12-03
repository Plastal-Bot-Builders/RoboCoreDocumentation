"""critic c9: MG90S output boss in the model - section the lift servo with planes x = 17..22.4 and report the circular
edges about the P1 axis (y 64, z 77) and the case end / boss extent in y at z 77. Robot mm."""
import sys, math
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle
from common import load_part
s = load_part('bc_after', 'servo_lift')
for x in (17.0, 18.0, 18.7, 19.5, 20.5, 21.2, 22.0, 22.4):
    sec = BRepAlgoAPI_Section(s.wrapped, gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0)))
    sec.Build()
    e = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    circ, ymax = set(), -1e9
    while e.More():
        ed = TopoDS.Edge_s(e.Current())
        c = BRepAdaptor_Curve(ed)
        b = cq.Edge(ed).BoundingBox()
        if 74.0 < (b.zmin + b.zmax) / 2 < 80.0 or b.zmin < 77 < b.zmax:
            ymax = max(ymax, b.ymax) if b.zmin <= 77.0 <= b.zmax else ymax
        if c.GetType() == GeomAbs_Circle:
            ci = c.Circle()
            l = ci.Location()
            if abs(l.Y() - 64.0) < 0.2 and abs(l.Z() - 77.0) < 0.2:
                circ.add(round(ci.Radius(), 3))
        e.Next()
    print('x %5.2f: circles about P1 r %s; max y of edges crossing z 77: %.3f' % (x, sorted(circ), ymax))
