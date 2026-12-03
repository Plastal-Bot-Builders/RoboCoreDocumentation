import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle, FancyArrow
import s1a_layout as L1, s1a2_layout as L2, s1a3_layout as L3
loops = json.load(open('/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad/floor_loops.json'))
fig = plt.figure(figsize=(17, 12)); fig.patch.set_facecolor('white')
ax = fig.add_axes([0.0, 0.0, 0.6, 1.0]); bx = fig.add_axes([0.61, 0.52, 0.38, 0.44]); cx_ = fig.add_axes([0.61, 0.03, 0.38, 0.46])
outer = [l for l in loops if l['outer']][0]['pts']
ax.add_patch(Polygon(outer, closed=True, fc='#d8d4cc', ec='#333', lw=1.5, zorder=1))
for l in [l for l in loops if not l['outer']]: ax.add_patch(Polygon(l['pts'], closed=True, fc='white', ec='#333', lw=1, zorder=2))
for n, p in L2.OPENINGS:
    if n.startswith('W'): ax.add_patch(Polygon(p, closed=True, fc='none', ec='#888', lw=1.0, ls='--', zorder=3))
ax.text(0, -70, 'grey dashed: 01A.2 windows W1-W3 (superseded)', ha='center', fontsize=7, color='#888', zorder=3)
for n, p in L3.OPENINGS:
    ax.add_patch(Polygon(p, closed=True, fc='white', ec='#1b5fb3', lw=1.6, zorder=4)); cx = sum(q[0] for q in p)/len(p); cy = sum(q[1] for q in p)/len(p)
    ax.text(cx, cy if not n.startswith('BAY') else -40, n.split(' ')[0], ha='center', va='center', fontsize=9, color='#1b5fb3', weight='bold', zorder=6)
for r, nm in ((L3.END_REAR, 'rear contact block (solid floor + walls, wiring behind)'), (L3.END_FRONT, 'front contact block')):
    xs = [q[0] for q in r]; ys = [q[1] for q in r]; ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys), fc='#f3d27a', ec='#9a6b00', lw=1.2, alpha=0.85, zorder=5)); ax.text(0, (min(ys)+max(ys))/2, nm, ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10)
# cassette (gold hatched) inside the bay
fr = L3.CASSETTE['frame']; xs = [q[0] for q in fr]; ys = [q[1] for q in fr]
ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys), fc='none', ec='#9a6b00', lw=1.4, ls='-', zorder=7))
for r in L3.CASSETTE['bars'] + L3.CASSETTE['rails']:
    xs = [q[0] for q in r]; ys = [q[1] for q in r]; ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys), fc='#f3d27a', ec='#9a6b00', lw=1.0, hatch='///', alpha=0.9, zorder=7))
for (hx, hy) in L3.CASSETTE['hooks']: ax.add_patch(Rectangle((hx - 2, hy - 3), 4, 6, fc='#9a6b00', ec='#5a3d00', lw=0.8, zorder=8))
ax.text(0, -48, 'cassette bar + scallops', ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10); ax.text(0, 0, 'cassette bar + scallops', ha='center', va='center', fontsize=7, color='#5a3d00', zorder=10)
ax.text(-25.8, -27.5, 'cassette\nrail', rotation=90, ha='center', va='center', fontsize=6.5, color='#5a3d00', zorder=10); ax.text(25.8, -27.5, 'cassette\nrail', rotation=90, ha='center', va='center', fontsize=6.5, color='#5a3d00', zorder=10)
xs = [q[0] for q in L3.BRIDGE]; ys = [q[1] for q in L3.BRIDGE]; ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys), fc='none', ec='#7a4ab0', lw=1.4, ls='--', zorder=8)); ax.text(0, -20, 'optional upper bridge between the motor walls (z 34..40, separate part)', ha='center', fontsize=6.5, color='#7a4ab0', zorder=10)
for (x0, y0, x1, y1), side in L2.CONTACTS: ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc='#c9a227', ec='#5a3d00', lw=1, zorder=9))
for cxv in L2.CELL_X: ax.add_patch(Rectangle((cxv - 9, L2.CELL_Y[0]), 18, L2.CELL_Y[1]-L2.CELL_Y[0], fc='none', ec='#2a7', lw=1.6, zorder=9))
ax.text(-19.8, -33, '18650', ha='center', fontsize=7, color='#2a7', rotation=90, zorder=10)
for n, r in L1.MEMBERS.items():
    if n.startswith(('C1', 'C2')): continue
    xs = [q[0] for q in r]; ys = [q[1] for q in r]; ax.add_patch(Rectangle((min(xs), min(ys)), max(xs)-min(xs), max(ys)-min(ys), fc='none', ec='#b3471b', lw=0.8, ls='--', zorder=5))
