"""Stage 18 offline verification on the geometry exported from Fusion (frame18/bridge18/deck18_native.step, x_comp = xr - 225.6).
Interference (printed parts vs every bought part and fastener), base flatness, clearances, escape (assembly) tests,
USB-C plug path, mass and CG change. Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I s18_check.py
"""
import json
import math
import os
import sys
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
src = open(S + 's18_precheck.py', encoding='utf-8').read().split("# ---------------------------------------------------------------- join tools must not touch parts")[0]
exec(compile(src, 'precheck_head', 'exec'))        # parts (motors +4.5, cradle, cells, PCB -8, line sensor, V-wheels, M5x25, nuts)
from s16_load import classifier

parts['line sensor (+4.29)'] = parts.pop('line sensor (+4.05)').translate(cq.Vector(0, 0, 0.24))


def imp(p, dx=225.6):
    return cq.importers.importStep(p).val().translate(cq.Vector(dx, 0, 0))


fr = imp(S + 'step/frame18_native.step')
br = imp(S + 'step/bridge18_native.step')
dk = imp(S + 'step/deck18_native.step')
fr17 = imp('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/step/frame17_fred_native.step')
for nm, s in (('frame18', fr), ('bridge18', br), ('deck18', dk), ('frame17 (Fred, before Chamfer5)', fr17)):
    b = s.BoundingBox()
    print('%-32s solids %d volume %.1f mm3 bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (nm, len(s.Solids()), s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)

# ---------------------------------------------------------------- hardware placed as in Fusion (+Z = head / entry direction)
def hw(name):
    return cq.importers.importStep(HW + name).val()


def place(shape, origin, d):
    if d == '+x':
        s = shape.rotate((0, 0, 0), (0, 1, 0), 90)
    elif d == '-x':
        s = shape.rotate((0, 0, 0), (0, 1, 0), -90)
    elif d == '-z':
        s = shape.rotate((0, 0, 0), (1, 0, 0), 180)
    else:
        s = shape
    return s.translate(cq.Vector(*origin))


m325, ins, m310, m38, m210 = (hw(n) for n in ('Screw_ISO7380_M3x25_button.step', 'Insert_heatset_M3_OD4.0_L5.0.step', 'Screw_ISO7380_M3x10_button.step',
                                            'Screw_ISO7380_M3x8_button.step', 'Screw_ISO7045_M2x10_pan.step'))
for nm, s in (('M3x25', m325), ('insert', ins), ('M3x10', m310), ('M3x8', m38), ('M2x10', m210)):
    b = s.BoundingBox()
    print('hw %-7s native bbox z %.2f..%.2f r %.2f' % (nm, b.zmin, b.zmax, b.xmax), flush=True)
for sx, sd, d in ((1, 'R', '+x'), (-1, 'L', '-x')):
    for z in (23.6, 41.4):
        parts['M3x25 motor %s z%.1f' % (sd, z)] = place(m325, (sx * 59.4, -20.0, z), d)
        parts['insert motor %s z%.1f' % (sd, z)] = place(ins, (sx * 40.45, -20.0, z), d)
    for z in (44.5, 38.5):
        parts['M3x10 bridge %s z%.1f' % (sd, z)] = place(m310, (sx * 37.8, -33.0, z), d)
    for y in (-47.6, -69.1):
        parts['M3x8 deck %s y%.1f' % (sd, y)] = place(m38, (sx * 31.75, y, 40.2), '+z')
    parts['M2x10 sensor %s' % sd] = place(m210, (sx * 25.5, 40.1, 14.79), '-z')
EXPECTED = {   # (printed part, fastener prefix): why an overlap is designed (threads in a pilot, insert press fit)
    ('frame18', 'insert'): 'heat-set insert OD 4.0 in a 3.9 pocket',
    ('frame18', 'M3x8 deck'): 'M3 thread-forming into a 2.5 pilot',
    ('frame18', 'M2x10 sensor'): 'M2 thread-forming into a 1.7 pilot',
    ('frame18', 'PCB (-8)'): 'M2x6 PCB front screws thread-forming into the wedge pilots',
    ('bridge18', 'M3x10 bridge'): 'M3 thread-forming into a 2.5 pilot',
    ('bridge18', 'PCB (-8)'): 'M2x4 PCB rear screws thread-forming into the tab pilots',
}


def clip(shape, b, m=1.0):
    return cq.Solid.makeBox(b.xlen + 2 * m, b.ylen + 2 * m, b.zlen + 2 * m, cq.Vector(b.xmin - m, b.ymin - m, b.zmin - m))


def inter(a, b):
    try:
        bb = b.BoundingBox()
        ab = a.BoundingBox()
        if bb.xmax < ab.xmin or ab.xmax < bb.xmin or bb.ymax < ab.ymin or ab.ymax < bb.ymin or bb.zmax < ab.zmin or ab.zmax < bb.zmin:
            return 0.0
        ac = a.intersect(clip(a, bb))
        return ac.intersect(b).Volume()
    except Exception as ex:
        return float('nan')


def dist(a, b):
    try:
        d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
        d.Perform()
        return d.Value()
    except Exception:
        return float('nan')


print('--- 1. interference: printed parts vs bought parts / fasteners (mm3)', flush=True)
issues = []
for pn, P in (('frame18', fr), ('bridge18', br), ('deck18', dk)):
    for k, p in parts.items():
        v = inter(P, p)
        if v != v or v > 0.01:
            why = next((w for (a, pre), w in EXPECTED.items() if a == pn and k.startswith(pre)), None)
            tag = 'expected (%s)' % why if why else 'CLASH'
            if v != v:
                tag = 'boolean failed'
            print('  %-9s x %-26s %8.3f  %s' % (pn, k, v, tag), flush=True)
            if tag != 'expected (%s)' % why:
                issues.append((pn, k, v))
for a, A, b, B in (('frame18', fr, 'bridge18', br), ('frame18', fr, 'deck18', dk), ('bridge18', br, 'deck18', dk)):
    v = inter(A, B)
    print('  %-9s x %-26s %8.3f  %s' % (a, b, v, 'ok' if v == v and v < 0.01 else 'CLASH'), flush=True)
    if not (v == v and v < 0.01):
        issues.append((a, b, v))
print('  unexpected overlaps: %d' % len(issues), flush=True)

print('--- 2. print base', flush=True)
low = [f for f in fr.Faces() if f.BoundingBox().zmin < 10.5 - 1e-3]
bot = [f for f in fr.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z - 10.5) < 1e-3 and f.normalAt().z < -0.99]
print('  frame faces below z 10.5: %d; bed faces at 10.5: %d, area %.0f mm2 (Stage 17: %.0f)' % (
    len(low), len(bot), sum(f.Area() for f in bot),
    sum(f.Area() for f in fr17.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z - 10.5) < 1e-3 and f.normalAt().z < -0.99)), flush=True)
