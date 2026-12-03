"""Concept drawing of the ultrasonic sensor housing read from Fred's sketch (IMG_2770): front, side, plan, and the
snap mechanism. Dimensions are the sensor-driven proposal; the chassis-side values are placeholders (see README)."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle
K, G, B, R = '#1b1b1b', '#9a9a9a', '#3b6fd6', '#d64b3b'
W, HB, HT, EW, EH = 58.0, 8.0, 34.0, 10.0, 40.0      # width, shoulder z, top edge z (between ears), ear width, ear top z
BOT = 46.0                                             # bottom edge width
FT_W, FT_H, FT_X = 8.0, 6.0, 17.0                      # feet (fixed hooks)
EYE_D, EYE_X, EYE_Z = 16.6, 13.0, 20.0
D, FACE_T, HOOK = 19.0, 3.0, 1.5                       # depth, face thickness, hook lip
fig, ax = plt.subplots(1, 3, figsize=(15, 6.2)); fig.patch.set_facecolor('white')
# ---- front
a = ax[0]
front = [(-BOT/2, 0), (BOT/2, 0), (W/2, HB), (W/2, 26), (W/2 - 2, EH), (W/2 - EW, EH), (W/2 - EW - 3, HT), (-(W/2 - EW - 3), HT), (-(W/2 - EW), EH), (-(W/2 - 2), EH), (-W/2, 26), (-W/2, HB)]
a.add_patch(Polygon(front, closed=True, fc='#e9e9e9', ec=K, lw=2))
for s in (-1, 1):
    a.add_patch(Rectangle((s*FT_X - FT_W/2, -FT_H), FT_W, FT_H, fc='#cfcfcf', ec=K, lw=1.5))
    a.add_patch(Circle((s*EYE_X, EYE_Z), EYE_D/2, fc='white', ec=K, lw=2)); a.add_patch(Circle((s*EYE_X, EYE_Z), 7.0, fc='#bfbfbf', ec=K, lw=1))
    a.add_patch(Rectangle((s*(W/2 - EW + 2.5) - 2.5, EH - 6.5), 5, 4, fc='white', ec=K, lw=1.2))   # ear window (release pad)
a.add_patch(Rectangle((-5.5, HT - 1), 11, 8, fc='#f6f6f6', ec=G, lw=1, ls='--'))                 # header pins through the top dip
a.text(0, HT + 9, 'sensor header\n(pins up, cable from above)', ha='center', fontsize=8, color=G)
a.text(0, -11, 'fixed hooks (into chassis slots)', ha='center', fontsize=8, color=R)
a.text(W/2 + 2, EH - 2, 'flexible ear latch\n(press to release)', fontsize=8, color=B, va='top')
a.set_title('Front (sensor face)'); a.set_xlim(-45, 50); a.set_ylim(-16, 52); a.set_aspect('equal'); a.axis('off')
# ---- side (looking from +x): housing hanging on the chassis wall
a = ax[1]
wall_t, wall_h = 4.0, 30.0   # placeholders
a.add_patch(Rectangle((0, -FT_H - 4), wall_t, wall_h + FT_H + 4, fc='#d9d9d9', ec=K, lw=1.5, hatch='//'))
a.text(wall_t + 1, -8, 'chassis wall\n(t = chassis_wall_thickness)', fontsize=8, color=G)
side = [(-D, 0), (-D, EH - 4), (-D + 4, EH), (-1.5, EH), (-1.5, 0)]                               # D profile: rounded front top
a.add_patch(Polygon(side, closed=True, fc='#e9e9e9', ec=K, lw=2))
a.add_patch(Rectangle((-D, EYE_Z - 8.3), FACE_T, 16.6, fc='white', ec=K, lw=1))                   # eye
a.add_patch(Rectangle((-D + FACE_T, EYE_Z - 10.2), 12, 20.4, fc='#bfbfbf', ec=K, lw=1))          # cans
a.add_patch(Rectangle((-D + FACE_T + 12, EYE_Z - 10.2), 1.6, 20.4, fc='#2f7d32', ec=K, lw=1))    # PCB
a.add_patch(Rectangle((-D + FACE_T + 12 + 1.6, EYE_Z + 7), 2.5, 8, fc=K))                        # header
a.add_patch(Polygon([(-1.5, 0), (-1.5, -FT_H), (wall_t + HOOK, -FT_H), (wall_t + HOOK, -FT_H + 2.0), (0.3, -FT_H + 2.0), (0.3, 0)], closed=True, fc=R, ec=K, lw=1.2))  # fixed hook through a slot
a.add_patch(Polygon([(-1.5, EH), (-1.5, wall_h - 4), (wall_t + 0.2, wall_h - 4), (wall_t + 0.2, wall_h + 2), (wall_t + 1.6, wall_h + 2), (wall_t + 1.6, wall_h - 1), (wall_t + 2.2, wall_h - 1), (wall_t + 2.2, wall_h + 4), (-1.5 + 0, wall_h + 4)], closed=True, fc=B, ec=K, lw=1.2, alpha=0.9))  # ear latch over the top edge
a.annotate('', xy=(-8, -2), xytext=(-20, 18), arrowprops=dict(arrowstyle='->', color=R, lw=1.5)); a.text(-30, 22, 'install: hooks in,\nrotate down\n(as sketched: "snap fit down")', fontsize=8, color=R)
a.text(-D - 14, wall_h + 6, 'latch nub =\nsnap_hook_engagement', fontsize=8, color=B)
a.set_title('Side section (hanging on the chassis wall)'); a.set_xlim(-46, 22); a.set_ylim(-16, 52); a.set_aspect('equal'); a.axis('off')
# ---- plan
a = ax[2]
plan = [(-W/2, 0), (W/2, 0), (W/2, -D + 3), (W/2 - 3, -D), (-(W/2 - 3), -D), (-W/2, -D + 3)]
a.add_patch(Polygon(plan, closed=True, fc='#e9e9e9', ec=K, lw=2))
a.add_patch(Rectangle((-22.7, -D + FACE_T), 45.4, 13.6 + 2.0, fc='white', ec=G, lw=1, ls='--'))   # pocket
for s in (-1, 1):
    a.add_patch(Circle((s*EYE_X, -D + FACE_T + 6), 8.0, fc='#bfbfbf', ec=K, lw=1))
    a.add_patch(Rectangle((s*FT_X - FT_W/2, 0), FT_W, 4 + HOOK, fc=R, ec=K, lw=1))
    a.add_patch(Rectangle((s*(W/2 - EW/2) - 2.5, -1.5), 5, 2.0, fc=B, ec=K, lw=1))
a.add_patch(Rectangle((-W/2 - 2, 0), W + 4, 4, fc='#d9d9d9', ec=K, lw=1, hatch='//'))
a.text(0, 7, 'chassis wall', ha='center', fontsize=8, color=G); a.text(0, -D - 4, 'housing_width = 58, housing_depth = 19', ha='center', fontsize=8)
a.set_title('Plan (from above)'); a.set_xlim(-45, 45); a.set_ylim(-30, 14); a.set_aspect('equal'); a.axis('off')
fig.suptitle('RoboCore ultrasonic sensor housing: concept read from the sketch (chassis-side sizes are placeholders)', fontsize=11)
fig.tight_layout(); fig.savefig('concept_housing.png', dpi=150); print('wrote concept_housing.png')
