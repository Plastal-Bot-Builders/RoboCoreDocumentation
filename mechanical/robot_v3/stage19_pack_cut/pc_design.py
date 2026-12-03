"""Pack-cutting stage feature generator (robot coordinates xr, y, z mm; frame z). Writes pc_features.json.

Feature = {name, group, target, plane YZ|XZ|XY, loops [{pts}|{c,r}], a, b}; see pc_fusion_lib.py for how a feature lands
in its target component. Groups are applied in order: join (fills, bosses, extensions) before cut (pockets, pilots).
Sources (measured on the exports, pc_survey*.py): P1 (y 64, z 77); left upright x -27.5..-23.5 with the MR85ZZ pocket
d8.1 (x -27.5..-24.85) and d5.3 bore; arm L cheek x -32..-28 (d4.9 dowel bore); arm R spline socket d4.6 x 22.5..26.4,
screw hole d2.2 x 26.4..32; jaws at xr +-10, y 141.8 in the current lift pose (+27 deg); head bottom plate z 83.04..86.79
(d6.2 counterbore to 84.84, d3.3 holes, 0.25 seats), jaw L top tube r 4.7 z 111.19..121 + top plate to 124.04 (M3 nut
pocket); gripper servo tab holes (10, 133.3) and (10, 161.1) on the top plate z 121..124, servo pocket y 135.5..158.8;
lift servo tab holes (y 44.7 / 72.5, z 77) through posts x 14.8..18.8; caster bridge inserts (+-44, 67/79) z 14.5..19.5
under a 1 mm cap (top z 20.5); PCB rear tabs z 49..52 over the bridge pads (top z 48.0); line sensor PCB holes at
xr +-25.8 (board model), posts with old d1.7 pilots at +-25.5 (z 14.5..20) above d2.5 floor holes (z 12.1..14.5).
"""
import json

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
F = []


def circ(u, v, r):
    return {'c': [u, v], 'r': r}


def poly(pts):
    return {'pts': [[round(float(a), 4), round(float(b), 4)] for a, b in pts]}


def feat(target, group, name, plane, loops, a, b):
    F.append(dict(target=target, group=group, name=name, plane=plane, loops=loops, a=a, b=b))


P1 = (64.0, 77.0)
FRAMES = ('tray', 'frame18')          # frame17 only if Fred wants the Stage 17 baseline changed too

# ---------------------------------------------------------------- 1. P1 left: 683ZZ like P2 (no MR85ZZ, no dowel)
feat('arm_L', 'cut', 'arm L 683ZZ pocket d7.1 x 3.0 from the outer face', 'YZ', [circ(P1[0], P1[1], 3.55)], -32.2, -29.0)
feat('arm_L', 'cut', 'arm L web d5.6 (boss reaches the inner ring)', 'YZ', [circ(P1[0], P1[1], 2.8)], -29.1, -27.9)
for fr in FRAMES:
    feat(fr, 'join', 'P1 left upright: MR85ZZ pocket and d5.3 bore filled', 'YZ', [circ(P1[0], P1[1], 4.15)], -27.5, -23.5)
    feat(fr, 'join', 'P1 left upright: d5.0 boss to the 683ZZ inner ring (x -29.0)', 'YZ', [circ(P1[0], P1[1], 2.5)], -29.0, -27.4)
    feat(fr, 'cut', 'P1 left upright: d3.4 for the M3x14 (nyloc inside)', 'YZ', [circ(P1[0], P1[1], 1.7)], -29.1, -23.4)

# ---------------------------------------------------------------- 2./3. jaw stubs thread into the head (M3x10 x 3)
JL, JR, JY = -10.0, 10.0, 141.8
for x, nm in ((JL, 'jaw L lower'), (JR, 'jaw R')):
    feat('head', 'join', '%s stub: d3.3 hole in the bottom plate and seat filled' % nm, 'XY', [circ(x, JY, 1.75)], 84.8, 86.79)
    feat('head', 'cut', '%s stub: d2.5 pilot through the plate (head stays in the d6.2 counterbore)' % nm, 'XY', [circ(x, JY, 1.25)], 84.7, 86.9)
feat('head', 'join', 'jaw L upper stub: M3 nut pocket and d3.3 bore filled', 'XY', [circ(JL, JY, 3.35)], 111.44, 124.04)
feat('head', 'cut', 'jaw L upper stub: d6.2 counterbore from the top to z 117.5', 'XY', [circ(JL, JY, 3.1)], 117.5, 124.2)
feat('head', 'cut', 'jaw L upper stub: d2.5 pilot in the tube (6 mm thread)', 'XY', [circ(JL, JY, 1.25)], 111.1, 117.6)

