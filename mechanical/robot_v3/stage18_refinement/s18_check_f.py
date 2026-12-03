"""Stage 18f offline verification on the parts exported from Fusion after Fred's pack rule
(frame18f/bridge18f/deck18f_native.step, x_comp = xr - 225.6).

Fasteners are split into head (native z >= 0) and shank (native z < 0):
  - a head may not overlap ANY part (it seats on a surface);
  - a shank may overlap only the part it threads into, by the thread-forming ring pi (r^2 - r_pilot^2) per mm, and a
    core cylinder of r_pilot - 0.05 along the shank must lie entirely in the pilot (0 = pilot present and aligned).
Also: other bought parts vs printed parts, print base, clearances, assembly/escape paths (incl. the rear M5 nut path and
the motor slide-in), line sensor overlap location, mass and CG.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I s18_check_f.py
"""
import math
import sys
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
ONLY = sys.argv[1:]          # e.g. 1c 2 3 4 5; empty = all
import os
TAG = os.environ.get('S18_TAG', '18g')                 # which export to check: 18f, 18g, ...
STEPS = {'frame': 'frame' + TAG, 'bridge': 'bridge' + TAG, 'deck': 'deck' + TAG}
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
src = open(S + 's18_precheck.py', encoding='utf-8').read().split("# ---------------------------------------------------------------- join tools must not touch parts")[0]
exec(compile(src, 'precheck_head', 'exec'))        # parts (motors +4.5, cradle, cells, PCB -8, line sensor, V-wheels, M5x25, nuts)
from s16_load import classifier

parts['line sensor (+4.29)'] = parts.pop('line sensor (+4.05)').translate(cq.Vector(0, 0, 0.24))

# the Stage 11 PCB solids include its four screws (M2x6 front, M2x4 rear): drop them, the Stage 18f screws are added below
SCREW_XY = [(30.6, 26.25), (-30.5, 26.65), (30.85, -26.95), (-30.95, -26.8)]
keep, drop = [], []
for s in pcb:
    b = s.BoundingBox()
    cx, cy = (b.xmin + b.xmax) / 2.0, (b.ymin + b.ymax) / 2.0
    if b.xlen < 4.6 and b.ylen < 4.6 and any(abs(cx - x) < 1.6 and abs(cy - y) < 1.6 for x, y in SCREW_XY):
        drop.append(s)
    else:
        keep.append(s)
