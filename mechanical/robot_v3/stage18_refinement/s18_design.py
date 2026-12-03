"""Stage 18 feature generator (robot frame coordinates xr, y, z in mm = Stage 17 world positions).

Every feature is a planar profile extruded between two offsets along one axis:
  plane 'YZ': profile (y, z), extruded along x from a to b
  plane 'XZ': profile (x, z), extruded along y from a to b
  plane 'XY': profile (x, y), extruded along z from a to b
Profiles are lists of loops; loop 0 is the outer boundary, further loops are holes. Circles are {'c': [u, v], 'r': r}.
group: 'cut1' (before the joins), 'join', 'cut2' (after the joins), 'wedgeA'/'wedgeB' (intersection pair), 'bridge_*', 'deck_*'.
Writes s18_features.json and review plots. Pure python + shapely (no CAD kernel).
"""
import json
import math
import sys
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
F = []


def poly(pts):
    return {'pts': [[round(float(a), 4), round(float(b), 4)] for a, b in pts]}


def circ(u, v, r):
    return {'c': [u, v], 'r': r}


def feat(name, group, plane, loops, a, b, mirror=True, comp='frame'):
    """mirror: also emit the x-mirrored copy (YZ: the extent flips; XZ/XY: the profile flips)."""
    F.append(dict(name=name + (' R' if mirror else ''), group=group, plane=plane, loops=loops, a=a, b=b, comp=comp))
    if mirror:
        if plane == 'YZ':
            F.append(dict(name=name + ' L', group=group, plane=plane, loops=loops, a=-b, b=-a, comp=comp))
        else:
            ml = []
            for lp in loops:
                if 'c' in lp:
                    ml.append(circ(-lp['c'][0], lp['c'][1], lp['r']))
                else:
                    ml.append(poly([(-u, v) for u, v in lp['pts']][::-1]))
            F.append(dict(name=name + ' L', group=group, plane=plane, loops=ml, a=a, b=b, comp=comp))


def hexagon(cu, cv, af, corners_along_v=True):
    R = af / math.sqrt(3.0)
    off = 90.0 if corners_along_v else 0.0
    return [(cu + R * math.cos(math.radians(off + 60 * k)), cv + R * math.sin(math.radians(off + 60 * k))) for k in range(6)]


# ---------------------------------------------------------------- cut1: clear what the joins would collide with
for nm, (cy, cz, spans) in {'old collar front': (71.5, 12.0, [(40.75, 41.85), (51.98, 53.08)]),
                            'old collar rear': (-75.5, 12.5, [(47.22, 48.32), (58.45, 59.55)])}.items():
    for k, (a, b) in enumerate(spans):
        feat('cut1 %s %d' % (nm, k), 'cut1', 'YZ', [circ(cy, cz, 3.9)], a, b)
feat('cut1 old board tab front', 'cut1', 'XY', [poly([(27.4, 17.9), (34.2, 17.9), (34.2, 31.1), (27.4, 31.1)])], 45.9, 52.1)
feat('cut1 old board tab rear', 'cut1', 'XY', [poly([(27.4, -31.4), (34.2, -31.4), (34.2, -22.2), (27.4, -22.2)])], 48.9, 52.1)
feat('cut1 old rear band wall', 'cut1', 'XY', [poly([(-34.1, -84.05), (34.1, -84.05), (34.1, -81.45), (-34.1, -81.45)])], 14.5, 24.6, mirror=False)
feat('cut1 switch notch (right side frame)', 'cut1', 'XY', [poly([(34.1, -23.0), (37.8, -23.0), (37.8, -11.9), (34.1, -11.9)])], 44.0, 52.1, mirror=False)
feat('cut1 upright post notch for the line sensor PCB', 'cut1', 'XY', [poly([(23.0, 28.7), (30.5, 28.7), (30.5, 53.6), (23.0, 53.6)])], 14.52, 16.3)

