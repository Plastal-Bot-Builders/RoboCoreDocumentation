"""Stage 03 static balance: mass table (estimates), CG, support reactions for the caster layouts. Lengths mm, masses g."""
import itertools
parts = [  # name, mass g, (x, y, z) CG, note
 ('Tray (printed, 84 cm3 PETG, ~100 % solid walls)', 100, (0, 0.5, 22.3), 'API centroid'),
 ('18650 cells x3', 141, (0, -27.9, 24.7), 'API centroid'),
 ('Battery cradle (15.6 cm3)', 18, (0, -26.3, 16.6), 'API centroid'),
 ('Upper bridge (3.4 cm3)', 4, (0, -30.0, 39.0), 'API centroid'),
 ('DG01D-E motors x2 (30 g each)', 60, (0, -27.0, 28.0), 'API centroid, +-49.1'),
 ('Wheels + tyres x2', 38, (0, 0.0, 28.0), 'API centroid, +-68'),
 ('Controller board (hidden, on the top chords)', 25, (0, -1.0, 54.2), 'hidden body centroid'),
 ('Line sensor PCB', 6, (0, 42.1, 10.5), 'API centroid'),
 ('HC-SR04 + housing (nose)', 15, (0, 70.0, 35.0), 'hidden body centroid'),
 ('Shoulder servo MG90S', 13, (-5, 58.4, 77.0), 'API centroid'),
 ('Crossbar + servo seat (hidden)', 5, (0, 55.0, 65.0), 'estimate'),
 ('Wiring, fasteners', 15, (0, 0.0, 30.0), 'estimate'),
 ('Casters x2 (8 g) + carriers (7.7 + 3.0 g)', 27, (0, -5.0, 14.0), 'this stage'),
]
ARM = [('Arm + wrist servo + jaws, stretched forward', 25, (0, 125.0, 92.0), 'hidden bodies'), ('Payload in the gripper', 20, (0, 155.0, 87.0), 'assumed 20 g')]
def cg(ps):
    m = sum(p[1] for p in ps); return m, tuple(sum(p[1]*p[2][k] for p in ps)/m for k in range(3))
out = []
out.append('%-50s %5s %7s %7s %7s  %s' % ('part', 'g', 'x', 'y', 'z', 'source'))
for p in parts: out.append('%-50s %5d %7.1f %7.1f %7.1f  %s' % (p[0], p[1], *p[2], p[3]))
m0, c0 = cg(parts); out.append('TOTAL (driving, no arm) %d g, CG (%.1f, %.1f, %.1f)' % (m0, *c0))
m1, c1 = cg(parts + ARM); out.append('TOTAL (arm forward + payload) %d g, CG (%.1f, %.1f, %.1f)' % (m1, *c1))
m2, c2 = cg(parts + [('Arm stowed up', 25, (0, 70.0, 150.0), ''), ('Payload', 20, (0, 75.0, 150.0), '')]); out.append('TOTAL (arm stowed up + payload) %d g, CG (%.1f, %.1f, %.1f)' % (m2, *c2))
out.append('')
# reactions: wheels at y 0 (x +-68), rear caster at y YR, front caster at y YF. Robot rests on wheels + the caster the CG leans to.
def react(m, c, YF, YR, label):
    y = c[1]
    if y <= 0:
        Rc = m * (-y) / (-YR); out.append('%-36s CG y %6.1f -> rests on the REAR caster: caster %5.1f g (%4.1f %%), wheels %5.1f g (%4.1f %%)' % (label, y, Rc, 100*Rc/m, m-Rc, 100*(m-Rc)/m))
    else:
        Rc = m * y / YF; out.append('%-36s CG y %6.1f -> rests on the FRONT caster: caster %5.1f g (%4.1f %%), wheels %5.1f g (%4.1f %%)' % (label, y, Rc, 100*Rc/m, m-Rc, 100*(m-Rc)/m))
    return Rc
out.append('--- two casters on the centreline: front y 73, rear y -82.5')
for (m, c, lab) in ((m0, c0, 'driving'), (m1, c1, 'arm forward + payload'), (m2, c2, 'arm stowed up')): react(m, c, 73.0, -82.5, lab)
# tipping without a front caster: forward deceleration that lifts the rear caster = g * (|y_cg|)/z_cg
import math
for (m, c, lab) in ((m0, c0, 'driving'), (m2, c2, 'arm stowed up')):
    out.append('%-36s no front support: nose-dives when braking harder than %.2f g (CG y %.1f, z %.1f)' % (lab, (-c[1])/c[2] if c[1] < 0 else 0.0, c[1], c[2]))
out.append('')
out.append('--- four casters at the corners (front pair at +-44, 73 under the prongs; rear pair at +-42, -72):')
for (m, c, lab) in ((m0, c0, 'driving'), (m1, c1, 'arm forward + payload')):
    y = c[1]
    if y <= 0: Rc = m * (-y) / 72.0; out.append('%-36s rear pair carries %5.1f g (%4.1f %%) = %4.1f g each; wheels %4.1f %%' % (lab, Rc, 100*Rc/m, Rc/2, 100*(m-Rc)/m))
    else: Rc = m * y / 73.0; out.append('%-36s front pair carries %5.1f g (%4.1f %%) = %4.1f g each; wheels %4.1f %%' % (lab, Rc, 100*Rc/m, Rc/2, 100*(m-Rc)/m))
# wheel-lift margin for corner casters: CG must stay between the diagonals wheel-L -> caster-R and wheel-R -> caster-L
def xlim(yc, cx, cy):   # x of the diagonal from wheel (-68,0) to caster (cx, cy) at height yc
    return -68 + (yc / cy) * (cx + 68)
out.append('wheel-lift margin (lateral CG offset that unloads a drive wheel): corner rear pair %.0f mm, corner front pair %.0f mm, centreline casters: none (rocking axis = wheel axle)' % (abs(xlim(c0[1], 42, -72)), abs(xlim(5.0, 44, 73))))
# roll from floor unevenness delta under one of a pair
out.append('roll from a 2 mm step under one caster of a pair: rear pair %.2f deg (84 mm apart), front pair %.2f deg (88 mm apart); centreline caster: 0 (pure pitch %.2f deg over 155 mm)' % (math.degrees(math.atan(2/84)), math.degrees(math.atan(2/88)), math.degrees(math.atan(2/155.5))))
print('\n'.join(out))
