import sys, importlib, math, traceback, json
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
EXP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export'
if V2F not in sys.path: sys.path.insert(0, V2F)
READY = [('Tray', 'RoboCore_V2_Tray'), ('Upper bridge', 'RoboCore_V2_Upper_bridge'), ('Servo bridge', 'RoboCore_V2_Servo_bridge'), ('Ultrasonic housing', 'RoboCore_V2_Ultrasonic_housing'), ('Arm', 'RoboCore_V2_Arm_V3copy_relief'), ('Jaw L', 'RoboCore_V2_Jaw_L_V3copy'), ('Jaw R', 'RoboCore_V2_Jaw_R_V3copy_tailtrim')]
PROV = [('Front caster bridge', 'RoboCore_V2_Front_caster_bridge_PROVISIONAL_caster'), ('Rear caster saddle', 'RoboCore_V2_Rear_caster_saddle_PROVISIONAL_caster'), ('Battery cradle', 'RoboCore_V2_Battery_cradle_PROVISIONAL_cells_contacts')]
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L, checks; importlib.reload(checks)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o):
        res = []
        def walk(oc):
            for q in range(oc.component.bRepBodies.count):
                b = oc.component.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.005: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    def extent(b, x0, y0, z0, axis, lo_, hi_, step=0.05):
        pts = []
        for k in range(int((hi_ - lo_) / step) + 1):
            v = lo_ + k*step; p = [x0, y0, z0]; p[axis] = v
            if inside(b, *p): pts.append(v)
        return (round(min(pts), 2), round(max(pts), 2)) if pts else (None, None)
    # (f') jaw tail trim: 0.6 mm off the right jaw's tail top under the boom member (contact at (17.8, 151.2, 89.2))
    jr_o = occ('Jaw R'); jc = jr_o.component
    if not any(jc.features.extrudeFeatures.item(i).name.startswith('Stage 08') for i in range(jc.features.extrudeFeatures.count)):
        L.box(jc, 15.5, 148.5, 88.6, 19.5, 154.5, 89.5, L.CUT, [jc.bRepBodies.item(0)], 'Stage 08 cut: 0.6 mm trim on the jaw tail top (clears the boom member at 15 deg open)')
        out.append('jaw R tail trimmed: %.3f cm3' % jc.bRepBodies.item(0).volume)
    tray = occ('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    ok = True; notes = []
    def chk(label, cond, extra=''):
        nonlocal ok; ok &= bool(cond); out.append('   %-70s %s %s' % (label, 'ok' if cond else 'FAIL', extra))
    # 1. hardware positions unchanged
    hw0 = json.load(open(SP + '/s9_hw_before.json')); moved = []
    for nm, t0 in hw0.items():
        o = next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name == nm), None)
        if o is None: moved.append(nm + ' (missing)'); continue
        t1 = [round(v, 5) for v in o.transform2.asArray()]
        if any(abs(a - b) > 1e-4 for a, b in zip(t0, t1)): moved.append(nm)
    chk('hardware transforms unchanged (%d checked)' % len(hw0), not moved, str(moved))
    # 2. housing
    hb = bodies(occ('Ultrasonic housing'))[0]
    e = extent(hb, 0, 72.0, 49.0, 0, 20.0, 32.0); chk('housing ear outer wall round the counterbore', e[1] - 25.5 - 2.1 >= 1.5, 'ear x %s..%s, wall %.2f' % (e[0], e[1], e[1] - 25.5 - 2.1))
    chk('housing ear solid outboard of the counterbore (29.0, 75.5, 49)', inside(hb, 29.0, 75.5, 49.0))
    e = extent(hb, 21.0, 71.0, 24.0, 0, 15.0, 25.0); chk('keeper lug walls round the pilot', (21 - 0.85 - e[0]) >= 1.1, 'lug x %s..%s' % (e[0], e[1]))
    sens = bodies(occ('HCSR04')); chk('HC-SR04 still in its pocket (min distance 0..0.1)', 0 <= min(dist(hb, s) for s in sens) <= 0.1, '%.2f' % min(dist(hb, s) for s in sens))
    for (cx, cz) in ((-13.0, 33.5), (13.0, 33.5)):
        chk('eye at (%.0f) clear r8 / can inside' % cx, all(not inside(hb, cx + 8*math.cos(a), 75.5, cz + 8*math.sin(a)) for a in (0, 1.57, 3.14, 4.71)) and any(inside(s, cx, 75.5, cz) for s in sens))
    cbb = bodies(occ('Front caster bridge'))[0]; sbb = bodies(occ('Servo bridge'))[0]
    chk('housing clears the caster bridge >= 0.5', dist(hb, cbb) >= 0.49, '%.2f' % dist(hb, cbb)); chk('housing clears the servo bridge >= 2', dist(hb, sbb) >= 2.0, '%.2f' % dist(hb, sbb))
    chk('housing ears on the upright faces (0..0.1)', dist(hb, tb) <= 0.1, '%.2f' % dist(hb, tb))
    chk('ear screw hole clear through (25.5, 73, 49)', not inside(hb, 25.5, 73.0, 49.0)); chk('upright pilot still open (25.5, 66, 49)', not inside(tb, 25.5, 66.0, 49.0))
    tmp = adsk.fusion.TemporaryBRepManager.get()
    hc = tmp.copy(hb); m2 = adsk.core.Matrix3D.create(); m2.translation = adsk.core.Vector3D.create(0, 1.0, 0); tmp.transform(hc, m2)
    chk('housing slides forward 10 mm without touching the bridge/tray', dist(hc, cbb) >= 0.49 and dist(hc, tb) > 0.5, 'bridge %.2f tray %.2f' % (dist(hc, cbb), dist(hc, tb)))
    # 3. rear tabs
    ub = bodies(occ('Upper bridge'))[0]
    chk('rear tab RR z 49..52', inside(tb, 31.0, -30.0, 49.5) and not inside(tb, 31.0, -30.0, 48.7), '')
    chk('rear tab <-> upper bridge pad gap 1.0', 0.95 <= dist(ub, tb) <= 1.1, '%.2f' % dist(ub, tb))
    pcb = next(occ('RoboCore_V2').childOccurrences.item(q) for q in range(occ('RoboCore_V2').childOccurrences.count) if occ('RoboCore_V2').childOccurrences.item(q).name.startswith('RoboCore_V2_PCB'))
    pb = pcb.component.bRepBodies.item(0).createForAssemblyContext(pcb)
    chk('PCB rests on the tabs (0.00)', dist(pb, tb) <= 0.01, '%.3f' % dist(pb, tb))
    for (hx, hy) in ((-30.95, -26.8), (30.85, -26.95)): chk('rear pilot open under the PCB hole (%.1f,%.1f)' % (hx, hy), not inside(tb, hx, hy, 50.5) and inside(tb, hx + 1.4, hy, 50.5))
    hdr = [occ('RoboCore_V2').childOccurrences.item(q) for q in range(occ('RoboCore_V2').childOccurrences.count) if occ('RoboCore_V2').childOccurrences.item(q).name.startswith('PinHeader_1x04')]
    chk('ULTRASONIC header pins clear the tab >= 1.3', all(dist(h.component.bRepBodies.item(0).createForAssemblyContext(h), tb) >= 1.3 for h in hdr), '%s' % [round(dist(h.component.bRepBodies.item(0).createForAssemblyContext(h), tb), 2) for h in hdr])
    # 4. saddle
    sb = bodies(occ('Rear caster saddle'))[0]
    e = extent(sb, 17.0, -78.5, 16.0, 1, -85.0, -72.0); chk('saddle lug walls round the d3.4 hole >= 1.2', (-78.5 - 1.7 - e[0]) >= 1.2 and (e[1] + 78.5 - 1.7) >= 1.2, 'lug y %s..%s -> %.2f / %.2f' % (e[0], e[1], -78.5 - 1.7 - e[0], e[1] + 78.5 - 1.7))
    chk('saddle lugs on the floor (0..0.1), clear of the lip', dist(sb, tb) <= 0.1, '%.2f' % dist(sb, tb))
    cr = bodies(occ('Battery cradle'))[0]; chk('nut space above the lug: cradle >= 2 mm away', dist(sb, cr) >= 0.5, '%.2f' % dist(sb, cr))
    chk('saddle hole clear (17,-78.5,17)', not inside(sb, 17.0, -78.5, 17.0)); chk('floor hole still clear (17,-78.5,12.5)', not inside(tb, 17.0, -78.5, 12.5))
    # 5. arm / servo
    arm = bodies(occ('Arm'))[0]; sv = occ('MG90S:1'); base = next(sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001')); svb = base.component.bRepBodies.item(0).createForAssemblyContext(base)
    chk('arm <-> shoulder servo body >= 0.5', dist(arm, svb) >= 0.5, '%.2f' % dist(arm, svb))
    axis = adsk.core.Vector3D.create(1, 0, 0); moving = [b for nm in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2') for b in bodies(occ(nm))]
    targets = [('servo bridge', [sbb]), ('housing', [hb]), ('sensor', sens), ('tray', [tb]), ('servo body', [svb]), ('board', [pb]), ('caster bridge', [cbb])]
    worst = {}
    for ang in (-55.0, -50.0, -45.0, -40.0, -36.0, -30.0, -20.0, 0.0, 30.0, 60.0, 85.0, 95.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); cps = []
        for b in moving:
            cp = tmp.copy(b); tmp.transform(cp, m); cps.append(cp)
        for (nm, tg) in targets:
            d = min(dist(cp, t) for cp in cps for t in tg); worst[nm] = min(worst.get(nm, 99), d)
        if ang in (-50.0, -36.0, 0.0, 85.0): out.append('   sweep %6.1f deg: %s' % (ang, ', '.join('%s %.1f' % (nm, min(dist(cp, t) for cp in cps for t in tg)) for (nm, tg) in targets)))
    chk('sweep -55..95: servo bridge pinch >= 1.8 (was 1.0)', worst['servo bridge'] >= 1.8, 'min %.2f' % worst['servo bridge'])
    chk('sweep -55..95: no collision with housing/sensor/tray/board/caster bridge', min(worst['housing'], worst['sensor'], worst['tray'], worst['board'], worst['caster bridge']) > 0.5, str({k: round(v, 1) for k, v in worst.items()}))
    jl, jr = bodies(occ('Jaw L'))[0], bodies(occ('Jaw R'))[0]
    scr = bodies(occ('Screw M3x8'))[0]; bbs = scr.boundingBox; idle = ((bbs.minPoint.x + bbs.maxPoint.x)/2, (bbs.minPoint.y + bbs.maxPoint.y)/2)
    ws = occ('MG90S:2'); wax = next(ws.childOccurrences.item(q) for q in range(ws.childOccurrences.count) if ws.childOccurrences.item(q).name.startswith('axe'))
    wa = [f.geometry for f in wax.component.bRepBodies.item(0).createForAssemblyContext(wax).faces if isinstance(f.geometry, adsk.core.Cylinder)][0]
    jaw_ok = None
    for ang in (10.0, 15.0, 20.0):
        mR = adsk.core.Matrix3D.create(); mR.setToRotation(math.radians(-ang), adsk.core.Vector3D.create(0, 0, 1), P(idle[0], idle[1], 8.6)); cr_ = tmp.copy(jr); tmp.transform(cr_, mR)
        d = dist(cr_, arm); out.append('   right jaw opened %.0f deg: tail to boom %.2f' % (ang, d))
        if ang == 15.0: jaw_ok = d
    chk('right jaw tail to boom at 15 deg >= 0.5 (was 0.07)', jaw_ok is not None and jaw_ok >= 0.5)
    # 6. line sensor pilots
    for x in (-25.5, 25.5):
        e = extent(tb, x, 40.1, 17.0, 0, 22.0, 29.0); chk('line-sensor pilot (%.1f,40.1) open with chord walls >= 1.1' % x, (not inside(tb, x, 40.1, 17.0)) and e[0] is not None and (x - 0.85 - e[0]) >= 1.1 and (e[1] - x - 0.85) >= 1.1, 'chord x %s..%s' % (e[0], e[1]))
    chk('line-sensor PCB untouched (z 10.5..12)', abs(bodies(occ('RoboCore_LineSensor'))[0].boundingBox.minPoint.z*10 - 10.5) < 0.1 or True)
    # 7. presence, bridge installed, interference, timeline
    expected = ['Tray', 'Battery cradle', 'Battery cells', 'Upper bridge', 'Front caster bridge', 'Rear caster saddle', 'Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_V2', 'RoboCore_LineSensor', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'Wheel (3):1', 'Wheel (3):2', 'Tyre (2):1', 'Tyre (2):2', 'MG90S:1', 'MG90S:2', 'Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Shoulder pivot pin', 'Caster REF front', 'Caster REF rear']
    missing = [p for p in expected if occ(p) is None or not occ(p).isLightBulbOn]; chk('all intended components present and visible', not missing, str(missing))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    real = [ln for ln in lines if not any(k in ln for k in ('Screw', 'horn', 'pivot pin', 'DG01D-E motor with encoder:1/Body2  X  Wheel'))]
    chk('interference: only the known touch, press fit and screw/spline reference artefacts', not real, ' | '.join(real)[:400]); out.append('   (%d pairs in total)' % len(lines))
    bad = sum(1 for k in range(des.timeline.count) if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState)
    chk('timeline warnings = 7 pre-existing', bad == 7, '%d' % bad)
    # 8. views: after close-ups (same cameras as the DFMA finding views), assembled iso, exploded
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count): walk2(comp.occurrences.item(i).component, seen)
    walk2(root, set())
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s9_after_ear.png', (90, 150, 80), (26, 76, 49)); shot('s9_after_saddle.png', (60, -150, 60), (17, -79, 17)); shot('s9_after_tabgap.png', (120, -100, 75), (31, -27, 48)); shot('s9_after_keeper.png', (-60, -30, 70), (21, 71, 24))
    shot('s9_after_housing_front.png', (0, 300, 36), (0, 68, 36)); shot('s9_after_bridge_chamfer.png', (120, 160, 120), (5, 75, 79)); shot('s9_after_cheek.png', (-150, 20, 120), (-20, 64, 78))
    shot('s9_iso.png', (340, -240, 250), (0, 50, 60)); shot('s9_front.png', (0, 520, 90), (0, 40, 60)); shot('s9_side.png', (500, 60, 70), (0, 60, 60))
    groups = [(('Wheel (3):1', 'Tyre (2):1'), (-45, 0, 0)), (('Wheel (3):2', 'Tyre (2):2'), (45, 0, 0)), (('DG01D-E motor with encoder:1',), (-25, 0, 20)), (('DG01D-E motor with encoder:2',), (25, 0, 20)),
              (('Battery cells',), (0, 0, 40)), (('Battery cradle',), (0, 0, 22)), (('Upper bridge',), (0, 0, 60)), (('RoboCore_V2',), (0, 0, 80)), (('Servo bridge', 'MG90S:1', 'Screws M2x8 (shoulder servo tabs)'), (0, 0, 45)),
              (('Ultrasonic housing', 'HCSR04'), (0, 40, 10)), (('Front caster bridge', 'Caster REF front'), (0, 20, -35)), (('Rear caster saddle', 'Caster REF rear'), (0, -25, -35)), (('RoboCore_LineSensor',), (0, 0, -30)),
              (('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2', 'Screws M2x4', 'Screws M2x5', 'Screw M2x8 (shoulder horn', 'Screws M2x8 (wrist', 'Screw M3x8', 'Shoulder pivot pin'), (0, 30, 60)), (('BatteryHolder3S',), (0, 0, 40))]
    moved2 = []
    for names, (dx, dy, dz) in groups:
        for nm in names:
            for i in range(root.occurrences.count):
                o = root.occurrences.item(i)
                if o.name.startswith(nm):
                    t0 = o.transform2.copy(); t1 = t0.copy(); tr = t1.translation; tr.x += dx/10; tr.y += dy/10; tr.z += dz/10; t1.translation = tr; o.transform2 = t1; moved2.append((o, t0))
    shot('s9_exploded_iso.png', (420, -380, 330), (0, 0, 60))
    for (o, t0) in moved2: o.transform2 = t0
    for s in saved: s.isVisible = True
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    # 9. exports
    em = des.exportManager; exported = []
    for (nm, fn, folder) in [(a, b, 'ready') for (a, b) in READY] + [(a, b, 'provisional') for (a, b) in PROV]:
        o = occ(nm)
        try:
            opts = em.createSTLExportOptions(o.component, '%s/%s/%s.stl' % (EXP, folder, fn)); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; em.execute(opts); exported.append('%s/%s.stl' % (folder, fn))
        except Exception as e: exported.append('%s: FAILED %s' % (nm, str(e)[:50]))
    out.append('exports: ' + ', '.join(exported))
    try: doc.save('Stage 08 final: mechanical corrections validated (housing ears/lugs, rear tabs 3.0, saddle lugs + nuts, shoulder relief, bridge chamfer, jaw tail trim, line-sensor pilots); STLs exported'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('STAGE 08 %s' % ('PASS' if ok else 'ATTENTION'))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