# ---------------------------------------------------------------- join: corners (Fred's faceted profiles moved up 4.5, filled down)
FRONT_TOP = [(64.15, 29.0), (68.9, 31.74), (74.1, 31.74), (83.4, 26.37), (86.0, 21.87)]
feat('join front rib swept +4.5', 'join', 'YZ', [poly([(56.2, 10.5), (56.2, 29.0)] + FRONT_TOP + [(86.0, 10.5)])], 34.0, 40.8)
feat('join front wall swept +4.5, 4 mm thick', 'join', 'YZ', [poly([(55.0, 10.5), (55.0, 29.0)] + FRONT_TOP + [(86.0, 10.5)])], 53.03, 57.03)
feat('join front well back wall +4.5', 'join', 'YZ', [poly([(56.2, 24.4), (58.45, 24.4), (58.45, 29.0), (56.2, 29.0)])], 40.7, 53.1)
feat('join front well end wall +4.5', 'join', 'YZ', [poly([(84.55, 10.5), (86.0, 10.5), (86.0, 21.87), (84.55, 24.38)])], 40.7, 53.1)
REAR_TOP = [(-90.8, 21.83), (-87.34, 27.83), (-78.96, 32.67)]
feat('join rear rib swept +4.5', 'join', 'YZ', [poly([(-90.8, 10.5)] + REAR_TOP + [(-72.06, 32.62), (-65.0, 28.4), (-65.0, 10.5)])], 40.47, 47.27)
feat('join rear wall swept +4.5, 4 mm thick, facet run out', 'join', 'YZ',
     [poly([(-90.8, 10.5)] + REAR_TOP + [(-72.04, 32.67), (-57.91, 24.5), (-57.91, 10.5)])], 59.5, 63.55)
feat('join rear well end wall +4.5', 'join', 'YZ', [poly([(-90.8, 10.5), (-88.55, 10.5), (-88.55, 25.73), (-90.8, 21.83)])], 47.17, 59.6)
for nm, (cy, cz, spans) in {'front': (71.5, 16.5, [(40.8, 41.8), (52.03, 53.03)]),
                            'rear': (-75.5, 17.0, [(47.27, 48.27), (58.5, 59.5)])}.items():
    for k, (a, b) in enumerate(spans):
        feat('join new collar %s %d' % (nm, k), 'join', 'YZ', [circ(cy, cz, 3.75)], a, b)

# ---------------------------------------------------------------- join: motor pads up 4.5, old holes filled
feat('join motor pad +4.5', 'join', 'YZ', [poly([(-27.0, 40.4), (-13.0, 40.4), (-13.0, 45.0), (-27.0, 45.0)])], 37.75, 40.45)
for z in (19.1, 36.9):
    feat('join fill old insert pocket + nut trap z%.1f' % z, 'join', 'YZ', [circ(-20.0, z, 3.35)], 34.15, 40.45)
feat('join fill old bridge screw hole y-25.1', 'join', 'YZ', [circ(-25.1, 44.5, 1.8)], 34.15, 37.85)

# ---------------------------------------------------------------- join: line sensor recess filled around the opening
OPEN = [(-23.15, 42.38), (-23.5, 42.74), (-23.5, 53.0), (23.5, 53.0), (23.5, 42.03), (23.27, 41.71), (23.08, 41.36), (22.94, 41.0),
        (22.84, 40.61), (22.8, 40.22), (22.81, 39.83), (22.87, 39.44), (22.98, 39.06), (23.14, 38.7), (23.35, 38.37), (23.6, 38.06),
        (23.88, 37.79), (24.2, 37.56), (24.55, 37.37), (24.92, 37.23), (25.3, 37.14), (25.3, 29.5), (-25.3, 29.5), (-25.3, 36.64),
        (-24.81, 36.74), (-24.35, 36.92), (-23.91, 37.16), (-23.51, 37.45), (-23.16, 37.81), (-22.86, 38.2), (-22.62, 38.64),
        (-22.44, 39.11), (-22.34, 39.6), (-22.3, 40.09), (-22.34, 40.59), (-22.44, 41.08), (-22.61, 41.55), (-22.85, 41.98)]
feat('join line sensor recess filled (opening kept)', 'join', 'XY',
     [poly([(-30.3, 28.45), (30.3, 28.45), (30.3, 53.55), (-30.3, 53.55)]), poly(OPEN)], 10.5, 12.05, mirror=False)

