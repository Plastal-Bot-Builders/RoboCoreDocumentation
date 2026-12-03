import adsk.core, adsk.fusion, traceback, math
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_save_log.txt'
EXPECT = [('Bearing 683ZZ', -29.0, 64.0, 77.0), ('Screw ISO 7380 M3x14', -32.0, 64.0, 77.0), ('Nut ISO 10511', -23.5, 64.0, 77.0),
          ('Screw ISO 7380 M3x10 button (STEP; Stage 11', -10.0, 141.77, 84.84), ('Screw ISO 7380 M3x10 button (STEP; Stage 11', 10.0, 141.77, 84.84),
          ('Screw ISO 7380 M3x10 button (STEP; Stage 11', -10.0, 141.8, 117.5), ('Screw MG90S kit horn', 27.4, 64.0, 77.0),
          ('Screw MG90S kit tab', 12.0, 44.7, 77.0), ('Screw MG90S kit tab', 12.0, 72.5, 77.0), ('Screw MG90S kit tab', 10.0, 133.3, 126.7),
          ('Screw MG90S kit tab', 10.0, 161.1, 126.7), ('Screw 2 mm self-tapper', 15.66, 148.76, 112.64), ('Screw 2 mm self-tapper', 18.18, 151.87, 112.64)]
DESC = ('Stage 19b: pack cut, hardware - 683ZZ + M3x14 + nyloc at P1 left; three M3x10 jaw stubs; MG90S kit horn screw (arm R) and kit tab screws; '
        'jaw R horn screws = salvaged 2 mm self-tappers; ball-caster PCB rear M2x6, line sensor M3x10 at xr 25.8, caster bridge M3x10; '
        'MR85ZZ, dowel, M3x40 + nut, M3x8, M2x10, washer, M2x4, M2x8 removed; rigid groups updated')

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        g = {}
        exec(open(LIB, encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        lift = root.occurrences.itemByName(g['LIFT'])
        kids = list(lift.childOccurrences)
        bad = 0
        for pref, x, y, z in EXPECT:
            best = None
            for c in kids:
                if c.component.name.startswith(pref):
                    t = c.transform2.translation
                    d = math.dist((t.x * 10 + 225.6, t.y * 10, t.z * 10), (x, y, z))
                    best = d if best is None or d < best else best
            bad += (best is None or best > 0.02)
            w('%-44s (%.2f, %.2f, %.2f): nearest %.3f' % (pref[:44], x, y, z, best if best is not None else -1))
        for nm in ('Stage 10 Jaw R', 'Stage 10 Jaw L', 'Stage 10 Gripper head', 'Stage 10 Lift arm L', 'Stage 10 Lift link L'):
            c = next(c for c in kids if c.component.name.startswith(nm))
            m = c.transform2
            w('%-22s t (%.2f %.2f %.2f) rot_x %.2f deg' % (nm, m.translation.x * 10, m.translation.y * 10, m.translation.z * 10,
              math.degrees(math.atan2(m.getCell(2, 1), m.getCell(1, 1)))))
        for par, pref, pts in (('Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1', 'Screw ISO 7045 M2x6', [(30.85, -26.95, 53.5), (-30.95, -26.8, 53.5)]),
                               ('Stage 12 Running gear + sensors (tray copy):1', 'Screw ISO 7380 M3x10', [(25.8, 40.1, 10.5), (-25.8, 40.1, 10.5), (44, 67, 10.5), (-44, 79, 10.5)])):
            p = root.occurrences.itemByName(par)
            for x, y, z in pts:
                d = min(math.dist((c.transform2.translation.x * 10 + 225.6, c.transform2.translation.y * 10, c.transform2.translation.z * 10), (x, y, z))
                        for c in p.childOccurrences if c.component.name.startswith(pref))
                bad += d > 0.02
                w('%-22s (%.2f, %.2f, %.2f): nearest %.3f' % (par[:22], x, y, z, d))
        tl = des.timeline
        tail = [(i, tl.item(i).name[:40], tl.item(i).healthState) for i in range(tl.count - 30, tl.count) if tl.item(i).healthState in (1, 2)]
        w('timeline %d marker %d pending %s; tail warnings %s; position misses %d' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot, tail, bad))
        if bad == 0 and not tail and tl.markerPosition == tl.count and not des.snapshots.hasPendingSnapshot:
            w(g['step_save'](DESC))
            w('modified after save: %s' % app.activeDocument.isModified)
        else:
            w('NOT SAVED')
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
