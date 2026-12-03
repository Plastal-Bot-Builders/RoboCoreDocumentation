"""F1-P2R-core step 6: wide material maps (0.25 mm grid) around the right P2 pivot: YZ at x 16.75 (cradle U-plate),
YZ at x 21.0 (nyloc gap), XZ at y 64.9 and XY at z 59 through the screw axis, with the Stage 10 design outlines.
Usage: v6_wide.py <variant> -> wide_<variant>.png"""
import math
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cadquery as cq
from OCP.gp import gp_Pnt
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/F1-P2R-core/'
Y0, Z0 = 64.9, 59.0
v = sys.argv[1]
clip = cq.Shape.importBrep(OUT + 'clip_%s.brep' % v)
sol = clip.Solids()
cls = [BRepClass3d_SolidClassifier(s.wrapped) for s in sol]


def inside(p):
    for c in cls:
        c.Perform(gp_Pnt(*p), 1e-7)
        if c.State() == TopAbs_IN:
            return 1
    return 0


def grid(fn, us, vs):
    img = np.zeros((len(vs), len(us)))
    for j, b in enumerate(vs):
        for i, a in enumerate(us):
            img[j, i] = inside(fn(a, b))
    return img


UPLATE = [(40.4, 64.75), (60.0, 64.75), (70.31, 55.0), (70.31, 52.05), (76.4, 52.05), (76.4, 84.0), (74.9, 85.5),
          (70.31, 85.5), (70.31, 70.7), (46.71, 70.7), (46.71, 85.5), (41.9, 85.5), (40.4, 84.0), (40.4, 64.75)]
WINDOW = [(62.0, 63.4), (68.9, 63.4), (68.9, 57.2), (62.0, 63.4)]
fig, axs = plt.subplots(2, 2, figsize=(16, 14))
ys = np.arange(43, 82.5, 0.25); zs = np.arange(40, 81, 0.25)
for ax, x in ((axs[0, 0], 16.75), (axs[0, 1], 21.0)):
    img = grid(lambda a, b: (x, a, b), ys, zs)
    ax.imshow(img, origin='lower', extent=(ys[0], ys[-1], zs[0], zs[-1]), cmap='Greys', vmin=0, vmax=1.6)
    ax.plot(*zip(*UPLATE), 'b--', lw=0.8, label='s10_build U-plate (y,z)')
    ax.plot(*zip(*WINDOW), 'g--', lw=0.8, label='s10_build gusset window')
    t = np.linspace(0, 2 * math.pi, 100)
    ax.plot(Y0 + 1.5 * np.cos(t), Z0 + 1.5 * np.sin(t), 'r-', lw=1)
    ax.plot(Y0 + 3.5 * np.cos(t), Z0 + 3.5 * np.sin(t), 'm--', lw=0.8)
    ax.set_title('%s YZ x = %.2f (grey = material); M3 red, rev4 relief r3.5 magenta' % (v, x), fontsize=9)
    ax.legend(fontsize=7, loc='upper right'); ax.set_xlabel('y'); ax.set_ylabel('z'); ax.set_aspect('equal')
xs = np.arange(8, 36, 0.25)
img = grid(lambda a, b: (a, Y0, b), xs, zs)
ax = axs[1, 0]
ax.imshow(img, origin='lower', extent=(xs[0], xs[-1], zs[0], zs[-1]), cmap='Greys', vmin=0, vmax=1.6)
ax.add_patch(plt.Rectangle((18.0, Z0 - 1.5), 14.0, 3.0, fill=False, ec='r'))
ax.add_patch(plt.Rectangle((32.0, Z0 - 2.85), 1.515, 5.7, fill=False, ec='r'))
ax.add_patch(plt.Rectangle((19.5, Z0 - 2.97), 4.0, 5.94, fill=False, ec='c'))
ax.add_patch(plt.Rectangle((29.0, Z0 - 3.5), 3.0, 7.0, fill=False, ec='orange'))
ax.set_title('%s XZ y = 64.9: screw red, nyloc cyan, 683ZZ orange' % v, fontsize=9); ax.set_xlabel('x'); ax.set_ylabel('z'); ax.set_aspect('equal')
ys2 = np.arange(43, 82.5, 0.25)
img = grid(lambda a, b: (a, b, Z0), xs, ys2)
ax = axs[1, 1]
ax.imshow(img, origin='lower', extent=(xs[0], xs[-1], ys2[0], ys2[-1]), cmap='Greys', vmin=0, vmax=1.6)
ax.add_patch(plt.Rectangle((18.0, Y0 - 1.5), 14.0, 3.0, fill=False, ec='r'))
ax.add_patch(plt.Rectangle((32.0, Y0 - 2.85), 1.515, 5.7, fill=False, ec='r'))
ax.add_patch(plt.Rectangle((19.5, Y0 - 2.75), 4.0, 5.5, fill=False, ec='c'))
ax.add_patch(plt.Rectangle((29.0, Y0 - 3.5), 3.0, 7.0, fill=False, ec='orange'))
ax.set_title('%s XY z = 59.0' % v, fontsize=9); ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_aspect('equal')
plt.tight_layout()
plt.savefig(OUT + 'wide_%s.png' % v, dpi=70)
print('saved', OUT + 'wide_%s.png' % v)