# ---------------------------------------------------------------- wedges for the PCB front corners (intersection of two prisms)
feat('wedge PCB front corner A', 'wedgeA', 'YZ', [poly([(23.5, 44.0), (32.5, 44.0), (32.5, 29.5), (23.5, 38.5)])], 27.6, 34.25)
feat('wedge PCB front corner B', 'wedgeB', 'XZ', [poly([(27.6, 44.0), (34.25, 44.0), (34.25, 26.4), (27.6, 33.0)])], 23.5, 32.5)

# ---------------------------------------------------------------- join: rear box side frames, gap fills, rear face, deck ledges
SF = [(-84.0, 10.5), (-50.0, 10.5), (-50.0, 23.4), (-64.5, 23.4), (-64.5, 41.6), (-50.0, 41.6), (-50.0, 46.0), (-44.0, 52.0),
      (-74.0, 52.0), (-84.0, 42.0)]
W2 = [(-68.5, 46.0), (-74.34, 46.0), (-80.2, 40.14), (-80.2, 27.0)]
feat('join rear box side frame (motor portal + 45 deg end)', 'join', 'YZ', [poly(SF), poly(W2)], 34.2, 37.8)
feat('join rear corner fill side frame to rib', 'join', 'YZ', [poly([(-84.0, 10.5), (-65.3, 10.5), (-65.3, 23.4), (-84.0, 23.4)])], 37.75, 40.52)


def warren(x0, x1, zb, zt, nodes_b, nodes_t, w):
    band = box(x0, zb, x1, zt)
    seq = sorted([(x, zb) for x in nodes_b] + [(x, zt) for x in nodes_t])
    struts = unary_union([LineString([seq[i], seq[i + 1]]).buffer(w / 2.0, cap_style=2) for i in range(len(seq) - 1)])
    win = band.difference(struts)
    return [g for g in (win.geoms if hasattr(win, 'geoms') else [win]) if g.area > 8]


FACE = [(-40.47, 10.5), (40.47, 10.5), (40.47, 28.0), (37.8, 30.67), (37.8, 42.0), (-37.8, 42.0), (-37.8, 30.67), (-40.47, 28.0)]
WIN = warren(-30.0, 30.0, 15.0, 29.5, [-30.0, -10.0, 10.0, 30.0], [-20.0, 0.0, 20.0], 3.5)   # lockup band z 29.5..42 above
win_loops = []
for g in WIN:
    g = g.buffer(-1.0, join_style=1).buffer(1.0, join_style=1).simplify(0.05)     # r 1 corners like the side frames
    win_loops.append(poly(list(g.exterior.coords)[:-1]))
feat('join rear face (Warren band, lockup band)', 'join', 'XZ', [poly(FACE)] + win_loops, -87.0, -84.0, mirror=False)
feat('join deck ledge front', 'join', 'XZ', [poly([(29.3, 38.0), (34.25, 38.0), (34.25, 29.05), (29.3, 34.0)])], -50.0, -45.2)
feat('join deck ledge rear', 'join', 'XZ', [poly([(29.3, 38.0), (34.25, 38.0), (34.25, 29.05), (29.3, 34.0)])], -73.2, -65.0)
feat('join deck ledge on the rear face', 'join', 'YZ', [poly([(-84.05, 38.0), (-81.0, 38.0), (-81.0, 34.0), (-84.05, 30.95)])], -34.25, 34.25, mirror=False)

# ---------------------------------------------------------------- cut2: bores, nut pockets, tunnels, inserts, pilots
feat('cut2 front bore', 'cut2', 'YZ', [circ(71.5, 16.5, 2.65)], 33.9, 57.2)
feat('cut2 rear bore', 'cut2', 'YZ', [circ(-75.5, 17.0, 2.65)], 40.3, 63.7)
feat('cut2 front nut pocket (from inside, corners up/down)', 'cut2', 'YZ', [poly(hexagon(71.5, 16.5, 8.1))], 33.9, 38.9)
feat('cut2 rear nut tunnel (from inside the rear box)', 'cut2', 'YZ', [poly(hexagon(-75.5, 17.0, 8.1))], 34.1, 45.37)
for z in (23.6, 41.4):
    feat('cut2 motor insert pocket z%.1f' % z, 'cut2', 'YZ', [circ(-20.0, z, 1.95)], 35.35, 40.5)
    feat('cut2 motor screw clearance z%.1f' % z, 'cut2', 'YZ', [circ(-20.0, z, 1.6)], 34.1, 35.4)
