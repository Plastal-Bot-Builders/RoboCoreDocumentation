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
SPOTS = [  # name, parts, axis, value, view limits (u0, u1, v0, v1)
    ('P1 left, plane y 64', ('tray_copy', 'arm_L'), 'y', 64.0, (-40, -10, 62, 92)),
    ('P1 left, plane x -27.0 (upright)', ('tray_copy', 'arm_L'), 'x', -27.0, (50, 80, 62, 92)),
    ('P1 left, plane z 77', ('tray_copy', 'arm_L'), 'z', 77.0, (-40, -10, 50, 80)),
    ('P1 right / arm R spline, plane y 64', ('tray_copy', 'arm_R'), 'y', 64.0, (10, 40, 62, 92)),
    ('lift servo tabs, plane z 77', ('tray_copy',), 'z', 77.0, (-20, 20, 35, 82)),
    ('lift servo tabs, plane x 0', ('tray_copy',), 'x', 0.0, (35, 82, 60, 95)),
    ('jaw axles, plane y 141.8', ('head', 'jaw_L', 'jaw_R'), 'y', 141.8, (-22, 22, 78, 130)),
    ('gripper servo tabs, plane x 10', ('head', 'jaw_R'), 'x', 10.0, (128, 180, 78, 130)),
    ('caster bridge inserts, plane y 67', ('tray_copy', 'caster_bridge_bc'), 'y', 67.0, (30, 58, 0, 30)),
    ('PCB rear tab R, plane y -26.9', ('tray_copy',), 'y', -26.9, (20, 42, 38, 60)),
    ('PCB rear tab R, plane x 30.9', ('tray_copy',), 'x', 30.9, (-40, -15, 38, 60)),
    ('line sensor post R, plane y 40.1', ('tray_copy',), 'y', 40.1, (14, 36, 4, 30)),
    ('line sensor post R, plane x 25.65', ('tray_copy',), 'x', 25.65, (28, 54, 4, 30)),
    ('line sensor, plan z 12', ('tray_copy',), 'z', 12.0, (14, 36, 28, 54)),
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
fig.savefig(D + 'plots/pc_survey.png')
print('plot saved', flush=True)

# cylindrical holes near each spot (axis, centre, radius, extent) -> exact pilot / pocket sizes
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder


def holes(shape, near, rad=4.0, label=''):
    out = set()
    for f in shape.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        cy = ad.Cylinder()
        r = cy.Radius()
        ax = cy.Axis()
        d = ax.Direction()
        bb = f.BoundingBox()
        c = ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)
        if r > 6 or sum((c[i] - near[i]) ** 2 for i in range(3)) ** 0.5 > rad + 8:
            continue
        axis = 'x' if abs(d.X()) > 0.99 else 'y' if abs(d.Y()) > 0.99 else 'z' if abs(d.Z()) > 0.99 else 'tilted'
        out.add((axis, round(2 * r, 2), round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2), round(bb.zmax, 2)))
    print('-- %s near %s' % (label, near), flush=True)
    for h in sorted(out):
        print('   %s dia %.2f  x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % h, flush=True)


holes(P['tray_copy'], (-26.0, 64.0, 77.0), label='tray copy P1 left (MR85ZZ pocket, bore)')
holes(P['arm_L'], (-30.0, 64.0, 77.0), label='arm L at P1 (dowel bore)')
holes(P['arm_R'], (30.0, 64.0, 77.0), label='arm R at P1 (spline socket, boss)')
holes(P['tray_copy'], (30.0, 64.0, 77.0), label='tray copy P1 right (d9.4 plain bearing)')
holes(P['tray_copy'], (0.0, 44.5, 77.0), label='tray copy lift servo tab front')
holes(P['tray_copy'], (0.0, 72.5, 77.0), label='tray copy lift servo tab rear')
holes(P['head'], (-10.0, 141.8, 100.0), rad=25, label='head jaw L axle')
holes(P['head'], (10.0, 141.8, 90.0), rad=10, label='head jaw R stub')
holes(P['head'], (10.0, 140.5, 96.5), rad=4, label='head gripper servo tab front')
holes(P['head'], (10.0, 168.5, 96.5), rad=4, label='head gripper servo tab rear')
holes(P['caster_bridge_bc'], (44.0, 67.0, 17.0), label='caster bridge insert R front')
holes(P['tray_copy'], (44.0, 67.0, 12.5), label='tray floor under the caster bridge insert R front')
holes(P['tray_copy'], (30.9, -26.9, 50.0), label='tray copy PCB rear tab R')
holes(P['tray_copy'], (25.6, 40.1, 14.0), label='tray copy line sensor R')
holes(P['tray_copy'], (-25.6, 40.1, 14.0), label='tray copy line sensor L')
print('done', flush=True)
