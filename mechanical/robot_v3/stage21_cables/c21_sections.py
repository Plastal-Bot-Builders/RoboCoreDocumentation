"""Section pictures of the Stage 18 scene for routing the cables (robot coordinates, mm)."""
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from c21_scene import load
COL = {'frame': '#4a5a70', 'bridge': '#c0392b', 'deck': '#8e44ad', 'cradle': '#2471a3', 'pboard': '#1e8449', 'pcb': '#27ae60', 'motors': '#d68910', 'lift': '#e67e22'}
M = {n: load(n) for n in COL}
fr = M['frame']; M['frame'] = trimesh.util.concatenate([p for p in fr.split(only_watertight=False) if np.all(np.abs(p.bounds[:, 0]) < 120) and np.all(np.abs(p.bounds[:, 1]) < 130)])
import sys
FRONT = 'front' in sys.argv
CUTS = ([('x', 26.0, (10, 160), (10, 160)), ('x', 33.0, (10, 160), (10, 160)), ('x', 0.0, (10, 160), (10, 160)), ('x', -26.0, (10, 160), (10, 160)),
         ('y', 40.0, (-50, 50), (10, 100)), ('y', 64.0, (-50, 50), (10, 100)), ('z', 50.0, (-50, 50), (10, 100)), ('z', 60.0, (-50, 50), (10, 100)),
         ('z', 70.0, (-50, 50), (10, 100)), ('z', 80.0, (-50, 50), (10, 100))] if FRONT else
        [('x', 25.0, (-95, 90), (5, 90)), ('x', 31.0, (-95, 90), (5, 90)), ('x', 0.0, (-95, 90), (5, 90)),
        ('y', -56.0, (-75, 75), (5, 90)), ('y', -45.0, (-75, 75), (5, 90)), ('y', -32.0, (-75, 75), (5, 90)),
        ('y', 0.0, (-75, 75), (5, 90)), ('y', 25.0, (-75, 75), (5, 90)), ('z', 40.0, (-75, 75), (-95, 90)), ('z', 48.0, (-75, 75), (-95, 90))])
fig, axs = plt.subplots(2, 5, figsize=(30, 13), dpi=90)
for ax, (axis, v, lu, lv) in zip(axs.flat, CUTS):
    n = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}[axis]
    o = [0, 0, 0]; o['xyz'.index(axis)] = v
    ij = {'x': (1, 2), 'y': (0, 2), 'z': (0, 1)}[axis]
    for name, m in M.items():
        sec = m.section(plane_origin=o, plane_normal=n)
        if sec is None:
            continue
        for e in sec.discrete:
            ax.plot(e[:, ij[0]], e[:, ij[1]], '-', color=COL[name], lw=0.8)
    ax.set_xlim(*lu); ax.set_ylim(*lv); ax.set_aspect('equal'); ax.grid(alpha=0.3)
    ax.set_title('%s = %.0f  (%s)' % (axis, v, ', '.join('%s %s' % (k, c) for k, c in list(COL.items())[:4]) if axis == 'x' and v == 25 else ''), fontsize=9)
    ax.set_xlabel('xyz'[ij[0]]); ax.set_ylabel('xyz'[ij[1]])
fig.suptitle('Stage 18 scene sections: frame grey-blue, bridge red, deck purple, cradle blue, protection board dark green, PCB green, motors orange', fontsize=12)
fig.savefig('work/sections_front.png' if FRONT else 'work/sections.png', bbox_inches='tight')
