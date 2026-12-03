"""B1: place motors and board; build the frame (side plates, pads, insert pockets, windows, brace, parking legs)
and the deck (board standoffs, frame screw holes, post holes, cable slot)."""
import traceback
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())

def build():
    out = []
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('active document is %s' % app().activeDocument.name)
        if occ('Frame'): raise RuntimeError('B1 already built')
        up = d.userParameters
        for n, v, c in (('bb_wheel_d', WHEEL_D, 'wheel diameter'), ('bb_axle_z', AXLE_Z, 'axle height above ground'), ('bb_rim_x', RIM_X, 'motor case rim |x|'),
                        ('bb_plate_t', PLATE_OUT - PLATE_IN, 'side plate thickness'), ('bb_deck_z', DECK_Z, 'deck underside height'), ('bb_cradle_z', CRADLE_Z, 'battery cradle base height')):
            if up.itemByName(n) is None: up.add(n, adsk.core.ValueInput.createByString('%g mm' % v), 'mm', c)
        # motors and board
        mR = occ('XRP motor'); mR.transform = motor_matrix(+1)
        mL = r.occurrences.addExistingComponent(mR.component, motor_matrix(-1))
        bo = occ('RoboCore V2 controller'); bo.transform = mat((0, 0, BOARD_Z))
        adsk.doEvents()
        if d.snapshots.hasPendingSnapshot: d.snapshots.add()
        out.append('motors placed: R box %s, L box %s; board box %s' % (bbox(max(all_bodies(mR), key=lambda b: b.volume)), bbox(max(all_bodies(mL), key=lambda b: b.volume)), bbox(max(all_bodies(bo), key=lambda b: b.volume))))
        # frame
        fo = L.new_component('Frame (printed PETG)'); fc = fo.component
        f = box(fc, PLATE_IN, -PLATE_Y, FRAME_Z0, PLATE_OUT, PLATE_Y, DECK_Z, NEW, None, 'B1 side plate R'); fb = f.bodies.item(0); fb.name = 'Frame'
        box(fc, -PLATE_IN, -PLATE_Y, FRAME_Z0, -PLATE_OUT, PLATE_Y, DECK_Z, JOIN, [fb], 'B1 side plate L'); fb = big(fc)
        box(fc, -PLATE_IN, -PLATE_Y, FRAME_Z0, PLATE_IN, PLATE_Y, FRAME_Z0 + BRACE_T, JOIN, [fb], 'B1 bottom brace'); fb = big(fc)
        for s in (1, -1):
            box(fc, -6, s * PLATE_Y - s * 1, FRAME_Z0, 6, s * 46, FRAME_Z0 + BRACE_T, JOIN, [fb], 'B1 parking leg arm %s' % ('front' if s > 0 else 'rear')); fb = big(fc)
            box(fc, -6, s * 42, 8.0, 6, s * 46, FRAME_Z0 + BRACE_T, JOIN, [fb], 'B1 parking leg foot %s (rest angle 10 deg)' % ('front' if s > 0 else 'rear')); fb = big(fc)
        for s in (1, -1):
            for dy in (HOLE_Y, -HOLE_Y):
                cyl_x(fc, s * PLATE_OUT - s * 0.5, s * PAD_OUT, dy, HOLE_Z, 10.0, JOIN, [fb], 'B1 motor pad %s y%+.1f' % ('R' if s > 0 else 'L', dy)); fb = big(fc)
        for s in (1, -1):
            box(fc, s * (PLATE_IN - 0.5), -10, AXLE_Z + 51, s * (PLATE_OUT + 0.5), 10, AXLE_Z + 63.5, CUT, [fb], 'B1 window: motor encoder connector and plug %s' % ('R' if s > 0 else 'L')); fb = big(fc)
            box(fc, s * (PLATE_IN - 0.5), -13, AXLE_Z - 4, s * (PLATE_OUT + 0.5), 13, AXLE_Z + 10, CUT, [fb], 'B1 lightening window %s' % ('R' if s > 0 else 'L')); fb = big(fc)
            box(fc, s * (PLATE_IN - 0.5), -13, AXLE_Z + 28, s * (PLATE_OUT + 0.5), 13, AXLE_Z + 46, CUT, [fb], 'B1 upper lightening window %s' % ('R' if s > 0 else 'L')); fb = big(fc)
            for dy in (HOLE_Y, -HOLE_Y):
                cyl_x(fc, s * PAD_OUT + s * 0.1, s * (PAD_OUT - 5.0), dy, HOLE_Z, 4.0, CUT, [fb], 'B1 M3 insert pocket 4x5 motor %s y%+.1f' % ('R' if s > 0 else 'L', dy)); fb = big(fc)
                cyl_x(fc, s * (PAD_OUT - 4.9), s * (PLATE_IN - 0.1), dy, HOLE_Z, 3.4, CUT, [fb], 'B1 screw tip clearance %s y%+.1f' % ('R' if s > 0 else 'L', dy)); fb = big(fc)
        cyl_z(fc, DECK_SCREWS, 4.0, DECK_Z - 5.0, DECK_Z + 0.1, CUT, [fb], 'B1 M3 insert pockets 4x5 for the deck screws'); fb = big(fc)
        out.append('frame: %d body, %.2f cm3, box %s' % (fc.bRepBodies.count, fb.volume, bbox(fb)))
        save('B1a: motors and board placed, frame built')
        # deck
        do = L.new_component('Deck (printed PETG)'); dc = do.component
        f = box(dc, -42, -32, DECK_Z, 42, 32, DECK_Z + DECK_T, NEW, None, 'B1 deck plate'); db = f.bodies.item(0); db.name = 'Deck'
        cyl_z(dc, BOARD_HOLES, 6.0, DECK_Z + DECK_T - 0.1, BOARD_Z, JOIN, [db], 'B1 board standoffs 6 x 5'); db = big(dc)
        cyl_z(dc, BOARD_HOLES, 1.7, BOARD_Z - 6.0, BOARD_Z + 0.1, CUT, [db], 'B1 M2 pilots 1.7 x 6 (M2x6 thread-forming)'); db = big(dc)
        cyl_z(dc, DECK_SCREWS, 3.4, DECK_Z - 0.1, DECK_Z + DECK_T + 0.1, CUT, [db], 'B1 deck screw holes 3.4 (M3x10 into the frame inserts)'); db = big(dc)
        cyl_z(dc, POSTS, 3.4, DECK_Z - 0.1, DECK_Z + DECK_T + 0.1, CUT, [db], 'B1 cradle post holes 3.4 (M3x10 from below)'); db = big(dc)
        box(dc, -12, -7, DECK_Z - 0.1, 12, 7, DECK_Z + DECK_T + 0.1, CUT, [db], 'B1 cable slot from the motor plugs'); db = big(dc)
        out.append('deck: %d body, %.2f cm3, box %s' % (dc.bRepBodies.count, db.volume, bbox(db)))
        save('B1b: deck built')
        # shaft double-D flats (for the B3 wheel bore)
        shaft = None
        for b in all_bodies(mR):
            if 'Gear shaft' in b.assemblyContext.name: shaft = b
        flats = []
        if shaft:
            for f_ in shaft.faces:
                g = f_.geometry
                if isinstance(g, adsk.core.Plane) and abs(g.normal.x) < 0.05:
                    bb = f_.boundingBox
                    if bb.minPoint.x * 10 > CASE_OUT_X - 0.5:
                        c = f_.pointOnFace; flats.append((round(c.y * 10, 2), round(c.z * 10 - AXLE_Z, 2), round(g.normal.y, 2), round(g.normal.z, 2)))
        out.append('shaft flats beyond the case (y, z-axle, ny, nz): %s' % sorted(set(flats)))
        # checks
        frameB = all_bodies(fo); deckB = all_bodies(do); mRB = all_bodies(mR); mLB = all_bodies(mL); bB = all_bodies(bo)
        out.append('frame<->motor R %.2f (int %.2f mm3), frame<->motor L %.2f (int %.2f), deck<->motors %.2f, deck<->board %.2f (int %.2f), frame<->deck int %.2f' % (
            min(dist(a, b) for a in frameB for b in mRB), inter(frameB, mRB), min(dist(a, b) for a in frameB for b in mLB), inter(frameB, mLB),
            min(dist(a, b) for a in deckB for b in mRB + mLB), min(dist(a, b) for a in deckB for b in bB), inter(deckB, bB), inter(frameB, deckB)))
        out.append('timeline %d' % d.timeline.count)
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
