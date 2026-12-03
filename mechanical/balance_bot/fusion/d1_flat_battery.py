"""D1 (Fred 2026-11-09: "Let the battery case sit flat on it's base", after "Lower the battery case right beneath the
controller and set in between the motors instead"). The 3x18650 holder lies flat (cells front-to-back) on a printed
tray between the frame plates, top cell at ~z 88.5, under the deck and below the motors' encoder plugs (z 92.5+).
To make the 61.5 mm-wide holder fit, the plates move out to |x| 31.25..35.25 and the motors and wheels follow
(+14.5 mm per side). The frame is rebuilt; the deck keeps its features with appended changes."""
import traceback, time, os
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
BB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot'
LOG = BB + '/fusion/logs/d1.log'
MECH = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech'
HW = MECH + '/robot_v3/hardware/step'
DX = 14.5
X0N = 31.65 + DX              # 46.15 red motor local z = 0 plane |x|
TZ = 47.53                    # red shaft axis on z 40
PL_IN, PL_OUT = 16.7 + DX + 0.05, 20.7 + DX + 0.05   # 31.25 .. 35.25
PADN = X0N - 8.4 - 0.2        # 37.55, 0.2 off the gearbox boss
HY, HZ = 8.88, TZ + 12.48
SEATN = X0N + 10.2 + 0.2      # 56.55 screw head seat
DS = [(33.25, 14.0), (-33.25, 14.0), (33.25, -14.0), (-33.25, -14.0)]          # deck screws on the plate tops
POSTS = [(22.0, 26.0), (-22.0, 26.0), (22.0, -26.0), (-22.0, -26.0)]           # tray posts on the brace
TRAY_TOP = 66.0
BRACE_TOP = FRAME_Z0 + BRACE_T

def motor_m(s): return mat((s * X0N, 0.0, TZ), (0, s, 0), (0, 0, -1), (-s, 0, 0))

