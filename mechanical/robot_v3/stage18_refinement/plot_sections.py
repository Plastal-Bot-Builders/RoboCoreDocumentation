import json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
D = json.load(open(S + 'sections.json'))
def draw(keys, lims, out, title, size=(16, 9)):
    fig, ax = plt.subplots(figsize=size, dpi=110)
    cols = ['#1f4e9c', '#c0392b', '#27ae60', '#8e44ad', '#d35400']
    for i, k in enumerate(keys):
        for L in D.get(k, []):
            xs = [p[0] for p in L]; ys = [p[1] for p in L]
            ax.plot(xs, ys, '-', lw=0.9, color=cols[i % len(cols)])
    ax.set_xlim(lims[0], lims[1]); ax.set_ylim(lims[2], lims[3]); ax.set_aspect('equal')
    ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(1))
    ax.yaxis.set_major_locator(MultipleLocator(10)); ax.yaxis.set_minor_locator(MultipleLocator(1))
    ax.grid(which='major', color='#999', lw=0.6); ax.grid(which='minor', color='#ddd', lw=0.3)
    ax.set_title(title + '   [' + ' / '.join(keys) + ']', fontsize=9)
    fig.tight_layout(); fig.savefig(S + 'plots/' + out); plt.close(fig)
# longitudinal (u = y, v = z)
draw(['frame x 36.00', 'frame x -36.00'], (-95, 90, 5, 90), 'sf_x36.png', 'side frame mid-plane x=+36 (blue) / -36 (red); y horizontal (rear left), z up')
draw(['frame x 37.40', 'frame x 39.10', 'frame x 41.20'], (-95, 90, 5, 60), 'x37_39_41.png', 'x=37.4 (blue), 39.1 (red), 41.2 (green)')
draw(['frame x 43.87', 'frame x 54.28', 'frame x 60.78'], (-95, 90, 5, 40), 'x44_54_61.png', 'rear rib mid x=43.87 (blue), front wall mid 54.28 (red), rear wall mid 60.78 (green)')
draw(['frame x 30.00', 'frame x 33.00'], (-95, 90, 5, 90), 'x30_33.png', 'x=30 (blue), x=33 (red)')
draw(['frame x 0.00', 'frame x 20.00'], (-95, 90, 5, 90), 'x0_20.png', 'x=0 (blue), x=20 (red)')
# transverse (u = x, v = z)
for ys in (['-40.00', '-45.00', '-50.00'], ['-55.00', '-60.00', '-64.00'], ['-68.00', '-72.00', '-75.50'], ['-80.00', '-84.00', '-88.00'], ['-12.00', '-20.00', '-26.90'], ['-33.00', '0.00', '26.50'], ['40.00', '50.00', '60.00'], ['71.50']):
    draw(['frame y ' + y for y in ys], (-75, 75, 5, 90), 'y_' + '_'.join(y.replace('-', 'm').replace('.00', '') for y in ys) + '.png', 'transverse y=' + ', '.join(ys) + ' (blue, red, green); x horizontal, z up', size=(14, 9))
# horizontal (u = x, v = y)
for zs in (['12.50'], ['16.00'], ['20.00'], ['25.00'], ['30.00'], ['35.00'], ['40.00'], ['44.00'], ['48.00'], ['51.00']):
    draw(['frame z ' + z for z in zs], (-75, 75, -95, 90), 'z_' + zs[0].replace('.', 'p') + '.png', 'horizontal z=' + zs[0] + '; x horizontal, y up (front at top)', size=(10, 12))
print('ok')
