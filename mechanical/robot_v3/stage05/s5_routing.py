"""Stage 05 proposed cable routing, top view (mm, robot frame: +y = nose/front, +x = right)."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patches as pa
fig, ax = plt.subplots(figsize=(9, 11)); ax.set_aspect('equal')
ax.add_patch(pa.Rectangle((-72.5, -84), 145, 170, fc='#eeeeee', ec='#999', lw=1))            # tray footprint
for s in (-1, 1): ax.add_patch(pa.Rectangle((s*34.2 if s > 0 else -38.2, -50), 4, 94, fc='#bbbbbb', ec='none'))  # side frames
ax.add_patch(pa.Rectangle((-29, -73), 58, 92, fc='#d9c9a3', ec='#a08a5a', lw=1, alpha=.7))      # battery cradle + cells
for cx in (-19.8, 0, 19.8): ax.add_patch(pa.Rectangle((cx-9, -60.5), 18, 65.8, fc='#4db3e6', ec='none', alpha=.6))
ax.add_patch(pa.Rectangle((-34, -36), 68, 12, fc='#888', ec='none', alpha=.5)); ax.text(0, -30, 'upper bridge (below the PCB)', ha='center', va='center', fontsize=7, color='w')
ax.add_patch(pa.Rectangle((-30, 29.1), 60, 24, fc='#2f7d4f', ec='none', alpha=.6)); ax.text(0, 41, 'line sensor (under the floor)', ha='center', va='center', fontsize=7, color='w')
for s in (-1, 1): ax.add_patch(pa.Rectangle((s*23.5 if s > 0 else -27.5, 38), 4, 32, fc='#bbbbbb', ec='none'))     # uprights
ax.add_patch(pa.Rectangle((-18.3, 41.7), 28.5, 32.3, fc='#222', alpha=.8)); ax.text(-4, 58, 'shoulder servo', ha='center', va='center', fontsize=7, color='w')
ax.add_patch(pa.Rectangle((-22.5, 62.6), 45, 7.2, fc='#3b5998', alpha=.6)); ax.text(0, 66, 'HC-SR04 (hidden)', ha='center', va='center', fontsize=6, color='w')
for s in (-1, 1): ax.add_patch(pa.Rectangle((s*32.6 if s > 0 else -61.2, -63.9), 28.6, 79.4, fc='#d33', ec='none', alpha=.35))   # motors
for s in (-1, 1): ax.add_patch(pa.Rectangle((s*35.9 if s > 0 else -44.1, -57.9), 8.2, 3.3, fc='#d33', ec='k', lw=.6)); ax.text(s*40, -62, 'motor JST-PH 6p', ha='center', fontsize=6)
# PCB and connectors
ax.add_patch(pa.Rectangle((-34, -30), 68, 60, fc='#1f7a3f', ec='k', lw=1.2, alpha=.85))
conn = [('USB-C', -4.5, -30, 9, 7.9, 'w'), ('XT30', -16.5, -28.8, 10.2, 5.1, 'y'), ('LINE 1x5', 13.9, -27, 12.7, 2.5, 'w'), ('ULTRA 1x4', -28.1, -27, 10.2, 2.5, 'w'),
        ('MOTOR_1', -27.3, 17.8, 8, 3.6, 'w'), ('MOTOR_2', 19.3, 17.8, 8, 3.6, 'w'), ('Qwiic', 29.4, 16.6, 3.6, 6, 'w'),
        ('SERVO 1/3', -27.9, -10.5, 2.6, 16.4, 'w'), ('SERVO 2/4', 25.3, -10.5, 2.6, 16.4, 'w'), ('EXP A', -15, -15.1, 2.6, 35.5, 'w'), ('EXP B', 12.4, -15.1, 2.6, 35.5, 'w'), ('ESP32-S3', -9, 4.2, 18, 25.6, '#555')]
for nm, x, y, w, h, c in conn:
    ax.add_patch(pa.Rectangle((x, y), w, h, fc=c, ec='k', lw=.5)); ax.text(x + w/2, y + h/2, nm, ha='center', va='center', fontsize=5.5, rotation=90 if h > w*1.5 else 0)
for (hx, hy) in ((-30.5, 26.65), (30.6, 26.25), (-30.95, -26.8), (30.85, -26.95)):
    ax.add_patch(pa.Circle((hx, hy), 1.1, fc='w', ec='k', lw=.6))
for (x0, x1, y0, y1) in ((-34.6, -27.5, 18, 31), (27.5, 34.6, 18, 31), (-34.6, -28.5, -31.3, -22.3), (28.5, 34.6, -31.3, -22.3)):
    ax.add_patch(pa.Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec='#e67e22', lw=1.5, ls='--'))
ax.text(44, 24, 'board tabs\n(dashed, under\nthe PCB corners)\nwith tie slots', fontsize=7, color='#e67e22', va='center')
# cable paths (proposed)
def path(pts, c, lab, lw=2.2):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=c, lw=lw, solid_capstyle='round'); ax.text(xs[-1], ys[-1], lab, fontsize=6.5, color=c, ha='left', va='bottom')
path([(-40, -58), (-30, -50), (-26, -34), (-24, 0), (-23, 28), (-23, 22)], '#c0392b', ' motor 1 (under the PCB)')
path([(40, -58), (30, -50), (26, -34), (24, 0), (23, 28), (23, 22)], '#c0392b', ' motor 2')
path([(10, 34), (16, 32), (18, 10), (20, -20), (20, -32), (20, -26)], '#8e44ad', ' line sensor (under the PCB)')
path([(-13, 70), (-20, 60), (-24, 40), (-26.6, 32), (-26.6, 2)], '#2980b9', ' shoulder servo (over the left edge)')
path([(0, 71), (-10, 62), (-22, 48), (-25, 34), (-25, 0), (-24, -34), (-23, -26)], '#16a085', ' ultrasonic (under the PCB)')
path([(-11, -72), (-11, -40), (-11, -26)], '#f39c12', ' battery rear lead')
path([(-14, 17), (-18, 10), (-22, -20), (-18, -36), (-13, -27)], '#f39c12', ' battery front lead')
ax.plot([-23, 23], [-33, -33], 'k:', lw=.8); ax.text(0, -36.5, 'USB-C plug envelope clear to the rear (nothing above z 48 behind the PCB)', ha='center', fontsize=6.5)
ax.set_xlim(-80, 95); ax.set_ylim(-90, 90); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm), nose up')
ax.set_title('RoboCore V2 — Stage 05 proposed cable routing (top view, PCB shown on the chords)\nsolid lines = proposed paths, not verified lengths/connector orientations', fontsize=9)
plt.tight_layout(); plt.savefig('s5_routing.png', dpi=160); print('routing diagram written')