print('PCB: dropped %d Stage 11 screw solids: %s' % (len(drop), ['x %.1f y %.1f z %.1f..%.1f' % ((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.zmin - 8, b.zmax - 8)
                                                         for b in (s.BoundingBox() for s in drop)]), flush=True)
parts['PCB (-8)'] = cq.Compound.makeCompound(keep).translate(cq.Vector(0, 0, -8.0))


def imp(p, dx=225.6):
    return cq.importers.importStep(p).val().translate(cq.Vector(dx, 0, 0))


fr = imp(S + 'step/%s_native.step' % STEPS['frame'])
br = imp(S + 'step/%s_native.step' % STEPS['bridge'])
dk = imp(S + 'step/%s_native.step' % STEPS['deck'])
fr17 = imp('/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/fred_edit/frame_fred_native.step')
PRINTED = {'frame18': fr, 'bridge18': br, 'deck18': dk}
for nm, s in (('frame' + TAG, fr), ('bridge' + TAG, br), ('deck' + TAG, dk), ('frame17 (Fred, before Chamfer5)', fr17)):
    b = s.BoundingBox()
    print('%-32s solids %d volume %.1f mm3 bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (nm, len(s.Solids()), s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)


def box(b, m):
    return cq.Solid.makeBox(b.xlen + 2 * m, b.ylen + 2 * m, b.zlen + 2 * m, cq.Vector(b.xmin - m, b.ymin - m, b.zmin - m))


def overlaps(bb1, bb2, m=0.0):
    return not (bb1.xmax + m < bb2.xmin or bb2.xmax + m < bb1.xmin or bb1.ymax + m < bb2.ymin or bb2.ymax + m < bb1.ymin or
                bb1.zmax + m < bb2.zmin or bb2.zmax + m < bb1.zmin)


def inter(a, b):
    """overlap volume of a (big printed part) and b, clipping a to b's box first; nan if the boolean fails."""
    try:
        bb = b.BoundingBox()
        if not overlaps(a.BoundingBox(), bb):
            return 0.0
        return a.intersect(box(bb, 1.0)).intersect(b).Volume()
    except Exception:
        return 0.0 if dist(a, b) > 1e-3 else float('nan')


def dist(a, b):
    try:
        d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
        d.Perform()
        return d.Value()
    except Exception:
        return float('nan')


# ---------------------------------------------------------------- fasteners (+Z native = head side, bearing face at z 0)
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


HWC = {}
for n in ('Screw_ISO7380_M3x25_button.step', 'Screw_ISO7380_M3x10_button.step', 'Screw_ISO7045_M2x6_pan.step', 'Insert_heatset_M3_OD4.0_L5.0.step'):
    s = hw(n)
    b = s.BoundingBox()
    head = s.intersect(cq.Solid.makeBox(20, 20, b.zmax + 1, cq.Vector(-10, -10, 0)))
    shank = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
    HWC[n] = (s, head, shank, -b.zmin)
    print('hw %-34s z %.2f..%.2f head r %.2f vol %.1f mm3 (head %.1f, shank %.1f)' % (n, b.zmin, b.zmax, b.xmax, s.Volume(), head.Volume(), shank.Volume()), flush=True)

M3, M2 = 1.5, 1.0
# 18f placed these on the old instance positions; 18g centres them on the board holes (measured by diag_f2.py)
SENSOR_X = 25.5 if TAG == '18f' else 25.8
PCB_XY = ([(30.6, 26.2), (-30.5, 26.6), (30.9, -26.9), (-30.9, -26.8)] if TAG == '18f' else
          [(30.6, 26.25), (-30.5, 26.65), (30.85, -26.95), (-30.95, -26.8)])
FAST = []      # label, file, origin, direction, threads into, major r, pilot r
for sx, sd, d in ((1, 'R', '+x'), (-1, 'L', '-x')):
    for z in (23.6, 41.4):
        FAST.append(('M3x25 motor %s z%.1f' % (sd, z), 'Screw_ISO7380_M3x25_button.step', (sx * 59.4, -20.0, z), d, 'insert', M3, None))
    for z in (44.5, 38.5):
        FAST.append(('M3x10 bridge %s z%.1f' % (sd, z), 'Screw_ISO7380_M3x10_button.step', (sx * 37.8, -33.0, z), d, 'bridge18', M3, 1.25))
    for y in (-47.6, -69.1):
        FAST.append(('M3x10 deck %s y%.1f' % (sd, y), 'Screw_ISO7380_M3x10_button.step', (sx * 31.75, y, 40.2), '+z', 'frame18', M3, 1.25))
    FAST.append(('M3x10 line sensor %s' % sd, 'Screw_ISO7380_M3x10_button.step', (sx * SENSOR_X, 40.1, 14.79), '-z', 'frame18', M3, 1.25))
FAST += [('M2x6 PCB front R', 'Screw_ISO7045_M2x6_pan.step', PCB_XY[0] + (45.5,), '+z', 'frame18', M2, 0.85),
         ('M2x6 PCB front L', 'Screw_ISO7045_M2x6_pan.step', PCB_XY[1] + (45.5,), '+z', 'frame18', M2, 0.85),
         ('M2x6 PCB rear R', 'Screw_ISO7045_M2x6_pan.step', PCB_XY[2] + (45.5,), '+z', 'bridge18', M2, 0.85),
         ('M2x6 PCB rear L', 'Screw_ISO7045_M2x6_pan.step', PCB_XY[3] + (45.5,), '+z', 'bridge18', M2, 0.85)]
for x in (10.0, -10.0):
    for y in (-57.5, 22.5):
        FAST.append(('M3x10 cradle x%+.0f y%.1f' % (x, y), 'Screw_ISO7380_M3x10_button.step', (x, y, 10.5), '-z', 'cradle', M3, 1.25))

OTHER = dict(parts)
OTHER.update(PRINTED)
fast_parts = {}
def want(k):
    return not ONLY or k in ONLY

for lab, n, o, d, tgt, rM, rp in FAST:
    fast_parts[lab] = place(HWC[n][0], o, d)
issues = []

if want('1a'):
    print('--- 1a. fasteners: head must touch nothing; shank only its own part (thread ring); core must sit in the pilot', flush=True)
    for lab, n, o, d, tgt, rM, rp in FAST:
        s, head, shank, L = HWC[n]
        H, K = place(head, o, d), place(shank, o, d)
        msgs = []
        for pk, P in OTHER.items():
            if pk.startswith('M5x25') or pk.startswith('nut'):
                continue
            vh = inter(P, H)
            if vh != vh or vh > 0.01:
                msgs.append('HEAD x %s %.3f' % (pk, vh))
                issues.append((lab, 'head', pk, vh))
            if pk == tgt:
                continue
            vk = inter(P, K)
            if vk != vk or vk > 0.01:
                msgs.append('SHANK x %s %.3f' % (pk, vk))
                issues.append((lab, 'shank', pk, vk))
        if tgt in OTHER and rp:
            P = OTHER[tgt]
            vk = inter(P, K)
            core = place(cq.Solid.makeCylinder(rp - 0.05, L - 0.2, cq.Vector(0, 0, -L + 0.1), cq.Vector(0, 0, 1)), o, d)
            vc = inter(P, core)
            ring = math.pi * (rM ** 2 - rp ** 2)
            eng = vk / ring if vk == vk else float('nan')
            ok = (vc == vc and vc < 0.01)
            msgs.append('into %s: thread overlap %.2f mm3 = %.1f mm engaged; core in pilot %s (%.3f)' % (tgt, vk, eng, 'ok' if ok else 'BLOCKED', vc))
            if not ok:
                issues.append((lab, 'core', tgt, vc))
        print('  %-22s %s' % (lab, ' | '.join(msgs) if msgs else 'clear'), flush=True)

if want('1b'):
    print('--- 1b. printed parts vs bought parts (mm3)', flush=True)
    EXPECTED = {('frame18', 'insert'): 'heat-set insert OD 4.0 in a 3.9 pocket'}
    ins = HWC['Insert_heatset_M3_OD4.0_L5.0.step'][0]
    for sx, sd, d in ((1, 'R', '+x'), (-1, 'L', '-x')):
        for z in (23.6, 41.4):
            parts['insert motor %s z%.1f' % (sd, z)] = place(ins, (sx * 40.45, -20.0, z), d)
    for pn, P in PRINTED.items():
        for k, p in parts.items():
            v = inter(P, p)
            if v != v or v > 0.01:
                why = next((w for (a, pre), w in EXPECTED.items() if a == pn and k.startswith(pre)), None)
                tag = 'expected (%s)' % why if why and v == v and v < 3.2 else ('boolean failed' if v != v else 'CLASH')
                print('  %-9s x %-26s %8.3f  %s' % (pn, k, v, tag), flush=True)
                if not tag.startswith('expected'):
                    issues.append((pn, k, '', v))
    for a, b in (('frame18', 'bridge18'), ('frame18', 'deck18'), ('bridge18', 'deck18')):
        v = inter(PRINTED[a], PRINTED[b])
        print('  %-9s x %-26s %8.3f  %s' % (a, b, v, 'ok' if v == v and v < 0.01 else 'CLASH'), flush=True)
        if not (v == v and v < 0.01):
            issues.append((a, b, '', v))
    print('  unexpected overlaps / blocked pilots: %d %s' % (len(issues), issues), flush=True)

if want('1c'):
    print('--- 1c. line sensor vs frame, per solid (where the 18d overlap was)', flush=True)
    for i, so in enumerate(parts['line sensor (+4.29)'].Solids()):
        v = inter(fr, so)
        if v != v or v > 0.001:
            b = so.BoundingBox()
            try:
                r = fr.intersect(box(b, 1.0)).intersect(so)
                rb = r.BoundingBox()
                at = 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (rb.xmin, rb.xmax, rb.ymin, rb.ymax, rb.zmin, rb.zmax)
            except Exception:
                dd = BRepExtrema_DistShapeShape(fr.intersect(box(b, 1.0)).wrapped, so.wrapped)
                dd.Perform()
                pts = [dd.PointOnShape1(k) for k in range(1, min(dd.NbSolution(), 12) + 1)]
                at = 'contact points (boolean failed): ' + ', '.join('(%.2f %.2f %.2f)' % (q.X(), q.Y(), q.Z()) for q in pts)
            print('  solid %2d bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f overlaps %.3f at %s' % (
                i, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, v, at), flush=True)

if want('2'):
    print('--- 2. print base', flush=True)
    low = [f for f in fr.Faces() if f.BoundingBox().zmin < 10.5 - 1e-3]
    bot = [f for f in fr.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z - 10.5) < 1e-3 and f.normalAt().z < -0.99]
    print('  frame faces below z 10.5: %d; bed faces at 10.5: %d, area %.0f mm2 (Stage 17: %.0f)' % (
        len(low), len(bot), sum(f.Area() for f in bot),
        sum(f.Area() for f in fr17.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z - 10.5) < 1e-3 and f.normalAt().z < -0.99)), flush=True)
    db = dk.BoundingBox()
    dbot = [f for f in dk.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z - db.zmin) < 1e-3 and f.normalAt().z < -0.99]
    print('  deck underside z %.2f, %d faces, area %.0f mm2 (prints flat, seats up)' % (db.zmin, len(dbot), sum(f.Area() for f in dbot)), flush=True)

