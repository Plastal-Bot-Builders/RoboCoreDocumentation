import os, sys, math
import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from parts import PARTS
from walls import source
P = {p[0]: p for p in PARTS}
w = source('wheel', P['wheel'][2])
c = np.array([0.0, 1.0, 40.0]); c[0] = 0
fig, axs = plt.subplots(1, 3, figsize=(18, 6.5), dpi=130)
# radial section between spokes: try angles, take the one with least material between r 12 and 26
best = None
for a in np.arange(0, 72, 3):
    n = np.array([0, math.cos(math.radians(a)), math.sin(math.radians(a))])
    sec = w.section(plane_origin=[78, 1, 40], plane_normal=np.cross([1, 0, 0], n))
    if sec is None: continue
    area = sum(p.area for p in sec.to_planar()[0].polygons_full)
    best = (area, a) if best is None or area < best[0] else best
for ax, a, t in ((axs[0], best[1], 'between spokes'), (axs[1], best[1] + 36, 'through a spoke')):
    d = np.array([0, math.cos(math.radians(a)), math.sin(math.radians(a))])
    sec = w.section(plane_origin=[78, 1, 40], plane_normal=np.cross([1, 0, 0], d))
    for e in sec.discrete:
        r = (e[:, 1] - 1) * d[1] + (e[:, 2] - 40) * d[2]
        ax.plot(e[:, 0], r, 'k-', lw=1)
    ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_xlabel('x (axle direction)'); ax.set_ylabel('radius'); ax.set_title('wheel section %s (angle %d)' % (t, a), fontsize=9)
    ax.set_xticks(np.arange(72, 87, 1)); ax.tick_params(labelsize=6)
# face areas by x level (downward/upward flat faces)
n = w.face_normals; cx = w.triangles_center[:, 0]; ar = w.area_faces
for sgn, nm in ((-1, '-x facing'), (1, '+x facing')):
    sel = n[:, 0] * sgn > 0.99
    lv = np.round(cx[sel], 1)
    for v in np.unique(lv):
        print('%s flat faces at x %.1f: %.0f mm2' % (nm, v, ar[sel][lv == v].sum()))
# views of both faces
for i, (sgn, t) in enumerate(((1, 'seen from +x'),)):
    pass
v = w.vertices; F = w.faces
axs[2].tripcolor(v[:, 1], v[:, 2], F, facecolors=(w.face_normals[:, 0] > 0.99).astype(float) * 1 + (w.face_normals[:, 0] < -0.99) * 0.5, cmap='viridis', edgecolors='none')
axs[2].set_aspect('equal'); axs[2].set_title('wheel seen along x (flat faces coloured)', fontsize=9)
fig.savefig('../preview/_wheel_sections.png', bbox_inches='tight')