feat('cut2 bridge lower screw hole', 'cut2', 'YZ', [circ(-33.0, 38.5, 1.7)], 34.1, 37.9)
feat('cut2 line sensor screw clearance in the floor', 'cut2', 'XY', [circ(25.5, 40.1, 1.2)], 10.4, 14.6)
feat('cut2 line sensor pilot in the post', 'cut2', 'XY', [circ(25.5, 40.1, 0.85)], 16.2, 21.0)
F.append(dict(name='cut2 PCB front pilot R', group='cut2', plane='XY', loops=[circ(30.6, 26.25, 0.85)], a=38.0, b=44.1, comp='frame'))
F.append(dict(name='cut2 PCB front pilot L', group='cut2', plane='XY', loops=[circ(-30.5, 26.65, 0.85)], a=38.0, b=44.1, comp='frame'))
for y in (-47.6, -69.1):
    feat('cut2 deck screw pilot y%.1f' % y, 'cut2', 'XY', [circ(31.75, y, 1.25)], 32.0, 38.1)

# ---------------------------------------------------------------- cut3: line sensor inserted from below (found in the assembly check)
F.append(dict(name='cut3 floor opening to the line sensor PCB outline (insert from below)', group='cut3', plane='XY',
              loops=[poly([(-30.3, 28.85), (30.3, 28.85), (30.3, 53.35), (-30.3, 53.35)])], a=10.4, b=14.6, comp='frame'))
for nm, x in (('R', 25.5), ('L', -25.5)):
    F.append(dict(name='cut3 line sensor pilot deepened %s' % nm, group='cut3', plane='XY', loops=[circ(x, 40.1, 0.85)], a=20.9, b=25.6, comp='frame'))

# ---------------------------------------------------------------- cut4: fixes from the assembly check on the exported frame
# the motor (can + encoder block through the side-frame portal) must slide in along -x: remove the rear wall's facet run-out
# and lower the arch-foot wall (and the root of its flare) to z 19.5 over the motor's y range; rear nuts need a floor channel
feat('cut4 motor path: arch foot lowered to z 19.5, facet run-out removed', 'cut4', 'XY',
     [poly([(59.4, -65.65), (64.7, -65.65), (64.7, -32.0), (59.4, -32.0)])], 19.5, 33.0)
feat('cut4 motor path: thickening slab beyond the pod', 'cut4', 'XY', [poly([(62.1, -65.65), (63.6, -65.65), (63.6, -57.8), (62.1, -57.8)])], 10.4, 19.6)
feat('cut4 rear nut approach channel in the floor', 'cut4', 'XY', [poly([(21.5, -79.65), (34.25, -79.65), (34.25, -71.35), (21.5, -71.35)])], 12.25, 14.6)

# ---------------------------------------------------------------- join2 / cut5: Fred's purchasable packs only (M3x10, M3x14, M3x25, M2x6)
# deck: M3x10 thread-forming (head on the counterbore floor z 40.2, tip z 30.2) -> ledges 4 mm deeper, pilots to z 29.7
feat('join2 deck ledge deepened front (M3x10)', 'join2', 'XZ', [poly([(29.3, 38.0), (34.25, 38.0), (34.25, 25.05), (29.3, 30.0)])], -50.0, -45.2)
feat('join2 deck ledge deepened rear (M3x10)', 'join2', 'XZ', [poly([(29.3, 38.0), (34.25, 38.0), (34.25, 25.05), (29.3, 30.0)])], -73.2, -65.0)
# line sensor: M3x10 thread-forming from below through the PCB's 3.2 holes into 6 mm bosses on the upright posts
feat('join2 line sensor boss (M3x10)', 'join2', 'XY', [circ(25.5, 40.1, 3.0)], 16.3, 25.5)
for y in (-47.6, -69.1):
    feat('cut5 deck pilot y%.1f deepened (M3x10)' % y, 'cut5', 'XY', [circ(31.75, y, 1.25)], 29.7, 38.1)
