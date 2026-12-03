import json, math, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, Arc
import s1a_layout as L1, s1a2_layout as L2
loops = json.load(open('/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad/floor_loops.json'))
fig = plt.figure(figsize=(17, 12)); fig.patch.set_facecolor('white')
ax = fig.add_axes([0.0, 0.0, 0.62, 1.0]); bx = fig.add_axes([0.63, 0.52, 0.36, 0.44]); cx_ = fig.add_axes([0.63, 0.03, 0.36, 0.46])
outer = [l for l in loops if l['outer']][0]['pts']
ax.add_patch(Polygon(outer, closed=True, fc='#d8d4cc', ec='#333', lw=1.5, zorder=1))
for l in [l for l in loops if not l['outer']]: ax.add_patch(Polygon(l['pts'], closed=True, fc='white', ec='#333', lw=1, zorder=2))
for n, p in L1.OPENINGS:   # original 01A openings, dashed
    if n.startswith('B'): ax.add_patch(Polygon(p, closed=True, fc='none', ec='#888', lw=1.2, ls='--', zorder=3)); cx = sum(q[0] for q in p)/len(p); cy = sum(q[1] for q in p)/len(p); ax.text(cx + 20, cy, n.split(' ')[0] + ' (01A, dropped)' if n[1] in '13' else n.split(' ')[0] + ' (01A)', fontsize=7, color='#888', zorder=3)
for n, p in L2.OPENINGS:   # revised openings
    ax.add_patch(Polygon(p, closed=True, fc='white', ec='#1b5fb3', lw=1.6, zorder=4)); cx = sum(q[0] for q in p)/len(p); cy = sum(q[1] for q in p)/len(p)
    ax.text(cx, cy, n.split(' ')[0], ha='center', va='center', fontsize=9, color='#1b5fb3', weight='bold', zorder=6)
for n, r in L2.BATTERY.items():   # battery mounting regions, gold
    xs = [q[0] for q in r]; ys = [q[1] for q in r]
    ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys), fc='#f3d27a', ec='#9a6b00', lw=1.2, alpha=0.85, zorder=5))
for (x0, y0, x1, y1), side in L2.CONTACTS:   # contact plates as measured
    ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc='#c9a227', ec='#5a3d00', lw=1, zorder=8))
for cx in L2.CELL_X:   # cells
    ax.add_patch(Rectangle((cx - 9, L2.CELL_Y[0]), 18, L2.CELL_Y[1]-L2.CELL_Y[0], fc='none', ec='#2a7', lw=1.6, zorder=9)); ax.text(cx, -27.5, '18650\nØ18 × 65', ha='center', va='center', fontsize=7, color='#2a7', zorder=9, rotation=90)
for n, r in L1.MEMBERS.items():   # frame members (dashed orange) as in 01A
    xs = [q[0] for q in r]; ys = [q[1] for q in r]
    ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys), fc='none', ec='#b3471b', lw=0.8, ls='--', zorder=5))
for s in (-1, 1):
    ax.add_patch(Rectangle((min(s*34.2, s*38.2), -50), 4, 83, fc='#555', ec='#222', lw=0.5, zorder=9)); ax.add_patch(Rectangle((min(s*24, s*27), 37.5), 3, 27.5, fc='#555', ec='#222', lw=0.5, zorder=9))
    ax.add_patch(Rectangle((min(s*31.6, s*68.1), -63.9), 36.5, 79.9, fc='none', ec='#c33', lw=0.9, zorder=8))
ax.text(0, -66, 'rear contact block\n(custom contacts in slots, wiring behind)', ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10)
ax.text(0, 10.5, 'front contact block', ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10)
ax.text(0, -49, 'comb on C1', ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10); ax.text(0, 0, 'comb on C2 (axle line)', ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10)
ax.text(-10, -24.5, 'rail', rotation=90, ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10); ax.text(10, -24.5, 'rail', rotation=90, ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10)
ax.text(0, 92, 'Stage 01A.2 plan: blue = revised openings, gold = battery mounting regions, green = cells, dark gold = measured contacts,\ngrey dashed = original 01A bays, orange dashed = frame members (unchanged), S1/S2 already cut', ha='center', fontsize=9, weight='bold')
ax.set_xlim(-90, 90); ax.set_ylim(-100, 98); ax.set_aspect('equal'); ax.axis('off')
# ---- section A-A at a comb (x-z)
bx.set_title('Section at a comb (C1 or C2), looking along y', fontsize=9, weight='bold')
bx.add_patch(Rectangle((-62, 10.5), 124, 4, fc='#d8d4cc', ec='#333', lw=1))           # floor crossmember
for s in (-1, 1): bx.add_patch(Rectangle((min(s*34.2, s*38.2), 14.5), 4, 37.5, fc='#555', ec='#222', lw=0.5))   # motor walls
# comb body: block with scallops
import numpy as np
xs = np.linspace(-31, 31, 400); top = np.full_like(xs, 14.5)
for cxv in L2.CELL_X:
    inside = np.abs(xs - cxv) < 9.2
    top[inside] = np.maximum(top[inside], 24.7 - np.sqrt(np.maximum(9.2**2 - (xs[inside]-cxv)**2, 0)))
