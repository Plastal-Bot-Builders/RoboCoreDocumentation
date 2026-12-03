import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def abody(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def tr(o):
        m = o.transform; return (round(m.translation.x*10, 2), round(m.translation.y*10, 2), round(m.translation.z*10, 2))
    for i in range(root.rigidGroups.count):
        g = root.rigidGroups.item(i); out.append('RG %d %s: %d occs, e.g. %s' % (i, g.name[:40], g.occurrences.count, [g.occurrences.item(k).name[:18] for k in range(min(6, g.occurrences.count))]))
    for i in range(root.asBuiltJoints.count):
        j = root.asBuiltJoints.item(i); jm = adsk.fusion.RevoluteJointMotion.cast(j.jointMotion)
        out.append('joint %s: occ1 %s occ2 %s, suppressed %s, value %.3f, limits %s..%s' % (j.name[:30], j.occurrenceOne.name[:16], j.occurrenceTwo.name[:16], j.isSuppressed, jm.rotationValue, jm.rotationLimits.minimumValue if jm.rotationLimits.isMinimumValueEnabled else None, jm.rotationLimits.maximumValue if jm.rotationLimits.isMaximumValueEnabled else None))
    # wheel test
    jw = root.asBuiltJoints.item(1); wm = adsk.fusion.RevoluteJointMotion.cast(jw.jointMotion); w = occ('Wheel (3):1')
    t0 = w.transform.copy(); wm.rotationValue = 0.5; adsk.doEvents(); t1 = w.transform
    out.append('wheel test: value read back %.3f; transform changed %s' % (wm.rotationValue, not t1.isEqualTo(t0)))
    wm.rotationValue = 0.0; adsk.doEvents()
    # shoulder test with details
    js = root.asBuiltJoints.item(0); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion); a = occ('Arm')
    ta = a.transform.copy(); jr0 = abody(occ('Jaw R')).boundingBox.minPoint.z*10
    sm.rotationValue = 0.35; adsk.doEvents()
    out.append('shoulder test: value read back %.3f; arm transform changed %s; jaw R zmin %.1f -> %.1f; axe transform %s' % (sm.rotationValue, not a.transform.isEqualTo(ta), jr0, abody(occ('Jaw R')).boundingBox.minPoint.z*10, tr(next(occ('MG90S:1').childOccurrences.item(i) for i in range(occ('MG90S:1').childOccurrences.count) if occ('MG90S:1').childOccurrences.item(i).name.startswith('axe')))))
    try:
        out.append('   joint geometry: axis %s origin %s' % ((round(js.geometry.primaryAxisVector.x, 2), round(js.geometry.primaryAxisVector.y, 2), round(js.geometry.primaryAxisVector.z, 2)), (round(js.geometry.origin.x*10, 1), round(js.geometry.origin.y*10, 1), round(js.geometry.origin.z*10, 1))))
    except Exception as e: out.append('   geometry read: %s' % str(e)[:60])
    sm.rotationValue = 0.0; adsk.doEvents()
    # cylinders of the wrist horn and the M3 idle screw
    for nm in ('Wrist horn', 'Screw M3x8 (idle jaw pivot)', 'Jaw L', 'Jaw R'):
        b = abody(occ(nm)); cs = []
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder): cs.append((round(g.radius*10, 2), (round(g.axis.x, 2), round(g.axis.y, 2), round(g.axis.z, 2)), (round(g.origin.x*10, 1), round(g.origin.y*10, 1), round(g.origin.z*10, 1))))
        out.append('%s cylinders: %s' % (nm, sorted(set(cs))[:12]))
    out.append('modified %s' % doc.isModified)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
