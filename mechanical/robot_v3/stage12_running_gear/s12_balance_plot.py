"""Side view of the support geometry with the centre of gravity for each lift pose / payload (from s12_balance.py)."""
import json
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import s12_balance as B

d = json.load(open(B.HERE + '/s12_mass_dump.json'))
items = B.build(d['rows'])
res = B.report(items, d['theta0'])

fig, ax = plt.subplots(figsize=(11, 4.6), dpi=150)
ink, mute, grid = '#1f2933', '#7b8794', '#e4e7eb'
ax.add_patch(Circle((0, 28), 28, fill=False, lw=1.6, ec=ink))
ax.add_patch(Circle((0, 28), 1.2, color=ink))
ax.add_patch(Circle(B.FRONT, B.R_BALL, fill=False, lw=1.4, ec=ink))
ax.add_patch(Circle(B.REAR, B.R_BALL, fill=False, lw=1.4, ec=ink))
ax.axhline(0, color=ink, lw=1.0)
ax.annotate('wheel / tyre contact\ny 0', (0, 0), (-12, -16), textcoords='offset points', ha='center', va='top', fontsize=8, color=ink)
ax.annotate('front ball y 73\n0.55 mm above floor', (B.FRONT[0], 0.5), (0, -16), textcoords='offset points', ha='center', va='top', fontsize=8, color=ink)
ax.annotate('rear ball y -82.5\ntouching', (B.REAR[0], 0), (0, -16), textcoords='offset points', ha='center', va='top', fontsize=8, color=ink)
cols = {0: '#2f6fb3', 50: '#d97a1f', 100: '#b23a48'}
marks = {-50: 'v', 0: 'o', 40: '^'}
for r in res:
    ax.scatter(r['y'], r['z'], s=46, marker=marks[r['theta']], color=cols[r['payload']], zorder=5, edgecolor='white', lw=0.6)
for pl, c in cols.items():
    ax.scatter([], [], color=c, s=40, label='payload %d g' % pl)
for th, mk in marks.items():
    ax.scatter([], [], marker=mk, color=mute, s=40, label='lift %+d deg' % th)
ax.axvspan(0, B.FRONT[0], color='#2f6fb3', alpha=0.05)
ax.text(36.5, 66, 'CG here: robot rests on wheels + front ball', ha='center', fontsize=8.5, color='#2f6fb3')
ax.text(-50, 38, 'CG here: wheels + rear ball', ha='center', fontsize=8.5, color=mute)
ax.set_xlim(-100, 100); ax.set_ylim(-14, 72)
ax.set_aspect('equal')
ax.set_xlabel('y (mm, + = front, axle at 0)', fontsize=9, color=ink)
ax.set_ylabel('z (mm)', fontsize=9, color=ink)
ax.tick_params(labelsize=8, colors=mute)
for s in ax.spines.values():
    s.set_color(grid)
ax.grid(color=grid, lw=0.6)
ax.legend(loc='upper left', fontsize=7.5, frameon=False, ncol=2)
ax.set_title('RoboCore V3 lift robot: centre of gravity vs supports (588 g empty)', fontsize=10.5, color=ink, loc='left')
fig.tight_layout()
out = B.HERE + '/../renders/stage12_balance_side.png'
fig.savefig(out)
print(out)
