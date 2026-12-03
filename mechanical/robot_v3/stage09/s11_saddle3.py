import adsk.core, adsk.fusion, traceback, math, sys
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    FO = adsk.fusion.FeatureOperations; JOIN = FO.JoinFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    bro = occ('Servo bridge'); brc = bro.component
    # remove the saddle features of build 2 (my own, this stage) and their sketches; rescan after each deletion
    removed = 0
    while True:
        hit = None
        for k in range(des.timeline.count - 1, max(des.timeline.count - 15, 0), -1):
            try: e = des.timeline.item(k).entity; nm = e.name
            except Exception: continue
            if nm.startswith('Stage 09 join: servo saddle') or nm.startswith('Stage 09 join: servo saddle'.split(':')[0] + ' join: servo saddle'): hit = e; break
        if hit is None: break
        sk = None
        try: sk = hit.profile.parentSketch
        except Exception:
            try: sk = hit.profile.item(0).parentSketch
            except Exception: pass
        hit.deleteMe(); removed += 1
        if sk:
            try: sk.deleteMe()
            except Exception: pass
    # orphan saddle sketches
    for q in range(brc.sketches.count - 1, -1, -1):
        skq = brc.sketches.item(q)
        if 'servo saddle' in skq.name:
            try: skq.deleteMe()
            except Exception: pass
    out.append('last items: ' + ', '.join(des.timeline.item(k).entity.name[:28] for k in range(des.timeline.count - 6, des.timeline.count)))
    out.append('removed %d saddle features; timeline %d' % (removed, des.timeline.count))
    brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume); out.append('bridge volume after removal %.3f' % brn.volume)
    # rebuild: measured case rim bottom z 70.9 (label to 70.8), rear face y 47.25, end face x -18.3, cross bar top z 62.95
    pad_top = 70.6; x0, x1, y0, y1 = -18.0, -2.0, 46.0, 54.0; lip_y0, lip_y1, lip_top = 45.55, 47.05, 74.1; stop_x0, stop_x1 = -20.0, -18.5
    L.box(brc, x0, y0, 62.85, x1, y1, pad_top, JOIN, [brn], 'Stage 09 join: servo saddle pad on the cross bar (0.3 under the MG90S case rim, 0.2 under its label)')
    brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume)
    L.box(brc, x0, lip_y0, pad_top - 0.1, x1, lip_y1, lip_top, JOIN, [brn], 'Stage 09 join: servo saddle rear lip (0.2 behind the case rear face)')
    brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume)
    L.box(brc, stop_x0, lip_y0, 62.85, stop_x1, y1, lip_top, JOIN, [brn], 'Stage 09 join: servo saddle end stop (0.2 outside the case end face)')
    brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume)
    out.append('bridge bodies %d, volume %.3f cm3' % (brc.bRepBodies.count, brn.volume))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 build 2: servo saddle (pad + rear lip + end stop) appended to the servo bridge, 0.2-0.3 clearance')
    brA = brn.createForAssemblyContext(bro)
    sv = occ('MG90S:1'); parts = []
    def walk(oc):
        for q in range(oc.component.bRepBodies.count): parts.append((oc.name, oc.component.bRepBodies.item(q).createForAssemblyContext(oc)))
        for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
    walk(sv)
    def dist(a, b):
        r = mm.measureMinimumDistance(a, b); return r.value*10, (round(r.positionOne.x*10, 1), round(r.positionOne.y*10, 1), round(r.positionOne.z*10, 1))
    for nm, b in parts:
        if b.volume > 0.0005: out.append('   bridge <-> servo %s: %.3f at %s' % (nm[:12], *dist(brA, b)))
    case = next(b for nm, b in parts if nm.startswith('base'))
    tmp = adsk.fusion.TemporaryBRepManager.get()
    for dz in (3.0, 8.0, 15.0):
        cp = tmp.copy(case); m = adsk.core.Matrix3D.create(); m.translation = adsk.core.Vector3D.create(0, 0, dz/10); tmp.transform(cp, m)
        out.append('   case lifted %+.0f mm: to bridge %.2f, to tray %.2f' % (dz, mm.measureMinimumDistance(cp, brA).value*10, mm.measureMinimumDistance(cp, max((occ('Tray').component.bRepBodies.item(q).createForAssemblyContext(occ('Tray')) for q in range(occ('Tray').component.bRepBodies.count)), key=lambda b: b.volume)).value*10))
    coll = adsk.core.ObjectCollection.create(); coll.add(brA); coll.add(case)
    res = des.analyzeInterference(des.createInterferenceInput(coll)); out.append('bridge/case interference: %.3f mm3' % (sum(res.item(k).interferenceBody.volume for k in range(res.count))*1000 if res else 0))
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
