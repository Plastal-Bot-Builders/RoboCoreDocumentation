"""RoboCore balance bot - concept massing model (not the build model; the build model will be made in Fusion).
Frame: x right, y forward, z up, ground z = 0, axle on the x axis at z = R. Units mm.
Run: uv run --no-project --python 3.12 --with cadquery --with matplotlib python -I massing.py <out_dir>"""
import sys, os, math
import cadquery as cq
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
P = dict(
    WHEEL_D=80.0, WHEEL_W=14.0, TYRE_T=5.0,
    CASE_X=22.8, CASE_Y=25.8, CASE_Z=80.0, SHAFT_FROM_END=16.0,   # SparkFun ROB-24053 envelope; shaft 16 mm from the front end
    HOLE_UP=20.0, HOLE_PITCH=17.8,                                 # gearbox through-holes 20 mm along the body from the shaft, 17.8 apart
    G=21.0,                                                        # case inner face |x|
    PLATE_T=4.0, PLATE_Y=20.0,
    DECK_Z=66.0, DECK_T=3.0, DECK_X=41.0, DECK_Y=32.0,
    BOARD_X=68.0, BOARD_Y=60.0, BOARD_T=1.6, STANDOFF=5.0,
    CRADLE_Z=100.0, CELL_D=18.5, CELL_L=65.0,
)
R = P['WHEEL_D'] / 2

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def cyl_x(x0, x1, y, z, d):
    return cq.Workplane('YZ').circle(d / 2).extrude(x1 - x0).translate((x0, y, z))

def cyl_z(x, y, z0, z1, d):
    return cq.Workplane('XY').circle(d / 2).extrude(z1 - z0).translate((x, y, z0))

parts = []   # (name, workplane, rgb)
G, CX, CY = P['G'], P['CASE_X'], P['CASE_Y']
zb, zt = R - P['SHAFT_FROM_END'], R - P['SHAFT_FROM_END'] + P['CASE_Z']
for s in (1, -1):
    xi, xo = sorted((s * G, s * (G + CX)))
    m = box(xi, xo, -CY / 2, CY / 2, zb, zt).edges('|Z').fillet(2.0)
    m = m.union(cyl_x(min(s * (G + CX), s * (G + CX + 7.1)), max(s * (G + CX), s * (G + CX + 7.1)), 0, R, 5.4))
    parts.append(('motor %s' % ('R' if s > 0 else 'L'), m, (0.85, 0.15, 0.13)))
    wx0 = s * (G + CX + 1.4); wx1 = s * (G + CX + 1.4 + P['WHEEL_W'])
    hub = cyl_x(min(wx0, wx1), max(wx0, wx1), 0, R, P['WHEEL_D'] - 2 * P['TYRE_T'])
    parts.append(('wheel %s' % ('R' if s > 0 else 'L'), hub, (0.93, 0.68, 0.15)))
    tyre = cyl_x(min(wx0, wx1) + 1.5, max(wx0, wx1) - 1.5, 0, R, P['WHEEL_D']).cut(cyl_x(min(wx0, wx1), max(wx0, wx1), 0, R, P['WHEEL_D'] - 2 * P['TYRE_T'] + 0.2))
    parts.append(('tyre %s' % ('R' if s > 0 else 'L'), tyre, (0.12, 0.12, 0.13)))
# frame: two side plates on the gearbox inner faces + bottom brace with parking legs
frame = None
for s in (1, -1):
    xi, xo = sorted((s * (G - P['PLATE_T']), s * G))
    pl = box(xi, xo, -P['PLATE_Y'], P['PLATE_Y'], R - 14, R + P['DECK_Z'])
    pl = pl.cut(box(xi - 1, xo + 1, -10, 10, R + 52, R + 63))                  # window: motor encoder connector + plug
    pl = pl.cut(box(xi - 1, xo + 1, -12, 12, R - 4, R + 12))                   # lightening window around the axle line
    for dy in (P['HOLE_PITCH'] / 2, -P['HOLE_PITCH'] / 2):                     # insert bosses at the gearbox holes
        bx0, bx1 = sorted((s * (G - P['PLATE_T']), s * (G - P['PLATE_T'] - 2.0)))
        pl = pl.union(cyl_x(bx0, bx1, dy, R + P['HOLE_UP'], 8.0))
    frame = pl if frame is None else frame.union(pl)
