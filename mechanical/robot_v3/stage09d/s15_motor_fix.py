import adsk.core, adsk.fusion, traceback, math, time
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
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
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def mat(rot, origin):
        m = adsk.core.Matrix3D.create(); o = P(origin[0]/10, origin[1]/10, origin[2]/10)
        if rot == 'z+x': m.setWithCoordinateSystem(o, V(0, 0, -1), V(0, 1, 0), V(1, 0, 0))
        elif rot == 'z-x': m.setWithCoordinateSystem(o, V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0))
        return m
    screws = occs('Screw ISO 7380 M3x25'); PAD_OUT = 40.45
    # the motor inserts are the four M3 insert instances currently at |x| 40.5..45.5
    inserts = [o for o in occs('Heat-set insert M3') if abs(box(body(o))[0]) > 39 and abs(box(body(o))[1]) < 47]
    out.append('found %d screws, %d motor inserts' % (len(screws), len(inserts)))
    old = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG chassis')), None)
    top = [old.occurrences.item(k) for k in range(old.occurrences.count) if old.occurrences.item(k).assemblyContext is None] if old else []
    if old: old.deleteMe()
    places_s = [('z+x', (59.4, -20.0, 19.1)), ('z+x', (59.4, -20.0, 36.9)), ('z-x', (-59.4, -20.0, 19.1)), ('z-x', (-59.4, -20.0, 36.9))]
    places_i = [('z+x', (PAD_OUT, -20.0, 19.1)), ('z+x', (PAD_OUT, -20.0, 36.9)), ('z-x', (-PAD_OUT, -20.0, 19.1)), ('z-x', (-PAD_OUT, -20.0, 36.9))]
    for o, pl in zip(screws, places_s): o.transform = mat(*pl)
    for o, pl in zip(inserts, places_i): o.transform = mat(*pl)
    adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    c = adsk.core.ObjectCollection.create()
    for o in top: c.add(o)
    rg = root.rigidGroups.add(c, True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, all chassis hardware, caster balls)'
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09d final: motors attached to the side walls (pads, M3 inserts, M3x25 from the wheel side)')
    def bodies(o):
        res = []
        def walk(oc):
            try: cc = oc.component
            except Exception: return
            for q in range(cc.bRepBodies.count):
                b = cc.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0002: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inter(a, b):
        cc = adsk.core.ObjectCollection.create(); cc.add(a); cc.add(b); r = des.analyzeInterference(des.createInterferenceInput(cc)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    tA = body(occ('Tray'))
    for sgn, mo_name, wh_name in ((1, 'DG01D-E motor with encoder:2', 'Wheel (3):2'), (-1, 'DG01D-E motor with encoder:1', 'Wheel (3):1')):
        mb = bodies(occ(mo_name)); wb = body(occ(wh_name)); gear = max(mb, key=lambda b: b.volume)
        for o in screws:
            b = body(o); bx = box(b)
            if (bx[0] > 0) == (sgn > 0): out.append('   %s screw x %.1f..%.1f z %.1f: gearbox d %.2f i %.2f (hole clearance), wheel d %.2f, tray d %.2f i %.2f, insert i %.2f' % ('right' if sgn > 0 else 'left', bx[0], bx[1], (bx[4]+bx[5])/2, dist(b, gear), inter(b, gear), dist(b, wb), dist(b, tA), inter(b, tA), max(inter(b, body(i_)) for i_ in inserts)))
        for o in inserts:
            b = body(o); bx = box(b)
            if (bx[0] > 0) == (sgn > 0): out.append('   %s insert x %.1f..%.1f z %.1f: tray d %.2f i %.2f, gearbox d %.2f' % ('right' if sgn > 0 else 'left', bx[0], bx[1], (bx[4]+bx[5])/2, dist(b, tA), inter(b, tA), dist(b, gear)))
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved_sk.append(s); s.isVisible = False
        for i in range(comp.constructionPlanes.count):
            p_ = comp.constructionPlanes.item(i)
            if p_.isLightBulbOn: saved_pl.append(p_); p_.isLightBulbOn = False
        for i in range(comp.occurrences.count):
            try: walk2(comp.occurrences.item(i).component, seen)
            except Exception: pass
    walk2(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = V(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    wR = occ('Wheel (3):2'); tR = occ('Tyre (2):2'); wR.isLightBulbOn = False; tR.isLightBulbOn = False
    shot('s15_motor_mount_R.png', (140, -90, 60), (48, -20, 28)); shot('s15_motor_mount_R_axis.png', (160, -20, 28), (40, -20, 28), persp=0.25)
    wR.isLightBulbOn = True; tR.isLightBulbOn = True
    shot('s15_motor_inside_R.png', (-10, -60, 70), (36, -20, 28)); shot('s15_rear_iso.png', (-300, -300, 220), (0, -30, 40))
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09d final: motors attached to the side walls (pads, M3 inserts, M3x25 from the wheel side)')
    out.append('timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try:
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
