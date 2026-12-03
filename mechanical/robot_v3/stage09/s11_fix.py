import adsk.core, adsk.fusion, traceback, math, sys
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
  des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
  js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
  try:
    import rc_lib as L
    FO = adsk.fusion.FeatureOperations; NEW, JOIN = FO.NewBodyFeatureOperation, FO.JoinFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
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
    # (b) M3x10 placeholders -> M3x8 (the pad insert hole is 5 deep: 3.9 upright + 4.1 engagement)
    fo = occ('REF fasteners (placeholders'); fc = fo.component
    for q in range(fc.bRepBodies.count - 1, -1, -1):
        b = fc.bRepBodies.item(q)
        if 'M3x10' in b.name: b.deleteMe()
    def cyl_x(comp, x0, x1, y, z, d, op, bodies_=None, name=None):
        sk = L.sketch(comp, L.plane_yz(comp, min(x0, x1)), (name or 'cyl') + ' sk'); L.circle(sk, min(x0, x1), y, z, d); L.done(sk)
        return L.extrude(comp, sk, L.all_profiles(sk), abs(x1 - x0), op, (1, 0, 0), bodies_, name)
    try: mag = L.appearance('REF placeholder (magenta)', (255, 0, 200))
    except Exception: mag = None
    for (y, z) in ((47.5, 56.0), (51.0, 62.0)):
        for sgn, side in ((1, 'right'), (-1, 'left')):
            f = cyl_x(fc, sgn*27.45, sgn*19.45, y, z, 3.0, NEW, None, 'REF M3x8 %s y%.1f shank' % (side, y)); b = f.bodies.item(0)
            cyl_x(fc, sgn*27.45, sgn*(27.45 + 1.65), y, z, 5.5, JOIN, [b], 'REF M3x8 %s y%.1f head' % (side, y))
            b = [fc.bRepBodies.item(k) for k in range(fc.bRepBodies.count)][-1]; b.name = 'REF placeholder M3x8 button head (servo bridge pad, %s, y%.1f) NOT inserted' % (side, y)
            if mag: L.paint(b, mag)
    out.append('placeholders now: %s' % [fc.bRepBodies.item(k).name[:34] for k in range(fc.bRepBodies.count)])
    # (c) jaw limits: jaw L opens with +, jaw R opens with -; closed = 0 (jaws touch at 0.35)
    jl = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Wrist')); jr = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Idle'))
    ml = adsk.fusion.RevoluteJointMotion.cast(jl.jointMotion); mr = adsk.fusion.RevoluteJointMotion.cast(jr.jointMotion)
    ml.rotationLimits.minimumValue = 0.0; ml.rotationLimits.maximumValue = math.radians(15); mr.rotationLimits.minimumValue = math.radians(-15); mr.rotationLimits.maximumValue = 0.0
    out.append('jaw limits: L 0..+15 (opens +), R -15..0 (opens -)')
    # (a) named interference at joint 0 and +45 (design -45)
    arm_occs = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'REF fastener M2x20', 'MG90S:2', 'Jaw L', 'Jaw R', 'Wrist horn', 'Screws M2x4 (gripper horn)']
    ch_occs = ['Tray', 'Servo bridge', 'Ultrasonic housing', 'HCSR04', 'Front caster bridge', 'MG90S:1', 'Upper bridge', 'REF fasteners (placeholders', 'Shoulder pivot pin', 'Screws M2x8 (shoulder servo tabs)', 'Caster REF front', 'Battery cradle', 'RoboCore_V2:1']
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def gap(a, b): return math.sqrt(sum(max(0.0, max(a[2*i] - b[2*i+1], b[2*i] - a[2*i+1]))**2 for i in range(3)))
    for aj in (0.0, 45.0, -95.0):
        sm.rotationValue = math.radians(aj); adsk.doEvents()
        ab = []
        for n in arm_occs: ab += bodies(occ(n))
        chb = []
        for n in ch_occs: chb += bodies(occ(n))
        abx = [box(b) for _, b in ab]
        sel = [(n, b) for n, b in chb if any(gap(box(b), x) < 0.5 for x in abx)]
        allb = ab + sel; coll = adsk.core.ObjectCollection.create()
        for n, b in allb: coll.add(b)
        tok = {}
        for n, b in allb:
            try: tok[b.entityToken] = n
            except Exception: pass
        res = des.analyzeInterference(des.createInterferenceInput(coll)); pairs = []
        if res:
            for q in range(res.count):
                r = res.item(q)
                def nm(e):
                    try:
                        if e.entityToken in tok: return tok[e.entityToken]
                    except Exception: pass
                    try: return (e.assemblyContext.name.split(':')[0][:14] if e.assemblyContext else e.parentComponent.name[:14]) + '/' + e.name[:12]
                    except Exception: return '?'
                pairs.append('%s ~ %s: %.2f' % (nm(r.entityOne), nm(r.entityTwo), r.interferenceBody.volume*1000))
        out.append('joint %+.0f (design %+.0f): %d bodies, %d pairs:' % (aj, -aj, coll.count, len(pairs)))
        for p_ in pairs: out.append('     ' + p_)
    sm.rotationValue = 0.0; adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 validation 2: bridge screw placeholders M3x8, jaw limits (L 0..15, R -15..0), named interference check')
    out.append('saved; timeline %d' % des.timeline.count)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try: sm.rotationValue = 0.0
  except Exception: pass
  print('\n'.join(out))
