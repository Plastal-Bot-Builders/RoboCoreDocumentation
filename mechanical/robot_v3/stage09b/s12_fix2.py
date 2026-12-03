import adsk.core, adsk.fusion, traceback, math, sys, os
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  saved_sk, saved_pl = [], []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    FO = adsk.fusion.FeatureOperations; CUT = FO.CutFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    cro = occ('Battery cradle'); cc = cro.component; m = cro.transform
    tx, ty, tz = m.translation.x*10, m.translation.y*10, m.translation.z*10
    out.append('cradle occurrence translation (%.2f, %.2f, %.2f); rotation row0 (%.2f, %.2f, %.2f)' % (tx, ty, tz, m.getCell(0, 0), m.getCell(0, 1), m.getCell(0, 2)))
    for nm in ('Tray', 'Arm', 'Servo bridge', 'Ultrasonic housing', 'Battery cells'):
        o = occ(nm); t = o.transform.translation; out.append('   %s translation (%.2f, %.2f, %.2f)' % (nm, t.x*10, t.y*10, t.z*10))
    # my cradle features: world bbox of their faces
    mine = []
    for k in range(des.timeline.count - 1, des.timeline.count - 40, -1):
        try: e = des.timeline.item(k).entity; nm = e.name
        except Exception: continue
        if nm.startswith('Stage 09b cut') and 'JST' in nm and e.objectType.endswith('ExtrudeFeature'):
            xs = []
            for q in range(e.faces.count):
                f = e.faces.item(q).createForAssemblyContext(cro); bb = f.boundingBox; xs.append((bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
            out.append('   my feature %d %s: world faces bbox %s' % (k, nm[:50], None if not xs else tuple(round(v, 1) for v in (min(a[0] for a in xs), max(a[1] for a in xs), min(a[2] for a in xs), max(a[3] for a in xs), min(a[4] for a in xs), max(a[5] for a in xs)))))
            mine.append(e)
    for e in mine:
        sk = None
        try: sk = e.profile.parentSketch
        except Exception:
            try: sk = e.profile.item(0).parentSketch
            except Exception: pass
        e.deleteMe()
        if sk:
            try: sk.deleteMe()
            except Exception: pass
    cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume); out.append('my %d cradle cuts removed; cradle volume %.3f (Fred: 27.422)' % (len(mine), cb.volume))
    # redo in component coordinates: world zone x +-(24..29.6), y -61..-53.5, z 19.5..36  ->  local = world - translation
    v0 = cb.volume
    for sgn in (1, -1):
        x0, x1 = sorted((sgn*24.0 - tx, sgn*29.6 - tx))
        L.box(cc, x0, -61.0 - ty, 19.5 - tz, x1, -53.5 - ty, 36.0 - tz, CUT, [cb], 'Stage 09b cut: %s motor encoder JST plug + wire clearance' % ('right' if sgn > 0 else 'left')); cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume)
    out.append('cradle %.3f -> %.3f cm3 (plug zones)' % (v0, cb.volume)); cA = cb.createForAssemblyContext(cro)
    out.append('world probe after the cut: (27.5,-57,25) %s, (25,-57,30) %s, (28,-57,21) %s, (26,-62,25) %s (should stay solid), (26,-52,25) %s' % (inside(cA, 27.5, -57, 25), inside(cA, 25, -57, 30), inside(cA, 28, -57, 21), inside(cA, 26, -62, 25), inside(cA, 26, -52, 25)))
    tmp = adsk.fusion.TemporaryBRepManager.get()
    def env_box(x0, x1, y0, y1, z0, z1):
        ob = adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/20, (y0+y1)/20, (z0+z1)/20), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1-x0)/10, (y1-y0)/10, (z1-z0)/10)
        return tmp.createBox(ob)
    cells = []
    o = occ('Battery cells')
    for q in range(o.component.bRepBodies.count): cells.append(o.component.bRepBodies.item(q).createForAssemblyContext(o))
    for sgn in (1, -1):
        env = env_box(min(sgn*35.47, sgn*27.47), max(sgn*35.47, sgn*27.47), -60.07, -54.57, 20.75, 35.25); wires = env_box(min(sgn*27.47, sgn*24.5), max(sgn*27.47, sgn*24.5), -60.07, -54.57, 20.75, 40.0)
        r = mm.measureMinimumDistance(env, cA)
        out.append('motor plug (%s): housing -> cradle %.2f at (%.1f, %.1f, %.1f), cells %.2f; wire zone -> cradle %.2f, cells %.2f' % ('right' if sgn > 0 else 'left', r.value*10, r.positionTwo.x*10, r.positionTwo.y*10, r.positionTwo.z*10, min(dist(env, c) for c in cells), dist(wires, cA), min(dist(wires, c) for c in cells)))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b fix 2: cradle motor-plug clearance cut in the right place (occurrence offset compensated)')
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
    walk(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s12_motor_plug_R.png', (-20, -170, 80), (31, -57, 28)); shot('s12_motor_plug_R_top.png', (30, -57, 140), (31, -57, 28), (0, 1, 0)); shot('s12_motor_plug_L.png', (20, -170, 80), (-31, -57, 28)); shot('s12_iso.png', (340, -240, 250), (0, 50, 60)); shot('s12_rear_iso.png', (-300, -300, 220), (0, -30, 40))
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    em = des.exportManager; path = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export/provisional/Battery_cradle.stl'
    opts = em.createSTLExportOptions(cro.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts)
    out.append('cradle STL re-exported; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try:
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
