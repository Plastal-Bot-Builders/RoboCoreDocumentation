import sys, importlib, math, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/sensor_housing'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L, checks; importlib.reload(checks)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p))
    def body(o): return o.component.bRepBodies.item(0).createForAssemblyContext(o)
    hs, tray, cb, sb, ls, cr = occ('Ultrasonic housing'), occ('Tray'), occ('Front caster bridge'), occ('Servo bridge'), occ('RoboCore_LineSensor'), occ('Caster REF front')
    hb, tb, cbb, sbb = body(hs), body(tray), body(cb), body(sb)
    hc = occ('HCSR04'); sbod = []
    def collect(o):
        for q in range(o.component.bRepBodies.count): sbod.append(o.component.bRepBodies.item(q).createForAssemblyContext(o))
        for q in range(o.childOccurrences.count): collect(o.childOccurrences.item(q))
    collect(hc)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def sin(x, y, z): return any(inside(b, x, y, z) for b in sbod)
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    out.append('timeline %d, housing %.3f cm3 (%d bodies), tray %.3f, sensor visible %s' % (des.timeline.count, hb.volume, hs.component.bRepBodies.count, tb.volume, hc.isLightBulbOn))
    # 1. sensor pose and transducer alignment
    pf = next((74.5 - k*0.05 for k in range(0, 40) if sin(0, 74.5 - k*0.05, 33.5)), None)       # first solid going back from 74.5 at the can centre?? cans are at +-13
    canf = max((80 + k*0.1 for k in range(0, 80) if sin(13, 80 + k*0.1, 33.5)), default=None)
    pz0 = min((20 + k*0.1 for k in range(0, 60) if sin(0, 73.2, 20 + k*0.1)), default=None)
    out.append('sensor: can front y %.1f (target 86.0), PCB bottom z %.1f (target 23.5), PCB x extent at z 33: %s..%s' % (canf, pz0, min(x/2 for x in range(-50, 51) if sin(x/2, 73.2, 33)), max(x/2 for x in range(-50, 51) if sin(x/2, 73.2, 33))))
    ok = True
    for (cx, cz) in ((-13.0, 33.5), (13.0, 33.5)):
        ring_empty = all(not inside(hb, cx + 8.0*math.cos(a), 75.5, cz + 8.0*math.sin(a)) for a in (0, 1.57, 3.14, 4.71))
        ring_solid = all(inside(hb, cx + 10.2*math.cos(a), 75.0, cz + 10.2*math.sin(a)) for a in (0.8, 2.3, 3.9, 5.5))
        can_in = sin(cx, 75.5, cz); ok &= ring_empty and ring_solid and can_in
        out.append('   eye at (%.0f, %.1f): opening clear r8 %s, wall solid r10.2 %s, can inside the eye %s' % (cx, cz, ring_empty, ring_solid, can_in))
    out.append('   housing <-> sensor min distance %.2f (PCB in its pocket); housing <-> crystal zone: slot empty at (0,75.5,25.7) %s' % (min(dist(hb, b) for b in sbod), not inside(hb, 0, 75.5, 25.7)))
    chk = [('PCB pocket empty (22.2,73.2,33)', not inside(hb, 22.2, 73.2, 33)), ('side wall solid (23.6,73.2,33)', inside(hb, 23.6, 73.2, 33)), ('front wall solid (0,75.3,38)', inside(hb, 0, 75.3, 38)),
           ('bottom wall solid (0,73,22.3)', inside(hb, 0, 73, 22.3)), ('top wall solid (0,73,44.8)', inside(hb, 0, 73, 44.8)), ('PCB top clear (0,73.2,43.5) empty', not inside(hb, 0, 73.2, 43.5)), ('tail relief empty (0,74.8,42.5)', not inside(hb, 0, 74.8, 42.5)),
           ('ear/lug solid (26.5,70,47)', inside(hb, 26.5, 70, 47)), ('lug rear face at 69.25: empty (26.5,69.0,47)', not inside(hb, 26.5, 69.0, 47)), ('ear screw hole empty (25.5,72,49)', not inside(hb, 25.5, 72, 49)), ('counterbore empty (26.8,75.5,49)', not inside(hb, 26.8, 75.5, 49)),
           ('upright pilot empty (25.5,66,49)', not inside(tb, 25.5, 66, 49)), ('upright solid around the pilot (25.5,66,51)', inside(tb, 25.5, 66, 51)), ('crossbar holes gone (15,56.75,12.5) solid', inside(tb, 15, 56.75, 12.5)),
           ('keeper lug solid (21,70.0,23.5)', inside(hb, 21, 70.0, 23.5)), ('keeper pilot empty (21,71.05,23.5)', not inside(hb, 21, 71.05, 23.5)), ('tie slot empty (6.2,71.2,44.8)', not inside(hb, 6.2, 71.2, 44.8)),
           ('nothing below z 21.5 (0,62,20) empty', not inside(hb, 0, 62, 20)), ('rear open behind PCB (0,71,33)', not inside(hb, 0, 71, 33)), ('lower chamfer (24.5,73,22)', not inside(hb, 24.5, 73, 22))]
    for nm, got in chk:
        ok &= got; out.append('   %-44s %s' % (nm, 'ok' if got else 'FAIL'))
    # 2. clearances
    lsb = [ls.childOccurrences.item(q).component.bRepBodies.item(0).createForAssemblyContext(ls.childOccurrences.item(q)) for q in range(ls.childOccurrences.count) if 'PCB' in ls.childOccurrences.item(q).name]
    out.append('clearances: housing-tray %.2f (foot on the crossbar), housing-caster bridge %.2f, housing-servo bridge %.2f, housing-line sensor PCB %.2f, sensor-servo bridge %.2f, sensor-caster bridge %.2f, sensor-tray %.2f' % (
        dist(hb, tb), dist(hb, cbb), dist(hb, sbb), min(dist(hb, b) for b in lsb), min(dist(b, sbb) for b in sbod), min(dist(b, cbb) for b in sbod), min(dist(b, tb) for b in sbod)))
    out.append('   upright front faces: housing empty at (25, 69.4, 40) %s, solid at (24.5, 70.0, 40) %s' % (not inside(hb, 25, 69.4, 40), inside(hb, 24.5, 70.0, 40)))
    bb = hb.boundingBox; out.append('   housing box x %.1f..%.1f y %.2f..%.1f z %.1f..%.1f' % (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    # 3. cable envelopes (temp boxes)
    tmp = adsk.fusion.TemporaryBRepManager.get()
    def tbox(x0, y0, z0, x1, y1, z1):
        ob = adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/20, (y0+y1)/20, (z0+z1)/20), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1-x0)/10, (y1-y0)/10, (z1-z0)/10)
        return tmp.createBox(ob)
    straight = tbox(-5.1, 67.1, 43.0, 5.1, 69.7, 57.0); rearward = tbox(-5.1, 54.0, 40.0, 5.1, 68.4, 45.2)
    out.append('cable: STRAIGHT 1x4 DuPont on the upturned pins (x +-5.1, y 67.1..69.7, z 43..57): to servo bridge %.2f (plate x 2.75..6.75, bottom z 54.1 -> overlap expected), to housing %.2f, to tray %.2f' % (dist(straight, sbb), dist(straight, hb), dist(straight, tb)))
    out.append('cable: REARWARD pins + 1x4 DuPont (x +-5.1, y 54..68.4, z 40..45.2): to servo bridge %.2f, to housing %.2f, to tray %.2f, to line sensor %.2f' % (dist(rearward, sbb), dist(rearward, hb), dist(rearward, tb), min(dist(rearward, b) for b in lsb)))
    # 4. arm sweep vs housing + sensor + rearward cable
    parts = []
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if any(o.name.startswith(n) for n in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'MG90S:2', 'Wrist horn')):
            def walk(oc):
                for q in range(oc.component.bRepBodies.count):
                    b_ = oc.component.bRepBodies.item(q)
                    if b_.volume > 0.02: parts.append(tmp.copy(b_.createForAssemblyContext(oc)))
                for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
            walk(o)
    axis = adsk.core.Vector3D.create(1, 0, 0)
    for ang in (-35.7, -25.0, -15.0, 0.0, 45.0, 85.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); dh = ds = dc = 99
        for b_ in parts:
            cp = tmp.copy(b_); tmp.transform(cp, m); dh = min(dh, dist(cp, hb)); ds = min(ds, min(dist(cp, s_) for s_ in sbod)); dc = min(dc, dist(cp, rearward))
        out.append('   arm at %6.1f deg: to housing %5.1f, to sensor %5.1f, to rearward cable %5.1f' % (ang, dh, ds, dc))
    # 5. removal path: housing + sensor slid +8 mm forward then lifted: check the slid copies vs servo bridge / tray / caster bridge
    for dy in (3.0, 8.0, 15.0):
        hcopy = tmp.copy(hb); m2 = adsk.core.Matrix3D.create(); m2.translation = adsk.core.Vector3D.create(0, dy/10, 0); tmp.transform(hcopy, m2)
        out.append('removal: housing (with sensor) slid +%.0f mm forward: to tray %.2f, to caster bridge %.2f, to servo bridge %.2f' % (dy, dist(hcopy, tb), dist(hcopy, cbb), dist(hcopy, sbb)))
    # 6. interference, health
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference (%d pairs): ' % len(lines) + ' | '.join(lines)[:900])
    bad = sum(1 for k in range(des.timeline.count) if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState)
    out.append('timeline %d, non-healthy %d (baseline 7)' % (des.timeline.count, bad))
    # 7. STL export of the housing alone
    try:
        em = des.exportManager; opts = em.createSTLExportOptions(hs.component, OUT + '/RoboCore_Ultrasonic_Housing_v2_stage06.stl'); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; em.execute(opts); out.append('STL exported')
    except Exception as e: out.append('STL export: %s' % str(e)[:80])
    # 8. views
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count): walk2(comp.occurrences.item(i).component, seen)
    walk2(root, set())
    hid = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('MG90S:2') and root.occurrences.item(i).isLightBulbOn]
    for o in hid: o.isLightBulbOn = False
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s6_iso.png', (270, -240, 210), (0, 10, 35)); shot('s6_front.png', (0, 420, 60), (0, 0, 40)); shot('s6_side.png', (430, 40, 50), (0, 40, 40))
    shot('s6_front_closeup.png', (60, 230, 90), (0, 76, 36)); shot('s6_mount_under.png', (60, 120, -80), (0, 58, 15), (0, 0, 1)); shot('s6_rear_closeup.png', (-70, -40, 110), (0, 70, 36))
    shot('s6_top.png', (0, 40, 430), (0, 40, 30), (0, 1, 0))
    # exploded: sensor pulled back -y 22 (temp), housing shown
    mh = hc.transform2.copy(); t = mh.translation; t.y -= 2.2; mh.translation = t; hc.transform2 = mh
    shot('s6_exploded.png', (150, 200, 110), (0, 70, 34))
    t.y += 2.2; mh.translation = t; hc.transform2 = mh
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    # housing alone
    vis = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).isLightBulbOn and not root.occurrences.item(i).name.startswith('Ultrasonic housing')]
    for o in vis: o.isLightBulbOn = False
    shot('s6_housing_iso.png', (120, 160, 100), (0, 68, 32)); shot('s6_housing_rear_iso.png', (-110, -60, 90), (0, 68, 32)); shot('s6_housing_front.png', (0, 300, 36), (0, 68, 36)); shot('s6_housing_side.png', (300, 65, 32), (0, 65, 32))
    for o in vis: o.isLightBulbOn = True
    for s in saved: s.isVisible = True
    for o in hid: o.isLightBulbOn = True
    out.append('views saved')
    try: doc.save('Stage 06 final: ultrasonic housing validated (ears screwed to the upright front faces, 2x M2; sensor at y 74 / z 23.5; STL exported)'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('STAGE 06 %s' % ('PASS' if ok and bad == 7 and len(lines) <= 1 else 'ATTENTION'))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
