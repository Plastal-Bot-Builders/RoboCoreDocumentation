"""critic c3: 683ZZ seating (pc_check has no section 2): split each bearing model into its inner ring (r <= 2.1) and
outer ring (r >= 2.9; library model: bore r 1.5, inner ring OD r 2.1, shields recessed 0.2 between r 2.1 and 2.9, outer
ring r 2.9..3.5) and list what touches each ring. A good pivot: inner ring touches only the parts that stand still
relative to the screw (screw head / boss / plate), outer ring only the part that turns, radial gap ring OD -> pocket
<= 0.1, and the screw head clear of the outer ring. Also: M3x14 tip protrusion through each nyloc. Robot mm.
Usage: c3_bearing.py bc|s18"""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import math
import cadquery as cq
from OCP.gp import gp_Pnt
from common import load_part, crop, hw_items, apply, dist, dist_pts, HWD, load_native, HWA, HWS

ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
ST = ROBOT + '_after'
FK = 'tray' if ROBOT == 'bc' else 'frame18'
H = HWA if ROBOT == 'bc' else HWS
GR = H['groups']
parts = {FK: crop(ST, FK, 'front', (-40.0, 40.0, 36.0, 90.0, 2.0, 92.0))}
for k in ('arm_L', 'arm_R', 'link_L', 'link_R', 'head', 'jaw_L', 'jaw_R', 'servo_grip', 'servo_lift'):
    parts[k] = load_part(ST, k)
hw = hw_items(ROBOT)
brg = load_native(HWD + 'Bearing_683ZZ_3x7x3.step')
inner_l = brg.intersect(cq.Solid.makeCylinder(2.12, 3.2, cq.Vector(0, 0, -0.1)))
outer_l = brg.cut(cq.Solid.makeCylinder(2.88, 3.2, cq.Vector(0, 0, -0.1)))
band_l = outer_l.intersect(cq.Solid.makeBox(8, 8, 2.0, cq.Vector(-4, -4, 0.5)))      # OD band without the faces
print('ring check: inner vol %.2f, outer vol %.2f, bearing vol %.2f' % (inner_l.Volume(), outer_l.Volume(), brg.Volume()))


def grp(name):
    g = GR.get(name, 'frame')
    if name == FK:
        return 'frame'
    return g


others = list(parts.items()) + [(h['label'], h['shape']) for h in hw if h['kind'] != 'bearing']
for h in hw:
    if h['kind'] != 'bearing':
        continue
    t = h['t']
    inner, outer, band = apply(inner_l, t), apply(outer_l, t), apply(band_l, t)
    bb = h['shape'].BoundingBox()
    near = []
    for nm, s in others:
        b = s.BoundingBox()
        if b.xmax < bb.xmin - 1 or bb.xmax < b.xmin - 1 or b.ymax < bb.ymin - 1 or bb.ymax < b.ymin - 1 or b.zmax < bb.zmin - 1 or bb.zmax < b.zmin - 1:
            continue
        di, do = dist(inner, s), dist(outer, s)
        if min(di, do) < 0.6:
            near.append((nm, di, do, dist(band, s)))
    print('\n%s   [bearing moves with: %s]' % (h['label'], GR.get(h['label'], '?')))
    for nm, di, do, db in sorted(near, key=lambda r: min(r[1], r[2])):
        print('   %-48s grp %-5s inner %.3f  outer %.3f  (OD band radial %.3f)' % (nm[:48], grp(nm), di, do, db))

print('\n--- M3x14 tip vs nyloc far face (axis protrusion, mm)')
screws = [h for h in hw if 'M3x14' in h['label']]
nuts = [h for h in hw if 'nyloc' in h['label']]
for s in screws:
    ts = s['t']
    p0 = gp_Pnt(0, 0, 0).Transformed(ts)
    tip = gp_Pnt(0, 0, -14.0).Transformed(ts)
    ax = ((tip.X() - p0.X()) / 14.0, (tip.Y() - p0.Y()) / 14.0, (tip.Z() - p0.Z()) / 14.0)
    best = None
    for n in nuts:
        c = gp_Pnt(0, 0, 2.0).Transformed(n['t'])
        v = (c.X() - p0.X(), c.Y() - p0.Y(), c.Z() - p0.Z())
        along = sum(v[i] * ax[i] for i in range(3))
        perp = math.sqrt(max(0.0, sum(x * x for x in v) - along * along))
        if perp < 0.5 and 0 < along < 14:
            n0, n1 = gp_Pnt(0, 0, 0).Transformed(n['t']), gp_Pnt(0, 0, 4.0).Transformed(n['t'])
            a0 = sum((n0.X() - p0.X(), n0.Y() - p0.Y(), n0.Z() - p0.Z())[i] * ax[i] for i in range(3))
            a1 = sum((n1.X() - p0.X(), n1.Y() - p0.Y(), n1.Z() - p0.Z())[i] * ax[i] for i in range(3))
            best = (n['label'], min(a0, a1), max(a0, a1))
    if best:
        print('  %-40s nut %s spans %.2f..%.2f from the head seat; tip at 14.00 -> protrudes %.2f (nylon ring is the last 1.0 mm)'
              % (s['label'], best[0][:30], best[1], best[2], 14.0 - best[2]))
    else:
        print('  %-40s no nyloc on the axis' % s['label'])
print('done')