if want('3'):
    print('--- 3. clearances (mm)', flush=True)
    frz = {}


    def fr_zone(key, b):
        if key not in frz:
            frz[key] = fr.intersect(cq.Solid.makeBox(b[1] - b[0], b[3] - b[2], b[5] - b[4], cq.Vector(b[0], b[2], b[4])))
        return frz[key]


    CL = [('V-wheel front R vs frame', parts['V-wheel front R'], ('fz', (30, 62, 52, 90, 0, 40))),
          ('V-wheel rear R vs frame', parts['V-wheel rear R'], ('rz', (36, 68, -95, -60, 0, 40))),
          ('motor R vs frame (portal, pads)', parts['motor R'], ('mz', (28, 70, -70, 20, 10, 50))),
          ('PCB vs frame', parts['PCB (-8)'], ('pz', (-38, 38, -35, 35, 36, 60))),
          ('line sensor vs frame', parts['line sensor (+4.29)'], ('lz', (-34, 34, 26, 56, 0, 30))),
          ('cells vs frame', parts['cells'], ('cz', (-36, 36, -60, 25, 10, 45))),
          ('deck screw head R y-47.6 vs frame', place(HWC['Screw_ISO7380_M3x10_button.step'][1], (31.75, -47.6, 40.2), '+z'), ('dz1', (25, 40, -56, -40, 25, 48))),
          ('deck screw head R y-69.1 vs frame', place(HWC['Screw_ISO7380_M3x10_button.step'][1], (31.75, -69.1, 40.2), '+z'), ('dz2', (25, 40, -78, -60, 25, 48))),
          ('line sensor screw head R vs frame', place(HWC['Screw_ISO7380_M3x10_button.step'][1], (SENSOR_X, 40.1, 14.79), '-z'), ('sz', (18, 34, 32, 48, 8, 30)))]
    for label, p, (k, b) in CL:
        print('  %-36s %.2f' % (label, dist(fr_zone(k, b), p)), flush=True)
    for label, a, b in (('M3x10 bridge R z44.5 vs motor R', fast_parts['M3x10 bridge R z44.5'], parts['motor R']),
                        ('M3x10 bridge R z38.5 vs motor R', fast_parts['M3x10 bridge R z38.5'], parts['motor R']),
                        ('deck vs motor R', dk, parts['motor R']), ('deck vs motor L', dk, parts['motor L']),
                        ('deck vs cells', dk, parts['cells']), ('deck vs cradle', dk, parts['cradle']), ('deck vs bridge18', dk, br),
                        ('bridge18 vs PCB', br, parts['PCB (-8)']), ('bridge18 vs motor R', br, parts['motor R']),
                        ('deck ledge (frame) vs cradle', fr_zone('lc', (26, 36, -75, -44, 20, 40)), parts['cradle']),
                        ('deck ledge (frame) vs motor R', fr_zone('lc', (26, 36, -75, -44, 20, 40)), parts['motor R']),
                        ('M2x6 PCB rear R head vs bridge', place(HWC['Screw_ISO7045_M2x6_pan.step'][1], PCB_XY[2] + (45.5,), '+z'), br)):
        print('  %-36s %.2f' % (label, dist(a, b)), flush=True)
    usb = cq.Solid.makeBox(12.4, 30.0, 6.5, cq.Vector(-6.2, -60.0, 46.8 - 3.25))
    print('  %-36s frame %.2f bridge %.2f deck %.2f' % ('USB-C plug envelope (12.4 x 6.5)', dist(fr_zone('uz', (-40, 40, -65, -25, 30, 60)), usb), dist(br, usb), dist(dk, usb)), flush=True)

