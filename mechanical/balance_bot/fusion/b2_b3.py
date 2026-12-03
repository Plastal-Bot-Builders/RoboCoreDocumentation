"""B2: posts on the deck (clear of the board's ON/OFF switch), old post holes filled, screw-tip clearances,
battery cradle (2 x 18650 lying across, end-wall bumpers, strap slots, XT30 notch), 18650 references.
B3: Ø80 wheel (printed, double-D press-fit bore) + TPU tyre, right instance at creation, left instance from identity."""
import traceback, time
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
LOG = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/logs/b2_b3.log'
POSTS2 = [(38.5, 22.0), (-38.5, 22.0), (38.5, -27.5), (-38.5, -27.5)]
POST_D = 8.0
CR_Y0, CR_Y1 = -31.5, 26.0
CELL_D, CELL_L, CELL_Y = 18.5, 69.0, 10.0
WHEEL_IN = 44.3            # 0.5 clear of the gearbox's outer extent (43.8)
WHEEL_W = 14.0
RIM_R, TYRE_R = 35.0, WHEEL_D / 2

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        if occ('Battery cradle'): raise RuntimeError('B2 already built')
        # --- deck: posts, fill old holes, tip clearances; frame: deck-screw tip clearance
        do = occ('Deck'); dc = do.component; db = big(dc)
        cyl_z(dc, POSTS, 3.6, DECK_Z - 0.1, DECK_Z + DECK_T + 0.1, JOIN, [db], 'B2 fill the B1 post holes (posts moved clear of the ON/OFF switch)'); db = big(dc)
        cyl_z(dc, POSTS2, POST_D, DECK_Z + DECK_T - 0.1, CRADLE_Z, JOIN, [db], 'B2 cradle posts 8 dia'); db = big(dc)
        cyl_z(dc, POSTS2, 4.0, CRADLE_Z - 5.0, CRADLE_Z + 0.1, CUT, [db], 'B2 M3 insert pockets 4x5 in the post tops'); db = big(dc)
        cyl_z(dc, POSTS2, 3.4, CRADLE_Z - 8.0, CRADLE_Z - 4.9, CUT, [db], 'B2 cradle screw tip clearance'); db = big(dc)
        log('deck: %d body, %.2f cm3, box %s' % (dc.bRepBodies.count, db.volume, bbox(db)))
        fo = occ('Frame'); fc = fo.component; fb = big(fc)
        cyl_z(fc, DECK_SCREWS, 3.4, DECK_Z - 8.0, DECK_Z - 4.9, CUT, [fb], 'B2 deck screw tip clearance'); fb = big(fc)
        # pads vs gearbox boss: trim 0.2 if they overlap
        mR = [o for o in occs('XRP motor') if o.transform2.translation.x > 0][0]
        case = [b for b in all_bodies(mR) if b.assemblyContext.name.startswith('Bottom half') or b.assemblyContext.name.startswith('Upper half')]
        v = inter([fb.createForAssemblyContext(fo)], case)
        log('pad/gearbox interference before trim: %.3f mm3' % v)
        if v > 0.001:
            for s in (1, -1):
                box(fc, s * (PAD_OUT - 0.2), -15, HOLE_Z - 6, s * (PAD_OUT + 0.5), 15, HOLE_Z + 6, CUT, [fb], 'B2 pad face trim 0.2 %s' % ('R' if s > 0 else 'L')); fb = big(fc)
            log('pad/gearbox interference after trim: %.3f mm3' % inter([fb.createForAssemblyContext(fo)], case))
        save('B2a: posts on the deck, screw-tip clearances')
        # --- battery cradle
        co = L.new_component('Battery cradle (printed PETG)'); cc = co.component
        z0 = CRADLE_Z; zt = z0 + 2.5
        f = box(cc, -42.5, CR_Y0, z0, 42.5, CR_Y1, zt, NEW, None, 'B2 cradle base'); cb = f.bodies.item(0); cb.name = 'Battery cradle'
        for s in (1, -1):
            box(cc, s * 36.5, -21.0, zt - 0.1, s * 39.5, 21.0, z0 + 28.0, JOIN, [cb], 'B2 end wall / bumper %s' % ('R' if s > 0 else 'L')); cb = big(cc)
        for s in (1, -1):
            box(cc, -36.6, s * 20.2, zt - 0.1, 36.6, s * 22.2, z0 + 10.0, JOIN, [cb], 'B2 side lip %s' % ('front' if s > 0 else 'rear')); cb = big(cc)
        cyl_z(cc, POSTS2, 3.4, z0 - 0.1, zt + 0.1, CUT, [cb], 'B2 cradle screw holes 3.4 (M3x10 into the post inserts)'); cb = big(cc)
        for x in (-20.0, 20.0):
            box(cc, x - 2.5, -26.0, z0 - 0.1, x + 2.5, -23.0, zt + 0.1, CUT, [cb], 'B2 strap slot rear x%+.0f' % x); cb = big(cc)
            box(cc, x - 2.5, 23.0, z0 - 0.1, x + 2.5, 25.0, zt + 0.1, CUT, [cb], 'B2 strap slot front x%+.0f' % x); cb = big(cc)
        box(cc, -21.0, CR_Y0 - 0.1, z0 - 0.1, -2.0, -21.5, zt + 0.1, CUT, [cb], 'B2 notch over the XT30 (battery leads drop into the plug)'); cb = big(cc)
        log('cradle: %d body, %.2f cm3, box %s' % (cc.bRepBodies.count, cb.volume, bbox(cb)))
        ro = L.new_component('18650 cells (REF, 1S2P)'); rc = ro.component
        for y in (CELL_Y, -CELL_Y):
            f = cyl_x(rc, -CELL_L / 2, CELL_L / 2, y, zt + 0.5 + CELL_D / 2, CELL_D, NEW, None, 'B2 18650 cell y%+.0f' % y); f.bodies.item(0).name = '18650 cell (REF)'
        try:
            blue = L.appearance('Cell blue (REF)', (40, 110, 200))
            for q in range(rc.bRepBodies.count): L.paint(rc.bRepBodies.item(q), blue)
        except Exception as e: log('paint cells: %s' % str(e)[:60])
        save('B2b: battery cradle and 18650 references')
        # --- B3 wheel and tyre (built at the right-hand position)
        wo = L.new_component('Wheel 80 (printed PETG)'); wc = wo.component
        xi, xo = WHEEL_IN, WHEEL_IN + WHEEL_W
        f = cyl_x(wc, xi, xo, 0, AXLE_Z, 14.0, NEW, None, 'B3 hub 14 dia'); wb = f.bodies.item(0); wb.name = 'Wheel'
        cyl_x(wc, xi + 4.0, xi + 7.0, 0, AXLE_Z, 2 * RIM_R - 1.0, JOIN, [wb], 'B3 web 3 mm'); wb = big(wc)
        cyl_x(wc, xi + 1.0, xo - 1.0, 0, AXLE_Z, 2 * RIM_R, JOIN, [wb], 'B3 rim 70 dia'); wb = big(wc)
        cyl_x(wc, xi + 1.0 + 0.1, xo - 1.0 - 0.1, 0, AXLE_Z, 2 * RIM_R - 6.0, CUT, [wb], 'B3 rim bore (3 mm rim wall)'); wb = big(wc)
        cyl_x(wc, xi + 4.0, xi + 7.0, 0, AXLE_Z, 2 * RIM_R - 1.0, JOIN, [wb], 'B3 web 3 mm (restore after the rim bore)'); wb = big(wc)
        for s in (0, 1):
            xa = xi + 1.0 if s == 0 else xo - 2.0
            cyl_x(wc, xa, xa + 1.0, 0, AXLE_Z, 2 * RIM_R + 2.0, JOIN, [wb], 'B3 tyre flange %s' % ('inner' if s == 0 else 'outer')); wb = big(wc)
        for k in range(6):
            a = math.radians(30 + 60 * k); rr = 20.0
            cyl_x(wc, xi + 3.9, xi + 7.1, rr * math.cos(a), AXLE_Z + rr * math.sin(a), 13.0, CUT, [wb], 'B3 lightening hole %d' % (k + 1)); wb = big(wc)
        sk = L.sketch(wc, L.plane_yz(wc, xi - 0.1), 'B3 double-D bore sk')
        rb = 5.45 / 2; fl = 1.85; ang = math.acos(fl / rb)
        lines = sk.sketchCurves.sketchLines; arcs = sk.sketchCurves.sketchArcs
        def sp(y, z): return L.sp(sk, xi - 0.1, y, AXLE_Z + z)
        za = rb * math.sin(ang)
        a1 = arcs.addByThreePoints(sp(fl, -za), sp(rb, 0), sp(fl, za))
        a2 = arcs.addByThreePoints(sp(-fl, za), sp(-rb, 0), sp(-fl, -za))
        lines.addByTwoPoints(a1.endSketchPoint, a2.startSketchPoint); lines.addByTwoPoints(a2.endSketchPoint, a1.startSketchPoint)
        L.done(sk)
        L.extrude(wc, sk, L.all_profiles(sk), 7.1, CUT, (1, 0, 0), [wb], 'B3 double-D press-fit bore 5.45 / 3.70 x 7 deep'); wb = big(wc)
        cyl_x(wc, xi + 6.9, xo + 0.1, 0, AXLE_Z, 3.0, CUT, [wb], 'B3 3 mm push-off / screw hole'); wb = big(wc)
        log('wheel: %d body, %.2f cm3, box %s' % (wc.bRepBodies.count, wb.volume, bbox(wb)))
        to = L.new_component('Tyre 80 (printed TPU)'); tc = to.component
        f = cyl_x(tc, xi + 2.0, xo - 2.0, 0, AXLE_Z, 2 * TYRE_R, NEW, None, 'B3 tyre outer 80'); tb = f.bodies.item(0); tb.name = 'Tyre'
        cyl_x(tc, xi + 1.9, xo - 1.9, 0, AXLE_Z, 2 * RIM_R - 0.3, CUT, [tb], 'B3 tyre bore 69.7 (0.15 stretch on the 70 rim)'); tb = big(tc)
        log('tyre: %d body, %.2f cm3, box %s' % (tc.bRepBodies.count, tb.volume, bbox(tb)))
        try:
            L.paint(wb, L.appearance('Wheel yellow (PETG)', (235, 175, 40))); L.paint(tb, L.appearance('Tyre black (TPU)', (30, 30, 32)))
            L.paint(big(occ('Frame').component), L.appearance('Frame grey (PETG)', (150, 160, 170)))
            L.paint(big(occ('Deck').component), L.appearance('Frame grey (PETG)', (150, 160, 170)))
            L.paint(cb, L.appearance('Frame grey (PETG)', (150, 160, 170)))
        except Exception as e: log('paint: %s' % str(e)[:60])
        r.occurrences.addExistingComponent(wc, mat((0, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1)))
        r.occurrences.addExistingComponent(tc, mat((0, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1)))
        save('B3: wheels and tyres (left instances from the right ones by a 180 deg turn)')
        # --- checks
        def B(o): return all_bodies(o)
        wR = [o for o in occs('Wheel 80')]; tR = [o for o in occs('Tyre 80')]
        motors = occs('XRP motor')
        for o in wR + tR:
            log('%s box %s' % (o.name, bbox(big(o.component).createForAssemblyContext(o))))
        for w, m_ in zip(sorted(wR, key=lambda o: -big(o.component).createForAssemblyContext(o).boundingBox.minPoint.x), sorted(motors, key=lambda o: -o.transform2.translation.x)):
            wbA = big(w.component).createForAssemblyContext(w)
            shaft = [b for b in B(m_) if b.assemblyContext.name.startswith('Gear shaft')]
            others = [b for b in B(m_) if not b.assemblyContext.name.startswith('Gear shaft')]
            log('%s: wheel<->shaft interference %.2f mm3 (press fit), wheel<->rest of motor %.2f mm' % (w.name, inter([wbA], shaft), min(dist(wbA, b) for b in others)))
        cr = big(co.component).createForAssemblyContext(co); dkA = big(dc).createForAssemblyContext(do)
        board = occ('RoboCore V2'); bparts = B(board)
        log('cradle<->posts interference %.2f, cradle<->board min %.2f mm, posts/deck<->board interference %.2f' % (inter([cr], [dkA]), min(dist(cr, b) for b in bparts), inter([dkA], bparts)))
        log('done in %.0f s; timeline %d' % (time.time() - t0, d.timeline.count))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
