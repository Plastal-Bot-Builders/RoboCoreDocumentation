import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    JD = adsk.fusion.JointDirections; KP = adsk.fusion.JointKeyPointTypes
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def abody(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def coll(*occs):
        c = adsk.core.ObjectCollection.create()
        for o in occs:
            if o is not None: c.add(o)
        return c
    # 1. drop the groups that split the servo shafts from their cases (skip when already regrouped)
    names = [root.rigidGroups.item(i).name for i in range(root.rigidGroups.count)]
    regroup = not any(n.startswith('RG chassis') and 'shaft body' in n for n in names)
    for i in (range(root.rigidGroups.count - 1, -1, -1) if regroup else []):
        g = root.rigidGroups.item(i)
        if g.name.startswith('RG chassis') or g.name.startswith('RG arm') or g.name.startswith('RG gripper'): g.deleteMe()
    out.append('rigid groups after cleanup: %d' % root.rigidGroups.count)
    tray = occ('Tray')
    chassis_names = ['Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_LineSensor', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'Caster REF front', 'Caster REF rear', 'Shoulder pivot pin', 'Upper bridge', 'RoboCore_V2:1', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'Screws M2x8 (shoulder servo tabs)', 'REF fasteners (placeholders', 'MG90S:1']
    if regroup:
      rg = root.rigidGroups.add(coll(tray, *[occ(n) for n in chassis_names]), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo incl. its shaft body)'
      arm_names = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'REF fastener M2x20', 'MG90S:2']
      rga = root.rigidGroups.add(coll(*[occ(n) for n in arm_names]), True); rga.name = 'RG arm (boom, horn, sleeve, screw placeholder, wrist servo incl. its shaft body; rotates about the shoulder)'
      rgg = root.rigidGroups.add(coll(occ('Jaw L'), occ('Wrist horn'), occ('Screws M2x4 (gripper horn)')), True); rgg.name = 'RG gripper driven (jaw L + wrist horn + its screws)'
    out.append('rigid groups: %d' % root.rigidGroups.count)
    # 2. shoulder test
    js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder'))
    sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
    sm.rotationLimits.isMinimumValueEnabled = False; sm.rotationLimits.isMaximumValueEnabled = False
    jr0 = abody(occ('Jaw R')).boundingBox; sm.rotationValue = math.radians(20); adsk.doEvents()
    jr1 = abody(occ('Jaw R')).boundingBox; sl = abody(occ('Shoulder sleeve R')).boundingBox; sv = next(occ('MG90S:1').childOccurrences.item(i) for i in range(occ('MG90S:1').childOccurrences.count) if occ('MG90S:1').childOccurrences.item(i).name.startswith('base')); sv = sv.component.bRepBodies.item(0).createForAssemblyContext(sv).boundingBox
    out.append('shoulder +20 deg: value %.3f; jaw R z %.1f -> %.1f, y %.1f -> %.1f; sleeve x %.2f..%.2f; servo case z %.1f..%.1f (must stay 70.9..83.1)' % (sm.rotationValue, jr0.minPoint.z*10, jr1.minPoint.z*10, jr0.maxPoint.y*10, jr1.maxPoint.y*10, sl.minPoint.x*10, sl.maxPoint.x*10, sv.minPoint.z*10, sv.maxPoint.z*10))
    moved = abs(jr1.minPoint.z - jr0.minPoint.z) > 0.01
    nose_up_positive = jr1.minPoint.z > jr0.minPoint.z
    sm.rotationValue = 0.0; adsk.doEvents()
    if moved:
        lo, hi = (math.radians(-50), math.radians(95)) if nose_up_positive else (math.radians(-95), math.radians(50))
        sm.rotationLimits.isMinimumValueEnabled = True; sm.rotationLimits.minimumValue = lo; sm.rotationLimits.isMaximumValueEnabled = True; sm.rotationLimits.maximumValue = hi
        out.append('shoulder moves; positive rotationValue = %s; limits %s' % ('nose up (gripper rises)' if nose_up_positive else 'nose down', '-50..+95' if nose_up_positive else '-95..+50 (i.e. 50 up / 95 ... check)'))
    else: out.append('SHOULDER STILL LOCKED')
    # 3. jaw joints on the jaws' own coaxial faces
    def face_by(body, r, origin, tol=0.6):
        for f in body.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(g.radius*10 - r) < 0.05 and abs(g.origin.x*10 - origin[0]) < tol and abs(g.origin.y*10 - origin[1]) < tol and abs(g.origin.z*10 - origin[2]) < tol: return f
        return None
    def revolute(o1, o2, face, name):
        for i in range(root.asBuiltJoints.count):
            if root.asBuiltJoints.item(i).name == name: return root.asBuiltJoints.item(i)
        inp = root.asBuiltJoints.createInput(o1, o2, adsk.fusion.JointGeometry.createByNonPlanarFace(face, KP.MiddleKeyPoint))
        inp.setAsRevoluteJointMotion(JD.ZAxisJointDirection); j = root.asBuiltJoints.add(inp); j.name = name; return j
    fL = face_by(abody(occ('Jaw L')), 3.7, (-9.0, 142.3, 86.9)); fR = face_by(abody(occ('Jaw R')), 1.65, (9.0, 142.3, 86.9))
    out.append('jaw faces: L %s, R %s' % (fL is not None, fR is not None))
    jl = revolute(occ('Arm'), occ('Jaw L'), fL, 'Wrist revolute (jaw L + wrist horn about the wrist servo axis)') if fL else None
    jrj = revolute(occ('Arm'), occ('Jaw R'), fR, 'Idle jaw revolute (jaw R about the M3 idle pivot)') if fR else None
    for j, nm in ((jl, 'jaw L'), (jrj, 'jaw R')):
        if not j: continue
        m = adsk.fusion.RevoluteJointMotion.cast(j.jointMotion); b0 = abody(occ(nm.replace('jaw ', 'Jaw '))).boundingBox
        m.rotationValue = math.radians(10); adsk.doEvents(); b1 = abody(occ(nm.replace('jaw ', 'Jaw '))).boundingBox
        out.append('%s +10 deg: x %.1f..%.1f -> %.1f..%.1f (tip y %.1f -> %.1f)' % (nm, b0.minPoint.x*10, b0.maxPoint.x*10, b1.minPoint.x*10, b1.maxPoint.x*10, b0.maxPoint.y*10, b1.maxPoint.y*10))
        m.rotationValue = 0.0; adsk.doEvents()
        m.rotationLimits.isMinimumValueEnabled = True; m.rotationLimits.minimumValue = math.radians(-15); m.rotationLimits.isMaximumValueEnabled = True; m.rotationLimits.maximumValue = math.radians(15)
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 build 3: grounded tray, rigid groups (chassis, arm, gripper, wheels, archive), as-built revolute joints (shoulder -50..+95, wrist, idle jaw, wheels)')
    out.append('joints asBuilt %d, rigid groups %d: %s' % (root.asBuiltJoints.count, root.rigidGroups.count, [root.asBuiltJoints.item(i).name[:26] for i in range(root.asBuiltJoints.count)]))
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
