import adsk.core, adsk.fusion, traceback, math, sys, os
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    FO = adsk.fusion.FeatureOperations; CUT = FO.CutFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    bro = occ('Servo bridge'); bc = bro.component; t = bro.transform.translation; out.append('bridge occurrence translation (%.2f, %.2f, %.2f)' % (t.x*10, t.y*10, t.z*10))
    bn = max((bc.bRepBodies.item(k) for k in range(bc.bRepBodies.count)), key=lambda b: b.volume); bA = bn.createForAssemblyContext(bro)
    sv = occ('MG90S:1'); case = None
    for q in range(sv.childOccurrences.count):
        ch = sv.childOccurrences.item(q)
        if ch.name.startswith('base'): case = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
    def interf():
        c = adsk.core.ObjectCollection.create(); c.add(bA); c.add(case); r = des.analyzeInterference(des.createInterferenceInput(c))
        return [(r.item(k).interferenceBody.volume*1000, box(r.item(k).interferenceBody)) for k in range(r.count)] if r else []
    before = interf(); out.append('overlaps before: %s' % [(round(v, 3), tuple(round(x, 2) for x in bx)) for v, bx in before])
    v0 = bn.volume
    for i, (v, bx) in enumerate(before):
        x0, x1, y0, y1, z0, z1 = bx; e = 0.2
        # relief box = overlap box grown by 0.2 mm, in the bridge component's coordinates (compensate its translation)
        L.box(bc, x0 - e - t.x*10, y0 - e - t.y*10, z0 - e - t.z*10, x1 + e - t.x*10, y1 + e - t.y*10, z1 + e - t.z*10, CUT, [bn], 'Stage 09b cut: 0.2 mm relief at the servo pocket overlap %d' % (i + 1))
        bn = max((bc.bRepBodies.item(k) for k in range(bc.bRepBodies.count)), key=lambda b: b.volume)
    bA = bn.createForAssemblyContext(bro); after = interf()
    out.append('bridge %.3f -> %.3f cm3; overlaps after: %s' % (v0, bn.volume, [(round(v, 3)) for v, _ in after]))
    r = mm.measureMinimumDistance(bA, case); out.append('bridge <-> servo case now %.3f at (%.1f, %.1f, %.1f) (0.08 = the flange on the plate, by design)' % (r.value*10, r.positionOne.x*10, r.positionOne.y*10, r.positionOne.z*10))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b: 0.2 mm relief at the servo pocket overlap (Fred-approved)')
    em = des.exportManager; path = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export/ready/Servo_bridge.stl'
    opts = em.createSTLExportOptions(bc, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts)
    out.append('bridge STL re-exported; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
