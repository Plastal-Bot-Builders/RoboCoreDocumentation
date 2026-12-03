"""C3d: the cradle screws' heads did not fit on the 1.9 mm flange between the cradle wall and the frame plate.
Brace and flanges extended past the plate ends (|y| 20..30.5), fixings moved to (+-15.3, +-25.5), wall notches for
the heads, old holes filled; screws and nylocs re-placed."""
import traceback, time
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
LOG = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/logs/c3d.log'
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
BRACE_TOP = FRAME_Z0 + BRACE_T
OLD = [(15.3, 12.0), (-15.3, 12.0), (15.3, -12.0), (-15.3, -12.0)]
NEW_H = [(15.3, 25.5), (-15.3, 25.5), (15.3, -25.5), (-15.3, -25.5)]

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root()
        def tz(o): return o.transform2.translation.z * 10
        def near(o, pts): return any(abs(o.transform2.translation.x * 10 - x) < 0.05 and abs(o.transform2.translation.y * 10 - y) < 0.05 for (x, y) in pts)
        for i in range(r.rigidGroups.count - 1, -1, -1):
            if r.rigidGroups.item(i).name.startswith('RG chassis'): r.rigidGroups.item(i).deleteMe()
        gone = [o for o in occs('Screw ISO 7380 M3x10') if near(o, OLD)] + [o for o in occs('Nut ISO 10511') if near(o, OLD)]
        log('removing %d cradle fasteners' % len(gone))
        for o in gone: o.deleteMe()
        fo = occ('Frame'); fc = fo.component; fb = big(fc)
        cyl_z(fc, OLD, 3.5, FRAME_Z0 - 0.1, BRACE_TOP + 0.1, JOIN, [fb], 'C3d fill the first cradle holes'); fb = big(fc)
        for s in (1, -1):
            box(fc, -16.9, s * 19.9, FRAME_Z0, 16.9, s * 30.5, BRACE_TOP, JOIN, [fb], 'C3d brace extension %s (cradle fixings past the plate ends)' % ('front' if s > 0 else 'rear')); fb = big(fc)
        cyl_z(fc, NEW_H, 3.4, FRAME_Z0 - 0.1, BRACE_TOP + 0.1, CUT, [fb], 'C3d brace holes 3.4 for the cradle (M3x10 + nyloc)'); fb = big(fc)
        co = occ('Battery cradle between'); cc = co.component; cb = big(cc)
        cyl_z(cc, OLD, 3.5, BRACE_TOP - 0.1, BRACE_TOP + 2.1, JOIN, [cb], 'C3d fill the first flange holes'); cb = big(cc)
        for sx in (1, -1):
            for sy in (1, -1):
                box(cc, sx * 14.5, sy * 17.9, BRACE_TOP, sx * 16.4, sy * 30.5, BRACE_TOP + 2.0, JOIN, [cb], 'C3d flange extension x%+d y%+d' % (sx, sy)); cb = big(cc)
                box(cc, sx * 12.1, sy * 22.0, BRACE_TOP + 1.9, sx * 14.8, sy * 29.0, BRACE_TOP + 6.5, CUT, [cb], 'C3d wall notch for the screw head x%+d y%+d' % (sx, sy)); cb = big(cc)
        cyl_z(cc, NEW_H, 3.4, BRACE_TOP - 0.1, BRACE_TOP + 2.1, CUT, [cb], 'C3d flange holes 3.4'); cb = big(cc)
        log('frame %.2f cm3, cradle %.2f cm3 (%d body)' % (fb.volume, cb.volume, cc.bRepBodies.count))
        save('C3d-1: brace and flanges extended, cradle fixings moved past the plate ends')
        def place(comp, m):
            o = r.occurrences.addExistingComponent(comp, m)
            if not all(abs(o.transform2.getCell(i, j) - m.getCell(i, j)) < 1e-6 for i in range(3) for j in range(4)): raise RuntimeError('matrix did not hold for %s' % comp.name)
            return o
        c10 = occs('Screw ISO 7380 M3x10')[0].component
        hw = [place(c10, mat((x, y, BRACE_TOP + 2.0))) for (x, y) in NEW_H]
        before = set(r.occurrences.item(i).entityToken for i in range(r.occurrences.count))
        opts = app().importManager.createSTEPImportOptions(HW + '/Nut_ISO10511_M3_nyloc.step'); opts.isViewFit = False
        try: app().importManager.importToTarget(opts, r)
        except Exception: pass
        ns_ = [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).entityToken not in before and r.occurrences.item(i).component.bRepBodies.count > 0][0]
        ns_.component.name = 'Nut ISO 10511 M3 nyloc (STEP; battery cradle, under the brace)'
        for q in range(ns_.component.bRepBodies.count): L.paint(ns_.component.bRepBodies.item(q), L.appearance('Hardware steel (STEP)', (205, 205, 210)))
        for (x, y) in NEW_H: hw.append(r.occurrences.addExistingComponent(ns_.component, mat((x, y, FRAME_Z0 - 4.0))))
        ns_.deleteMe()
        c = adsk.core.ObjectCollection.create()
        for o in [fo, occ('Deck'), co, occ('Battery holder'), occ('RoboCore V2')] + occs('XRP motor red') + occs('Screw ISO') + occs('Heat-set insert') + occs('Nut ISO'): c.add(o)
        g = r.rigidGroups.add(c, True); g.name = 'RG chassis (frame grounded; deck, battery cradle + holder, board, red motors, fasteners)'
        save('C3d-2: cradle screws and nylocs re-placed; chassis group')
        hwb = [b for o in hw for b in all_bodies(o)]
        log('cradle fasteners vs frame %.2f mm3, vs cradle %.2f mm3 (screw shanks in 3.4 holes: expect 0); timeline %d; %.0f s' % (
            inter(hwb, [big(fc).createForAssemblyContext(fo)]), inter(hwb, [big(cc).createForAssemblyContext(co)]), d.timeline.count, time.time() - t0))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
