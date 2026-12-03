"""Shaded isometric pictures of the hardware meshes (parts_mesh.json -> <name>.png), plus the drive-wheel crop."""
import json
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
COL = {'steel': (0.70, 0.72, 0.75), 'chrome': (0.86, 0.87, 0.89), 'brass': (0.80, 0.64, 0.30), 'pom': (0.16, 0.16, 0.17)}
L = np.array([-0.45, -0.55, 0.70]); L = L / np.linalg.norm(L)
mesh = json.load(open(os.path.join(HERE, 'parts_mesh.json')))
for name, items in mesh.items():
    fig = plt.figure(figsize=(4, 3), dpi=160)
    ax = fig.add_subplot(111, projection='3d')
    allv = []
    for it in items:
        v = np.array(it['v']); t = np.array(it['t'])
        tri = v[t]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        lam = np.abs(n @ L)
        base = np.array(COL[it['m']])
        shade = 0.28 + 0.72 * lam
        fc = np.clip(base[None, :] * shade[:, None] + 0.10 * lam[:, None] ** 8, 0, 1)
        pc = Poly3DCollection(tri, facecolors=fc, edgecolors='none', linewidths=0)
        ax.add_collection3d(pc)
        allv.append(v)
    V = np.vstack(allv)
    lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2 * 1.02
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1))
    elev, azim = (22, -55) if name != 'vwheel' else (58, -60)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    p = os.path.join(HERE, name + '.png')
    fig.savefig(p, facecolor='white')
    plt.close(fig)
    im = Image.open(p).convert('RGB')
    a = np.asarray(im); mask = (a < 245).any(2)
    ys, xs = np.where(mask)
    if len(xs):
        pad = 18
        box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height))
        im = im.crop(box)
    w, h = im.size; s = 360 / max(w, h)
    im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
    canvas = Image.new('RGB', (400, 300), 'white')
    canvas.paste(im, ((400 - im.width) // 2, (300 - im.height) // 2))
    canvas.save(p)
    print(p)
# drive wheel + tyre from the V-wheel-version front render
R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/renders/stage15_vwheel_front34.png'
im = Image.open(R).convert('RGB').crop((495, 470, 665, 680))
w, h = im.size; s = 280 / max(w, h)
im = im.resize((int(w * s), int(h * s)), Image.LANCZOS)
canvas = Image.new('RGB', (400, 300), 'white'); canvas.paste(im, ((400 - im.width) // 2, (300 - im.height) // 2))
canvas.save(os.path.join(HERE, 'drive_wheel.png'))
# Fred's V-wheel photo
ph = Image.open('/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/images/6.png').convert('RGB')
w, h = ph.size; s = 280 / max(w, h)
ph = ph.resize((int(w * s), int(h * s)), Image.LANCZOS)
canvas = Image.new('RGB', (400, 300), 'white'); canvas.paste(ph, ((400 - ph.width) // 2, (300 - ph.height) // 2))
canvas.save(os.path.join(HERE, 'vwheel_photo.png'))
print('done')