db = dk.BoundingBox()
print('  deck prints flat on its underside z %.2f; bridge as before (handle up)' % db.zmin, flush=True)

print('--- 3. clearances (mm)', flush=True)
rz = lambda b, m: cq.Solid.makeBox(b[1] - b[0], b[3] - b[2], b[5] - b[4], cq.Vector(b[0], b[2], b[4]))
frz = {}
def fr_zone(key, box):
    if key not in frz:
        frz[key] = fr.intersect(rz(box, 0))
    return frz[key]
CL = [('V-wheel front R vs frame', 'V-wheel front R', ('fz', (30, 62, 52, 90, 0, 40))),
      ('V-wheel rear R vs frame', 'V-wheel rear R', ('rz', (36, 68, -95, -60, 0, 40))),
      ('motor R vs frame (portal, pads)', 'motor R', ('mz', (30, 62, -70, 20, 10, 50))),
      ('PCB vs frame', 'PCB (-8)', ('pz', (-38, 38, -35, 35, 36, 60))),
      ('line sensor vs frame', 'line sensor (+4.29)', ('lz', (-34, 34, 26, 56, 0, 26))),
      ('cells vs frame', 'cells', ('cz', (-36, 36, -60, 25, 10, 45))),
      ('M3x10 bridge R z44.5 vs motor R', None, None)]
for label, pk, zone in CL:
    if zone is None:
        print('  %-36s %.2f' % (label, dist(parts['M3x10 bridge R z44.5'], parts['motor R'])), flush=True)
        print('  %-36s %.2f' % ('M3x10 bridge R z38.5 vs motor R', dist(parts['M3x10 bridge R z38.5'], parts['motor R'])), flush=True)
        continue
    print('  %-36s %.2f' % (label, dist(fr_zone(zone[0], zone[1]), parts[pk])), flush=True)
print('  %-36s %.2f' % ('deck vs motor R', dist(dk, parts['motor R'])), flush=True)
print('  %-36s %.2f' % ('deck vs cells', dist(dk, parts['cells'])), flush=True)
print('  %-36s %.2f' % ('deck vs bridge18', dist(dk, br)), flush=True)
print('  %-36s %.2f' % ('bridge18 vs PCB', dist(br, parts['PCB (-8)'])), flush=True)
print('  %-36s %.2f' % ('bridge18 vs motor R', dist(br, parts['motor R'])), flush=True)
usb = cq.Solid.makeBox(12.4, 30.0, 6.5, cq.Vector(-6.2, -60.0, 46.8 - 3.25))
print('  %-36s frame %.2f bridge %.2f deck %.2f' % ('USB-C plug envelope (12.4 x 6.5)', dist(fr_zone('uz', (-40, 40, -65, -25, 30, 60)), usb), dist(br, usb), dist(dk, usb)), flush=True)

