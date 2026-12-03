import adsk.core, adsk.fusion, traceback, math, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    out.append('doc %s, timeline %d (Stage 08 final was 1544), modified %s' % (doc.name, des.timeline.count, doc.isModified))
    try: out.append('API version %s' % doc.dataFile.versionNumber)
    except Exception as e: out.append('version unavailable: %s' % str(e)[:50])
    out.append('--- timeline items from index 1540:')
    for k in range(1540, des.timeline.count):
        it = des.timeline.item(k)
        try: e = it.entity; nm = e.name; typ = e.objectType.split('::')[-1]
        except Exception: nm, typ = '?', '?'
        try: h = 'OK' if it.healthState == adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState else 'WARN'
        except Exception: h = '?'
        own = ''
        try: own = e.parentComponent.name[:18]
        except Exception: pass
        out.append('   %4d %-4s %-18s %-18s %s' % (k, h, typ, own, nm[:70]))
    out.append('--- root occurrences (vis/hid, bodies, box):')
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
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
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if o.name.startswith('RoboCore_V2') or o.name.startswith('RoboCore_LineSensor') or o.name.startswith('BatteryHolder'): out.append('   %s %s (subtree skipped)' % ('VIS' if o.isLightBulbOn else 'hid', o.name)); continue
        bs = bodies(o)
        if bs:
            t = (min(box(b)[0] for b in bs), max(box(b)[1] for b in bs), min(box(b)[2] for b in bs), max(box(b)[3] for b in bs), min(box(b)[4] for b in bs), max(box(b)[5] for b in bs))
            out.append('   %s %-52s %2d bodies %7.2f cm3  x %6.1f..%6.1f y %6.1f..%6.1f z %5.1f..%5.1f' % ('VIS' if o.isLightBulbOn else 'hid', o.name[:52], len(bs), sum(b.volume for b in bs), *t))
        else: out.append('   %s %-52s (no bodies)' % ('VIS' if o.isLightBulbOn else 'hid', o.name[:52]))
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tc = tray.component; out.append('tray bodies %d: %s' % (tc.bRepBodies.count, [(tc.bRepBodies.item(q).name, round(tc.bRepBodies.item(q).volume, 2), tc.bRepBodies.item(q).isVisible) for q in range(tc.bRepBodies.count)]))
    tb = max((tc.bRepBodies.item(q).createForAssemblyContext(tray) for q in range(tc.bRepBodies.count)), key=lambda b: b.volume)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    for xx in (25.5, -25.5):
        out.append('--- upright at x %.1f: cols y 20..92 step 1, rows z 92..10 step 2' % xx)
        for z in range(92, 9, -2): out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, xx, y, z) else '.' for y in range(20, 93))))
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    names = ['Arm', 'Shoulder horn', 'Shoulder pivot pin', 'Servo bridge', 'MG90S:1', 'Jaw L', 'Jaw R', 'MG90S:2', 'Wrist horn', 'Shoulder peg', 'Servo seat', 'Crossbar']
    parts = {n: (occ(n), bodies(occ(n)) if occ(n) else []) for n in names}
    out.append('--- shoulder connectivity (min distances, mm):')
    pairs = [('Arm', 'Shoulder horn'), ('Arm', 'Shoulder pivot pin'), ('Arm', 'MG90S:1'), ('Shoulder horn', 'MG90S:1'), ('Shoulder pivot pin', 'Tray'), ('Arm', 'Tray'), ('Servo bridge', 'Tray'), ('Servo bridge', 'MG90S:1'), ('Arm', 'Servo bridge'), ('MG90S:2', 'Arm'), ('Jaw L', 'Arm'), ('Jaw R', 'Arm')]
    for (a, b) in pairs:
        A = parts.get(a, (None, []))[1] if a != 'Tray' else [tb]; Bq = parts.get(b, (None, []))[1] if b != 'Tray' else [tb]
        if A and Bq: out.append('   %-20s <-> %-20s %.2f' % (a, b, min(dist(x, y) for x in A for y in Bq)))
        else: out.append('   %-20s <-> %-20s (missing: %s)' % (a, b, 'A' if not A else 'B'))
    sv = occ('MG90S:1')
    if sv:
        for q in range(sv.childOccurrences.count):
            ch = sv.childOccurrences.item(q)
            if ch.name.startswith('axe'):
                b = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
                out.append('   servo shaft axis (dia,y,z): %s; x %.1f..%.1f' % (sorted(set((round(f.geometry.radius*20, 2), round(f.geometry.origin.y*10, 2), round(f.geometry.origin.z*10, 2)) for f in b.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.axis.x) > 0.99))[:2], box(b)[0], box(b)[1]))
    for x in (25.5, -25.5):
        ys = [64 + k*0.05 for k in range(-100, 101) if not inside(tb, x, 64 + k*0.05, 77.0)]
        out.append('   upright bore at x %.1f, z 77: empty y %s..%s' % (x, round(min(ys), 2) if ys else None, round(max(ys), 2) if ys else None))
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count): walk2(comp.occurrences.item(i).component, seen)
    walk2(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s10_iso.png', (340, -240, 250), (0, 50, 60)); shot('s10_rear_iso.png', (-300, 300, 240), (0, 40, 60)); shot('s10_side_R.png', (500, 60, 70), (0, 60, 60)); shot('s10_side_L.png', (-500, 60, 70), (0, 60, 60))
    shot('s10_front.png', (0, 520, 90), (0, 40, 60)); shot('s10_top.png', (0, 60, 500), (0, 50, 40), (0, 1, 0)); shot('s10_shoulder_R.png', (170, 0, 130), (22, 62, 76)); shot('s10_shoulder_L.png', (-170, 0, 130), (-22, 62, 76)); shot('s10_shoulder_front.png', (20, 200, 120), (0, 64, 75)); shot('s10_uprights_rear.png', (-60, -120, 110), (0, 55, 55))
    for s in saved: s.isVisible = True
    out.append('views saved')
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