if want('4'):
    print('--- 4. assembly / escape paths (overlap mm3 after each move; 0 = free)', flush=True)


    def esc(label, shape, moves, against):
        out = []
        for v in moves:
            s = shape.translate(cq.Vector(*v))
            tot = 0.0
            for A in against:
                w = inter(A, s)
                tot += w if w == w else 999
            out.append('%s %.2f' % (tuple(round(t, 1) for t in v), tot))
        print('  %-40s %s' % (label, ' | '.join(out)), flush=True)


    nutR, nutF = parts['nut rear R'], parts['nut front R']
    esc('front nut R: out of pocket (-x), then up', nutF, [(-4.0, 0, 0), (-6.5, 0, 0), (-6.5, 0, 8.0), (-6.5, 0, 20.0)], [fr])
    esc('rear nut R: tunnel -> floor channel (-x)', nutR, [(-6.0, 0, 0), (-11.5, 0, 0), (-16.2, 0, 0)], [fr])
    esc('rear nut R: then up, cradle NOT fitted', nutR, [(-16.2, 0, 4.0), (-16.2, 0, 12.0), (-16.2, 0, 24.0), (-16.2, 0, 40.0)], [fr])
    esc('rear nut R: then up, cradle fitted', nutR, [(-16.2, 0, 4.0), (-16.2, 0, 12.0), (-16.2, 0, 24.0)], [fr, parts['cradle']])
    esc('rear nut R: straight up at channel x', nutR, [(-11.5, 0, 6.0), (-11.5, 0, 12.0), (-11.5, 0, 24.0)], [fr])
    esc('deck lifted (+z)', dk, [(0, 0, 1.0), (0, 0, 10.0), (0, 0, 40.0)], [fr, br])
    esc('bridge lifted, PCB off (+z)', br, [(0, 0, 1.0), (0, 0, 10.0), (0, 0, 40.0)], [fr])
    esc('motor R out (+x), wheel off', parts['motor R'], [(2.0, 0, 0), (6.0, 0, 0), (12.0, 0, 0), (20.0, 0, 0), (30.0, 0, 0), (45.0, 0, 0)], [fr])
    esc('motor R out (+x) vs rear V-wheel set', parts['motor R'], [(2.0, 0, 0), (6.0, 0, 0), (12.0, 0, 0), (20.0, 0, 0), (30.0, 0, 0)],
        [parts['V-wheel rear R'], parts['M5x25 rear R']])
    esc('line sensor dropped out (-z)', parts['line sensor (+4.29)'], [(0, 0, -1.0), (0, 0, -6.0), (0, 0, -15.0)], [fr])
    esc('V-wheel front R lifted, axle out (+z)', parts['V-wheel front R'], [(0, 0, 3.0), (0, 0, 15.0), (0, 0, 30.0)], [fr])
    esc('V-wheel rear R lifted, axle out (+z)', parts['V-wheel rear R'], [(0, 0, 3.0), (0, 0, 15.0), (0, 0, 30.0)], [fr])
    esc('cells dropped (-z), cradle off', parts['cells'], [(0, 0, -5.0), (0, 0, -15.0), (0, 0, -30.0)], [fr])

