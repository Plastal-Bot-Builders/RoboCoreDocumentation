import adsk.core, adsk.fusion, traceback, math, os
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export'
def run(context):
  out = []
  saved_sk, saved_pl = [], []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    fb = body(occ('Front caster bridge')); sb = body(occ('Rear caster saddle')); tb = body(occ('Tray')); hs = body(occ('Ultrasonic housing')); cr = body(occ('Battery cradle'))
    balls = occs('Ball steel 12.7'); b1 = body(balls[0]); b2 = body(balls[1])
    for lbl, b, y0, bb_ in (('front', fb, 74.5, b1), ('rear', sb, -81.0, b2)):
        out.append('--- %s socket section at y %.1f (x -10..10 step 0.5, z 22..2): # part, o ball' % (lbl, y0))
        for z in range(22, 1, -1): out.append('   z %2d |%s|' % (z, ''.join('#' if inside(b, -10 + k*0.5, y0, z) else ('o' if inside(bb_, -10 + k*0.5, y0, z) else '.') for k in range(0, 41))))
    for lbl, b, y0, zlip in (('front', fb, 73.0, 4.2), ('rear', sb, -82.5, 3.7)):
        rs = [k*0.05 for k in range(0, 200) if inside(b, k*0.05, y0 + 1.0, zlip + 0.05)]
        out.append('%s lip at z %.2f (off the slit): solid from r %.2f (opening %.2f) to r %.2f' % (lbl, zlip, min(rs) if rs else -1, 2*min(rs) if rs else -1, max(rs) if rs else -1))
        zs = [z*0.1 for z in range(0, 240) if inside(b, 0.0, y0 + 2.0, z*0.1)]
        out.append('%s along the axis (offset 2 mm in y): solid z %s' % (lbl, [round(v, 1) for v in (min(zs), max(zs))] if zs else None))
    # clearances and interference of the sockets with neighbours
    def inter(a, b):
        c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b); r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    out.append('front bridge: tray d %.2f i %.2f, housing d %.2f, ball d %.2f i %.2f; rear saddle: tray d %.2f i %.2f, cradle d %.2f, ball d %.2f i %.2f' % (dist(fb, tb), inter(fb, tb), dist(fb, hs), dist(fb, b1), inter(fb, b1), dist(sb, tb), inter(sb, tb), dist(sb, cr), dist(sb, b2), inter(sb, b2)))
    out.append('ball bottoms: front z %.2f (hover 0.5), rear z %.2f; tyre plane z 0' % (b1.boundingBox.minPoint.z*10, b2.boundingBox.minPoint.z*10))
    # archive the hidden caster references
    arch = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG archive')), None)
    if arch:
        members = [arch.occurrences.item(k) for k in range(arch.occurrences.count) if arch.occurrences.item(k).assemblyContext is None]; arch.deleteMe()
        c = adsk.core.ObjectCollection.create()
        for o in members + [occ('Caster REF front'), occ('Caster REF rear')]:
            if o: c.add(o)
        g = root.rigidGroups.add(c, True); g.name = 'RG archive (obsolete, empty or superseded components, hidden, grounded, not in the build)'; out.append('archive group: %d members' % g.occurrences.count)
    # views
    def walk(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved_sk.append(s); s.isVisible = False
        for i in range(comp.constructionPlanes.count):
            p_ = comp.constructionPlanes.item(i)
            if p_.isLightBulbOn: saved_pl.append(p_); p_.isLightBulbOn = False
        for i in range(comp.occurrences.count):
            try: walk(comp.occurrences.item(i).component, seen)
            except Exception: pass
    walk(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = V(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s14_under_iso.png', (200, -260, -200), (0, 0, 20), (0, 0, 1)); shot('s14_front_caster.png', (90, 150, -60), (0, 73, 10)); shot('s14_rear_caster.png', (90, -170, -60), (0, -82.5, 10)); shot('s14_front_caster_side.png', (160, 73, 8), (0, 73, 8)); shot('s14_rear_caster_side.png', (160, -82.5, 8), (0, -82.5, 8)); shot('s14_iso.png', (340, -240, 250), (0, 50, 60))
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09c final: rev 2 style ball casters (half-inch balls in printed sockets) on the front bridge and rear saddle')
    em = des.exportManager
    for name, sub, fn in (('Front caster bridge', 'ready', 'Front_caster_bridge.stl'), ('Rear caster saddle', 'ready', 'Rear_caster_saddle.stl')):
        o = occ(name); path = os.path.join(R, sub, fn)
        opts = em.createSTLExportOptions(o.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts); out.append('exported %s (%.0f kB)' % (fn, os.path.getsize(path)/1024))
    for fn in ('Front_caster_bridge.stl', 'Rear_caster_saddle.stl'):
        p = os.path.join(R, 'provisional', fn)
        if os.path.exists(p): os.remove(p); out.append('removed provisional/%s' % fn)
    out.append('saved; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  try:
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
