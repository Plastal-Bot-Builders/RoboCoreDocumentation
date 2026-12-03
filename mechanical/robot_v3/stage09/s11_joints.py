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
    # 0. move the M2x20 placeholder into its own component (it belongs to the arm group)
    fo = occ('REF fasteners (placeholders'); fc = fo.component
    m20 = next((fc.bRepBodies.item(q) for q in range(fc.bRepBodies.count) if 'M2x20' in fc.bRepBodies.item(q).name), None)
    if m20:
        no = L.new_component('REF fastener M2x20 placeholder (arm group, NOT inserted hardware)')
        try: m20.moveToComponent(no); out.append('M2x20 placeholder moved to its own component')
        except Exception as e: out.append('moveToComponent failed: %s' % str(e)[:80]); no = None
    m20o = occ('REF fastener M2x20') if m20 else None
    # 1. ground the tray
    tray = occ('Tray'); tray.isGrounded = True; out.append('Tray grounded: %s' % tray.isGrounded)
    # 2. rigid groups
    sv1 = occ('MG90S:1'); sv2 = occ('MG90S:2')
    sv1_parts = [sv1.childOccurrences.item(i) for i in range(sv1.childOccurrences.count)]
    sv2_parts = [sv2.childOccurrences.item(i) for i in range(sv2.childOccurrences.count)]
    axe1 = child(sv1, 'axe'); axe2 = child(sv2, 'axe')
    chassis_names = ['Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_LineSensor', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'Caster REF front', 'Caster REF rear', 'Shoulder pivot pin', 'Upper bridge', 'RoboCore_V2:1', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'Screws M2x8 (shoulder servo tabs)', 'REF fasteners (placeholders']
    chassis = [tray] + [occ(n) for n in chassis_names]
    split_shaft = True
    try:
        rg = root.rigidGroups.add(coll(*chassis, *[p for p in sv1_parts if p is not axe1]), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo case)'
        out.append('rigid group chassis: %d occurrences (servo case parts nested)' % rg.occurrences.count)
    except Exception as e:
        split_shaft = False; out.append('nested servo parts rejected (%s) -> whole MG90S:1 in the chassis group' % str(e)[:60])
        rg = root.rigidGroups.add(coll(*chassis, sv1), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo)'
    arm_names = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)']
    arm = [occ(n) for n in arm_names] + ([m20o] if m20o else [])
    try:
        if split_shaft:
            rga = root.rigidGroups.add(coll(*arm, axe1, *[p for p in sv2_parts if p is not axe2]), True); out.append('rigid group arm: shoulder shaft and wrist servo case included')
        else:
            rga = root.rigidGroups.add(coll(*arm, sv2), True)
    except Exception as e:
        out.append('arm group with nested parts failed (%s) -> plain' % str(e)[:60]); split_shaft = False
        rga = root.rigidGroups.add(coll(*arm, sv2), True)
    rga.name = 'RG arm (boom, horn, sleeve, wrist servo; rotates about the shoulder)'
    grip = [occ('Jaw L'), occ('Wrist horn'), occ('Screws M2x4 (gripper horn)')]
    try:
        rgg = root.rigidGroups.add(coll(*grip, axe2) if split_shaft else coll(*grip), True)
    except Exception as e:
        out.append('gripper group with shaft failed (%s)' % str(e)[:60]); rgg = root.rigidGroups.add(coll(*grip), True)
    rgg.name = 'RG gripper driven (jaw L + wrist horn)'
    rgw1 = root.rigidGroups.add(coll(occ('Wheel (3):1'), occ('Tyre (2):1')), True); rgw1.name = 'RG wheel left'
    rgw2 = root.rigidGroups.add(coll(occ('Wheel (3):2'), occ('Tyre (2):2')), True); rgw2.name = 'RG wheel right'
    arch_names = ['Truss R', 'Truss L', 'Motor plate R', 'Motor plate L', 'Backplate', 'Bezel', 'Caster cup (1):2', 'Caster cup (1):3', 'Peg (1):2', 'Peg (1):3', 'Pin (1):2', 'Crossbar (1)', 'Shoulder peg', 'Servo seat', 'Screw M2x8 (shoulder horn centre)']
    arch = [occ(n) for n in arch_names if occ(n)]
    for o in arch: o.isGrounded = True
    rgx = root.rigidGroups.add(coll(*arch), True); rgx.name = 'RG archive (obsolete or empty components, hidden, grounded, not in the build)'
    out.append('rigid groups: %d' % root.rigidGroups.count)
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
        inp = root.asBuiltJoints.createInput(o1, o2, adsk.fusion.JointGeometry.createByNonPlanarFace(face, KP.CenterKeyPoint))
        inp.setAsRevoluteJointMotion(JD.ZJointDirection)
        j = root.asBuiltJoints.add(inp); j.name = name; return j
    jsh = revolute(tray, occ('Arm'), fsh, 'Shoulder revolute (arm about the pivot axis y64 z77, x-axis)')
    out.append('shoulder joint health %s, motion type %s' % (jsh.healthState, jsh.jointMotion.jointType))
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
    out.append('joints: %d, asBuilt %d, rigid groups %d; health: %s' % (root.joints.count, root.asBuiltJoints.count, root.rigidGroups.count, [(root.asBuiltJoints.item(i).name[:22], root.asBuiltJoints.item(i).healthState) for i in range(root.asBuiltJoints.count)]))
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
