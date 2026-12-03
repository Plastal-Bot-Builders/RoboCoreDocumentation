"""18g frame: side-frame section at the lower bridge screw hole (y -33, z 38.5), x 36.0 and x 34.6, plus the minimum wall."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cadquery as cq
from shapely.geometry import Point, Polygon
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.TopoDS import TopoDS
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
fr = cq.importers.importStep(S + 'step/frame18g2_native.step').val().translate(cq.Vector(225.6, 0, 0))
zone = fr.intersect(cq.Solid.makeBox(6, 30, 20, cq.Vector(33.5, -48, 30)))
fig, axs = plt.subplots(1, 2, figsize=(14, 7), dpi=90)
for ax, x in zip(axs, (36.0, 37.4)):
    sec = BRepAlgoAPI_Section(zone.wrapped, gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0)), True); sec.Build()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current())); a, b = c.FirstParameter(), c.LastParameter()
        pts = [c.Value(a + (b - a) * k / 16.0) for k in range(17)]
        ax.plot([p.Y() for p in pts], [p.Z() for p in pts], 'k-', lw=1)
        ex.Next()
    ax.add_patch(plt.Circle((-33.0, 38.5), 2.85, fill=False, ec='r', ls='--'))
    ax.add_patch(plt.Circle((-33.0, 38.5), 4.0, fill=False, ec='b', ls=':'))
    ax.set_xlim(-48, -18); ax.set_ylim(30, 50); ax.set_aspect('equal'); ax.grid(True, lw=0.3); ax.set_title('frame 18g, plane x %.1f (red: M3 head r 2.85, blue: r 4 pad)' % x)
fig.tight_layout(); fig.savefig(S + 'plots/s18g_bridge_lower_hole.png'); print('saved')
