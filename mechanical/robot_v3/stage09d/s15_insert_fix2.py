import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    ins = occs('Heat-set insert M3')
    out.append('M3 insert instances before: %s' % [box(body(o))[0:2] + box(body(o))[4:6] for o in ins])
    stray = [o for o in ins if 45 < max(abs(box(body(o))[0]), abs(box(body(o))[1])) < 46 and abs(box(body(o))[2] + 20) < 3]
    out.append('stray (at |x| 40.5..45.5): %d' % len(stray))
    def matzz(origin):
        m = adsk.core.Matrix3D.create(); m.setWithCoordinateSystem(P(origin[0]/10, origin[1]/10, origin[2]/10), V(1, 0, 0), V(0, -1, 0), V(0, 0, -1)); return m
    old = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG chassis')), None)
    top = [old.occurrences.item(k) for k in range(old.occurrences.count) if old.occurrences.item(k).assemblyContext is None] if old else []
    if old: old.deleteMe()
    targets = [(44, 67, 14.5), (44, 79, 14.5), (-44, 67, 14.5), (-44, 79, 14.5)]
    # which caster targets are currently empty?
    present = [box(body(o)) for o in ins]
    empty = [t for t in targets if not any(abs((b[0]+b[1])/2 - t[0]) < 1 and abs((b[2]+b[3])/2 - t[1]) < 1 and abs(b[4] - 14.5) < 0.6 for b in present)]
    out.append('empty caster-bridge insert positions: %s' % empty)
    for o, t in zip(stray, empty): o.transform = matzz(t)
    adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    c = adsk.core.ObjectCollection.create()
    for o in top: c.add(o)
    rg = root.rigidGroups.add(c, True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, all chassis hardware, caster balls)'
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09d final v3: motor mounts; all caster-bridge inserts restored')
    ins = occs('Heat-set insert M3'); fb = body(occ('Front caster bridge')); tA = body(occ('Tray'))
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    for o in ins:
        b = body(o); bx = box(b); out.append('   insert at x %.1f..%.1f y %.1f z %.1f..%.1f: bridge d %.2f, tray d %.2f' % (bx[0], bx[1], (bx[2]+bx[3])/2, bx[4], bx[5], dist(b, fb), dist(b, tA)))
    out.append('timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
