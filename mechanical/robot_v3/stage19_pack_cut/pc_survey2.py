"""Pack-cutting stage survey (ball-caster lift robot first): section plots + numbers at every spot that changes.
Parts are the native STEP exports with their Fusion world transforms (pc_transforms.json, translation in cm);
robot coordinates for the ball-caster robot: xr = world x + 225.6. Output: plots/pc_*.png and printed probes.
Usage: uv run --offline --no-project --python 3.12 --with cadquery --with matplotlib python -u -I pc_survey.py
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pln, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.TopoDS import TopoDS

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
T = json.load(open(D + 'pc_transforms.json'))


def load(key, dx=225.6):
    s = cq.importers.importStep(D + 'step/%s_native.step' % key).val()
    m = T[key]['world']
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


P = {k: load(k) for k in ('tray_copy', 'arm_L', 'arm_R', 'link_L', 'head', 'jaw_L', 'jaw_R', 'caster_bridge_bc')}
for k, s in P.items():
    b = s.BoundingBox()
    print('%-18s vol %9.1f  bbox xr %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (k, s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)


def section(shape, origin, normal):
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(*origin), gp_Dir(*normal)), True)
    sec.Build()
    segs = []
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current()))
        a, b = c.FirstParameter(), c.LastParameter()
        segs.append([(p.X(), p.Y(), p.Z()) for p in (c.Value(a + (b - a) * k / 16.0) for k in range(17))])
        ex.Next()
    return segs


COL = {'tray_copy': 'k', 'arm_L': 'tab:orange', 'arm_R': 'tab:orange', 'link_L': 'tab:green', 'head': 'tab:blue', 'jaw_L': 'tab:red',
       'jaw_R': 'tab:purple', 'caster_bridge_bc': 'tab:brown'}
AX = {'x': ((1, 0, 0), 1, 2, 'y', 'z'), 'y': ((0, 1, 0), 0, 2, 'xr', 'z'), 'z': ((0, 0, 1), 0, 1, 'xr', 'y')}
SPOTS = [  # zoomed second pass: gripper head + jaws, lift servo posts, arm R spline
    ('jaw L axle, plane x -10', ('head', 'jaw_L'), 'x', -10.0, (128, 156, 80, 126)),
    ('jaw R stub, plane x 10', ('head', 'jaw_R'), 'x', 10.0, (128, 156, 80, 126)),
    ('jaws, plane y 141.8 zoom', ('head', 'jaw_L', 'jaw_R'), 'y', 141.8, (-20, 20, 80, 126)),
    ('head plan z 85.8 (bottom plate)', ('head',), 'z', 85.8, (-22, 22, 120, 166)),
    ('head plan z 116 (above the hubs)', ('head', 'jaw_L', 'jaw_R'), 'z', 116.0, (-22, 22, 120, 170)),
    ('head plan z 122.5 (top plate)', ('head',), 'z', 122.5, (-30, 30, 115, 170)),
    ('gripper tab front, plane y 133.3', ('head',), 'y', 133.3, (0, 20, 110, 130)),
    ('gripper tab rear, plane y 161.1', ('head',), 'y', 161.1, (0, 20, 110, 130)),
    ('lift servo posts plan z 77 zoom', ('tray_copy', 'arm_R'), 'z', 77.0, (8, 30, 36, 80)),
    ('lift servo post front, plane y 44.7', ('tray_copy',), 'y', 44.7, (8, 30, 64, 90)),
    ('lift servo post rear, plane y 72.5', ('tray_copy',), 'y', 72.5, (8, 30, 64, 90)),
    ('arm R spline zoom, plane z 77', ('tray_copy', 'arm_R'), 'z', 77.0, (18, 36, 56, 72)),
]
fig, axs = plt.subplots(4, 4, figsize=(24, 24), dpi=80)
for ax, (title, keys, a, val, lim) in zip(axs.flat, SPOTS):
    n, iu, iv, lu, lv = AX[a]
    o = tuple(val if n[i] else 0.0 for i in range(3))
    for k in keys:
        for sg in section(P[k], o, n):
            ax.plot([q[iu] for q in sg], [q[iv] for q in sg], '-', color=COL[k], lw=1)
    ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3]); ax.set_aspect('equal'); ax.grid(True, lw=0.3)
    ax.set_title(title + '  [' + ', '.join(keys) + ']', fontsize=9); ax.set_xlabel(lu); ax.set_ylabel(lv)
for ax in list(axs.flat)[len(SPOTS):]:
    ax.axis('off')
fig.tight_layout()
fig.savefig(D + 'plots/pc_survey2.png')
print('plot saved', flush=True)

print('done', flush=True)
