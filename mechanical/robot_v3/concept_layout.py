"""RoboCore V3 concept layout: Barigadam grammar on RoboCore's components, to scale, 8 mm grid. Plan and side view."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, FancyBboxPatch
Y = '#f0b428'; K = '#222'; G = '#888'; B = '#3b5bdb'
fig, (ax, az) = plt.subplots(2, 1, figsize=(11, 15), gridspec_kw={'height_ratios': [170, 95]})
def grid(a, x0, x1, y0, y1):
    for x in range(int(x0 // 8) * 8, int(x1) + 1, 8): a.plot([x, x], [y0, y1], color='#ddd', lw=0.5, zorder=0)
    for y in range(int(y0 // 8) * 8, int(y1) + 1, 8): a.plot([x0, x1], [y, y], color='#ddd', lw=0.5, zorder=0)
# ---------------- plan (x across, y forward) ----------------
grid(ax, -88, 88, -88, 92)
tray = [(-50, -84), (50, -84), (62, -72), (62, -36), (81, -30), (81, 30), (62, 36), (62, 44), (52, 60), (52, 86), (36, 86), (36, 60), (-36, 60), (-36, 86), (-52, 86), (-52, 60), (-62, 44), (-62, 36), (-81, 30), (-81, -30), (-62, -36), (-62, -72)]
ax.add_patch(Polygon(tray, closed=True, fc='#fbe6a8', ec=Y, lw=3, label='tray floor + curb'))
for s in (1, -1):   # wheel arches (open), motors, wheels
    ax.add_patch(Rectangle((s * 62 - (0 if s > 0 else 16), -32), 16, 64, fc='white', ec=Y, lw=1.5, ls='--'))
    ax.add_patch(Rectangle((min(s * 31.6, s * 68), -64), 36.4, 80, fc='#e05050', ec=K, lw=1, alpha=0.85))
    ax.add_patch(Rectangle((min(s * 62.4, s * 76.8), -28), 14.4, 56, fc=K, ec=K, lw=1))
ax.add_patch(Rectangle((-31, -66), 62, 78, fc='#444', ec=K, lw=1, alpha=0.9)); ax.text(0, -62, '3 x 18650 holder (on the floor)', ha='center', color='white', fontsize=9)
ax.add_patch(Rectangle((-30, -38), 60, 63, fc='#2f7d4f', ec=K, lw=1, alpha=0.9)); ax.text(0, -10, 'controller board\non an open cradle, plugs outward', ha='center', color='white', fontsize=9)
for s in (1, -1):   # side trusses (feet on the tray) and the shoulder crossbar
    ax.add_patch(Rectangle((s * 29 - 2, 18), 4, 44, fc=Y, ec=K, lw=1)); ax.text(s * 29, 64, 'truss', ha='center', fontsize=8)
ax.add_patch(Rectangle((-31, 62), 62, 4, fc=Y, ec=K, lw=1)); ax.text(0, 70, 'shoulder crossbar (arm pivot, servo on the right)', ha='center', fontsize=8)
ax.add_patch(Rectangle((-22.5, 31), 45, 20, fc='#5a3', ec=K, lw=1)); ax.text(0, 41, 'line sensor (under the floor)', ha='center', fontsize=8, color='white')
ax.add_patch(Rectangle((-28, 62.5), 56, 12, fc=K, ec=K)); ax.text(0, 80, 'sonar pod (snap bezel frame)', ha='center', fontsize=8)
for s in (1, -1): ax.add_patch(Circle((s * 49, -73), 6.5, fc=G, ec=K)); 
ax.text(0, -78, 'casters', ha='center', fontsize=8)
# bus pins on the 8 mm grid along the curb
for y in range(-80, 60, 8):
    for s in (1, -1): ax.plot([s * 58], [y], marker='o', ms=3, color=K)
ax.set_xlim(-92, 92); ax.set_ylim(-92, 96); ax.set_aspect('equal'); ax.set_title('RoboCore V3 concept, plan: 162 wide, 170 long, 8 mm grid. Open tray with curb and wheel arches; electronics zoned tail -> mid -> nose', fontsize=10)
ax.set_xlabel('x, mm'); ax.set_ylabel('y, mm (forward)')
# ---------------- side view (y forward, z up) ----------------
grid(az, -88, 92, 0, 95)
az.add_patch(Rectangle((-84, 10.5), 170, 4, fc=Y, ec=K)); az.text(-60, 7, 'floor 4 mm, prints flat', fontsize=8)
az.add_patch(Rectangle((-84, 14.5), 170, 10, fc='#fbe6a8', ec=Y, lw=1.5)); az.text(60, 18, 'curb 10 mm', fontsize=8)
az.add_patch(Circle((0, 28), 28, fc='none', ec=K, lw=2)); az.text(0, 28, 'wheel', ha='center', fontsize=8)
az.add_patch(Rectangle((-64, 15.5), 80, 25, fc='#e05050', ec=K, alpha=0.6)); az.text(-45, 42, 'DG01D-E (outboard)', fontsize=8)
az.add_patch(Rectangle((-66, 14.5), 78, 22, fc='#444', ec=K, alpha=0.9)); az.text(-50, 25, '18650 x3', color='white', fontsize=8)
az.add_patch(Rectangle((-38, 38), 63, 1.6, fc='#2f7d4f', ec=K)); az.text(-8, 45, 'board at z 38, parts up to ~52', fontsize=8)
az.add_patch(Polygon([(18, 14.5), (62, 14.5), (31, 77), (27, 77)], closed=True, fc='none', ec=Y, lw=3)); az.text(40, 60, 'side truss\n(A-frame)', fontsize=8)
az.add_patch(Circle((64, 77), 3, fc=Y, ec=K)); az.text(66, 82, 'shoulder pivot y 64 z 77 (as V2)', fontsize=8)
az.add_patch(Rectangle((31, 10.5), 20, 3, fc='#5a3', ec=K)); az.text(32, 5, 'line sensor', fontsize=8)
az.add_patch(Rectangle((62.5, 12), 12, 44, fc=K)); az.text(76, 50, 'sonar pod', fontsize=8)
az.add_patch(Circle((-73, 6.5), 6.5, fc=G, ec=K)); az.text(-82, -3, 'caster', fontsize=8)
az.set_xlim(-92, 96); az.set_ylim(-6, 95); az.set_aspect('equal'); az.set_title('Side view: no deck. Floor at 10.5, curb to 24.5, board cradle at 38, crossbar at 77. Overall height ~80 to the pivot (V2: 52 deck + 64 board top).', fontsize=10)
az.set_xlabel('y, mm (forward)'); az.set_ylabel('z, mm')
plt.tight_layout(); plt.savefig('concept_layout.png', dpi=120); print('wrote concept_layout.png')
