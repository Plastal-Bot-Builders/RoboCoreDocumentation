"""B4c fixes: wheel bore re-cut with the flats facing front/back (the B3 bore was rotated 90 deg); plate windows
widened to clear the encoder board; front cradle lip relieved for the screw heads; motor screws re-placed 0.2 mm out.
Then the affected pairs are re-checked and the affected STLs re-exported."""
import traceback, time, os
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
BB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot'
LOG = BB + '/fusion/logs/b4c.log'
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
WHEEL_IN = 44.3
SEAT = MOTOR_X0 + 9.9 + 0.2

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root(); tl = d.timeline
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        # 1. wheel bore: delete the rotated B3 cut and its sketch, cut it again correctly
        wc = occ('Wheel 80').component
        feat = next((wc.features.extrudeFeatures.item(i) for i in range(wc.features.extrudeFeatures.count) if wc.features.extrudeFeatures.item(i).name.startswith('B3 double-D')), None)
        if feat:
            sk = feat.profile.parentSketch if hasattr(feat.profile, 'parentSketch') else feat.profile.item(0).parentSketch
            feat.deleteMe(); sk.deleteMe(); log('deleted the rotated B3 bore and its sketch')
        wb = big(wc); xi = WHEEL_IN
        sk = L.sketch(wc, L.plane_yz(wc, xi - 0.1), 'B4 double-D bore sk (flats normal to y, as the shaft)')
        rb = 5.45 / 2; fl = 1.85; za = math.sqrt(rb * rb - fl * fl)
        def sp(y, z): return L.sp(sk, xi - 0.1, y, AXLE_Z + z)
        arcs = sk.sketchCurves.sketchArcs; lines = sk.sketchCurves.sketchLines
        top = arcs.addByThreePoints(sp(-fl, za), sp(0, rb), sp(fl, za))
        bot = arcs.addByThreePoints(sp(fl, -za), sp(0, -rb), sp(-fl, -za))
        lines.addByTwoPoints(top.endSketchPoint, bot.startSketchPoint); lines.addByTwoPoints(bot.endSketchPoint, top.startSketchPoint)
        L.done(sk)
        L.extrude(wc, sk, L.all_profiles(sk), 7.1, CUT, (1, 0, 0), [wb], 'B4 double-D press-fit bore 5.45 / flats 3.70, 7 deep'); wb = big(wc)
        # 2. plate windows wider
        fc = occ('Frame').component; fb = big(fc)
        for s in (1, -1):
            box(fc, s * (PLATE_IN - 0.5), -11.5, AXLE_Z + 51, s * (PLATE_OUT + 0.5), 11.5, AXLE_Z + 63.5, CUT, [fb], 'B4 window widened to y +-11.5 (encoder board 20.6 wide) %s' % ('R' if s > 0 else 'L')); fb = big(fc)
        # 3. front cradle lip relief
        cc = occ('Battery cradle').component; cb = big(cc)
        for s in (1, -1):
            box(cc, s * 34.0, 18.5, CRADLE_Z + 2.4, s * 42.6, 26.1, CRADLE_Z + 10.1, CUT, [cb], 'B4 front lip relief for the cradle screw head %s' % ('R' if s > 0 else 'L')); cb = big(cc)
        save('B4c-1: wheel bore re-cut, windows widened, lip relief')
        # 4. motor screws: delete, re-import, place 0.2 mm out, rebuild the chassis group
        old = occs('Screw ISO 7380 M3x25')
        grp = next((r.rigidGroups.item(i) for i in range(r.rigidGroups.count) if r.rigidGroups.item(i).name.startswith('RG chassis')), None)
        members = [grp.occurrences.item(k) for k in range(grp.occurrences.count) if grp.occurrences.item(k).assemblyContext is None] if grp else []
        keep = [m for m in members if not m.name.startswith('Screw ISO 7380 M3x25')]
        if grp: grp.deleteMe()
        for o in old: o.deleteMe()
        before = set(r.occurrences.item(i).entityToken for i in range(r.occurrences.count))
        opts = app().importManager.createSTEPImportOptions(HW + '/Screw_ISO7380_M3x25_button.step'); opts.isViewFit = False
        try: app().importManager.importToTarget(opts, r)
        except Exception: pass
        src = [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).entityToken not in before and r.occurrences.item(i).component.bRepBodies.count > 0][0]
        comp = src.component; comp.name = 'Screw ISO 7380 M3x25 button (STEP; motor gearbox to frame inserts)'
        for q in range(comp.bRepBodies.count): L.paint(comp.bRepBodies.item(q), L.appearance('Hardware steel (STEP)', (205, 205, 210)))
        new = []
        for s in (1, -1):
            for dy in (HOLE_Y, -HOLE_Y):
                new.append(r.occurrences.addExistingComponent(comp, mat((s * SEAT, dy, HOLE_Z), (0, s, 0), (0, 0, 1), (s, 0, 0))))
        src.deleteMe()
        c = adsk.core.ObjectCollection.create()
        for o in keep + new: c.add(o)
        g = r.rigidGroups.add(c, True); g.name = 'RG chassis (frame grounded; deck, cradle, cells, board, motors, fasteners)'
        save('B4c-2: motor screws re-placed 0.2 mm out of the gearbox face')
        # re-check the affected pairs
        frame = [big(fc).createForAssemblyContext(occ('Frame'))]
        crA = [big(cc).createForAssemblyContext(occ('Battery cradle'))]
        for m_ in occs('XRP motor'):
            mb = all_bodies(m_)
            sh = [b for b in mb if b.assemblyContext.name.startswith('Gear shaft')]
            whs = [w for w in occs('Wheel 80') if (big(w.component).createForAssemblyContext(w).boundingBox.minPoint.x > 0) == (m_.transform2.translation.x > 0)]
            wA = [big(whs[0].component).createForAssemblyContext(whs[0])]
            scr = [b for o in new if (o.transform2.translation.x > 0) == (m_.transform2.translation.x > 0) for b in all_bodies(o)]
            log('%s: frame %.2f mm3, wheel/shaft %.2f mm3 (flat press fit), screws/motor %.2f mm3, screws/wheel min %.2f mm' % (
                m_.name[-2:], inter(frame, mb), inter(wA, sh), inter(scr, [b for b in mb if not b.assemblyContext.name.startswith('Gear shaft')]), min(dist(a, b) for a in scr for b in wA)))
        c10 = [b for o in occs('Screw ISO 7380 M3x10') for b in all_bodies(o)]
        log('cradle/M3x10 %.2f mm3' % inter(crA, c10))
        em = d.exportManager
        for prefix, fn in (('Frame', 'BalanceBot_Frame.stl'), ('Battery cradle', 'BalanceBot_Battery_cradle.stl'), ('Wheel 80', 'BalanceBot_Wheel_80_x2.stl')):
            o = occ(prefix); path = BB + '/export/' + fn
            opts = em.createSTLExportOptions(o.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False
            em.execute(opts); log('re-exported %s' % fn)
        log('volumes: frame %.2f, cradle %.2f, wheel %.2f cm3; timeline %d; done in %.0f s' % (big(fc).volume, big(cc).volume, big(wc).volume, tl.count, time.time() - t0))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