brace = box(-(G - P['PLATE_T']), G - P['PLATE_T'], -P['PLATE_Y'], P['PLATE_Y'], R - 14, R - 10)
legs = box(-6, 6, -46, 46, R - 14, R - 10).union(box(-6, 6, 42, 46, R - 32, R - 10)).union(box(-6, 6, -46, -42, R - 32, R - 10))
frame = frame.union(brace).union(legs)
parts.append(('frame (printed)', frame, (0.62, 0.66, 0.70)))
dz0 = R + P['DECK_Z']
deck = box(-P['DECK_X'], P['DECK_X'], -P['DECK_Y'], P['DECK_Y'], dz0, dz0 + P['DECK_T']).edges('|Z').fillet(4)
deck = deck.cut(box(-14, 14, -8, 8, dz0 - 1, dz0 + 5))                         # cable slot from the motor plugs
parts.append(('deck (printed)', deck, (0.55, 0.60, 0.65)))
bz0 = dz0 + P['DECK_T'] + P['STANDOFF']
for (x, y) in ((30.7, 26.7), (-30.7, 26.7), (30.7, -26.7), (-30.7, -26.7)):
    parts.append(('standoff', cyl_z(x, y, dz0 + P['DECK_T'], bz0, 5.0), (0.55, 0.60, 0.65)))
board = box(-P['BOARD_X'] / 2, P['BOARD_X'] / 2, -P['BOARD_Y'] / 2, P['BOARD_Y'] / 2, bz0, bz0 + P['BOARD_T']).edges('|Z').fillet(3)
parts.append(('controller V2', board, (0.10, 0.42, 0.25)))
parts.append(('board parts', box(-22, 22, -18, 26, bz0 + P['BOARD_T'], bz0 + P['BOARD_T'] + 9), (0.15, 0.15, 0.17)))
parts.append(('XT30', box(-16.5, -6.3, -28.9, -23.7, bz0 + P['BOARD_T'], bz0 + P['BOARD_T'] + 12.7), (0.95, 0.75, 0.25)))
cz0 = R + P['CRADLE_Z']
posts = None
for (x, y) in ((38, 15), (-38, 15), (38, -15), (-38, -15)):
    p = cyl_z(x, y, dz0 + P['DECK_T'], cz0, 7.0)
    posts = p if posts is None else posts.union(p)
cradle = box(-40, 40, -22, 22, cz0, cz0 + 2.5).union(box(-40, -36, -22, 22, cz0, cz0 + 21)).union(box(36, 40, -22, 22, cz0, cz0 + 21))
cradle = cradle.union(box(-30, 30, -3, 3, cz0 + 21, cz0 + 30)).union(box(-30, -24, -3, 3, cz0 + 2, cz0 + 30)).union(box(24, 30, -3, 3, cz0 + 2, cz0 + 30))
parts.append(('posts + battery cradle (printed)', posts.union(cradle), (0.62, 0.66, 0.70)))
for y in (10.0, -10.0):
    parts.append(('18650 cell', cyl_x(-P['CELL_L'] / 2, P['CELL_L'] / 2, y, cz0 + 2.5 + P['CELL_D'] / 2, P['CELL_D']), (0.15, 0.45, 0.80)))

# mass / CG budget (grams, z of each item's centre)
budget = [('wheels + tyres (printed)', 2 * 22, R), ('XRP motors', 2 * 31, R + 24), ('frame + deck (printed)', 48, R + 32),
          ('controller V2 + standoffs', 26, bz0 + 3), ('cradle + posts (printed)', 18, cz0 + 8),
          ('2 x 18650 cells', 2 * 46, cz0 + 2.5 + P['CELL_D'] / 2), ('screws, inserts, wires', 22, R + 50)]