feat('cut5 line sensor pilot 2.5 (M3x10)', 'cut5', 'XY', [circ(25.5, 40.1, 1.25)], 16.2, 25.3)

# ---------------------------------------------------------------- cut6 (18g): fixes from the 18f check (heads split from shanks)
# deck screw heads (ISO 7380 M3, dk 5.7) reach xr 34.6; the side frames start at 34.2 -> 0.41 mm3 into the frame at each
# corner (hidden in 18d, when a thread overlap counted as expected): a 3.1 relief round each seat, above the ledge
for y in (-47.6, -69.1):
    feat('cut6 deck screw head relief y%.1f' % y, 'cut6', 'XY', [circ(31.75, y, 3.1)], 40.2, 42.3)
# line sensor PCB (z 14.79..16.30) still met a 0.7 mm sliver of each upright post (x 22.3..23.0) -> 3.46 mm3; the M3
# heads under the PCB touched the same sliver: widen the cut1 notch inwards to x 21.5
feat('cut6 line sensor post notch widened', 'cut6', 'XY', [poly([(21.5, 28.7), (30.5, 28.7), (30.5, 53.6), (21.5, 53.6)])], 14.4, 16.3)

# join3 / cut7 (18g): the line sensor PCB holes are 3.2 at xr +-25.8 (measured on the board model), not +-25.5: the old M2
# screws had the slack to hide 0.3 mm, an M3 does not (0.75 mm3 into the board). Fill the 25.5 pilots, boss + pilot at 25.8
feat('join3 line sensor pilot at 25.5 filled', 'join3', 'XY', [circ(25.5, 40.1, 1.3)], 16.3, 25.3)
feat('join3 line sensor boss at 25.8', 'join3', 'XY', [circ(25.8, 40.1, 3.0)], 16.3, 25.5)
feat('cut7 line sensor pilot 2.5 at 25.8', 'cut7', 'XY', [circ(25.8, 40.1, 1.25)], 16.2, 25.3)

# cut8 (18g): the motor slide-out test still met the frame from 8 mm of travel on: a foot behind the drive wheel just
# outboard of the cut4 strip (xr 64.7..72.47, y -35.15..-32.0, up to z 24.5) under the gearbox (bottom z 20.0): lower
# it to z 19.5 like cut4
feat('cut8 motor path: outer foot behind the drive wheel lowered to z 19.5', 'cut8', 'XY', [poly([(64.6, -35.6), (73.0, -35.6), (73.0, -31.9), (64.6, -31.9)])], 19.5, 33.0)

# cut9 (18g): the relief floor (z 40.2) was level with the deck seat, so a deck printed 0.1 mm thin would leave the head on
# the frame and the deck loose: relief floor 0.7 mm lower than the seat
for y in (-47.6, -69.1):
    feat('cut9 deck screw head relief deepened y%.1f' % y, 'cut9', 'XY', [circ(31.75, y, 3.1)], 39.5, 40.3)

# join4 (18h, from the adversarial review): the right motor's upper insert pocket (z 41.4, crown 43.35) sat only 0.65 mm
# under the switch notch floor (z 44.0) over x 35.4..37.75 -> pressing the insert could bulge or crack it. Raise the notch
# floor to the motor pad top (z 45) over the insert, clear of the switch (its body ends at xr 35.48): roof 1.65 mm
F.append(dict(name='join4 motor insert roof R (switch notch floor to z 45 over the insert)', group='join4', plane='XY',
              loops=[poly([(35.6, -22.2), (37.8, -22.2), (37.8, -17.8), (35.6, -17.8)])], a=43.95, b=45.0, comp='frame'))

