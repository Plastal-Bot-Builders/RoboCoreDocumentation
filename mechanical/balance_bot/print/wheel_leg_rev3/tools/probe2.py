import os, sys
import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from parts import PARTS
from walls import source
P = {p[0]: p for p in PARTS}
m = source('body', P['body'][2])
fig, axs = plt.subplots(1, 3, figsize=(16, 6), dpi=130)
for ax, (o, n, ij, lim, t) in zip(axs, (
        ((0, 0, 66.2), (0, 0, 1), (0, 1), ((25, 44), (-20, 0)), 'body section z = 66.2 (x right, y forward)'),
        ((0, -10.8, 0), (0, 1, 0), (0, 2), ((25, 44), (55, 76)), 'body section y = -10.8 (x, z)'),
        ((35.0, 0, 0), (1, 0, 0), (1, 2), ((-20, 0), (55, 76)), 'body section x = 35.0 (y, z)'))):
    sec = m.section(plane_origin=o, plane_normal=n)
    for e in sec.discrete:
        ax.plot(e[:, ij[0]], e[:, ij[1]], 'k-', lw=0.8)
    ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1]); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(t, fontsize=9)
axs[0].plot(35.0, -10.8, 'r+', ms=14); axs[1].plot(35.0, 66.2, 'r+', ms=14); axs[2].plot(-10.8, 66.2, 'r+', ms=14)
fig.savefig('../preview/_body_servo_sliver.png', bbox_inches='tight')
