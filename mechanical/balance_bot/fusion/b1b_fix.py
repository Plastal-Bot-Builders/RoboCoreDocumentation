"""B1 fix: left motor transform set explicitly; frame rebuilt with the brace first so both plates join one body;
shaft flats measured; contact check."""
import traceback
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())

def build_frame(fc, out):
    f = box(fc, -(PLATE_IN + 0.2), -PLATE_Y, FRAME_Z0, PLATE_IN + 0.2, PLATE_Y, FRAME_Z0 + BRACE_T, NEW, None, 'B1 bottom brace'); fb = f.bodies.item(0); fb.name = 'Frame'
    for s in (1, -1):
        box(fc, s * PLATE_IN, -PLATE_Y, FRAME_Z0, s * PLATE_OUT, PLATE_Y, DECK_Z, JOIN, [fb], 'B1 side plate %s' % ('R' if s > 0 else 'L')); fb = big(fc)
    for s in (1, -1):
        box(fc, -6, s * (PLATE_Y - 1), FRAME_Z0, 6, s * 46, FRAME_Z0 + BRACE_T, JOIN, [fb], 'B1 parking leg arm %s' % ('front' if s > 0 else 'rear')); fb = big(fc)
        box(fc, -6, s * 42, 8.0, 6, s * 46, FRAME_Z0 + BRACE_T + 0.1, JOIN, [fb], 'B1 parking leg foot %s (rest angle 10 deg)' % ('front' if s > 0 else 'rear')); fb = big(fc)
    for s in (1, -1):
        for dy in (HOLE_Y, -HOLE_Y):
            cyl_x(fc, s * (PLATE_OUT - 0.5), s * PAD_OUT, dy, HOLE_Z, 10.0, JOIN, [fb], 'B1 motor pad %s y%+.1f' % ('R' if s > 0 else 'L', dy)); fb = big(fc)
    for s in (1, -1):
        sd = 'R' if s > 0 else 'L'
        box(fc, s * (PLATE_IN - 0.5), -10, AXLE_Z + 51, s * (PLATE_OUT + 0.5), 10, AXLE_Z + 63.5, CUT, [fb], 'B1 window: motor encoder connector and plug %s' % sd); fb = big(fc)
        box(fc, s * (PLATE_IN - 0.5), -13, AXLE_Z - 4, s * (PLATE_OUT + 0.5), 13, AXLE_Z + 10, CUT, [fb], 'B1 lower lightening window %s' % sd); fb = big(fc)
        box(fc, s * (PLATE_IN - 0.5), -13, AXLE_Z + 28, s * (PLATE_OUT + 0.5), 13, AXLE_Z + 46, CUT, [fb], 'B1 upper lightening window %s' % sd); fb = big(fc)
        for dy in (HOLE_Y, -HOLE_Y):
            cyl_x(fc, s * (PAD_OUT + 0.1), s * (PAD_OUT - 5.0), dy, HOLE_Z, 4.0, CUT, [fb], 'B1 M3 insert pocket 4x5 motor %s y%+.1f' % (sd, dy)); fb = big(fc)
            cyl_x(fc, s * (PAD_OUT - 4.9), s * (PLATE_IN - 0.1), dy, HOLE_Z, 3.4, CUT, [fb], 'B1 screw tip clearance %s y%+.1f' % (sd, dy)); fb = big(fc)
    cyl_z(fc, DECK_SCREWS, 4.0, DECK_Z - 5.0, DECK_Z + 0.1, CUT, [fb], 'B1 M3 insert pockets 4x5 for the deck screws'); fb = big(fc)
    out.append('frame: %d body, %.2f cm3, box %s' % (fc.bRepBodies.count, fb.volume, bbox(fb)))
    return fb

def build():
    out = []
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('active document is %s' % app().activeDocument.name)
        ms = occs('XRP motor')
        ms[0].transform = motor_matrix(+1); ms[1].transform = motor_matrix(-1)
        adsk.doEvents()
        if d.snapshots.hasPendingSnapshot: d.snapshots.add()
        for o in ms: out.append('%s: largest body box %s' % (o.name, bbox(max(all_bodies(o), key=lambda b: b.volume))))
        old = occ('Frame')
        if old: old.deleteMe()
        fo = L.new_component('Frame (printed PETG)'); fc = fo.component
        build_frame(fc, out)
        save('B1c: left motor placed, frame rebuilt as one body')
        # shaft flats
        flats = set()
        for b in all_bodies(ms[0]):
            if 'Gear shaft' not in b.assemblyContext.name: continue
            for f_ in b.faces:
                g = f_.geometry
                if isinstance(g, adsk.core.Plane) and abs(g.normal.x) < 0.05 and f_.boundingBox.maxPoint.x * 10 > CASE_OUT_X + 1:
                    c = f_.pointOnFace; bb = f_.boundingBox
                    flats.add((round(c.y * 10, 2), round(c.z * 10 - AXLE_Z, 2), round(g.normal.y, 2), round(g.normal.z, 2), round(bb.minPoint.x * 10, 1), round(bb.maxPoint.x * 10, 1)))
        out.append('shaft flats (y, z-axle, ny, nz, x0, x1): %s' % sorted(flats))
        # what touches motor R
        frameB = all_bodies(fo)
        for o in ms:
            best = None
            for a in frameB:
                for b in all_bodies(o):
                    m = app().measureManager.measureMinimumDistance(a, b)
                    if best is None or m.value < best[0]: best = (m.value, b.assemblyContext.name, m.positionOne)
            out.append('frame <-> %s: %.2f at (%.1f, %.1f, %.1f) on %s; interference %.2f mm3' % (o.name, best[0] * 10, best[2].x * 10, best[2].y * 10, best[2].z * 10, best[1], inter(frameB, all_bodies(o))))
        out.append('timeline %d' % d.timeline.count)
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