# ---------------------------------------------------------------- 5. lift arm R on the MG90S kit horn screw (PM2.5x4)
feat('arm_R', 'cut', 'arm R: d5.2 counterbore for the kit M2.5x4 pan head (face x 27.4)', 'YZ', [circ(P1[0], P1[1], 2.6)], 27.4, 32.2)
feat('arm_R', 'cut', 'arm R: d2.8 clearance through the 1.0 web', 'YZ', [circ(P1[0], P1[1], 1.4)], 26.3, 27.5)

# ---------------------------------------------------------------- 6. servo tabs on the kit self-tappers (2 x 8, pilot d1.7 >= 6 deep)
for fr in FRAMES:
    for nm, y0, y1, yh, yold in (('front', 40.5, 47.0, 44.7, 44.45), ('rear', 69.6, 75.8, 72.5, 72.55)):
        # post x 14.8..18.8 extended to x 21.2 (45 deg underside, prints without support)
        feat(fr, 'join', 'lift servo post %s extended to x 21.2' % nm, 'XZ', [poly([(18.7, 68.3), (21.2, 70.8), (21.2, 85.5), (18.7, 85.5)])], y0, y1)
        feat(fr, 'join', 'lift servo post %s: old pilot filled' % nm, 'YZ', [circ(yold, 77.0, 1.0)], 14.9, 18.8)
        feat(fr, 'cut', 'lift servo post %s: d1.7 pilot 6.4 deep on the tab hole' % nm, 'YZ', [circ(yh, 77.0, 0.85)], 14.7, 21.1)
for nm, yh, clip in (('front', 133.3, (130.5, 135.3)), ('rear', 161.1, (159.0, 163.9))):
    # D-shaped boss under the 3 mm top plate (stays out of the servo pocket y 135.5..158.8)
    import math
    pts = [(JR + 2.5 * math.cos(math.radians(t)), yh + 2.5 * math.sin(math.radians(t))) for t in range(0, 360, 15)]
    pts = [(x, min(max(y, clip[0]), clip[1])) for x, y in pts]
    feat('head', 'join', 'gripper servo tab %s: boss under the top plate (pilot 6 deep)' % nm, 'XY', [poly(pts)], 117.9, 121.2)
    feat('head', 'cut', 'gripper servo tab %s: d1.7 pilot to z 117.9' % nm, 'XY', [circ(JR, yh, 0.85)], 117.8, 124.2)

# gripper horn -> jaw R: Fred drills the horn holes to 2 mm and uses salvaged 2 mm self-tappers; the jaw pilots were d1.5
for x, y in ((15.66, 148.76), (18.18, 151.87)):
    feat('jaw_R', 'cut', 'jaw R horn screw pilot opened d1.5 -> d1.7 (%.2f, %.2f)' % (x, y), 'XY', [circ(x, y, 0.85)], 105.0, 111.3)

# ---------------------------------------------------------------- 4. front caster bridge (ball-caster): M3x10 tips need room above the inserts
for x in (44.0, -44.0):
    for y in (67.0, 79.0):
        feat('caster_bridge', 'cut', 'caster bridge: d3.4 through the cap above the insert (%+.0f, %.0f) for the M3x10 tip' % (x, y), 'XY',
             [circ(x, y, 1.7)], 19.4, 20.7)

# ---------------------------------------------------------------- 7a. ball-caster PCB rear corners M2x6: tip room in the bridge pads
for x, y in ((30.85, -26.95), (-30.95, -26.8)):
    feat('upper_bridge', 'cut', 'upper bridge pad: d2.2 tip room under the PCB rear tab (%+.2f, %.2f)' % (x, y), 'XY', [circ(x, y, 1.1)], 46.6, 48.1)

# ---------------------------------------------------------------- 7b. ball-caster line sensor on M3x10 at the real holes (xr +-25.8)
for x in (25.8, -25.8):
    xo = 25.5 if x > 0 else -25.5
    feat('tray', 'join', 'line sensor post: old d1.7 pilot at %+.1f filled' % xo, 'XY', [circ(xo, 40.1, 1.0)], 14.5, 20.0)
    feat('tray', 'cut', 'line sensor: floor hole at %+.1f opened to d3.4 (clearance)' % x, 'XY', [circ(x, 40.1, 1.7)], 12.0, 14.55)
    feat('tray', 'cut', 'line sensor post: d2.5 pilot at %+.1f to z 21.1 (6.0 thread)' % x, 'XY', [circ(x, 40.1, 1.25)], 14.5, 21.1)

# ---------------------------------------------------------------- 8. battery cradle screws (found in the Stage 18 review)
# the four M3x10 from below formed threads in the 4 mm floor (d2.5 holes since Stage 01D) AND the cradle, so they could
# not clamp; the rear saddle holes are already d3.4. Clearance d3.4 through the floor (ball-caster tray copy)
for x in (10.0, -10.0):
    for y in (-57.5, 22.5):
        feat('tray', 'cut', 'battery cradle screw clearance d3.4 through the floor (%+.0f, %.1f)' % (x, y), 'XY', [circ(x, y, 1.7)], 10.4, 14.6)