for s in (-1, 1):
    for (y0, y1) in (L3.C1_OUT, L3.C2_OUT): ax.add_patch(Rectangle((min(s*28, s*54), y0), 26, y1-y0, fc='none', ec='#b3471b', lw=0.8, ls='--', zorder=5))
    ax.add_patch(Rectangle((min(s*34.2, s*38.2), -50), 4, 83, fc='#555', ec='#222', lw=0.5, zorder=9)); ax.add_patch(Rectangle((min(s*24, s*27), 37.5), 3, 27.5, fc='#555', ec='#222', lw=0.5, zorder=9))
ax.text(42, -49, 'C1', fontsize=7, color='#b3471b', zorder=10); ax.text(42, 0, 'C2', fontsize=7, color='#b3471b', zorder=10)
ax.text(0, 92, 'Stage 01A.3 plan (bottom-loaded battery): blue = openings (S1/S2 cut, S3 and BAY proposed), gold = chassis contact blocks,\nhatched gold = battery cassette (separate part, snaps up into the bay), green = cells, dark gold = measured contacts, purple = optional bridge', ha='center', fontsize=9, weight='bold')
ax.set_xlim(-90, 90); ax.set_ylim(-100, 98); ax.set_aspect('equal'); ax.axis('off')
# section at a cassette bar (x-z): insertion from below
bx.set_title('Section at a cassette bar: cassette with cells pushed up from below', fontsize=9, weight='bold')
bx.add_patch(Rectangle((-62, 10.5), 34, 4, fc='#d8d4cc', ec='#333', lw=1)); bx.add_patch(Rectangle((28, 10.5), 34, 4, fc='#d8d4cc', ec='#333', lw=1))
for s in (-1, 1): bx.add_patch(Rectangle((min(s*34.2, s*38.2), 14.5), 4, 37.5, fc='#555', ec='#222', lw=0.5))
xs = np.linspace(-27.6, 27.6, 400); top = np.full_like(xs, 12.0)
for cxv in L2.CELL_X:
    m = np.abs(xs - cxv) < 9.2; top[m] = np.maximum(top[m], 24.7 - np.sqrt(np.maximum(9.2**2 - (xs[m]-cxv)**2, 0)))