print('--- 4. escape / assembly paths (overlap mm3 after the move; 0 = free)', flush=True)
def esc(label, shape, vec_list, against):
    out = []
    for v in vec_list:
        s = shape.translate(cq.Vector(*v))
        tot = 0.0
        for A in against:
            w = inter(A, s)
            tot += w if w == w else 999
        out.append('%s %.2f' % (v, tot))
    print('  %-34s %s' % (label, ' | '.join(out)), flush=True)
esc('front nut R out of its pocket (-x)', parts['nut front R'], [(-4.0, 0, 0), (-6.5, 0, 0)], [fr])
esc('rear nut R through the tunnel (-x)', parts['nut rear R'], [(-6.0, 0, 0), (-11.5, 0, 0), (-20.0, 0, 0)], [fr])
esc('deck lifted (+z)', dk, [(0, 0, 1.0), (0, 0, 10.0), (0, 0, 40.0)], [fr, br])
esc('bridge lifted, PCB off (+z)', br, [(0, 0, 1.0), (0, 0, 10.0), (0, 0, 40.0)], [fr])
esc('motor R pulled out (+x)', parts['motor R'], [(2.0, 0, 0), (6.0, 0, 0), (12.0, 0, 0), (30.0, 0, 0)], [fr])
esc('line sensor dropped out (-z)', parts['line sensor (+4.29)'], [(0, 0, -1.0), (0, 0, -6.0), (0, 0, -15.0)], [fr])
esc('V-wheel front R lifted (+z)', parts['V-wheel front R'], [(0, 0, 3.0), (0, 0, 15.0), (0, 0, 30.0)], [fr])
esc('V-wheel rear R lifted (+z)', parts['V-wheel rear R'], [(0, 0, 3.0), (0, 0, 15.0), (0, 0, 30.0)], [fr])
esc('cells dropped (-z), cradle off', parts['cells'], [(0, 0, -5.0), (0, 0, -15.0), (0, 0, -30.0)], [fr])

print('--- 5. mass and CG change (PETG 1.27 x 0.8 effective, as Stage 12)', flush=True)
D = 1.27 * 0.8 / 1000.0
def mc(s):
    c = s.Center()
    return s.Volume(), (c.x, c.y, c.z)
items = []
for nm, a, b in (('frame', fr17, fr), ('bridge + handle', bridge17, br)):
    va, ca = mc(a); vb, cb = mc(b)
    items.append((nm, va * D, ca, vb * D, cb))
vd, cdk = mc(dk)
items.append(('rear deck', 0.0, (0, 0, 0), vd * D, cdk))
for nm, ma, ca, mb, cb in items:
    print('  %-16s %6.1f g (y %6.1f z %5.1f) -> %6.1f g (y %6.1f z %5.1f)' % (nm, ma, ca[1], ca[2], mb, cb[1], cb[2]), flush=True)
steel = 7.85 / 1000.0
extra_hw = [('M5x25 vs M5x20 (4x)', 4 * math.pi * 2.5 ** 2 * 5.0 * steel, (0, -2.0, 16.75)),
            ('2 x M3x10 bridge lower', 2 * 0.70, (0, -33.0, 38.5)),
            ('4 x M3x8 deck', 4 * 0.60, (0, -58.3, 37.0))]
for nm, m, c in extra_hw:
    print('  %-26s +%.1f g' % (nm, m), flush=True)
M0, C0 = 588.0, (0.4, 12.7, 34.9)                  # Stage 12 model, level, empty
moving = 70.0 + 19.2 + 16.2 + 30.0                  # motors, drive wheels, tyres, V-wheel sets stay at their world height
dm = sum(mb - ma for nm, ma, ca, mb, cb in items) + sum(m for nm, m, c in extra_hw)
my = sum(mb * cb[1] - ma * ca[1] for nm, ma, ca, mb, cb in items) + sum(m * c[1] for nm, m, c in extra_hw)
mz = sum(mb * cb[2] - ma * ca[2] for nm, ma, ca, mb, cb in items) + sum(m * c[2] for nm, m, c in extra_hw)
M1 = M0 + dm
y1 = (M0 * C0[1] + my) / M1
z_frame = (M0 * C0[2] + mz) / M1                                     # in frame coordinates
z1 = z_frame - 4.5 * (M1 - moving) / M1                              # body 4.5 lower in the world
print('  total %.0f g -> %.0f g (+%.0f g); CG y %.1f -> %.1f mm ahead of the drive axle; CG z %.1f -> %.1f mm above the ground' % (M0, M1, dm, C0[1], y1, C0[2], z1), flush=True)
print('done', flush=True)
