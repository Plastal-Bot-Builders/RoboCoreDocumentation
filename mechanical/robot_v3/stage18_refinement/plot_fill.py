import json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from matplotlib.path import Path
from matplotlib.patches import PathPatch
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
D = json.load(open(S + 'sections.json'))
def draw(key, lims, out, size):
    fig, ax = plt.subplots(figsize=size, dpi=100)
    verts, codes = [], []
    for L in D.get(key, []):
        if len(L) < 3: continue
        verts += [tuple(p) for p in L] + [tuple(L[0])]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(L) - 1) + [Path.CLOSEPOLY]
    if verts:
        ax.add_patch(PathPatch(Path(verts, codes), facecolor='#9db7e0', edgecolor='#1f3e7a', lw=0.7))
    ax.set_xlim(lims[0], lims[1]); ax.set_ylim(lims[2], lims[3]); ax.set_aspect('equal')
    ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(1))
    ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(1))
    ax.grid(which='major', color='#777', lw=0.5); ax.grid(which='minor', color='#e3e3e3', lw=0.3)
    ax.set_title(key, fontsize=10)
    fig.tight_layout(); fig.savefig(S + 'plots/F_' + out); plt.close(fig)
for k in sys.argv[1:]:
    ax, v = k.split()[1], k.split()[2]
    if ax == 'x':
        draw(k, (-95, 90, 5, 60) if abs(float(v)) > 38 else (-95, 90, 5, 90), k.replace(' ', '_') + '.png', (17, 6.5) if abs(float(v)) > 38 else (17, 9))
    elif ax == 'y':
        draw(k, (-75, 75, 5, 90), k.replace(' ', '_') + '.png', (13, 8.5))
    else:
        draw(k, (-75, 75, -95, 90), k.replace(' ', '_') + '.png', (9, 11))
print('ok')