# join4 / cut10 (18h, adversarial review): the lower bridge screw hole (d3.4 at y -33, z 38.5) sits in a 5 mm Warren
# diagonal of each side frame (0.44 mm to the rear window, head over the window): d8 pad through the side frame, hole re-cut
feat('join4 bridge lower screw pad d8 (side frame)', 'join4', 'YZ', [circ(-33.0, 38.5, 4.0)], 34.2, 37.8)
feat('cut10 bridge lower screw hole re-cut d3.4', 'cut10', 'YZ', [circ(-33.0, 38.5, 1.7)], 34.1, 37.9)
# battery cradle screws (M3x10 from below) formed threads in the 4 mm floor AND the cradle, so they could not clamp (the
# floor holes were d2.5 pilots since Stage 01D/11): d3.4 clearance through the floor
for x in (10.0, -10.0):
    for y in (-57.5, 22.5):
        F.append(dict(name='cut10 cradle screw clearance d3.4 through the floor (%+.0f, %.1f)' % (x, y), group='cut10', plane='XY',
                      loops=[circ(x, y, 1.7)], a=10.4, b=14.6, comp='frame'))

# join5 / cut10 more (18h, adversarial printability review; the project rule is 'everything flat, no supports'):
# - line sensor PCB seat (post undersides at z 16.3) hung over the opened floor, held only at y 53.6 (17 mm cantilever,
#   5.8 mm above the bed): a rib along each post seat to a riser on the floor in front of the opening makes it a ~25 mm
#   bridge. Right rib stays at x >= 25.0 (two small parts on the board top at x 21.4..24.8, y 32.7..34.7)
F.append(dict(name='join5 line sensor seat bridge rib R', group='join5', plane='XY', loops=[poly([(25.0, 28.0), (29.3, 28.0), (29.3, 37.6), (25.0, 37.6)])],
              a=16.3, b=17.8, comp='frame'))
F.append(dict(name='join5 line sensor seat bridge riser R', group='join5', plane='XY', loops=[poly([(25.0, 28.0), (29.3, 28.0), (29.3, 28.8), (25.0, 28.8)])],
              a=14.4, b=16.4, comp='frame'))
F.append(dict(name='join5 line sensor seat bridge rib L', group='join5', plane='XY', loops=[poly([(-29.3, 28.0), (-22.3, 28.0), (-22.3, 37.1), (-29.3, 37.1)])],
              a=16.3, b=17.8, comp='frame'))
F.append(dict(name='join5 line sensor seat bridge riser L', group='join5', plane='XY', loops=[poly([(-29.3, 28.0), (-22.3, 28.0), (-22.3, 28.8), (-29.3, 28.8)])],
              a=14.4, b=16.4, comp='frame'))
# - the right switch notch left the side frame's top chord a 16.65 mm cantilever: vertical web behind the notch
F.append(dict(name='join5 switch notch: web under the top chord (R side frame)', group='join5', plane='YZ',
              loops=[poly([(-11.9, 25.0), (-10.4, 25.0), (-10.4, 46.5), (-11.9, 46.5)])], a=34.2, b=37.8, comp='frame'))
# - M5 nut pockets / tunnels were 8.1 AF for an 8.0 nut (0.05 mm a side; printed horizontal holes come out undersize)
feat('cut10 front nut pocket 8.4 AF', 'cut10', 'YZ', [poly(hexagon(71.5, 16.5, 8.4))], 33.9, 38.9)
feat('cut10 rear nut tunnel 8.4 AF', 'cut10', 'YZ', [poly(hexagon(-75.5, 17.0, 8.4))], 34.1, 45.37)
# - first-layer slivers (0.4 / 0.2 mm) left at the ends of the floor opening by the old recess fill
for y0, y1 in ((28.3, 28.86), (53.34, 53.9)):
    F.append(dict(name='cut10 floor opening end sliver y %.2f..%.2f' % (y0, y1), group='cut10', plane='XY',
                  loops=[poly([(-30.3, y0), (30.3, y0), (30.3, y1), (-30.3, y1)])], a=10.4, b=12.15, comp='frame'))

# ---------------------------------------------------------------- bridge (separate part, same coordinates)
F.append(dict(name='bridge join: fill the old lockup on the rear face', group='bridge_join', plane='XZ',
              loops=[poly([(-27.6, 34.4), (27.6, 34.4), (27.6, 48.6), (-27.6, 48.6)])], a=-35.5, b=-34.9, comp='bridge'))
