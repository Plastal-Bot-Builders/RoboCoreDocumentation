import adsk.core, adsk.fusion, traceback, math, sys, os, time
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
STEP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; imp = app.importManager
    FO = adsk.fusion.FeatureOperations; CUT, JOIN = FO.CutFeatureOperation, FO.JoinFeatureOperation
    P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create; t0 = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def nbig(o): return max((o.component.bRepBodies.item(q) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    BALL_D, CLEAR, LIP, TUBE_D, VENT_D, SLIT_W = 12.7, 0.2, 3.7, 16.0, 5.5, 0.8
    rb = BALL_D / 2; rr = rb + CLEAR; kk = math.sqrt(0.5)
    rlip = math.sqrt(rr * rr - (rb - LIP) ** 2)
    out.append('socket: tube %.1f, cavity r %.2f, lip opening %.2f (retention %.2f/side), vent %.1f' % (TUBE_D, rr, 2 * rlip, rb - rlip, VENT_D))
    def socket(o, y0, zb, top, name):
        c = o.component; b = nbig(o); v0 = b.volume
        zc = zb + rb; zlip = zb + LIP
        # fill the obsolete screw holes and nut pockets
        L.cyl_z(c, [(7.5, y0), (-7.5, y0)], 6.4, 16.4, top, JOIN, [b], 'Stage 09c join: fill the provisional caster screw holes (%s)' % name); b = nbig(o)
        # socket tube from the lip up into the span / plate
        L.cyl_z(c, [(0.0, y0)], TUBE_D, zlip, 16.6, JOIN, [b], 'Stage 09c join: ball caster socket tube (%s)' % name); b = nbig(o)
        # cavity: rev 2 profile revolved about the socket axis
        p45 = (rr * kk, zc + rr * kk); rv = VENT_D / 2; zv = p45[1] + (p45[0] - rv)
        sk = L.sketch(c, L.plane_xz(c, y0), 'Stage 09c ball cavity (%s) sk' % name); lines = sk.sketchCurves.sketchLines
        pts = [(0, zlip - 1.0), (rlip + 1.0, zlip - 1.0), (rlip, zlip), (p45[0], p45[1]), (rv, zv), (rv, top + 0.5), (0, top + 0.5)]
        q = [sk.sketchPoints.add(L.sp(sk, x, y0, z)) for (x, z) in pts]
        lines.addByTwoPoints(q[0], q[1]); lines.addByTwoPoints(q[1], q[2])
        sk.sketchCurves.sketchArcs.addByThreePoints(q[2], L.sp(sk, rr, y0, zc), q[3])
        lines.addByTwoPoints(q[3], q[4]); lines.addByTwoPoints(q[4], q[5]); lines.addByTwoPoints(q[5], q[6]); ax = lines.addByTwoPoints(q[6], q[0]); L.done(sk)
        L.revolve(c, L.all_profiles(sk), ax, CUT, [b], 'Stage 09c cut: ball cavity, 45-deg cone and vent (%s)' % name); b = nbig(o)
        # four spring fingers: two crossing slits from below the lip up to the span underside
        h = TUBE_D / 2 + 0.5
        L.box(c, -h, y0 - SLIT_W / 2, zlip - 0.5, h, y0 + SLIT_W / 2, 16.4, CUT, [b], 'Stage 09c cut: caster slit x (%s)' % name); b = nbig(o)
        L.box(c, -SLIT_W / 2, y0 - h, zlip - 0.5, SLIT_W / 2, y0 + h, 16.4, CUT, [b], 'Stage 09c cut: caster slit y (%s)' % name); b = nbig(o)
        out.append('%s: %.3f -> %.3f cm3; ball centre z %.2f, lip z %.2f, vent from z %.2f' % (name, v0, b.volume, zc, zlip, zv))
        return zc
    zc_f = socket(occ('Front caster bridge'), 73.0, 0.5, 21.0, 'front, hover 0.5')
    zc_r = socket(occ('Rear caster saddle'), -82.5, 0.0, 21.0, 'rear')
    doc.save('Stage 09c build 1: rev 2 style ball caster sockets in the front bridge and rear saddle')
    # retire the provisional caster blocks and their screws / nuts
    for i in range(root.occurrences.count - 1, -1, -1):
        o = root.occurrences.item(i)
        if 'PROVISIONAL caster' in o.name: o.deleteMe()
    for nm in ('Caster REF front', 'Caster REF rear'):
        o = occ(nm)
        if o: o.isLightBulbOn = False; o.isGrounded = True
    # balls
    path = os.path.join(STEP, 'Ball_steel_12.7_half_inch.step'); before = set(root.occurrences.item(i).name for i in range(root.occurrences.count))
    opts = imp.createSTEPImportOptions(path); opts.isViewFit = False
    try: imp.importToTarget(opts, root)
    except Exception: pass
    added = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name not in before and root.occurrences.item(i).component.bRepBodies.count > 0]
    bo = added[0]; bc = bo.component; bc.name = 'Ball steel 12.7 (1/2 inch, STEP; snaps into the caster sockets)'
    L.paint(bc.bRepBodies.item(0), L.appearance('Hardware steel (STEP)', (205, 205, 210)))
    bo2 = root.occurrences.addExistingComponent(bc, adsk.core.Matrix3D.create())
    def mat(origin):
        m = adsk.core.Matrix3D.create(); m.setWithCoordinateSystem(P(origin[0]/10, origin[1]/10, origin[2]/10), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)); return m
    bo.transform = mat((0, 73.0, 0.5)); bo2.transform = mat((0, -82.5, 0.0)); adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    def coll(*oc):
        c = adsk.core.ObjectCollection.create()
        for o in oc:
            if o is not None: c.add(o)
        return c
    old = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG chassis')), None)
    top = [old.occurrences.item(k) for k in range(old.occurrences.count) if old.occurrences.item(k).assemblyContext is None] if old else []
    if old: old.deleteMe()
    rg = root.rigidGroups.add(coll(*top, bo, bo2), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, all chassis hardware, caster balls)'
    arch = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG archive')), None)
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09c build 2: provisional casters retired, half-inch balls placed in the sockets')
    # checks
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inter(a, b):
        c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b); r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    fb = body(occ('Front caster bridge')); sb = body(occ('Rear caster saddle')); tb = body(occ('Tray')); hs = body(occ('Ultrasonic housing')); cr = body(occ('Battery cradle'))
    b1 = body(bo); b2 = body(bo2)
    out.append('front ball box %s: socket d %.2f i %.2f; rear ball box %s: socket d %.2f i %.2f' % (box(b1), dist(b1, fb), inter(b1, fb), box(b2), dist(b2, sb), inter(b2, sb)))
    out.append('front socket vs tray %.2f, housing %.2f, cradle %.2f; rear socket vs tray %.2f, cradle %.2f; bridge box %s saddle box %s' % (dist(fb, tb), dist(fb, hs), dist(fb, cr), dist(sb, tb), dist(sb, cr), box(fb), box(sb)))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    for lbl, b, y0 in (('front', fb, 73.0), ('rear', sb, -82.5)):
        out.append('--- %s socket section at y %.1f (x -10..10 step 0.5, z 22..2): # part, o ball' % (lbl, y0)); bb_ = b1 if lbl == 'front' else b2
        for z in range(22, 1, -1): out.append('   z %2d |%s|' % (z, ''.join('#' if inside(b, -10 + k*0.5, y0, z) else ('o' if inside(bb_, -10 + k*0.5, y0, z) else '.') for k in range(0, 41))))
    out.append('timeline %d, modified %s, %.0f s' % (des.timeline.count, doc.isModified, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