ridge = lambda x0, x1, h: [(x0, 14.5), (x0, h), (x1, h), (x1, 14.5)]
poly = [(-31, 14.5)] + list(zip(xs, np.minimum(top, 30))) + [(31, 14.5)]
bx.add_patch(Polygon(poly, closed=True, fc='#f3d27a', ec='#9a6b00', lw=1.2))
for (x0, x1) in ((-31, -28.5), (28.5, 31)): bx.add_patch(Polygon(ridge(x0, x1, 31.5), closed=True, fc='#f3d27a', ec='#9a6b00', lw=1.2))   # outer ridges with the bar catch
for (x0, x1) in ((-10.7, -9.1), (9.1, 10.7)): bx.add_patch(Polygon(ridge(x0, x1, 23.5), closed=True, fc='#f3d27a', ec='#9a6b00', lw=1.2))  # low guide ridges
bx.add_patch(Rectangle((-31, 34.0), 62, 3, fc='#e8c15a', ec='#9a6b00', lw=1.2, ls='--'))   # retainer bar (snap-on, later)
for cxv in L2.CELL_X: bx.add_patch(Circle((cxv, 24.7), 9, fc='#bfe8d0', ec='#2a7', lw=1.4))
bx.text(0, 36.6, 'snap-on retainer bar (one per comb, serviceable)', ha='center', fontsize=7, color='#5a3d00')
bx.text(-47, 12.5, 'C1 / C2 (8 wide)', fontsize=7, color='#333'); bx.text(0, 18.5, '1.2 mm', ha='center', fontsize=6, color='#5a3d00'); bx.text(20, 27.5, 'z 24.7', fontsize=6, color='#2a7')
bx.text(-10, 20, 'guide\nridge', ha='center', fontsize=6, color='#5a3d00'); bx.text(30.5, 33, 'catch', ha='center', fontsize=6, color='#5a3d00')
bx.set_xlim(-66, 66); bx.set_ylim(5, 60); bx.set_aspect('equal'); bx.axis('off')
# ---- side section at a cell axis (y-z)
cx_.set_title('Side section at the centre cell (x = 0)', fontsize=9, weight='bold')
cx_.add_patch(Rectangle((-84, 10.5), 170, 4, fc='#d8d4cc', ec='#333', lw=1))
for (y0, y1) in ((-28, -12), (-8, 8), (12, 28)): pass
for (y0, y1) in ((L2.WIN_Y[0], L2.WIN_Y[1]),): cx_.add_patch(Rectangle((y0, 10.5), y1 - y0, 4, fc='white', ec='#1b5fb3', lw=1.2))   # window W2 under the cell
cx_.add_patch(Rectangle((-73, 14.5), 15, 18.5, fc='#f3d27a', ec='#9a6b00', lw=1.2)); cx_.add_patch(Rectangle((3, 14.5), 15, 18.5, fc='#f3d27a', ec='#9a6b00', lw=1.2))   # end blocks
cx_.add_patch(Rectangle((-53, 14.5), 8, 1.3, fc='#f3d27a', ec='#9a6b00', lw=1.2)); cx_.add_patch(Rectangle((-4, 14.5), 8, 1.3, fc='#f3d27a', ec='#9a6b00', lw=1.2))   # comb scallop bottoms at the centre line
cx_.add_patch(Rectangle((-71.2, 17.4), 10.7, 14.7, fc='#c9a227', ec='#5a3d00', lw=1)); cx_.add_patch(Rectangle((5.5, 17.4), 10.7, 14.7, fc='#c9a227', ec='#5a3d00', lw=1))   # contacts as measured
cx_.add_patch(Rectangle((-60.5, 15.7), 65, 18, fc='#bfe8d0', ec='#2a7', lw=1.4))   # cell
cx_.add_patch(Rectangle((-53, 34), 8, 3, fc='#e8c15a', ec='#9a6b00', lw=1.2, ls='--')); cx_.add_patch(Rectangle((-4, 34), 8, 3, fc='#e8c15a', ec='#9a6b00', lw=1.2, ls='--'))
cx_.text(-27.5, 24.7, '18650, axis z 24.7', ha='center', va='center', fontsize=7, color='#2a7'); cx_.text(-65.5, 36, 'rear block\n+ contact', ha='center', fontsize=6.5, color='#5a3d00'); cx_.text(10.5, 36, 'front block\n+ contact', ha='center', fontsize=6.5, color='#5a3d00')
cx_.text(-49, 8.5, 'C1', ha='center', fontsize=7); cx_.text(0, 8.5, 'C2', ha='center', fontsize=7); cx_.text(-24.5, 8.5, 'W2 window (cell exposed)', ha='center', fontsize=7, color='#1b5fb3'); cx_.text(-77, 8.5, 'rear band', fontsize=6.5)
cx_.set_xlim(-88, 32); cx_.set_ylim(4, 44); cx_.set_aspect('equal'); cx_.axis('off')
fig.savefig('Stage01A2_battery_layout.png', dpi=140); print('wrote Stage01A2_battery_layout.png')
