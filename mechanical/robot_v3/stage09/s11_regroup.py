import adsk.core, adsk.fusion, traceback, math, time, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
  des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
  js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
  saved_sk, saved_pl = [], []
  try:
    P = adsk.core.Point3D.create; t0 = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def coll(*occs):
        c = adsk.core.ObjectCollection.create()
        for o in occs:
            if o is not None: c.add(o)
        return c
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0005: res.append((path + '/' + c.bRepBodies.item(q).name[:22], b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name.split(':')[0][:8])
        walk(o, o.name.split(':')[0][:16]); return res
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def gap(a, b): return math.sqrt(sum(max(0.0, max(a[2*i] - b[2*i+1], b[2*i] - a[2*i+1]))**2 for i in range(3)))
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    # 1. regroup with children included
    for i in range(root.rigidGroups.count - 1, -1, -1):
        g = root.rigidGroups.item(i)
        if g.name.startswith('RG chassis') or g.name.startswith('RG arm'): g.deleteMe()
    tray = occ('Tray')
    chassis_names = ['Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_LineSensor', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'Caster REF front', 'Caster REF rear', 'Shoulder pivot pin', 'Upper bridge', 'RoboCore_V2:1', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'Screws M2x8 (shoulder servo tabs)', 'REF fasteners (placeholders', 'MG90S:1']
    rg = root.rigidGroups.add(coll(tray, *[occ(n) for n in chassis_names]), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo)'
    arm_names = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'REF fastener M2x20', 'MG90S:2']
    rga = root.rigidGroups.add(coll(*[occ(n) for n in arm_names]), True); rga.name = 'RG arm (boom, horn, sleeve, screw placeholder, wrist servo; rotates about the shoulder)'
    out.append('regrouped: chassis %d, arm %d occurrences (children included)' % (rg.occurrences.count, rga.occurrences.count))
    # 2. motion check: wrist servo and arm move together
    w0 = box([b for n, b in bodies(occ('MG90S:2')) if 'base' in n][0]); a0 = box([b for _, b in bodies(occ('Arm'))][0])
    sm.rotationValue = math.radians(45); adsk.doEvents()
    w1 = box([b for n, b in bodies(occ('MG90S:2')) if 'base' in n][0]); a1 = box([b for _, b in bodies(occ('Arm'))][0])
    out.append('at design -45: arm ymax %.1f -> %.1f; wrist servo zmin %.1f -> %.1f (must move)' % (a0[3], a1[3], w0[4], w1[4]))
    sm.rotationValue = 0.0; adsk.doEvents()
    moved = abs(w1[4] - w0[4]) > 1
    if not moved: raise RuntimeError('wrist servo still not following the arm')
    # 3. sweep every 5 deg (joint -95..+45) and ground contact
    arm_occs = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'REF fastener M2x20', 'MG90S:2', 'Jaw L', 'Jaw R', 'Wrist horn', 'Screws M2x4 (gripper horn)']
    ch_occs = ['Tray', 'Servo bridge', 'Ultrasonic housing', 'HCSR04', 'Front caster bridge', 'Battery cradle', 'Battery cells', 'MG90S:1', 'Upper bridge', 'REF fasteners (placeholders', 'Shoulder pivot pin', 'RoboCore_LineSensor', 'RoboCore_V2:1', 'Caster REF front']
    ch = {}
    for n in ch_occs:
        o = occ(n)
        if o: ch[n.split(':')[0][:18]] = [b for _, b in bodies(o)]
    cols = list(ch.keys()); table = []
    lim_hi = math.degrees(sm.rotationLimits.maximumValue)
    for aj in list(range(-95, 46, 5)) + [lim_hi, 45.5, 46.0]:
        sm.rotationValue = math.radians(aj); adsk.doEvents()
        ab = []
        for n in arm_occs: ab += bodies(occ(n))
        abx = [box(b) for _, b in ab]; low = min(((n, bx[4]) for (n, b), bx in zip(ab, abx)), key=lambda t: t[1])
        row = {'joint': aj, 'design': -aj, 'zmin': round(low[1], 2), 'lowest': low[0]}
        for cn in cols:
            best = 99.0
            for cb in ch[cn]:
                cbx = box(cb)
                for (n, b), bx in zip(ab, abx):
                    if gap(bx, cbx) > 6: continue
                    d = dist(b, cb)
                    if d < best: best = d
            row[cn] = round(best, 2) if best < 99 else None
        table.append(row)
    sm.rotationValue = 0.0; adsk.doEvents()
    json.dump(table, open(SP + '/s11_sweep2.json', 'w'), indent=1)
    hdr = ['joint', 'design', 'zmin', 'lowest'] + cols; out.append('--- sweep (joint = -design):'); out.append('   ' + ' | '.join(h[:10] for h in hdr))
    for r in table: out.append('   ' + ' | '.join(str(r.get(h)) for h in hdr))
    # 4. named interference at three poses (arm group vs overlapping chassis bodies)
    for aj in (0.0, 45.0, -95.0):
        sm.rotationValue = math.radians(aj); adsk.doEvents()
        ab = []
        for n in arm_occs: ab += bodies(occ(n))
        chb = []
        for n in ch_occs: chb += bodies(occ(n))
        abx = [box(b) for _, b in ab]; sel = [(n, b) for n, b in chb if any(gap(box(b), x) < 0.5 for x in abx)]
        allb = ab + sel; c = adsk.core.ObjectCollection.create(); tok = {}
        for n, b in allb:
            c.add(b)
            try: tok[b.entityToken] = n
            except Exception: pass
        res = des.analyzeInterference(des.createInterferenceInput(c)); pairs = []
        if res:
            for q in range(res.count):
                r = res.item(q)
                def nm(e):
                    try:
                        if e.entityToken in tok: return tok[e.entityToken]
                    except Exception: pass
                    return '?'
                pairs.append('%s ~ %s: %.2f' % (nm(r.entityOne), nm(r.entityTwo), r.interferenceBody.volume*1000))
        out.append('interference at joint %+.0f (design %+.0f): %d pairs: %s' % (aj, -aj, len(pairs), ' ; '.join(pairs)))
    sm.rotationValue = 0.0; adsk.doEvents()
    # 5. pose views again (sketches / planes hidden), then save
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved_sk.append(s); s.isVisible = False
        for i in range(comp.constructionPlanes.count):
            p = comp.constructionPlanes.item(i)
            if p.isLightBulbOn: saved_pl.append(p); p.isLightBulbOn = False
        for i in range(comp.occurrences.count):
            try: walk2(comp.occurrences.item(i).component, seen)
            except Exception: pass
    walk2(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    for aj, tag in ((lim_hi, 'floor'), (-45.0, 'up45'), (-95.0, 'up95'), (25.0, 'down25')):
        sm.rotationValue = math.radians(aj); adsk.doEvents()
        shot('s11_pose_%s_side.png' % tag, (500, 60, 70), (0, 70, 60)); shot('s11_pose_%s_iso.png' % tag, (340, -240, 250), (0, 60, 60))
    sm.rotationValue = 0.0; adsk.doEvents()
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 final v2: rigid groups with nested parts included (wrist servo follows the arm); sweep and interference re-verified')
    out.append('saved; timeline %d; %.0f s' % (des.timeline.count, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try:
    sm.rotationValue = 0.0
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
