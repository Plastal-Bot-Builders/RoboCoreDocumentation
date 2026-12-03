"""Dense wall probe round given spots (are single-sample hits real?) + section pictures of the tail and the wheel."""
import os, sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from parts import BB, PARTS
from walls import source
P = {p[0]: p for p in PARTS}
SPOTS = {'body': [(35.0, -10.8, 66.2), (42.0, 8.0, 42.0), (22.7, 49.6, 91.5), (-32.3, 15.3, 66.0)],
         'leg_r': [(48.0, -14.2, -17.1)]}
for key, spots in SPOTS.items():
    m = source(key, P[key][2])
    pts, fi = trimesh.sample.sample_surface_even(m, 120000, seed=3)
    nrm = m.face_normals[fi]
    for s in spots:
        sel = np.linalg.norm(pts - np.array(s), axis=1) < 3.0
        o = pts[sel] - nrm[sel] * 1e-3
        loc, ri, _ = m.ray.intersects_location(o, -nrm[sel], multiple_hits=False)
        d = np.full(sel.sum(), np.inf); d[ri] = np.linalg.norm(loc - o[ri], axis=1)
        print('%s %s: %d points within 3 mm, walls under 1.0: %d, under 0.5: %d, min %.2f, median %.2f' % (
            key, s, sel.sum(), (d < 1.0).sum(), (d < 0.5).sum(), d.min(), np.median(d)))
os.makedirs('../preview', exist_ok=True)
fig, axs = plt.subplots(1, 3, figsize=(15, 5), dpi=130)
for ax, (fn, title) in zip(axs[:2], (('../stl/_tail_replica_hw12.stl', 'Tail as designed (R3z), section x = 10'), ('../stl/_tail_hw14_body_coords.stl', 'Tail half-width 14, section x = 10'))):
    m = trimesh.load(fn, force='mesh')
    sec = m.section(plane_origin=[10, 0, 0], plane_normal=[1, 0, 0])
    for e in sec.discrete:
        ax.plot(e[:, 1], e[:, 2], 'k-', lw=1)
    ax.set_aspect('equal'); ax.set_title(title, fontsize=9); ax.grid(alpha=.3); ax.set_xlabel('y'); ax.set_ylabel('z')
w = source('wheel', P['wheel'][2])
c = w.bounds.mean(0)
sec = w.section(plane_origin=c, plane_normal=[0, 1, 0])
for e in sec.discrete:
    axs[2].plot(e[:, 0], e[:, 2], 'k-', lw=1)
axs[2].set_aspect('equal'); axs[2].set_title('Wheel, section through the axle (x = axle direction)', fontsize=9); axs[2].grid(alpha=.3)
fig.savefig('../preview/_sections_tail_wheel.png', bbox_inches='tight')
print('wheel centre', np.round(c, 2))