bx.add_patch(Polygon([(-27.6, 10.5)] + list(zip(xs, np.minimum(top, 30))) + [(27.6, 10.5)], closed=True, fc='#f3d27a', ec='#9a6b00', lw=1.2, hatch='///'))
for (x0, x1, h) in ((-27.6, -25.6, 31), (25.6, 27.6, 31), (-10.7, -9.1, 23.5), (9.1, 10.7, 23.5)): bx.add_patch(Polygon([(x0, 10.5), (x0, h), (x1, h), (x1, 10.5)], closed=True, fc='#f3d27a', ec='#9a6b00', lw=1.2, hatch='///'))
for s in (-1, 1): bx.add_patch(Polygon([(s*27.6, 14.6), (s*30.0, 14.6), (s*30.0, 15.6), (s*27.6, 17.0)], closed=True, fc='#9a6b00', ec='#5a3d00', lw=0.8))   # snap hooks over the floor top
bx.add_patch(Rectangle((-38.2, 34.0), 76.4, 6, fc='none', ec='#7a4ab0', lw=1.2, ls='--'))
for cxv in L2.CELL_X: bx.add_patch(Circle((cxv, 24.7), 9, fc='#bfe8d0', ec='#2a7', lw=1.4))
bx.add_patch(FancyArrow(0, 2, 0, 5, width=1.2, head_width=4, head_length=2, color='#1b5fb3')); bx.text(6, 3.5, 'insert / remove from below', fontsize=7, color='#1b5fb3')
bx.text(-50, 12.5, 'spine', fontsize=7); bx.text(45, 12.5, 'spine', fontsize=7); bx.text(0, 37, 'optional bridge', ha='center', fontsize=6.5, color='#7a4ab0'); bx.text(29.5, 18.5, 'hook', fontsize=6, color='#5a3d00')
bx.set_xlim(-66, 66); bx.set_ylim(-2, 58); bx.set_aspect('equal'); bx.axis('off')
# side section (y-z) at the centre cell
cx_.set_title('Side section at the centre cell: contacts on the chassis, cassette carries the cell', fontsize=9, weight='bold')
cx_.add_patch(Rectangle((-84, 10.5), 23.2, 4, fc='#d8d4cc', ec='#333', lw=1)); cx_.add_patch(Rectangle((5.8, 10.5), 80, 4, fc='#d8d4cc', ec='#333', lw=1))
cx_.add_patch(Rectangle((-73, 14.5), 12.2, 18.5, fc='#f3d27a', ec='#9a6b00', lw=1.2)); cx_.add_patch(Rectangle((5.8, 14.5), 12.2, 18.5, fc='#f3d27a', ec='#9a6b00', lw=1.2))
cx_.add_patch(Rectangle((-71.2, 17.4), 10.7, 14.7, fc='#c9a227', ec='#5a3d00', lw=1)); cx_.add_patch(Rectangle((5.5, 17.4), 10.7, 14.7, fc='#c9a227', ec='#5a3d00', lw=1))
cx_.add_patch(Rectangle((-60.3, 10.5), 65.6, 1.5, fc='#f3d27a', ec='#9a6b00', lw=1.0, hatch='///'))   # cassette frame bottom
for (y0, y1) in ((-52, -44), (-4, 4)): cx_.add_patch(Rectangle((y0, 10.5), y1 - y0, 5.2, fc='#f3d27a', ec='#9a6b00', lw=1.0, hatch='///'))   # bars under the cell (to the scallop bottom 15.7)
cx_.add_patch(Rectangle((-60.5, 15.7), 65, 18, fc='#bfe8d0', ec='#2a7', lw=1.4))
cx_.add_patch(Rectangle((-31.5, 34), 8, 6, fc='none', ec='#7a4ab0', lw=1.2, ls='--'))
cx_.add_patch(FancyArrow(-27.5, 2, 0, 5, width=1.2, head_width=4, head_length=2, color='#1b5fb3'))
cx_.text(-27.5, 24.7, '18650, axis z 24.7', ha='center', va='center', fontsize=7, color='#2a7'); cx_.text(-67, 36, 'rear block\n+ contact', ha='center', fontsize=6.5, color='#5a3d00'); cx_.text(12, 36, 'front block\n+ contact', ha='center', fontsize=6.5, color='#5a3d00')
cx_.text(-48, 8, 'bar', ha='center', fontsize=7, color='#5a3d00'); cx_.text(0, 8, 'bar', ha='center', fontsize=7, color='#5a3d00'); cx_.text(-27.5, -1, 'BAY opening y -60.8..5.8', ha='center', fontsize=7, color='#1b5fb3'); cx_.text(-77, 8, 'rear band', fontsize=6.5)
cx_.set_xlim(-88, 32); cx_.set_ylim(-4, 44); cx_.set_aspect('equal'); cx_.axis('off')
fig.savefig('Stage01A3_bottom_loaded_layout.png', dpi=140); print('wrote Stage01A3_bottom_loaded_layout.png')
