import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def abody(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def coll(*occs):
        c = adsk.core.ObjectCollection.create()
        for o in occs:
            if o is not None: c.add(o)
        return c
    js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder'))
    sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
    def test(label):
        sm.rotationLimits.isMinimumValueEnabled = False; sm.rotationLimits.isMaximumValueEnabled = False
        z0 = abody(occ('Arm')).boundingBox.maxPoint.y*10; sm.rotationValue = math.radians(20); adsk.doEvents()
        z1 = abody(occ('Arm')).boundingBox.maxPoint.y*10; zj = abody(occ('Jaw R')).boundingBox.minPoint.z*10
        sm.rotationValue = 0.0; adsk.doEvents()
        out.append('%s: arm ymax %.1f -> %.1f (jaw R zmin at 20 deg %.1f)' % (label, z0, z1, zj)); return abs(z1 - z0) > 0.01
    test('as grouped now')
    # recreate chassis / arm groups with top-level occurrences only (children follow their parents)
    for i in range(root.rigidGroups.count - 1, -1, -1):
        g = root.rigidGroups.item(i)
        if g.name.startswith('RG chassis') or g.name.startswith('RG arm'): g.deleteMe()
    ok_alone = test('arm ungrouped (arm alone on the joint)')
    tray = occ('Tray')
    arm_names = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'REF fastener M2x20', 'MG90S:2']
    rga = root.rigidGroups.add(coll(*[occ(n) for n in arm_names]), False); rga.name = 'RG arm (boom, horn, sleeve, screw placeholder, wrist servo; rotates about the shoulder)'
    ok_arm = test('arm group (top-level members only)')
    chassis_names = ['Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_LineSensor', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'Caster REF front', 'Caster REF rear', 'Shoulder pivot pin', 'Upper bridge', 'RoboCore_V2:1', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'Screws M2x8 (shoulder servo tabs)', 'REF fasteners (placeholders', 'MG90S:1']
    rg = root.rigidGroups.add(coll(tray, *[occ(n) for n in chassis_names]), False); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo)'
    ok_all = test('arm group + chassis group (top-level members only)')
    if ok_all:
        sm.rotationValue = math.radians(20); adsk.doEvents(); up = abody(occ('Jaw R')).boundingBox.minPoint.z*10 > 81.3; sm.rotationValue = 0.0; adsk.doEvents()
        lo, hi = (math.radians(-50), math.radians(95)) if up else (math.radians(-95), math.radians(50))
        sm.rotationLimits.isMinimumValueEnabled = True; sm.rotationLimits.minimumValue = lo; sm.rotationLimits.isMaximumValueEnabled = True; sm.rotationLimits.maximumValue = hi
        out.append('positive rotationValue = %s; limits set %s' % ('nose up' if up else 'nose down', '-50..+95' if up else '-95..+50'))
        if des.snapshots.hasPendingSnapshot: des.snapshots.add()
        doc.save('Stage 09 build 3: grounded tray, rigid groups (top-level members), as-built revolute joints (shoulder -50..+95, wrist, idle jaw, wheels)')
        out.append('saved; timeline %d' % des.timeline.count)
    else:
        out.append('NOT saved: shoulder still locked with groups; alone %s' % ok_alone)
    out.append('rigid groups %d, asBuilt %d, modified %s' % (root.rigidGroups.count, root.asBuiltJoints.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