# ---------------------------------------------------------------- 19d: fixes from the Stage 19 review (4 Nov)
# lower jaw stubs: counterbore 1.8 -> 0.75 deep (screws move down 1.05 mm) = 3.0 mm of thread instead of 1.9
for x in (JL, JR):
    feat('head', 'join_d', 'lower stub %+.0f: counterbore 1.8 -> 0.75 deep (3.0 mm thread)' % x, 'XY', [circ(x, 141.765, 3.1)], 83.794, 84.844)
    feat('head', 'cut_d', 'lower stub %+.0f: d2.5 pilot through the new floor' % x, 'XY', [circ(x, 141.765, 1.25)], 83.69, 86.9)
# kit tab pilots back on the servo's 28.0 hole pitch (model holes: lift y 44.554 / 72.554, z 76.996; gripper x 10.004,
# y 133.211 / 161.211); plugs close the 27.8-pitch pilots and the old ones (and the 0.15 mm crescent at the post face)
for nm, yp, yh in (('front', 133.28, 133.211), ('rear', 161.18, 161.211)):     # names as in the 19a features
    feat('head', 'join_d', 'gripper tab %s: plug over the old pilots' % nm, 'XY', [circ(JR, yp, 1.2)], 117.9, 124.04)
    feat('head', 'cut_d', 'gripper tab %s: d1.7 pilot on the servo hole (10.004, %.3f)' % (nm, yh), 'XY', [circ(10.004, yh, 0.85)], 117.8, 124.2)
for fr in FRAMES:
    for nm, yp, yh in (('front', 44.65, 44.554), ('rear', 72.525, 72.554)):
        feat(fr, 'join_d', 'lift servo post %s: plug over the old pilots' % nm, 'YZ', [circ(yp, 77.0, 1.0)], 14.75, 21.1)
        feat(fr, 'cut_d', 'lift servo post %s: d1.7 pilot on the servo hole (y %.3f)' % (nm, yh), 'YZ', [circ(yh, 76.996, 0.85)], 14.7, 21.1)

# P2 right (pre-existing, found in the Stage 19 review): the M3x14's last 0.75 mm runs into the merged lift-servo cradle
# strut (x 14.75..18.75), so the nyloc cannot clamp the 683ZZ inner ring. Re-cut the Stage 10 rev4 tip relief at the end
# of the timeline (the strip that refilled it came later).
for fr in FRAMES:
    feat(fr, 'cut_e', 'P2 right: d4 tip relief in the cradle strut for the M3x14 (x 17.4..18.9)', 'YZ', [circ(64.9, 59.0, 2.0)], 17.4, 18.9)

# rear lift-servo post extension (19a) cut 0.4 mm into the MG90S output boss (r 6.0 about P1): give it the old post's
# boss relief, a d13 cylinder about P1 over the extension's x range (found by the Stage 19 review critic, 4 Nov)
for fr in FRAMES:
    feat(fr, 'cut_f', 'lift servo post rear: d13 relief about P1 for the servo output boss', 'YZ', [circ(64.0, 77.0, 6.5)], 18.6, 21.3)

# ---------------------------------------------------------------- 19e: from the report review (4 Nov)
# the lift servo goes in 2.7 mm left of its place and slides right (Stage 10 rev 4): on the way down its output boss
# (r 6.0 about P1, reaches y 70.0) hits the face of the y 72.5 post's extension (y 69.6) at 2..10 mm above its seat.
# Start that extension at y 70.5, like the old post face: a strip y 69.5..70.5 under the extension's own outline.
for fr in FRAMES:
    feat(fr, 'cut_g', 'lift servo post y 72.5: extension starts at y 70.5 (servo boss path on the way in)', 'XZ',
         [poly([(18.70, 68.25), (21.3, 70.85), (21.3, 85.6), (18.70, 85.6)])], 69.5, 70.5)
# F2 (pre-existing since Stage 01D/11): the front M3x10 of each upper-bridge pair (y -25.1) meets a 0.5 mm skin over
# its pilot, which is also 0.1 mm off the screw axis. One d2.5 pilot on the screw axis through the pad, each side.
feat('upper_bridge', 'cut_g', 'upper bridge: d2.5 pilot on the front M3x10 axis (+x side)', 'YZ', [circ(-25.1, 44.5, 1.25)], 27.5, 34.1)
feat('upper_bridge', 'cut_g', 'upper bridge: d2.5 pilot on the front M3x10 axis (-x side)', 'YZ', [circ(-25.1, 44.5, 1.25)], -34.1, -27.5)

json.dump(F, open(D + 'pc_features.json', 'w'), indent=0)
from collections import Counter
print('features', len(F))
print(Counter((f['target'], f['group']) for f in F))
