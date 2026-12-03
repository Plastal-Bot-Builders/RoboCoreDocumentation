"""Sections of the 18f frame where the motor hits it on the way out (x 55..75, y -70..-25): plan at z 22 and z 24,
cross-sections at y -33.5 and x 67, with the motor body outline (at rest and slid out 12 mm) for reference.
Usage: uv run --offline --no-project --python 3.12 --with cadquery --with matplotlib --with shapely python -u -I sect_motor_path.py
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.TopoDS import TopoDS

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
fr = cq.importers.importStep(S + 'step/frame18f_native.step').val().translate(cq.Vector(225.6, 0, 0))
zone = fr.intersect(cq.Solid.makeBox(25, 50, 30, cq.Vector(52, -72, 8)))


def section(shape, origin, normal):
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(*origin), gp_Dir(*normal)), True)
    sec.Build()
    segs = []
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current()))
        a, b = c.FirstParameter(), c.LastParameter()
        pts = [c.Value(a + (b - a) * k / 12.0) for k in range(13)]
        segs.append([(p.X(), p.Y(), p.Z()) for p in pts])
        ex.Next()
    return segs


fig, axs = plt.subplots(2, 2, figsize=(16, 13), dpi=90)
for ax, (title, o, n, iu, iv, lim) in zip(axs.flat, [
        ('plan z 22 (x right, y up)', (0, 0, 22), (0, 0, 1), 0, 1, (52, 77, -72, -22)),
        ('plan z 24', (0, 0, 24), (0, 0, 1), 0, 1, (52, 77, -72, -22)),
        ('section y -33.5 (x right, z up)', (0, -33.5, 0), (0, 1, 0), 0, 2, (52, 77, 8, 38)),
        ('section x 67 (y right, z up)', (67, 0, 0), (1, 0, 0), 1, 2, (-72, -22, 8, 38))]):
    for sg in section(zone, o, n):
        ax.plot([p[iu] for p in sg], [p[iv] for p in sg], 'k-', lw=1)
    ax.set_xlim(*lim[:2]); ax.set_ylim(*lim[2:]); ax.set_aspect('equal'); ax.grid(True, lw=0.3); ax.set_title(title)
    if iu == 0 and iv == 1:      # cut4 box and motor footprint for reference
        ax.add_patch(plt.Rectangle((59.4, -65.65), 5.3, 33.65, fill=False, ec='orange', lw=1.5, ls='--'))
    if iu == 0 and iv == 2:
        ax.axhline(20.0, color='blue', lw=0.8, ls=':'); ax.axhline(19.5, color='orange', lw=0.8, ls='--')
fig.tight_layout()
fig.savefig(S + 'plots/s18f_motor_path_sections.png')
print('saved', flush=True)
