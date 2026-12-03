import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from secgeo import region, plot, S
def fig(key, lims, size):
    f, ax = plt.subplots(figsize=size, dpi=100)
    plot(ax, region(key))
    ax.set_xlim(lims[0], lims[1]); ax.set_ylim(lims[2], lims[3]); ax.set_aspect('equal')
    ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(1))
    ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(1))
    ax.grid(which='major', color='#777', lw=0.5); ax.grid(which='minor', color='#e6e6e6', lw=0.3)
    ax.set_title(key, fontsize=10); f.tight_layout(); f.savefig(S + 'plots/E_' + key.replace(' ', '_') + '.png'); plt.close(f)
for k in sys.argv[1:]:
    a, v = k.split()[1], float(k.split()[2])
    if a == 'x': fig(k, (-95, 90, 5, 90) if abs(v) < 38 else (-95, 90, 5, 45), (17, 9) if abs(v) < 38 else (17, 5))
    elif a == 'y': fig(k, (-75, 75, 5, 90), (13, 8.5))
    else: fig(k, (-75, 75, -95, 90), (9, 11))
print('ok')