if want('5'):
    print('--- 5. mass and CG change (PETG 1.27 x 0.8 effective, as Stage 12)', flush=True)
    D = 1.27 * 0.8 / 1000.0
    STEEL = 7.85 / 1000.0


    def mc(s):
        c = s.Center()
        return s.Volume(), (c.x, c.y, c.z)


    items = []
    for nm, a, b in (('frame', fr17, fr), ('bridge + handle', bridge17, br)):
        va, ca = mc(a)
        vb, cb = mc(b)
        items.append((nm, va * D, ca, vb * D, cb))
    vd, cdk = mc(dk)
    items.append(('rear deck', 0.0, (0, 0, 0), vd * D, cdk))
    for nm, ma, ca, mb, cb in items:
        print('  %-16s %6.1f g (y %6.1f z %5.1f) -> %6.1f g (y %6.1f z %5.1f)' % (nm, ma, ca[1], ca[2], mb, cb[1], cb[2]), flush=True)
    m310 = HWC['Screw_ISO7380_M3x10_button.step'][0].Volume() * STEEL
    m26 = HWC['Screw_ISO7045_M2x6_pan.step'][0].Volume() * STEEL
    m28 = hw('Screw_ISO7045_M2x8_pan.step').Volume() * STEEL
    m24 = hw('Screw_ISO7045_M2x4_pan.step').Volume() * STEEL
    extra_hw = [('M5x25 vs M5x20 (4x)', 4 * math.pi * 2.5 ** 2 * 5.0 * STEEL, (0, -2.0, 16.75)),
                ('2 x M3x10 bridge lower', 2 * m310, (0, -33.0, 38.5)),
                ('4 x M3x10 deck', 4 * m310, (0, -58.3, 35.2)),
                ('2 x M3x10 line sensor (was M2x8)', 2 * (m310 - m28), (0, 40.1, 19.8)),
                ('2 x M2x6 PCB rear (was M2x4)', 2 * (m26 - m24), (0, -26.9, 42.5))]
    for nm, m, c in extra_hw:
        print('  %-34s %+.2f g' % (nm, m), flush=True)
    M0, C0 = 588.0, (0.4, 12.7, 34.9)                  # Stage 12 model, level, empty
    moving = 70.0 + 19.2 + 16.2 + 30.0                  # motors, drive wheels, tyres, V-wheel sets stay at their world height
    dm = sum(mb - ma for nm, ma, ca, mb, cb in items) + sum(m for nm, m, c in extra_hw)
    my = sum(mb * cb[1] - ma * ca[1] for nm, ma, ca, mb, cb in items) + sum(m * c[1] for nm, m, c in extra_hw)
    mz = sum(mb * cb[2] - ma * ca[2] for nm, ma, ca, mb, cb in items) + sum(m * c[2] for nm, m, c in extra_hw)
    M1 = M0 + dm
    y1 = (M0 * C0[1] + my) / M1
    z_frame = (M0 * C0[2] + mz) / M1
    z1 = z_frame - 4.5 * (M1 - moving) / M1
    print('  total %.0f g -> %.0f g (%+.0f g); CG y %.1f -> %.1f mm ahead of the drive axle; CG z %.1f -> %.1f mm above the ground' % (M0, M1, dm, C0[1], y1, C0[2], z1), flush=True)
print('done', flush=True)
