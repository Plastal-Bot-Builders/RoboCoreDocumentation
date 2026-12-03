import adsk.core, adsk.fusion, traceback, math, time
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
  des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
  js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
  try:
    P = adsk.core.Point3D.create; t0 = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0005: res.append((path + '/' + c.bRepBodies.item(q).name, b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path)
        walk(o, o.name.split(':')[0][:20]); return res
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def gap(a, b): return math.sqrt(sum(max(0.0, max(a[2*i] - b[2*i+1], b[2*i] - a[2*i+1]))**2 for i in range(3)))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    arm_occs = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'REF fastener M2x20', 'MG90S:2', 'Jaw L', 'Jaw R', 'Wrist horn', 'Screws M2x4 (gripper horn)']
    def armb():
        r = []
        for n in arm_occs: r += bodies(occ(n))
        return r
    # 1. fine sweep for the ground contact
    out.append('--- ground contact (joint +a = design -a): lowest arm-group point')
    contact = None
    for k in range(80, 101):
        aj = k*0.5; sm.rotationValue = math.radians(aj); adsk.doEvents()
        ab = armb(); nm, zmin = min(((n, box(b)[4]) for n, b in ab), key=lambda t: t[1])
        if k % 4 == 0 or (contact is None and zmin <= 0): out.append('   joint %.1f (design -%.1f): zmin %.2f (%s)' % (aj, aj, zmin, nm))
        if contact is None and zmin <= 0: contact = aj
    out.append('ground contact at design %.1f deg -> shoulder limit set to design -%.1f (joint +%.1f)' % (-(contact or 50), (contact or 50) - 0.5, (contact or 50) - 0.5))
    lim_hi = (contact or 50) - 0.5
    sm.rotationValue = 0.0; adsk.doEvents()
    sm.rotationLimits.maximumValue = math.radians(lim_hi)
    # 2. interference at representative poses (arm group vs chassis parts whose boxes overlap), known pairs listed
    ch_occs = ['Tray', 'Servo bridge', 'Ultrasonic housing', 'HCSR04', 'Front caster bridge', 'Battery cradle', 'Battery cells', 'MG90S:1', 'Upper bridge', 'REF fasteners (placeholders', 'Shoulder pivot pin', 'RoboCore_LineSensor', 'RoboCore_V2:1', 'Caster REF front', 'Screws M2x8 (shoulder servo tabs)']
    chb = []
    for n in ch_occs:
        o = occ(n)
        if o: chb += bodies(o)
    out.append('--- interference at poses (mm3; pairs):')
    for aj in (-95, -45, 0, 30, lim_hi):
        sm.rotationValue = math.radians(aj); adsk.doEvents(); ab = armb(); abx = [box(b) for _, b in ab]
        coll = adsk.core.ObjectCollection.create(); names = {}
        for n, b in ab: coll.add(b); names[b.entityToken if hasattr(b, 'entityToken') else id(b)] = n
        sel = [(n, b) for n, b in chb if any(gap(box(b), x) < 0.5 for x in abx)]
        for n, b in sel: coll.add(b)
        res = des.analyzeInterference(des.createInterferenceInput(coll))
        pairs = []
        if res:
            for q in range(res.count):
                r = res.item(q); e1, e2 = r.entityOne, r.entityTwo
                def nm(e):
                    try: return (e.assemblyContext.name.split(':')[0][:18] if e.assemblyContext else 'root') + '/' + e.name[:14]
                    except Exception: return '?'
                pairs.append('%s~%s %.2f' % (nm(e1), nm(e2), r.interferenceBody.volume*1000))
        out.append('   joint %+.1f (design %+.1f): %d bodies checked, %d interferences: %s' % (aj, -aj, coll.count, len(pairs), '; '.join(pairs)[:600]))
    sm.rotationValue = 0.0; adsk.doEvents()
    # 3. gripper at +-15 (both jaws) at 0 and at the ground pose
    jl = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Wrist')); jr = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Idle'))
    ml = adsk.fusion.RevoluteJointMotion.cast(jl.jointMotion); mr = adsk.fusion.RevoluteJointMotion.cast(jr.jointMotion)
    out.append('--- gripper (jaw angles deg; min distances mm):')
    for sh in (0.0, lim_hi):
        sm.rotationValue = math.radians(sh); adsk.doEvents()
        for (al, ar) in ((0, 0), (15, -15), (-15, 15), (15, 15), (-15, -15)):
            ml.rotationValue = math.radians(al); mr.rotationValue = math.radians(ar); adsk.doEvents()
            L_ = [b for _, b in bodies(occ('Jaw L'))][0]; R_ = [b for _, b in bodies(occ('Jaw R'))][0]; A_ = [b for _, b in bodies(occ('Arm'))][0]; W_ = [b for _, b in bodies(occ('MG90S:2'))]
            tipL = box(L_)[3]; tipR = box(R_)[3]; spread = (box(L_)[0], box(R_)[1])
            out.append('   shoulder %+.1f jawL %+d jawR %+d: L-R %.2f, L-arm %.2f, R-arm %.2f, L-wrist servo %.2f, R-wrist servo %.2f, tips y %.1f/%.1f, outer spread x %.1f..%.1f, zmin %.1f' % (-sh, al, ar, dist(L_, R_), dist(L_, A_), dist(R_, A_), min(dist(L_, w) for w in W_), min(dist(R_, w) for w in W_), tipL, tipR, spread[0], spread[1], min(box(L_)[4], box(R_)[4])))
        ml.rotationValue = 0.0; mr.rotationValue = 0.0; adsk.doEvents()
    sm.rotationValue = 0.0; adsk.doEvents()
    # 4. servo tab-screw driver access (Ø4 driver from the screw heads to x -40)
    tmp = adsk.fusion.TemporaryBRepManager.get(); tray = [b for _, b in bodies(occ('Tray'))][0]; bridge = [b for _, b in bodies(occ('Servo bridge'))][0]
    for (y, z) in ((45.56, 76.95), (73.06, 76.95)):
        cyl = tmp.createCylinderOrCone(P(-0.6, y/10, z/10), 0.2, P(-4.0, y/10, z/10), 0.2)
        out.append('   driver path (O4, x -6..-40) at (%.1f, %.1f): tray %.2f, bridge %.2f' % (y, z, dist(cyl, tray), dist(cyl, bridge)))
    # 5. upright continuity: solid along the right post and rail from the floor to the pivot boss
    pts = [(25.5, 41, 15), (25.5, 41, 25), (25.5, 41, 35), (25.5, 41, 43), (25.5, 48, 50), (25.5, 54, 60), (25.5, 58, 68), (25.5, 62, 74), (25.5, 66, 84), (25.5, 64.5, 30), (25.5, 64.5, 50), (25.5, 66, 68), (30.5, 41, 24), (30.5, 41, 42), (36.2, 25, 48)]
    out.append('   continuity probes (right upright post/rail/front post/ties/side chord): %s' % [(p, inside(tray, *p)) for p in pts])
    out.append('   mirror (left): %s' % [((-p[0], p[1], p[2]), inside(tray, -p[0], p[1], p[2])) for p in pts])
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 validation: shoulder limit set at the measured floor contact (design -%.1f), gripper and interference checked' % lim_hi)
    out.append('saved; timeline %d; time %.0f s' % (des.timeline.count, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try: sm.rotationValue = 0.0
  except Exception: pass
  print('\n'.join(out))
