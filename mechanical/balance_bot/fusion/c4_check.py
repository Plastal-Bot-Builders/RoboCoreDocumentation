"""C4 (after C3: 3x18650 holder between the motors, under the controller): interference scan (fasteners, printed parts, motor cases, PCB), mass and centre-of-mass budget from the
Fusion geometry, timeline health, views and STL exports."""
import traceback, time, os
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
BB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot'
LOG = BB + '/fusion/logs/c4.log'

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    saved_sk, saved_pl, hidden = [], [], []
    try:
        d = design(); r = root(); mm = app().measureManager
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        # ---- collect labelled bodies
        items = []   # (label, body)
        def add(prefix, label, filt=None):
            for o in occs(prefix):
                for b in all_bodies(o):
                    if filt is None or filt(b): items.append(('%s %s' % (label, o.name.split(':')[-1]), b))
        add('Frame', 'frame'); add('Deck', 'deck'); add('Battery cradle between', 'cradle'); add('Wheel 80', 'wheel'); add('Tyre 80', 'tyre'); add('Battery holder', 'holder')
        add('XRP motor red', 'motor')
        add('RoboCore V2', 'board PCB', lambda b: b.assemblyContext.name.startswith('RoboCore_V2_PCB'))
        add('Screw ISO 7380 M3x25', 'M3x25'); add('Heat-set insert M3', 'insert'); add('Screw ISO 7380 M3x10', 'M3x10'); add('Screw ISO 7045 M2x6', 'M2x6')
        boxes = [b.boundingBox for _, b in items]
        def overlap(a, b): return a.minPoint.x <= b.maxPoint.x and b.minPoint.x <= a.maxPoint.x and a.minPoint.y <= b.maxPoint.y and b.minPoint.y <= a.maxPoint.y and a.minPoint.z <= b.maxPoint.z and b.minPoint.z <= a.maxPoint.z
        pairs = []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                li, lj = items[i][0].split(' ')[0], items[j][0].split(' ')[0]
                if li == lj and li in ('motor', 'holder'): continue
                if not overlap(boxes[i], boxes[j]): continue
                c = adsk.core.ObjectCollection.create(); c.add(items[i][1]); c.add(items[j][1])
                res = d.analyzeInterference(d.createInterferenceInput(c))
                v = sum(res.item(k).interferenceBody.volume for k in range(res.count)) * 1000 if res else 0.0
                if v > 0.005: pairs.append((items[i][0], items[j][0], round(v, 2)))
        log('interference pairs (mm3): %d' % len(pairs))
        for p in pairs: log('   %s ~ %s: %.2f' % p)
        # ---- mass budget
        PETG, TPU, STEEL, BRASS, FILL = 1.27, 1.21, 7.85, 8.5, 0.6
        rows = []
        def body_mass(prefix, label, dens, fill=1.0):
            for o in occs(prefix):
                bs = all_bodies(o); v = sum(b.volume for b in bs); m = v * dens * fill
                cz = sum(b.physicalProperties.centerOfMass.z * 10 * b.volume for b in bs) / v
                cy = sum(b.physicalProperties.centerOfMass.y * 10 * b.volume for b in bs) / v
                rows.append((label, m, cy, cz))
        def fixed_mass(prefix, label, m):
            for o in occs(prefix):
                bs = all_bodies(o); v = sum(b.volume for b in bs)
                cz = sum(b.physicalProperties.centerOfMass.z * 10 * b.volume for b in bs) / v
                cy = sum(b.physicalProperties.centerOfMass.y * 10 * b.volume for b in bs) / v
                rows.append((label, m, cy, cz))
        body_mass('Frame', 'frame (PETG, 60 % fill)', PETG, FILL); body_mass('Deck', 'deck (PETG, 60 %)', PETG, FILL); body_mass('Battery cradle between', 'battery cradle (PETG, 60 %)', PETG, FILL)
        body_mass('Wheel 80', 'wheel (PETG, 60 %)', PETG, FILL); body_mass('Tyre 80', 'tyre (TPU, 100 %)', TPU)
        fixed_mass('XRP motor', 'XRP motor (assumed 31 g)', 31.0); fixed_mass('RoboCore V2', 'V2 board (assumed 26 g)', 26.0)
        for o in occs('Battery holder'):
            for b in all_bodies(o):
                n = b.assemblyContext.name
                cm = b.physicalProperties.centerOfMass
                if n.startswith('Battery18650'): rows.append(('3 x 18650 cells (46 g each)', 46.0, cm.y * 10, cm.z * 10))
                elif n.startswith('BatteryCasePlastic'): rows.append(('3-cell holder (ABS)', b.volume * 1.05, cm.y * 10, cm.z * 10))
                else: rows.append(('3-cell holder springs', b.volume * 7.85, cm.y * 10, cm.z * 10))
        for pre, dens in (('Screw ISO', STEEL), ('Heat-set', BRASS)): body_mass(pre, 'fasteners', dens)
        rows.append(('wires + strap (estimate)', 12.0, 0.0, DECK_Z + 4))
        agg = {}
        for n, m, cy, cz in rows:
            a = agg.setdefault(n, [0.0, 0.0, 0.0]); a[0] += m; a[1] += m * cy; a[2] += m * cz
        mt = sum(a[0] for a in agg.values()); cyt = sum(a[1] for a in agg.values()) / mt; czt = sum(a[2] for a in agg.values()) / mt
        for n, a in agg.items(): log('   %-28s %6.1f g  CG y %5.1f z %5.1f' % (n, a[0], a[1] / a[0], a[2] / a[0]))
        Iax = sum(m * ((cy) ** 2 + (cz - AXLE_Z) ** 2) for n, m, cy, cz in rows) * 1e-9   # kg m2, point masses about the axle
        L_ = (czt - AXLE_Z) / 1000; Mk = mt / 1000
        Iax += Mk * (0.13 ** 2) / 12 * 0.5     # rough self-inertia of the distributed parts
        w = math.sqrt(Mk * 9.81 * L_ / Iax)
        log('TOTAL %.0f g; CG y %.1f mm (offset from the axle), z %.1f mm = %.1f mm above the axle; I_axle ~%.2e kg m2; fall time constant ~%.0f ms; torque to hold 15 deg %.3f N m per motor (stall 0.15)' % (
            mt, cyt, czt, czt - AXLE_Z, Iax, 1000 / w, Mk * 9.81 * L_ * math.sin(math.radians(15)) / 2))
        # ---- XT30 plug room under the tray
        bo = occ('RoboCore V2')
        for k in range(bo.childOccurrences.count):
            ch = bo.childOccurrences.item(k)
            if ch.component.name.startswith('CONN-TH_XT30'):
                top = ch.boundingBox.maxPoint.z * 10
                log('XT30 housing top z %.1f; nothing above the board now (tray removed): the plug and leads are free' % top)
        # ---- timeline health
        bad = []
        for k in range(d.timeline.count):
            it = d.timeline.item(k)
            try:
                if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append((k, it.name))
            except Exception: pass
        log('timeline %d items, unhealthy: %s' % (d.timeline.count, bad))
        # ---- views (sketches and planes hidden while capturing)
        def walk(comp, seen):
            if comp.id in seen: return
            seen.add(comp.id)
            for i in range(comp.sketches.count):
                s = comp.sketches.item(i)
                if s.isVisible: saved_sk.append(s); s.isVisible = False
            for i in range(comp.constructionPlanes.count):
                p = comp.constructionPlanes.item(i)
                if p.isLightBulbOn: saved_pl.append(p); p.isLightBulbOn = False
            for i in range(comp.occurrences.count):
                try: walk(comp.occurrences.item(i).component, seen)
                except Exception: pass
        walk(r, set()); vp = app().activeViewport
        def shot(name, eye, target, up=(0, 0, 1), persp=0.4):
            cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
            cam.eye = P3(*[v / 10 for v in eye]); cam.target = P3(*[v / 10 for v in target]); cam.upVector = V3(*up); cam.perspectiveAngle = persp
            vp.camera = cam; vp.refresh(); vp.saveAsImageFile(BB + '/renders/' + name, 1600, 1100)
        shot('c4_iso.png', (330, -380, 300), (0, 0, 85)); shot('c4_rear_iso.png', (-330, 380, 300), (0, 0, 85))
        shot('c4_front.png', (0, -600, 90), (0, 0, 85), persp=0.3); shot('c4_side.png', (600, 0, 90), (0, 0, 85), persp=0.3)
        shot('c4_top.png', (0, 0, 600), (0, 0, 85), (0, 1, 0), persp=0.3)
        for o in occs('Wheel 80') + occs('Tyre 80'):
            if o.isLightBulbOn: hidden.append(o); o.isLightBulbOn = False
        shot('c4_motor_mount.png', (150, -170, 130), (30, 0, 62)); shot('c4_frame_inside.png', (-90, -200, 170), (0, 0, 80))
        shot('c4_battery_between_motors.png', (210, -170, 120), (0, 0, 62)); shot('c4_battery_front.png', (0, -260, 70), (0, 0, 62), persp=0.3)
        for o in hidden: o.isLightBulbOn = True
        hidden = []
        shot('c4_board_xt30.png', (-140, -200, 190), (-11, -26, 120))
        log('views saved')
        # ---- STL exports
        em = d.exportManager
        for prefix, fn in (('Frame', 'BalanceBot_Frame.stl'), ('Deck', 'BalanceBot_Deck_with_posts.stl'), ('Battery cradle between', 'BalanceBot_Battery_cradle_between_motors.stl'), ('Wheel 80', 'BalanceBot_Wheel_80_x2.stl'), ('Tyre 80', 'BalanceBot_Tyre_80_TPU_x2.stl')):
            o = occ(prefix); path = BB + '/export/' + fn
            opts = em.createSTLExportOptions(o.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False
            em.execute(opts); log('exported %s (%.0f kB)' % (fn, os.path.getsize(path) / 1024))
        log('done in %.0f s' % (time.time() - t0))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    finally:
        for s in saved_sk: s.isVisible = True
        for p in saved_pl: p.isLightBulbOn = True
        for o in hidden: o.isLightBulbOn = True
    return '\n'.join(out)