mt = sum(m for _, m, _ in budget); zc = sum(m * z for _, m, z in budget) / mt
lines = ['%-28s %5.0f g  at z %5.1f' % (n, m, z) for n, m, z in budget]
lines.append('%-28s %5.0f g  CG z %5.1f mm = %.1f mm above the axle' % ('TOTAL', mt, zc, zc - R))
print('\n'.join(lines))

# STEP assembly for Fusion (reference only)
assy = cq.Assembly(name='RoboCore balance bot massing')
for i, (n, w, c) in enumerate(parts):
    assy.add(w, name='%02d %s' % (i, n), color=cq.Color(*c))
assy.save(os.path.join(OUT, 'balance_bot_massing.step'))

# painter's-algorithm render
def render(path, view, up, title, lims=None, size=(9, 9)):
    v = np.array(view, float); v /= np.linalg.norm(v)
    u = np.array(up, float); u = u - v * (u @ v); u /= np.linalg.norm(u); r_ = np.cross(u, v)
    light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    polys, cols, depth = [], [], []
    for n, w, c in parts:
        verts, tris = w.val().tessellate(0.15, 0.2)
        V = np.array([[p.x, p.y, p.z] for p in verts])
        def split(a, b, cc, out_):
            if max(np.linalg.norm(a - b), np.linalg.norm(b - cc), np.linalg.norm(cc - a)) <= 4.0: out_.append((a, b, cc)); return
            ab, bc, ca = (a + b) / 2, (b + cc) / 2, (cc + a) / 2
            for q in ((a, ab, ca), (ab, b, bc), (ca, bc, cc), (ab, bc, ca)): split(*q, out_)
        small = []
        for t in tris: split(V[t[0]], V[t[1]], V[t[2]], small)
        for a, b, cc in small:
            nrm = np.cross(b - a, cc - a); ln = np.linalg.norm(nrm)
            if ln < 1e-9: continue
            nrm /= ln
            if nrm @ v < 0: continue                      # back face (v points from the model toward the viewer)
            shade = 0.45 + 0.55 * max(0.0, nrm @ light)
            tri = np.array([a, b, cc])
            polys.append(np.c_[tri @ r_, tri @ u]); depth.append((tri @ v).mean()); cols.append(tuple(min(1, k * shade) for k in c))
    order = np.argsort(depth)
    fig, ax = plt.subplots(figsize=size, dpi=130)
    ax.add_collection(PolyCollection([polys[i] for i in order], facecolors=[cols[i] for i in order], edgecolors=[cols[i] for i in order], linewidths=0.2))
    allp = np.vstack(polys); pad = 8
    ax.set_xlim(allp[:, 0].min() - pad, allp[:, 0].max() + pad); ax.set_ylim(allp[:, 1].min() - pad, allp[:, 1].max() + pad)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=11)
    fig.savefig(path, bbox_inches='tight', facecolor='white'); plt.close(fig)

render(os.path.join(OUT, 'massing_iso.png'), (1.0, -1.4, 0.9), (0, 0, 1), 'RoboCore balance bot - concept massing (iso)')
render(os.path.join(OUT, 'massing_front.png'), (0, -1, 0.0001), (0, 0, 1), 'front view (wheel axle left-right)', size=(8, 9))
render(os.path.join(OUT, 'massing_side.png'), (1, 0.0001, 0.0001), (0, 0, 1), 'side view (parks on a leg at ~10 deg when off)', size=(8, 9))
bb = cq.Compound.makeCompound([w.val() for _, w, _ in parts]).BoundingBox()
print('overall: width %.0f (x) x depth %.0f (y, legs included) x height %.0f mm' % (bb.xlen, bb.ylen, bb.zlen))
open(os.path.join(OUT, 'massing_budget.txt'), 'w').write('\n'.join(lines) + '\noverall %.0f x %.0f x %.0f mm\n' % (bb.xlen, bb.ylen, bb.zlen))
