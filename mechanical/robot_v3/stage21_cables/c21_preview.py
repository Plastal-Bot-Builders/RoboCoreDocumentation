"""Stage 21 pictures from c21_harness.json:
  ../renders/stage21_wiring_diagram.png  what connects to what, pin by pin (V2.0 board)
  ../renders/stage21_harness_views.png   the routed cables in the Stage 18 robot: top, side and a 3D view
Run: uv run --no-project --python 3.12 --with trimesh --with numpy --with scipy --with rtree --with networkx --with matplotlib --with shapely python c21_preview.py"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from c21_harness import spline

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', 'renders')
J = json.load(open(os.path.join(H, 'c21_harness.json')))
CAB = J['cables']
BOARD = J['board']
SCH = {s['id']: s for s in J['schedule']}
col = lambda c: tuple(v / 255.0 for v in c['colour'])
WIRE = {'M+': '#c0392b', 'M-': '#2c3e50', '3V3': '#e74c3c', 'V (3V3)': '#e74c3c', 'GND': '#111111', 'G (GND)': '#111111',
        'BATT+': '#c0392b', 'BATT-': '#111111', 'P+': '#c0392b', 'P-': '#111111'}


# ---------------------------------------------------------------- 1. wiring diagram
def wiring_diagram():
    fig, ax = plt.subplots(figsize=(17, 12.5), dpi=130)
    ax.set_xlim(0, 170); ax.set_ylim(0, 125); ax.axis('off')
    ax.add_patch(FancyBboxPatch((68, 8), 34, 108, boxstyle='round,pad=0.6', fc='#e8f5e9', ec='#1e8449', lw=2))
    ax.text(85, 112, 'RoboCore V2.0\ncontroller', ha='center', va='center', fontsize=13, weight='bold', color='#145a32')
    ax.text(85, 10.5, 'switch SW101 on the board\nUSB-C charges the cells (MCP73871)', ha='center', va='center', fontsize=7.5, color='#145a32')
    order_l = ['C3', 'C1', 'C6', 'C8']          # board connectors drawn on the left
    order_r = ['C2', 'C7', 'C9']                # on the right
    pack = ['C4', 'C5']                         # cell-side wires (no board connector)
    y = 102
    slots = {}
    for cid in order_l + order_r:
        c = next(k for k in CAB if k['id'] == cid)
        n = len(BOARD[c['board']]['pins'])
        slots[cid] = n
    yl, yr = 104, 104
    for side, ids in (('L', order_l), ('R', order_r)):
        yy = 104
        for cid in ids:
            c = next(k for k in CAB if k['id'] == cid)
            b = BOARD[c['board']]
            pins = b['pins']
            h = 3.0 * len(pins) + 4
            bx = 68.5 if side == 'L' else 89.5
            ax.add_patch(FancyBboxPatch((bx, yy - h), 12, h, boxstyle='round,pad=0.2', fc='white', ec='#1e8449', lw=1))
            ax.text(bx + 6, yy - 1.6, c['board'], ha='center', va='center', fontsize=8.5, weight='bold')
            dx = 10 if side == 'L' else 160
            dw = 50
            dxx = 6 if side == 'L' else 114
            ax.add_patch(FancyBboxPatch((dxx, yy - h), dw, h, boxstyle='round,pad=0.2', fc='#f4f6f7', ec='#566573', lw=1))
            ax.text(dxx + dw / 2, yy - 1.6, '%s  %s' % (cid, c['device'][:46]), ha='center', va='center', fontsize=7, weight='bold')
            # pin rows (board order)
            bpins = {p: i for i, p in enumerate(pins)}
            dev = c['device_pins']
            for i, p in enumerate(pins):
                ypin = yy - 5 - 3.0 * i
                px = bx + (1 if side == 'L' else 11)
                ax.text(bx + 6, ypin, '%d %s' % (i + 1, p), ha='center', va='center', fontsize=6.3)
            for i, p in enumerate(dev):
                ypin = yy - 5 - 3.0 * i
                ax.text(dxx + (dw - 2 if side == 'L' else 2), ypin, '%s %d' % (p, i + 1) if side == 'L' else '%d %s' % (i + 1, p),
                        ha='right' if side == 'L' else 'left', va='center', fontsize=6.3)
            for a, b_ in c['pinmap']:
                if isinstance(a, int):
                    di, bi = a - 1, b_ - 1
                else:
                    di = dev.index(a)
                    bi = bpins[b_]
                y0 = yy - 5 - 3.0 * di
                y1 = yy - 5 - 3.0 * bi
                x0 = dxx + dw if side == 'L' else dxx
                x1 = bx if side == 'L' else bx + 12
                pname = pins[bi]
                ax.plot([x0 + (0.3 if side == 'L' else -0.3), x1], [y0, y1], '-', lw=1.6, color=WIRE.get(pname, col(c)), alpha=0.9)
            crossed = any((isinstance(a, int) and a != b_) for a, b_ in c['pinmap']) or any(
                (not isinstance(a, int)) and dev.index(a) != bpins[b_] for a, b_ in c['pinmap'])
            lab = '%s mm%s' % (SCH[cid]['standard_mm'], '  CROSSED' if crossed else '  straight')
            ax.text((dxx + dw + bx) / 2 if side == 'L' else (bx + 12 + dxx) / 2, yy + 0.6, lab, ha='center', va='bottom', fontsize=6.8,
                    color='#922b21' if crossed else '#1d8348', weight='bold')
            yy -= h + 4
    # the pack: cells -> protection board -> C3
    yy = 30
    ax.add_patch(FancyBboxPatch((6, 6), 50, 24, boxstyle='round,pad=0.2', fc='#fdebd0', ec='#ca6f1e', lw=1))
    ax.text(31, 27.5, 'Battery pack (in the cradle)', ha='center', fontsize=8.5, weight='bold')
    ax.text(31, 19, '3 x Samsung ICR18650-26F in PARALLEL (1S3P, 3.7 V)\nrear contacts (-) --C4--> B-  |  front contacts (+) --C5--> B+\n'
            'protection board P+ / P- --C3--> XT30 (J102)\nnever in series: 11.1 V would destroy the board', ha='center', va='center', fontsize=7.2)
    ax.set_title('RoboCore V3 (Stage 18) wiring with the V2.0 board: every cable, pin by pin', fontsize=13)
    fig.savefig(os.path.join(R, 'stage21_wiring_diagram.png'), bbox_inches='tight', facecolor='white')
    plt.close(fig)


# ---------------------------------------------------------------- 2. routed views
def views():
    import trimesh
    from c21_scene import load
    M = {n: load(n) for n in ('frame', 'deck', 'bridge', 'cradle', 'pboard', 'pcb', 'motors', 'lift')}
    fr = M['frame']
    M['frame'] = trimesh.util.concatenate([p for p in fr.split(only_watertight=False)
                                           if np.all(np.abs(p.bounds[:, 0]) < 120) and np.all(np.abs(p.bounds[:, 1]) < 130)])
    STY = {'frame': ('#95a5a6', 0.5), 'deck': ('#a569bd', 0.7), 'bridge': ('#e59866', 0.7), 'cradle': ('#5dade2', 0.8),
           'pboard': ('#196f3d', 1.0), 'pcb': ('#27ae60', 1.2), 'motors': ('#f5b041', 0.8), 'lift': ('#f0b27a', 0.5)}
    fig = plt.figure(figsize=(22, 9.5), dpi=120)
    for k, (title, ij, cut) in enumerate((('Top view (cables over the outlines at z 40 and 50)', (0, 1), ('z', (40.0, 50.0))),
                                          ('Side view from the right (sections at x 0 and x 25)', (1, 2), ('x', (0.0, 25.0))))):
        ax = fig.add_subplot(1, 3, k + 1)
        n = {'z': [0, 0, 1], 'x': [1, 0, 0]}[cut[0]]
        for v in cut[1]:
            o = [0, 0, 0]; o['xyz'.index(cut[0])] = v
            for name, m in M.items():
                sec = m.section(plane_origin=o, plane_normal=n)
                if sec is None:
                    continue
                for e in sec.discrete:
                    ax.plot(e[:, ij[0]], e[:, ij[1]], '-', color=STY[name][0], lw=STY[name][1])
        for c in CAB:
            S = spline(c['route'])
            ax.plot(S[:, ij[0]], S[:, ij[1]], '-', color=col(c), lw=c['dia'] * 1.3, solid_capstyle='round')
            m = S[len(S) // 2]
            ax.text(m[ij[0]], m[ij[1]], c['id'], fontsize=8, weight='bold', color=col(c),
                    bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.8))
        for jn, b in BOARD.items():
            if k == 0:
                ax.plot(b['at'][0], b['at'][1], 's', color='#145a32', ms=5)
                ax.text(b['at'][0] + 1.2, b['at'][1] + 1.2, jn, fontsize=6.5, color='#145a32')
        ax.set_aspect('equal'); ax.grid(alpha=0.25); ax.set_title(title, fontsize=10)
        ax.set_xlabel('xyz'[ij[0]] + ' (mm)'); ax.set_ylabel('xyz'[ij[1]] + ' (mm)')
        if k == 0:
            ax.set_xlim(-60, 60); ax.set_ylim(-95, 155)
        else:
            ax.set_xlim(-95, 155); ax.set_ylim(0, 160)
    ax = fig.add_subplot(1, 3, 3, projection='3d')
    for name in ('pcb', 'cradle', 'motors', 'deck', 'bridge'):
        m = M[name]
        b = m.bounds if name in ('pcb',) else None
        tri = m.triangles if len(m.faces) < 6000 else m.triangles[::max(1, len(m.faces) // 6000)]
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection
        ax.add_collection3d(Poly3DCollection(tri, facecolor=STY[name][0], edgecolor='none', alpha=0.18))
    for c in CAB:
        S = spline(c['route'])
        ax.plot(S[:, 0], S[:, 1], S[:, 2], '-', color=col(c), lw=c['dia'] * 1.2)
        ax.text(*S[len(S) // 2], c['id'], fontsize=8, weight='bold', color=col(c))
    ax.set_xlim(-60, 60); ax.set_ylim(-80, 150); ax.set_zlim(0, 150)
    ax.set_box_aspect((120, 230, 150)); ax.view_init(elev=24, azim=-58); ax.set_title('3D view of the harness', fontsize=10)
    ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_zlabel('z')
    fig.suptitle('Stage 21: cable routes in the Stage 18 V-wheel robot (V2.0 board). C1/C2 motors, C3 battery lead, C4/C5 cell bus, '
                 'C6 lift servo, C7 gripper servo, C8 ultrasonic, C9 line sensor', fontsize=11)
    fig.savefig(os.path.join(R, 'stage21_harness_views.png'), bbox_inches='tight', facecolor='white')


if __name__ == '__main__':
    wiring_diagram()
    views()
    print('wrote', os.path.join(R, 'stage21_wiring_diagram.png'), os.path.join(R, 'stage21_harness_views.png'))
