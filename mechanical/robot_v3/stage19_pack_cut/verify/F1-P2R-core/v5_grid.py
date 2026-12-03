"""F1-P2R-core step 5: filled YZ material maps (point classification on a 0.1 mm grid) at several x through the
cradle gusset / relief, around the right P2 axis. Usage: v5_grid.py <variant> -> grid_<variant>.png"""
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
loc = clip.intersect(cq.Solid.makeBox(8, 20, 20, cq.Vector(13, Y0 - 10, Z0 - 10)))
sol = loc.Solids()
XS = [14.5, 16.0, 17.2, 17.6, 18.2, 18.6]
ys = np.arange(Y0 - 8, Y0 + 8 + 1e-9, 0.1)
zs = np.arange(Z0 - 8, Z0 + 8 + 1e-9, 0.1)
fig, axs = plt.subplots(2, 3, figsize=(18, 12))
for ax, x in zip(axs.ravel(), XS):
    img = np.zeros((len(zs), len(ys)))
    for s in sol:
        cl = BRepClass3d_SolidClassifier(s.wrapped)
        for j, z in enumerate(zs):
            for i, y in enumerate(ys):
                if img[j, i]:
                    continue
                cl.Perform(gp_Pnt(x, y, z), 1e-7)
                if cl.State() == TopAbs_IN:
                    img[j, i] = 1
    ax.imshow(img, origin='lower', extent=(ys[0], ys[-1], zs[0], zs[-1]), cmap='Greys', vmin=0, vmax=1.6)
    t = np.linspace(0, 2 * math.pi, 200)
    for r, c, ls in ((1.5, 'r', '-'), (1.25, 'm', '--'), (1.7, 'g', ':'), (3.5, 'b', '--')):
        ax.plot(Y0 + r * np.cos(t), Z0 + r * np.sin(t), color=c, ls=ls, lw=1)
    # the two diagonal planes found on the faces: n = (0.687, 0.727); bar lower edge n.p 85.76, relief limit 88.271
    n = np.array([0.687, 0.727]); n = n / np.linalg.norm(n)
    for c, col in ((85.76, 'orange'), (88.271, 'c')):
        yy = np.array([Y0 - 8, Y0 + 8]); zz = (c - n[0] * yy) / n[1]
        ax.plot(yy, zz, color=col, lw=0.8)
    ax.set_xlim(Y0 - 8, Y0 + 8); ax.set_ylim(Z0 - 8, Z0 + 8); ax.set_aspect('equal')
    ax.set_title('%s: material (grey) at x = %.1f; M3 r1.5 red, pilot r1.25 magenta, d3.4 green, rev4 relief r3.5 blue' % (v, x), fontsize=8)
    ax.set_xlabel('y'); ax.set_ylabel('z')
    print('x %.1f: material fraction in r1.5 disc %.3f, in r1.25 disc %.3f' % (
        x, *[img[(np.add.outer((zs - Z0) ** 2, (ys - Y0) ** 2) <= rr * rr)].mean() for rr in (1.5, 1.25)]), flush=True)
plt.tight_layout()
plt.savefig(OUT + 'grid_%s.png' % v, dpi=80)
print('saved', OUT + 'grid_%s.png' % v)