feat('bridge cut: pads above the bar under the PCB', 'bridge_cut1', 'XY', [poly([(26.9, -30.4), (34.1, -30.4), (34.1, -23.9), (26.9, -23.9)])], 41.0, 49.5, comp='bridge')
F.append(dict(name='bridge join: rear PCB tab R', group='bridge_join2', plane='XY', loops=[poly([(28.4, -29.6), (33.4, -29.6), (33.4, -24.2), (28.4, -24.2)])], a=40.9, b=44.0, comp='bridge'))
F.append(dict(name='bridge join: rear PCB tab L', group='bridge_join2', plane='XY', loops=[poly([(-33.5, -29.6), (-28.6, -29.6), (-28.6, -24.2), (-33.5, -24.2)])], a=40.9, b=44.0, comp='bridge'))
F.append(dict(name='bridge cut: handle opening down to z 41 (USB-C, XT30 lead)', group='bridge_cut2', plane='XZ',
              loops=[poly([(-19.0, 41.0), (19.0, 41.0), (22.0, 44.0), (22.0, 52.0), (-22.0, 52.0), (-22.0, 44.0)])], a=-39.1, b=-28.0, comp='bridge'))
F.append(dict(name='bridge cut: rear PCB pilot R', group='bridge_cut2', plane='XY', loops=[circ(30.85, -26.95, 0.85)], a=40.4, b=44.1, comp='bridge'))
F.append(dict(name='bridge cut: rear PCB pilot L', group='bridge_cut2', plane='XY', loops=[circ(-30.95, -26.8, 0.85)], a=40.4, b=44.1, comp='bridge'))
feat('bridge cut: lower screw pilot', 'bridge_cut2', 'YZ', [circ(-33.0, 38.5, 1.25)], 24.0, 34.15, comp='bridge')
# PCB rear corners now M2x6 (pack rule): pilots at least 5 mm deep below the PCB seat (z 44)
F.append(dict(name='bridge cut: rear PCB pilot R deepened (M2x6)', group='bridge_cut3', plane='XY', loops=[circ(30.85, -26.95, 0.85)], a=38.9, b=44.1, comp='bridge'))
F.append(dict(name='bridge cut: rear PCB pilot L deepened (M2x6)', group='bridge_cut3', plane='XY', loops=[circ(-30.95, -26.8, 0.85)], a=38.9, b=44.1, comp='bridge'))

# ---------------------------------------------------------------- deck (separate part)
DECK = [(-34.0, -42.0), (-17.0, -42.0), (-17.0, -48.0), (-5.5, -48.0), (-5.5, -42.0), (34.0, -42.0), (34.0, -50.3), (23.5, -50.3),
        (23.5, -64.7), (34.0, -64.7), (34.0, -83.8), (-34.0, -83.8), (-34.0, -64.7), (-23.5, -64.7), (-23.5, -50.3), (-34.0, -50.3)]
holes = []
for x in (-20.0, -12.0, 12.0, 20.0):
    for y in (-46.0, -54.0, -62.0, -70.0, -78.0):
        if (x, y) == (-12.0, -46.0):
            continue
        holes.append(circ(x, y, 2.4))
for x in (-28.0, 28.0):
    holes.append(circ(x, -78.0, 2.4))
SCREWS = [(31.75, -47.6), (-31.75, -47.6), (31.75, -69.1), (-31.75, -69.1)]
for x, y in SCREWS:
    holes.append(circ(x, y, 1.7))
F.append(dict(name='deck plate (Technic/M4 grid 8 mm, 4 mm thick)', group='deck_body', plane='XY', loops=[poly(DECK)] + holes, a=38.0, b=42.0, comp='deck'))
F.append(dict(name='deck counterbores M3 button', group='deck_cut', plane='XY', loops=[circ(x, y, 3.1) for x, y in SCREWS], a=40.2, b=42.1, comp='deck'))
# one counterbore per feature (a multi-circle loop list reads as outer + holes, so only the first got cut in Fusion)
for k, (x, y) in enumerate(SCREWS[1:]):
    F.append(dict(name='deck counterbore %d (x %.2f y %.1f)' % (k + 2, x, y), group='deck_cut2', plane='XY', loops=[circ(x, y, 3.1)], a=40.2, b=42.1, comp='deck'))
