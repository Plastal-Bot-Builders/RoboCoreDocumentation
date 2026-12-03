import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
import s1a_layout as LY
loops = json.load(open('/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad/floor_loops.json'))
fig, ax = plt.subplots(figsize=(11, 12)); fig.patch.set_facecolor('white')
outer = [l for l in loops if l['outer']][0]['pts']; inner = [l for l in loops if not l['outer']]
ax.add_patch(Polygon(outer, closed=True, fc='#d8d4cc', ec='#333', lw=1.5, zorder=1))
for l in inner: ax.add_patch(Polygon(l['pts'], closed=True, fc='white', ec='#333', lw=1, zorder=2))
ax.add_patch(Rectangle((-30, 29), 60, 24, fc='none', ec='#777', lw=0.8, ls=':', zorder=3)); ax.text(0, 41, 'line-sensor recess\n(from below)', ha='center', va='center', fontsize=7, color='#555', zorder=6)
for n, p in LY.OPENINGS:
    ax.add_patch(Polygon(p, closed=True, fc='white', ec='#1b5fb3', lw=1.6, zorder=4))
    cx = sum(q[0] for q in p) / len(p); cy = sum(q[1] for q in p) / len(p)
    ax.text(cx, cy, n.split(' ')[0], ha='center', va='center', fontsize=10, color='#1b5fb3', weight='bold', zorder=6)
# members (hatched overlays)
for n, r in LY.MEMBERS.items():
    xs = [q[0] for q in r]; ys = [q[1] for q in r]
    ax.add_patch(Rectangle((min(xs), min(ys)), max(xs) - min(xs), max(ys) - min(ys), fc='none', ec='#b3471b', lw=0.9, ls='--', zorder=5))
labels = [(0, -75.5, 'C0 rear band / corner islands (casters later)'), (0, -49, 'C1  motor-wall rear ends'), (0, 0, 'C2  axle line'), (0, 23, 'C3  front of bay'),
          (34.75, -62, 'L spine R'), (-34.75, -62, 'L spine L'), (0, 57, 'N nose band (housing edge)'), (31, 40, 'tie'), (-31, 40, 'tie')]
for x, y, t in labels: ax.text(x, y, t, ha='center', va='center', fontsize=7.5, color='#b3471b', zorder=7, rotation=90 if 'spine' in t else 0)
# hardware footprints
ax.add_patch(Rectangle((-30.8, -71.2), 61.6, 87.4, fc='none', ec='#2a7', lw=1.2, zorder=8)); ax.text(0, -36, 'battery holder footprint\n(temporary part)', ha='center', fontsize=7, color='#2a7', zorder=8)
for s in (-1, 1):
    ax.add_patch(Rectangle((min(s*31.6, s*68.1), -63.9), 36.5, 79.9, fc='none', ec='#c33', lw=1.2, zorder=8)); ax.text(s*50, -58, 'motor', ha='center', fontsize=7, color='#c33', zorder=8)
    ax.add_patch(Rectangle((min(s*62.4, s*76.8), -25), 14.4, 50, fc='none', ec='#a60', lw=1.2, zorder=8))
    ax.add_patch(Rectangle((min(s*34.2, s*38.2), -50), 4, 83, fc='#555', ec='#222', lw=0.5, zorder=9)); ax.add_patch(Rectangle((min(s*24, s*27), 37.5), 3, 27.5, fc='#555', ec='#222', lw=0.5, zorder=9))
    ax.add_patch(Rectangle((min(s*27, s*34.2), 38), 7.2, 5, fc='#777', ec='#222', lw=0.5, zorder=9)); ax.add_patch(Circle((s*25.8, 40.1), 3, fc='none', ec='#222', lw=0.8, zorder=10))
ax.text(36.2, -8, 'motor wall', fontsize=7, color='#eee', rotation=90, ha='center', va='center', zorder=10); ax.text(25.5, 51, 'truss', fontsize=6.5, color='#eee', rotation=90, ha='center', va='center', zorder=10)
# dimensions
def dim(x0, y0, x1, y1, text, off=(0, 0)):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='<->', color='#333', lw=0.8), zorder=11)
    ax.text((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], text, fontsize=7, ha='center', va='center', color='#333', zorder=11, bbox=dict(fc='white', ec='none', pad=0.5))
dim(-28, -85, 28, -85, 'bays 56 wide (x ±28)'); dim(28, -88, 41.5, -88, '13.5', (0, -3)); dim(41.5, -85, 54, -85, '12.5')
dim(-62, -70, -62, -52, 'B1 18', (-6, 0)); dim(-62, -46, -62, -3, 'B2 43', (-6, 0)); dim(-62, 3, -62, 20, 'B3 17', (-6, 0)); dim(-62, -52, -62, -46, 'C1 6', (-8, 0)); dim(-62, -3, -62, 3, 'C2 6', (-8, 0)); dim(-62, 20, -62, 26, 'C3 6', (-8, 0))
dim(62, -81.5, 62, -70, 'rear band 11.5', (9, 0)); dim(62, 48, 62, 60, 'nose 12', (8, 0)); dim(62, 26, 62, 48, 'S3 22', (6, 0))
ax.text(0, -95, 'gussets 5 mm at 45° on every square corner, internal fillets r 2; members: perimeter 6, crossmembers 6, spines 13.5 (incl. the 4 mm motor wall)', ha='center', fontsize=8)
ax.text(0, 92, 'RoboCore Stage 01A: proposed open-frame floor (plan view, floor z 10.5..14.5)\nblue = openings to cut in 01B, orange = members kept, dark grey = standing walls and trusses', ha='center', fontsize=9.5, weight='bold')
ax.set_xlim(-90, 90); ax.set_ylim(-100, 96); ax.set_aspect('equal'); ax.axis('off'); fig.tight_layout(); fig.savefig('Stage01A_layout.png', dpi=150); print('wrote Stage01A_layout.png')
