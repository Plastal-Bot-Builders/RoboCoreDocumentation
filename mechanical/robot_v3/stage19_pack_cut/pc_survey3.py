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


P = {k: load(k) for k in ('tray_copy', 'upper_bridge_bc', 'head', 'caster_bridge_bc')}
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


COL = {'upper_bridge_bc': 'tab:cyan', 'tray_copy': 'k', 'arm_L': 'tab:orange', 'arm_R': 'tab:orange', 'link_L': 'tab:green', 'head': 'tab:blue', 'jaw_L': 'tab:red',
       'jaw_R': 'tab:purple', 'caster_bridge_bc': 'tab:brown'}
AX = {'x': ((1, 0, 0), 1, 2, 'y', 'z'), 'y': ((0, 1, 0), 0, 2, 'xr', 'z'), 'z': ((0, 0, 1), 0, 1, 'xr', 'y')}
SPOTS = [  # third pass: PCB rear tabs vs the upper bridge, lift servo posts full height, caster bridge cap
    ('PCB rear tab R + bridge, plane y -26.9', ('tray_copy', 'upper_bridge_bc'), 'y', -26.9, (20, 42, 36, 58)),
    ('PCB rear tab R + bridge, plane x 30.9', ('tray_copy', 'upper_bridge_bc'), 'x', 30.9, (-42, -18, 36, 58)),
    ('PCB rear tab R + bridge, plan z 47', ('tray_copy', 'upper_bridge_bc'), 'z', 47.0, (20, 42, -40, -15)),
    ('PCB rear tab L + bridge, plane y -26.8', ('tray_copy', 'upper_bridge_bc'), 'y', -26.8, (-42, -20, 36, 58)),
    ('lift servo post front full, plane y 44.7', ('tray_copy',), 'y', 44.7, (6, 30, 40, 92)),
    ('lift servo post rear full, plane y 72.5', ('tray_copy',), 'y', 72.5, (6, 30, 40, 92)),
    ('lift servo posts, plane x 16.8', ('tray_copy',), 'x', 16.8, (34, 82, 40, 92)),
    ('lift servo posts, plane x 20.0 (extension)', ('tray_copy',), 'x', 20.0, (34, 82, 40, 92)),
    ('caster bridge, plane x 44', ('tray_copy', 'caster_bridge_bc'), 'x', 44.0, (58, 88, 0, 30)),
    ('head top plate, plane y 133.3 (wide)', ('head',), 'y', 133.3, (-28, 28, 100, 128)),
    ('head top plate, plane y 161.1 (wide)', ('head',), 'y', 161.1, (-28, 28, 100, 128)),
    ('head plan z 119 (under the top plate)', ('head',), 'z', 119.0, (-30, 30, 115, 170)),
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
fig.savefig(D + 'plots/pc_survey3.png')
print('plot saved', flush=True)

print('done', flush=True)