# 2026-11-03: Fred replaced the front-right round counterbore with a square step open to the edge and the motor notch
# (Extrude3: xr 28.65..34.0, y -50.3..-44.5, floor z 40.2), because the round one broke through both edges. The other
# three seats follow his shape (open edges overshoot 0.5 mm into air; the rear steps run to the notch at y -64.7)
F.append(dict(name='deck seat front L (as Fred front R)', group='deck_cut3', plane='XY', loops=[poly([(-34.5, -50.8), (-28.65, -50.8), (-28.65, -44.5), (-34.5, -44.5)])], a=40.2, b=42.1, comp='deck'))
F.append(dict(name='deck seat rear R (as Fred front R)', group='deck_cut3', plane='XY', loops=[poly([(28.65, -72.2), (34.5, -72.2), (34.5, -64.2), (28.65, -64.2)])], a=40.2, b=42.1, comp='deck'))
F.append(dict(name='deck seat rear L (as Fred front R)', group='deck_cut3', plane='XY', loops=[poly([(-34.5, -72.2), (-28.65, -72.2), (-28.65, -64.2), (-34.5, -64.2)])], a=40.2, b=42.1, comp='deck'))

json.dump(F, open(S + 's18_features.json', 'w'), indent=0)
print('features', len(F))
from collections import Counter
print(Counter(f['group'] for f in F))
print('rear face windows', len(WIN), [round(g.area, 1) for g in WIN])

# ---------------------------------------------------------------- review plots
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    sys.path.insert(0, S)
    from secgeo import region, plot as rplot

    def loops_geom(loops):
        out = []
        for lp in loops:
            if 'c' in lp:
                out.append(Polygon([(lp['c'][0] + lp['r'] * math.cos(t * math.pi / 24), lp['c'][1] + lp['r'] * math.sin(t * math.pi / 24)) for t in range(48)]))
            else:
                out.append(Polygon(lp['pts']))
        g = out[0]
        for h in out[1:]:
            g = g.difference(h) if g.contains(h.representative_point()) else g.union(h)
        return g
    panels = [('frame x 36.00', (-95, -40, 5, 60), lambda f: f['plane'] == 'YZ' and f['a'] < 36 < f['b'] and f['comp'] == 'frame'),
              ('frame x 43.87', (-95, -55, 5, 40), lambda f: f['plane'] == 'YZ' and f['a'] < 43.87 < f['b'] and f['comp'] == 'frame'),
              ('frame x 37.40', (50, 90, 5, 40), lambda f: f['plane'] == 'YZ' and f['a'] < 37.4 < f['b'] and f['comp'] == 'frame'),
              ('frame x 54.28', (50, 90, 5, 40), lambda f: f['plane'] == 'YZ' and f['a'] < 54.28 < f['b'] and f['comp'] == 'frame'),
              ('frame x 60.78', (-95, -45, 5, 40), lambda f: f['plane'] == 'YZ' and f['a'] < 60.78 < f['b'] and f['comp'] == 'frame'),
              ('frame y -84.00', (-50, 50, 5, 55), lambda f: f['plane'] == 'XZ' and f['a'] <= -85.5 <= f['b'] and f['comp'] == 'frame')]
    fig, axs = plt.subplots(3, 2, figsize=(18, 16), dpi=90)
    for ax, (key, lim, sel) in zip(axs.flat, panels):
        rplot(ax, region(key), fc='#c7d3e8', ec='#55607a')
        for f in F:
            if f['group'] in ('wedgeA', 'wedgeB'):
                continue
            if sel(f):
                col = {'cut1': '#d62728', 'join': '#2ca02c', 'cut2': '#ff7f0e'}.get(f['group'], '#9467bd')
                rplot(ax, loops_geom(f['loops']), fc=col, ec='k', lw=0.4, alpha=0.45)
        ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3]); ax.set_aspect('equal'); ax.grid(True, lw=0.3)
        ax.set_title(key + ' (grey = Stage 17; green join, red cut1, orange cut2)', fontsize=9)
    fig.tight_layout(); fig.savefig(S + 'plots/s18_design_review.png'); plt.close(fig)
    print('plot ok')
except Exception as ex:
    print('plot failed', ex)
