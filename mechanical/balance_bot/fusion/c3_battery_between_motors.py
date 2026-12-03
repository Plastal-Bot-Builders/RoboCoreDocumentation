"""C3 (Fred 2026-11-09: "Lower the battery case right beneath the controller and set in between the motors instead").
The 3x18650 holder stands as a slab in the 33.4 mm gap between the frame plates (cells front-to-back, stacked three
high), on the bottom brace, z 30.2..91.7, just under the motors' encoder plugs (z ~92.5..98.5) and the deck.
Also: the wheel hub, removed by the B3 rim bore between x 45.4 and 57.2, is restored and its bore re-cut."""
import traceback, time, os
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
BB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot'
LOG = BB + '/fusion/logs/c3.log'
MECH = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech'
HW = MECH + '/robot_v3/hardware/step'
POSTS2 = [(38.5, 22.0), (-38.5, 22.0), (38.5, -27.5), (-38.5, -27.5)]
WHEEL_IN = 44.3
BRACE_TOP = FRAME_Z0 + BRACE_T          # 30.0
H_XOFF, H_ZC = -9.8, BRACE_TOP + 0.2 + 30.75   # holder envelope x -11.76..11.76, plastic z 30.2..91.7
WALL_IN, WALL_T, WALL_Y, WALL_TOP = 12.2, 2.5, 41.8, 86.0
FLANGE_HOLES = [(15.3, 12.0), (-15.3, 12.0), (15.3, -12.0), (-15.3, -12.0)]

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        if occ('Battery cradle between'): raise RuntimeError('C3 already built')
        def coll(lst):
            c = adsk.core.ObjectCollection.create()
            for o in lst: c.add(o)
            return c
        def tz(o): return o.transform2.translation.z * 10
        P = adsk.core.Point3D.create
        def ins(b, x, y, z): return b.pointContainment(P(x / 10, y / 10, z / 10)) == adsk.fusion.PointContainment.PointInsidePointContainment
        # ---- 1. wheel hub restored, bore and push-off hole re-cut
        wo = occ('Wheel 80'); wc = wo.component; wb = big(wc)
        cyl_x(wc, WHEEL_IN, WHEEL_IN + 14.0, 0, AXLE_Z, 14.0, JOIN, [wb], 'C3 restore the 14 dia hub (the B3 rim bore had cut it away)'); wb = big(wc)
        xi = WHEEL_IN
        sk = L.sketch(wc, L.plane_yz(wc, xi - 0.1), 'C3 double-D bore sk')
        rb = 5.45 / 2; fl = 1.85; za = math.sqrt(rb * rb - fl * fl)
        def sp(y, z): return L.sp(sk, xi - 0.1, y, AXLE_Z + z)
        top = sk.sketchCurves.sketchArcs.addByThreePoints(sp(-fl, za), sp(0, rb), sp(fl, za))
        bot = sk.sketchCurves.sketchArcs.addByThreePoints(sp(fl, -za), sp(0, -rb), sp(-fl, -za))
        sk.sketchCurves.sketchLines.addByTwoPoints(top.endSketchPoint, bot.startSketchPoint); sk.sketchCurves.sketchLines.addByTwoPoints(bot.endSketchPoint, top.startSketchPoint)
        L.done(sk)
        L.extrude(wc, sk, L.all_profiles(sk), 7.1, CUT, (1, 0, 0), [wb], 'C3 double-D press-fit bore re-cut 5.45 / flats 3.70, 7 deep'); wb = big(wc)
        cyl_x(wc, xi + 6.9, xi + 14.1, 0, AXLE_Z, 3.0, CUT, [wb], 'C3 3 mm push-off / screw hole re-cut'); wb = big(wc)
        wA = wb.createForAssemblyContext(wo)
        log('wheel: %.2f cm3; hub solid at x 47 r 3.5: %s, r 6.5: %s; bore open at x 47 r 1.5: %s' % (wb.volume, ins(wA, 47, 0, AXLE_Z + 3.5), ins(wA, 47, 0, AXLE_Z + 6.5), not ins(wA, 47, 0, AXLE_Z + 1.5)))
        # ---- 2. remove the tray, its hardware, the holder instance and the posts
        for i in range(r.rigidGroups.count - 1, -1, -1):
            if r.rigidGroups.item(i).name.startswith('RG chassis'): r.rigidGroups.item(i).deleteMe()
        gone = [occ('Battery tray'), occ('Battery holder')] + [o for o in occs('Screw ISO 7380 M3x10') if abs(tz(o) - 150.0) < 0.05] + [o for o in occs('Heat-set insert M3') if abs(tz(o) - 148.0) < 0.05]
        log('removing: %s' % [o.name.split(' (')[0] for o in gone if o])
        for o in gone:
            if o: o.deleteMe()
        do = occ('Deck'); dc = do.component; db = big(dc)
        cyl_z(dc, POSTS2, 8.4, DECK_Z + DECK_T, 148.1, CUT, [db], 'C3 posts removed (battery now between the motors)'); db = big(dc)
        box(dc, -20.0, -32.1, DECK_Z - 0.1, -2.0, -26.0, DECK_Z + DECK_T + 0.1, CUT, [db], 'C3 rear notch for the battery leads up to the XT30'); db = big(dc)
        log('deck: %d body, %.2f cm3, box %s' % (dc.bRepBodies.count, db.volume, bbox(db)))
        fo = occ('Frame'); fc = fo.component; fb = big(fc)
        cyl_z(fc, FLANGE_HOLES, 3.4, FRAME_Z0 - 0.1, BRACE_TOP + 0.1, CUT, [fb], 'C3 brace holes 3.4 for the battery cradle (M3x10 + nyloc)'); fb = big(fc)
        save('C3a: hub restored; tray, posts and tray hardware removed; deck notch; brace holes')
        # ---- 3. cradle between the plates
        co = L.new_component('Battery cradle between the motors (printed PETG)'); cc = co.component
        xo = WALL_IN + WALL_T
        f = box(cc, WALL_IN, -WALL_Y, BRACE_TOP, xo, WALL_Y, WALL_TOP, NEW, None, 'C3 wall R'); cb = f.bodies.item(0); cb.name = 'Battery cradle'
        box(cc, -xo, -WALL_Y + 2.0, BRACE_TOP, xo, -WALL_Y, BRACE_TOP + 5.0, JOIN, [cb], 'C3 rear tie bar'); cb = big(cc)
        box(cc, -xo, WALL_Y - 2.0, BRACE_TOP, xo, WALL_Y, BRACE_TOP + 5.0, JOIN, [cb], 'C3 front tie bar'); cb = big(cc)
        box(cc, -WALL_IN, -WALL_Y, BRACE_TOP, -xo, WALL_Y, WALL_TOP, JOIN, [cb], 'C3 wall L'); cb = big(cc)
        for s in (1, -1):
            box(cc, s * (xo - 0.2), -18.0, BRACE_TOP, s * 16.4, 18.0, BRACE_TOP + 2.0, JOIN, [cb], 'C3 flange %s' % ('R' if s > 0 else 'L')); cb = big(cc)
        cyl_z(cc, FLANGE_HOLES, 3.4, BRACE_TOP - 0.1, BRACE_TOP + 2.1, CUT, [cb], 'C3 flange holes 3.4'); cb = big(cc)
        for s in (1, -1):
            for zt in (50.0, 70.0):
                box(cc, s * (xo - 0.6), -WALL_Y - 0.1, zt - 2.0, s * (xo + 0.1), WALL_Y + 0.1, zt + 2.0, CUT, [cb], 'C3 cable-tie groove z %.0f %s' % (zt, 'R' if s > 0 else 'L')); cb = big(cc)
        try: L.paint(cb, L.appearance('Frame grey (PETG)', (150, 160, 170)))
        except Exception as e: log('paint: %s' % str(e)[:60])
        log('cradle: %d body, %.2f cm3, box %s' % (cc.bRepBodies.count, cb.volume, bbox(cb)))
        # ---- 4. holder (fresh import so the source sits at identity)
        before = set(r.occurrences.item(i).entityToken for i in range(r.occurrences.count))
        opts = app().importManager.createSTEPImportOptions(MECH + '/robot/export/components/Battery_holder_3x18650.step'); opts.isViewFit = False
        try: app().importManager.importToTarget(opts, r)
        except Exception: pass
        hs = [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).entityToken not in before][0]
        try: hs.component.name = 'Battery holder 3x18650 (STEP; between the motors)'
        except Exception: pass
        holder = r.occurrences.addExistingComponent(hs.component, mat((H_XOFF, 0.0, H_ZC), (0, 0, 1), (1, 0, 0), (0, 1, 0)))
        hs.deleteMe()
        save('C3b: battery cradle between the motors, 3x18650 holder placed as an upright slab')
        # ---- 5. hardware: cradle screws + nylocs
        def place(comp, m):
            o = r.occurrences.addExistingComponent(comp, m)
            if not all(abs(o.transform2.getCell(i, j) - m.getCell(i, j)) < 1e-6 for i in range(3) for j in range(4)): raise RuntimeError('matrix did not hold for %s' % comp.name)
            return o
        c10 = occs('Screw ISO 7380 M3x10')[0].component
        hw = [place(c10, mat((x, y, BRACE_TOP + 2.0))) for (x, y) in FLANGE_HOLES]
        before = set(r.occurrences.item(i).entityToken for i in range(r.occurrences.count))
        opts = app().importManager.createSTEPImportOptions(HW + '/Nut_ISO10511_M3_nyloc.step'); opts.isViewFit = False
        try: app().importManager.importToTarget(opts, r)
        except Exception: pass
        ns_ = [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).entityToken not in before and r.occurrences.item(i).component.bRepBodies.count > 0][0]
        ns_.component.name = 'Nut ISO 10511 M3 nyloc (STEP; battery cradle, under the brace)'
        for q in range(ns_.component.bRepBodies.count): L.paint(ns_.component.bRepBodies.item(q), L.appearance('Hardware steel (STEP)', (205, 205, 210)))
        for (x, y) in FLANGE_HOLES: hw.append(r.occurrences.addExistingComponent(ns_.component, mat((x, y, FRAME_Z0 - 4.0))))
        ns_.deleteMe()
        log('hardware placed: %d' % len(hw))
        # ---- 6. groups
        chassis = [fo, do, co, holder, occ('RoboCore V2')] + occs('XRP motor red') + occs('Screw ISO') + occs('Heat-set insert') + occs('Nut ISO')
        g = r.rigidGroups.add(coll(chassis), True); g.name = 'RG chassis (frame grounded; deck, battery cradle + holder, board, red motors, fasteners)'
        save('C3c: cradle fasteners and chassis group')
        # ---- 7. quick checks
        hb = all_bodies(holder); cA = [big(cc).createForAssemblyContext(co)]; fA = [big(fc).createForAssemblyContext(fo)]
        mb = [b for m in occs('XRP motor red') for b in all_bodies(m)]
        log('holder box %s' % (bbox(max(hb, key=lambda b: b.volume)),))
        log('holder/cradle %.2f mm3, holder/frame %.2f mm3, holder/motors %.2f mm3, cradle/frame %.2f mm3, holder<->deck %.2f mm, holder<->motors %.2f mm' % (
            inter(hb, cA), inter(hb, fA), inter(hb, mb), inter(cA, fA), min(dist(a, big(dc).createForAssemblyContext(do)) for a in hb), min(dist(a, b) for a in hb for b in mb)))
        tmp = adsk.fusion.TemporaryBRepManager.get()
        for s in (1, -1):
            x0, x1 = sorted((s * 1.15, s * 14.15))
            ob = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 20, 0, 9.55), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10, 1.5, 0.6)
            plug = tmp.createBox(ob)
            log('encoder plug envelope %s (x %.1f..%.1f, y +-7.5, z 92.5..98.5) <-> holder %.2f mm' % ('R' if s > 0 else 'L', x0, x1, min(app().measureManager.measureMinimumDistance(plug, b).value * 10 for b in hb)))
        log('done in %.0f s; timeline %d' % (time.time() - t0, d.timeline.count))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
