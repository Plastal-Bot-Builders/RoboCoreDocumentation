import adsk.core, adsk.fusion, traceback, math, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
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
    # hardware transforms snapshot
    hw = {}
    for p in ('DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'Wheel (3):1', 'Wheel (3):2', 'Tyre (2):1', 'Tyre (2):2', 'MG90S:1', 'MG90S:2', 'HCSR04', 'RoboCore_LineSensor', 'RoboCore_V2', 'Battery cells', 'Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Caster REF front', 'Caster REF rear'):
        o = occ(p)
        if o: hw[o.name] = [round(v, 5) for v in o.transform2.asArray()]
    json.dump(hw, open(SP + '/s9_hw_before.json', 'w'), indent=1); out.append('hardware transforms recorded: %d' % len(hw))
    # 1. arm left cheek vs servo body: x extents at the pivot region
    arm = bodies(occ('Arm'))[0]; sv = occ('MG90S:1'); base = next(sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001'))
    svb = base.component.bRepBodies.item(0).createForAssemblyContext(base)
    for (y, z) in ((64, 77), (64, 82), (60, 73), (68, 81), (56, 77), (64, 86)):
        xs = [(-24 + k*0.05) for k in range(0, 160) if inside(arm, -24 + k*0.05, y, z)]
        sx = [(-24 + k*0.05) for k in range(0, 160) if inside(svb, -24 + k*0.05, y, z)]
        out.append('   left cheek at (y %d, z %d): arm x %s..%s | servo body from x %s' % (y, z, round(min(xs), 2) if xs else None, round(max(xs), 2) if xs else None, round(min(sx), 2) if sx else None))
    r = mm.measureMinimumDistance(arm, svb); out.append('   arm<->servo min %.3f at arm (%.1f, %.1f, %.1f) / servo (%.1f, %.1f, %.1f)' % (r.value*10, r.positionOne.x*10, r.positionOne.y*10, r.positionOne.z*10, r.positionTwo.x*10, r.positionTwo.y*10, r.positionTwo.z*10))
    # 2. pinch at the servo bridge at -36 deg: closest points
    tmp = adsk.fusion.TemporaryBRepManager.get(); axis = adsk.core.Vector3D.create(1, 0, 0)
    sbb = occ('Servo bridge').component.bRepBodies.item(0).createForAssemblyContext(occ('Servo bridge'))
    for ang in (-36.0, -33.0, -40.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); cp = tmp.copy(arm); tmp.transform(cp, m)
        r = mm.measureMinimumDistance(cp, sbb); out.append('   arm at %.0f deg <-> servo bridge: %.2f at arm (%.1f, %.1f, %.1f) / bridge (%.1f, %.1f, %.1f)' % (ang, r.value*10, r.positionOne.x*10, r.positionOne.y*10, r.positionOne.z*10, r.positionTwo.x*10, r.positionTwo.y*10, r.positionTwo.z*10))
    # 3. jaw tails at +15 deg: closest points to the boom
    jl, jr = bodies(occ('Jaw L'))[0], bodies(occ('Jaw R'))[0]
    scr = bodies(occ('Screw M3x8'))[0]; bbs = scr.boundingBox; idle = ((bbs.minPoint.x + bbs.maxPoint.x)/2, (bbs.minPoint.y + bbs.maxPoint.y)/2)
    ws = occ('MG90S:2'); wax = next(ws.childOccurrences.item(q) for q in range(ws.childOccurrences.count) if ws.childOccurrences.item(q).name.startswith('axe'))
    wa = [f.geometry for f in wax.component.bRepBodies.item(0).createForAssemblyContext(wax).faces if isinstance(f.geometry, adsk.core.Cylinder)][0]
    for ang in (10.0, 15.0, 20.0):
        mR = adsk.core.Matrix3D.create(); mR.setToRotation(math.radians(-ang), adsk.core.Vector3D.create(0, 0, 1), P(idle[0], idle[1], 8.6))
        mL = adsk.core.Matrix3D.create(); mL.setToRotation(math.radians(ang), wa.axis, wa.origin)
        cr = tmp.copy(jr); tmp.transform(cr, mR); cl = tmp.copy(jl); tmp.transform(cl, mL)
        r1 = mm.measureMinimumDistance(cr, arm); r2 = mm.measureMinimumDistance(cl, arm)
        out.append('   jaws %.0f deg: R-jaw<->boom %.2f at jaw (%.1f,%.1f,%.1f) boom (%.1f,%.1f,%.1f); L-jaw<->boom %.2f at jaw (%.1f,%.1f,%.1f) boom (%.1f,%.1f,%.1f)' % (ang, r1.value*10, r1.positionOne.x*10, r1.positionOne.y*10, r1.positionOne.z*10, r1.positionTwo.x*10, r1.positionTwo.y*10, r1.positionTwo.z*10, r2.value*10, r2.positionOne.x*10, r2.positionOne.y*10, r2.positionOne.z*10, r2.positionTwo.x*10, r2.positionTwo.y*10, r2.positionTwo.z*10))
    out.append('   jaws at rest: R-jaw<->boom %.2f, L-jaw<->boom %.2f' % (mm.measureMinimumDistance(jr, arm).value*10, mm.measureMinimumDistance(jl, arm).value*10))
    # 4. line sensor slots: section at x 25 (y 36..44, z 9..21) and plan at z 13.5 / 17
    tray = occ('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    out.append('--- tray section at x 25.0 round the line-sensor slot: rows z 20..9 step 0.5, cols y 36..44 step 0.5')
    for k in range(0, 23):
        z = 20 - k*0.5; out.append('   z %4.1f |%s|' % (z, ''.join('#' if inside(tb, 25.0, 36 + j*0.5, z) else '.' for j in range(0, 17))))
    out.append('--- tray plan at z 13.5 (lip) rows x 21..30 step 0.5, cols y 36..44 step 0.5')
    for k in range(0, 19):
        x = 21 + k*0.5; out.append('   x %4.1f |%s|' % (x, ''.join('#' if inside(tb, x, 36 + j*0.5, 13.5) else '.' for j in range(0, 17))))
    ls = occ('RoboCore_LineSensor'); pcb = next(ls.childOccurrences.item(q) for q in range(ls.childOccurrences.count) if 'PCB' in ls.childOccurrences.item(q).name)
    pb = pcb.component.bRepBodies.item(0).createForAssemblyContext(pcb)
    out.append('   line sensor PCB hole: empty at (25.8, 40.1, 11.2)? %s; PCB z %.2f..%.2f' % (not inside(pb, 25.8, 40.1, 11.2), pb.boundingBox.minPoint.z*10, pb.boundingBox.maxPoint.z*10))
    # 5. saddle lugs and the lip
    sd = occ('Rear caster saddle'); sb = sd.component.bRepBodies.item(0).createForAssemblyContext(sd)
    out.append('   saddle lug R: y extent at (17, z 16) %s; lip inner face at x 17: solid from y %s' % ([round(-85 + k*0.1, 1) for k in range(0, 130) if inside(sb, 17, -85 + k*0.1, 16)][::60], max((-86 + k*0.1 for k in range(0, 60) if inside(tb, 17, -86 + k*0.1, 20)), default=None)))
    # 6. rear board tabs: z extent at (31, -27)
    zs = [48 + k*0.1 for k in range(0, 50) if inside(tb, 31, -27, 48 + k*0.1)]; out.append('   rear tab RR z %.1f..%.1f' % (min(zs), max(zs)))
    ub = occ('Upper bridge').component.bRepBodies.item(0).createForAssemblyContext(occ('Upper bridge'))
    zs = [44 + k*0.1 for k in range(0, 60) if inside(ub, 31, -27, 44 + k*0.1)]; out.append('   bridge pad at (31,-27) z %.1f..%.1f' % (min(zs), max(zs)))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