def build_frame(fc, log):
    f = box(fc, -(PL_IN + 0.2), -30.5, FRAME_Z0, PL_IN + 0.2, 30.5, BRACE_TOP, NEW, None, 'D1 bottom brace'); fb = f.bodies.item(0); fb.name = 'Frame'
    for s in (1, -1):
        box(fc, s * PL_IN, -PLATE_Y, FRAME_Z0, s * PL_OUT, PLATE_Y, DECK_Z, JOIN, [fb], 'D1 side plate %s' % ('R' if s > 0 else 'L')); fb = big(fc)
    for s in (1, -1):
        box(fc, -6, s * 30.0, FRAME_Z0, 6, s * 46, BRACE_T + FRAME_Z0, JOIN, [fb], 'D1 parking leg arm %s' % ('front' if s > 0 else 'rear')); fb = big(fc)
        box(fc, -6, s * 42, 8.0, 6, s * 46, BRACE_TOP + 0.1, JOIN, [fb], 'D1 parking leg foot %s (rest angle 10 deg)' % ('front' if s > 0 else 'rear')); fb = big(fc)
    for s in (1, -1):
        for dy in (HY, -HY):
            cyl_x(fc, s * (PL_OUT - 0.5), s * PADN, dy, HZ, 10.0, JOIN, [fb], 'D1 motor pad %s y%+.2f' % ('R' if s > 0 else 'L', dy)); fb = big(fc)
        cyl_z(fc, [(s * 33.25, 14.0), (s * 33.25, -14.0)], 8.0, DECK_Z - 6.0, DECK_Z, JOIN, [fb], 'D1 deck screw bosses %s' % ('R' if s > 0 else 'L')); fb = big(fc)
    for s in (1, -1):
        sd = 'R' if s > 0 else 'L'
        x0, x1 = s * (PL_IN - 0.5), s * (PL_OUT + 0.5)
        box(fc, x0, -11.5, AXLE_Z + 51, x1, 11.5, AXLE_Z + 63.5, CUT, [fb], 'D1 window: encoder cover and plug %s' % sd); fb = big(fc)
        box(fc, x0, -9.5, AXLE_Z + 63.3, x1, 9.5, DECK_Z + 0.1, CUT, [fb], 'D1 top slot for the encoder cover %s' % sd); fb = big(fc)
        box(fc, x0, -13, AXLE_Z + 28, x1, 13, AXLE_Z + 46, CUT, [fb], 'D1 upper lightening window %s' % sd); fb = big(fc)
        box(fc, x0, -8.5, AXLE_Z + 45.9, x1, 8.5, AXLE_Z + 51.1, CUT, [fb], 'D1 crossbar opening for the encoder cover %s' % sd); fb = big(fc)
        box(fc, x0, -13, AXLE_Z - 4, x1, 13, AXLE_Z + 10, CUT, [fb], 'D1 lower lightening window %s' % sd); fb = big(fc)
        for dy in (HY, -HY):
            cyl_x(fc, s * (PADN + 0.1), s * (PADN - 5.25), dy, HZ, 4.0, CUT, [fb], 'D1 M3 insert pocket 4x5.25 motor %s y%+.2f' % (sd, dy)); fb = big(fc)
            cyl_x(fc, s * (PADN - 5.15), s * (PL_IN - 0.1), dy, HZ, 3.4, CUT, [fb], 'D1 screw tip clearance %s y%+.2f' % (sd, dy)); fb = big(fc)
    cyl_z(fc, DS, 4.0, DECK_Z - 5.0, DECK_Z + 0.1, CUT, [fb], 'D1 M3 insert pockets 4x5 for the deck screws'); fb = big(fc)
    cyl_z(fc, DS, 3.4, DECK_Z - 8.0, DECK_Z - 4.9, CUT, [fb], 'D1 deck screw tip clearance'); fb = big(fc)
    cyl_z(fc, POSTS, 3.4, FRAME_Z0 - 0.1, BRACE_TOP + 0.1, CUT, [fb], 'D1 brace holes 3.4 for the tray posts (M3x10 from below)'); fb = big(fc)
    log('frame: %d body, %.2f cm3, box %s' % (fc.bRepBodies.count, fb.volume, bbox(fb)))
    return fb

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        if occ('Battery tray (flat'): raise RuntimeError('D1 already built')
        def coll(lst):
            c = adsk.core.ObjectCollection.create()
            for o in lst: c.add(o)
            return c
        def imp(path, name):
            before = set(r.occurrences.item(i).entityToken for i in range(r.occurrences.count))
            opts = app().importManager.createSTEPImportOptions(path); opts.isViewFit = False
            try: app().importManager.importToTarget(opts, r)
            except Exception: pass
            o = [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).entityToken not in before and (r.occurrences.item(i).component.bRepBodies.count > 0 or r.occurrences.item(i).childOccurrences.count > 0)][0]
            try: o.component.name = name
            except Exception: pass
            return o
        def place(comp, m):
            o = r.occurrences.addExistingComponent(comp, m)
            if not all(abs(o.transform2.getCell(i, j) - m.getCell(i, j)) < 1e-6 for i in range(3) for j in range(4)): raise RuntimeError('matrix did not hold for %s' % comp.name)
            return o
        steel = L.appearance('Hardware steel (STEP)', (205, 205, 210)); brass = L.appearance('Hardware brass (STEP)', (200, 160, 80))
        # ---- 1. clear joints, groups and superseded occurrences
        for i in range(r.asBuiltJoints.count - 1, -1, -1): r.asBuiltJoints.item(i).deleteMe()
        for i in range(r.rigidGroups.count - 1, -1, -1):
            if not r.rigidGroups.item(i).name.startswith('RG archive'): r.rigidGroups.item(i).deleteMe()
        gone = occs('XRP motor red') + [occ('Frame'), occ('Battery cradle between'), occ('Battery holder')] + occs('Screw ISO 7380 M3x25') + occs('Screw ISO 7380 M3x10') + occs('Heat-set insert M3') + occs('Nut ISO')
        log('removing %d occurrences' % len([o for o in gone if o]))
        for o in gone:
            if o: o.deleteMe()
        save('D1a: superseded frame, motors, upright battery cradle and hardware removed')
        # ---- 2. new frame
        fo = L.new_component('Frame (printed PETG)'); fc = fo.component
        build_frame(fc, log)
        try: L.paint(big(fc), L.appearance('Frame grey (PETG)', (150, 160, 170)))
        except Exception: pass
        save('D1b: frame rebuilt for the wider motor spacing')
        # ---- 3. deck
        do = occ('Deck'); dc = do.component; db = big(dc)
        cyl_z(dc, DECK_SCREWS, 3.6, DECK_Z - 0.1, DECK_Z + DECK_T + 0.1, JOIN, [db], 'D1 fill the old deck screw holes'); db = big(dc)
        cyl_z(dc, DS, 3.4, DECK_Z - 0.1, DECK_Z + DECK_T + 0.1, CUT, [db], 'D1 deck screw holes 3.4 over the plate tops'); db = big(dc)
        for s in (1, -1):
            box(dc, s * 14.0, -6.0, DECK_Z - 0.1, s * 29.0, 6.0, DECK_Z + DECK_T + 0.1, CUT, [db], 'D1 motor cable slot %s' % ('R' if s > 0 else 'L')); db = big(dc)
        log('deck: %d body, %.2f cm3' % (dc.bRepBodies.count, db.volume))
        # ---- 4. flat battery tray
        to = L.new_component('Battery tray (flat, between the motors, printed PETG)'); tc = to.component
        f = box(tc, -31.0, -42.0, TRAY_TOP - 3.0, 31.0, 42.0, TRAY_TOP, NEW, None, 'D1 tray plate'); tb = f.bodies.item(0); tb.name = 'Battery tray'
        cyl_z(tc, POSTS, 8.0, BRACE_TOP, TRAY_TOP - 2.9, JOIN, [tb], 'D1 tray posts 8 dia down to the brace'); tb = big(tc)
        cyl_z(tc, POSTS, 4.0, BRACE_TOP - 0.1, BRACE_TOP + 5.0, CUT, [tb], 'D1 M3 insert pockets 4x5 in the post feet'); tb = big(tc)
        cyl_z(tc, POSTS, 3.4, BRACE_TOP + 4.9, BRACE_TOP + 7.5, CUT, [tb], 'D1 post screw tip clearance'); tb = big(tc)
        for sx in (1, -1):
            for sy in (1, -1):
                box(tc, sx * 24.0, sy * 39.65, TRAY_TOP - 0.1, sx * 30.5, sy * 41.65, TRAY_TOP + 5.0, JOIN, [tb], 'D1 end stop x%+d y%+d (clear of the spring tabs)' % (sx, sy)); tb = big(tc)
        try: L.paint(tb, L.appearance('Frame grey (PETG)', (150, 160, 170)))
        except Exception: pass
        log('tray: %d body, %.2f cm3, box %s' % (tc.bRepBodies.count, tb.volume, bbox(tb)))
        save('D1c: deck holes moved, cable slots; flat battery tray on four posts')
        # ---- 5. imported parts at creation
        ms = imp(MECH + '/robot/vendor/sparkfun_DG01D-E/DG01D-E_positioned_for_RoboCore.step', 'XRP motor red (DG01D-E, STEP)')
        mR = r.occurrences.addExistingComponent(ms.component, motor_m(+1)); mL = r.occurrences.addExistingComponent(ms.component, motor_m(-1)); ms.deleteMe()
        hs = imp(MECH + '/robot/export/components/Battery_holder_3x18650.step', 'Battery holder 3x18650 (STEP; flat on the tray)')
        holder = r.occurrences.addExistingComponent(hs.component, mat((0.0, 0.0, TRAY_TOP + 0.9), (1, 0, 0), (0, 0, 1), (0, -1, 0))); hs.deleteMe()
        s25 = imp(HW + '/Screw_ISO7380_M3x25_button.step', 'Screw ISO 7380 M3x25 button (STEP; motor gearbox to frame inserts)')
        s10 = imp(HW + '/Screw_ISO7380_M3x10_button.step', 'Screw ISO 7380 M3x10 button (STEP; deck to frame, tray posts to brace)')
        si = imp(HW + '/Insert_heatset_M3_OD4.0_L5.0.step', 'Heat-set insert M3 4.0x5.0 (STEP; motor pads, frame tops, tray posts)')
        for o, app_ in ((s25, steel), (s10, steel), (si, brass)):
            for q in range(o.component.bRepBodies.count): L.paint(o.component.bRepBodies.item(q), app_)
        hw = []
        down = ((1, 0, 0), (0, -1, 0), (0, 0, -1))
        for s in (1, -1):
            for dy in (HY, -HY):
                hw.append(r.occurrences.addExistingComponent(s25.component, mat((s * SEATN, dy, HZ), (0, s, 0), (0, 0, 1), (s, 0, 0))))
                hw.append(r.occurrences.addExistingComponent(si.component, mat((s * PADN, dy, HZ), (0, s, 0), (0, 0, 1), (s, 0, 0))))
        for (x, y) in DS:
            hw.append(r.occurrences.addExistingComponent(si.component, mat((x, y, DECK_Z))))
            hw.append(r.occurrences.addExistingComponent(s10.component, mat((x, y, DECK_Z + DECK_T))))
        for (x, y) in POSTS:
            hw.append(r.occurrences.addExistingComponent(si.component, mat((x, y, BRACE_TOP), *down)))
            hw.append(r.occurrences.addExistingComponent(s10.component, mat((x, y, FRAME_Z0), *down)))
        for o in (s25, s10, si): o.deleteMe()
        log('placed: 2 motors, holder, %d fasteners' % len(hw))
        save('D1d: red motors, flat holder and fasteners placed')
        # ---- 6. wheels and tyres moved out by re-instancing
        wsrc = [w for w in occs('Wheel 80') if abs(w.transform2.translation.x) < 1e-6 and w.transform2.getCell(0, 0) > 0][0]
        tsrc = [t for t in occs('Tyre 80') if abs(t.transform2.translation.x) < 1e-6 and t.transform2.getCell(0, 0) > 0][0]
        oldwt = occs('Wheel 80') + occs('Tyre 80')
        mRw = mat((DX, 0, 0)); mLw = mat((-DX, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1))
        wR = place(wsrc.component, mRw); wL = place(wsrc.component, mLw); tR = place(tsrc.component, mRw); tL = place(tsrc.component, mLw)
        for o in oldwt: o.deleteMe()
        # ---- 7. grounding, groups, joints
        fo.isGrounded = True
        chassis = [fo, do, to, holder, occ('RoboCore V2'), mR, mL] + occs('Screw ISO') + occs('Heat-set insert')
        g = r.rigidGroups.add(coll(chassis), True); g.name = 'RG chassis (frame grounded; deck, flat battery tray + holder, board, red motors, fasteners)'
        for w, t, m_, side in ((wR, tR, mR, 'right'), (wL, tL, mL, 'left')):
            gw = r.rigidGroups.add(coll([w, t]), True); gw.name = 'RG wheel %s (wheel + tyre)' % side
            wb = big(w.component).createForAssemblyContext(w)
            hub = max((f_ for f_ in wb.faces if isinstance(f_.geometry, adsk.core.Cylinder) and abs(f_.geometry.radius * 10 - 7.0) < 0.05), key=lambda f_: f_.area)
            ji = r.asBuiltJoints.createInput(m_, w, adsk.fusion.JointGeometry.createByNonPlanarFace(hub, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint))
            ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
            j = r.asBuiltJoints.add(ji); j.name = 'Wheel %s revolute (on the red motor shaft)' % side
            o_ = j.geometry.origin; log('%s joint through (%.1f, %.1f, %.1f)' % (side, o_.x * 10, o_.y * 10, o_.z * 10))
        save('D1e: wheels moved out, chassis and wheel groups, wheel joints')
        # ---- 8. quick checks
        fA = [big(fc).createForAssemblyContext(fo)]; tA = [big(tc).createForAssemblyContext(to)]; hb = all_bodies(holder)
        mb = [b for m_ in (mR, mL) for b in all_bodies(m_)]
        log('frame/motors %.2f, holder/tray %.2f, holder/frame %.2f, holder/motors %.2f, tray/frame %.2f mm3' % (inter(fA, mb), inter(hb, tA), inter(hb, fA), inter(hb, mb), inter(tA, fA)))
        log('holder<->frame %.2f mm, holder<->motors %.2f mm, holder<->deck %.2f mm' % (min(dist(a, fA[0]) for a in hb), min(dist(a, b) for a in hb for b in mb), min(dist(a, big(dc).createForAssemblyContext(do)) for a in hb)))
        tmp = adsk.fusion.TemporaryBRepManager.get(); P = adsk.core.Point3D.create
        for s in (1, -1):
            x0, x1 = sorted((s * (X0N - 17.5 - 13.0), s * (X0N - 17.5)))
            plug = tmp.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 20, 0, 9.55), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1 - x0) / 10, 1.5, 0.6))
            log('encoder plug envelope %s (x %.1f..%.1f, z 92.5..98.5) <-> holder %.2f mm, <-> frame %.2f mm' % ('R' if s > 0 else 'L', x0, x1, min(app().measureManager.measureMinimumDistance(plug, b).value * 10 for b in hb), app().measureManager.measureMinimumDistance(plug, fA[0]).value * 10))
        for w, m_ in ((wR, mR), (wL, mL)):
            wA = [big(w.component).createForAssemblyContext(w)]
            log('%s: wheel/motor %.2f mm3, wheel<->motor screws %.2f mm' % (w.name, inter(wA, all_bodies(m_)), min(dist(wA[0], b) for o in occs('Screw ISO 7380 M3x25') for b in all_bodies(o))))
        log('done in %.0f s; timeline %d' % (time.time() - t0, d.timeline.count))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
