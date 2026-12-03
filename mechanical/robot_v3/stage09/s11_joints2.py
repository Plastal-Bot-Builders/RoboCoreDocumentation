import adsk.core, adsk.fusion, traceback, math, sys
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create; JD = adsk.fusion.JointDirections; KP = adsk.fusion.JointKeyPointTypes
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def child(o, p): return next((o.childOccurrences.item(i) for i in range(o.childOccurrences.count) if o.childOccurrences.item(i).name.startswith(p)), None)
    def abody(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def coll(*occs):
        c = adsk.core.ObjectCollection.create()
        for o in occs:
            if o is not None: c.add(o)
        return c
    out.append('state: rigid groups %d, tray grounded %s, asBuilt %d' % (root.rigidGroups.count, occ('Tray').isGrounded, root.asBuiltJoints.count))
    if root.rigidGroups.count < 6 or not occ('Tray').isGrounded: raise RuntimeError('rigid groups / grounding missing - rerun s11_joints.py')
    tray = occ('Tray')
    # 3. as-built joints
    def cyl_face(body, axis, r_lo, r_hi, near, tol=1.5):
        best = None
        for f in body.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and r_lo <= g.radius*10 <= r_hi and abs(getattr(g.axis, axis)) > 0.99:
                o = g.origin; d = max(abs(o.x*10 - near[0]) if near[0] is not None else 0, abs(o.y*10 - near[1]) if near[1] is not None else 0, abs(o.z*10 - near[2]) if near[2] is not None else 0)
                if d < tol and (best is None or f.area > best.area): best = f
        return best
    armB = abody(occ('Arm')); fsh = cyl_face(armB, 'x', 2.6, 2.8, (None, 64, 77)); out.append('shoulder axis face: r %.2f x %.1f..%.1f' % (fsh.geometry.radius*10, fsh.boundingBox.minPoint.x*10, fsh.boundingBox.maxPoint.x*10))
    def revolute(o1, o2, face, name):
        inp = root.asBuiltJoints.createInput(o1, o2, adsk.fusion.JointGeometry.createByNonPlanarFace(face, KP.MiddleKeyPoint))
        inp.setAsRevoluteJointMotion(JD.ZAxisJointDirection)
        for i in range(root.asBuiltJoints.count):
            if root.asBuiltJoints.item(i).name == name: return root.asBuiltJoints.item(i)
        j = root.asBuiltJoints.add(inp); j.name = name; return j
    jsh = revolute(tray, occ('Arm'), fsh, 'Shoulder revolute (arm about the pivot axis y64 z77, x-axis)')
    out.append('shoulder joint motion type %s' % jsh.jointMotion.jointType)
    # sign test: jaw R tip z before / after +20 deg
    jr = abody(occ('Jaw R')); z0 = jr.boundingBox.minPoint.z*10; y0 = jr.boundingBox.maxPoint.y*10
    jm = adsk.fusion.RevoluteJointMotion.cast(jsh.jointMotion); jm.rotationValue = math.radians(20); adsk.doEvents()
    jr = abody(occ('Jaw R')); z1 = jr.boundingBox.minPoint.z*10; y1 = jr.boundingBox.maxPoint.y*10
    sleeve = abody(occ('Shoulder sleeve R')); horn = abody(occ('Shoulder horn'))
    out.append('rotation +20 deg: jaw R z %.1f -> %.1f, y %.1f -> %.1f; sleeve box x %.2f..%.2f (should be unchanged 19.8..28.75); horn x %.2f' % (z0, z1, y0, y1, sleeve.boundingBox.minPoint.x*10, sleeve.boundingBox.maxPoint.x*10, horn.boundingBox.minPoint.x*10))
    nose_down_positive = z1 < z0
    jm.rotationValue = 0.0; adsk.doEvents()
    lim = jm.rotationLimits
    lo, hi = (math.radians(-95), math.radians(50)) if nose_down_positive else (math.radians(-50), math.radians(95))
    lim.isMinimumValueEnabled = True; lim.minimumValue = lo; lim.isMaximumValueEnabled = True; lim.maximumValue = hi
    out.append('shoulder limits set: %s (positive rotationValue = %s)' % ('-95..+50' if nose_down_positive else '-50..+95', 'nose down' if nose_down_positive else 'nose up'))
    # gripper: jaw L group about the wrist horn hub (vertical), jaw R about the idle M3 screw (vertical)
    wh = abody(occ('Wrist horn')); fwl = cyl_face(wh, 'z', 1.0, 3.0, (None, None, None), 99)
    jl = revolute(occ('Arm'), occ('Jaw L'), fwl, 'Wrist revolute (jaw L + wrist horn about the wrist servo axis)') if fwl else None
    out.append('wrist joint: %s' % ('ok r %.2f at (%.1f, %.1f)' % (fwl.geometry.radius*10, fwl.geometry.origin.x*10, fwl.geometry.origin.y*10) if fwl else 'no hub face found'))
    scr = abody(occ('Screw M3x8 (idle jaw pivot)')); fjr = cyl_face(scr, 'z', 1.2, 1.6, (None, None, None), 99)
    jrj = revolute(occ('Arm'), occ('Jaw R'), fjr, 'Idle jaw revolute (jaw R about the M3 idle pivot)') if fjr else None
    out.append('idle jaw joint: %s' % ('ok r %.2f at (%.1f, %.1f)' % (fjr.geometry.radius*10, fjr.geometry.origin.x*10, fjr.geometry.origin.y*10) if fjr else 'no screw face found'))
    for j in (jl, jrj):
        if j:
            m = adsk.fusion.RevoluteJointMotion.cast(j.jointMotion); m.rotationLimits.isMinimumValueEnabled = True; m.rotationLimits.minimumValue = math.radians(-15); m.rotationLimits.isMaximumValueEnabled = True; m.rotationLimits.maximumValue = math.radians(15)
    # wheels about the motor shaft (x-axis at y 0 z 28 approx): smallest x-cylinder in the wheel near the centre
    for side, w, mtr in (('left', occ('Wheel (3):1'), occ('DG01D-E motor with encoder:1')), ('right', occ('Wheel (3):2'), occ('DG01D-E motor with encoder:2'))):
        wb = abody(w); fw = cyl_face(wb, 'x', 0.5, 5.0, (None, 0, 28), 3.0)
        if fw: jw = revolute(mtr, w, fw, 'Wheel revolute %s (about the motor shaft)' % side); out.append('wheel %s joint ok (r %.2f at y %.2f z %.2f)' % (side, fw.geometry.radius*10, fw.geometry.origin.y*10, fw.geometry.origin.z*10))
        else: out.append('wheel %s: no axis face found' % side)
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 build 3: assembly grounded, rigid groups (chassis, arm, gripper, wheels, archive) and as-built revolute joints (shoulder -50..95, wrist, idle jaw, wheels)')
    out.append('joints: %d, asBuilt %d, rigid groups %d; health: %s' % (root.joints.count, root.asBuiltJoints.count, root.rigidGroups.count, [(root.asBuiltJoints.item(i).name[:22], root.asBuiltJoints.item(i).jointMotion.jointType) for i in range(root.asBuiltJoints.count)]))
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
