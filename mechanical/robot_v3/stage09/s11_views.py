import adsk.core, adsk.fusion, traceback, math
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument
  des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
  js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
  saved_sk, saved_pl = [], []
  try:
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    # merge the unnamed placeholder head bodies into their named shanks (join across a coincident face left them separate)
    fo = occ('REF fasteners (placeholders'); fc = fo.component
    named = [fc.bRepBodies.item(q) for q in range(fc.bRepBodies.count) if fc.bRepBodies.item(q).name.startswith('REF')]
    loose = [fc.bRepBodies.item(q) for q in range(fc.bRepBodies.count) if not fc.bRepBodies.item(q).name.startswith('REF')]
    merged = 0
    def ctr(b):
        bb = b.boundingBox; return ((bb.minPoint.y + bb.maxPoint.y)/2, (bb.minPoint.z + bb.maxPoint.z)/2, (bb.minPoint.x + bb.maxPoint.x)/2)
    for q in range(len(loose)):
        loose = [fc.bRepBodies.item(k) for k in range(fc.bRepBodies.count) if not fc.bRepBodies.item(k).name.startswith('REF')]
        if not loose: break
        lb = loose[0]; c = ctr(lb)
        named = [fc.bRepBodies.item(k) for k in range(fc.bRepBodies.count) if fc.bRepBodies.item(k).name.startswith('REF')]
        tgt = min(named, key=lambda nb: (ctr(nb)[0] - c[0])**2 + (ctr(nb)[1] - c[1])**2 + 0.01*(ctr(nb)[2] - c[2])**2)
        tools = adsk.core.ObjectCollection.create(); tools.add(lb)
        ci = fc.features.combineFeatures.createInput(tgt, tools); ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation; ci.isKeepToolBodies = False
        try: fc.features.combineFeatures.add(ci); merged += 1
        except Exception as e: out.append('combine failed: %s' % str(e)[:60]); break
    out.append('placeholder bodies merged: %d; now %d bodies: %s' % (merged, fc.bRepBodies.count, [fc.bRepBodies.item(q).name[:30] for q in range(fc.bRepBodies.count)]))
    # final visibility: upper bridge and PCB shown (brief 7/9); sketches and planes hidden for the views only
    for n in ('Upper bridge', 'RoboCore_V2:1'):
        o = occ(n); o.isLightBulbOn = True
    def walk(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved_sk.append(s); s.isVisible = False
        for i in range(comp.constructionPlanes.count):
            p = comp.constructionPlanes.item(i)
            if p.isLightBulbOn: saved_pl.append(p); p.isLightBulbOn = False
        for i in range(comp.occurrences.count):
            try: walk(comp.occurrences.item(i).component, seen)
            except Exception: pass
    walk(root, set()); out.append('hidden for views: %d sketches, %d planes' % (len(saved_sk), len(saved_pl)))
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    lim_hi = math.degrees(sm.rotationLimits.maximumValue)
    sm.rotationValue = 0.0; adsk.doEvents()
    shot('s11_iso.png', (340, -240, 250), (0, 50, 60)); shot('s11_rear_iso.png', (-300, 300, 240), (0, 40, 60)); shot('s11_front.png', (0, 520, 90), (0, 40, 60))
    shot('s11_pivot_L.png', (-150, 10, 120), (-23, 63, 76)); shot('s11_pivot_L_axis.png', (-260, 64, 77), (-23, 64, 77)); shot('s11_bearing_R.png', (150, 10, 120), (24, 63, 76)); shot('s11_bearing_R_axis.png', (260, 64, 77), (24, 64, 77)); shot('s11_bearing_R_front.png', (120, 180, 110), (24, 64, 76))
    shot('s11_front_axis.png', (0, 330, 77), (0, 64, 77), persp=0.25)
    shot('s11_saddle.png', (-170, -40, 40), (-10, 55, 68)); shot('s11_saddle_below.png', (-120, 20, 20), (-10, 55, 68)); shot('s11_saddle_rear.png', (-60, -120, 100), (-8, 52, 68))
    shot('s11_upright_conn_R.png', (120, -60, 60), (30, 42, 35)); shot('s11_upright_conn_inside.png', (0, -110, 90), (0, 45, 45)); shot('s11_bridge_pads.png', (-150, -40, 90), (-24, 50, 60))
    shot('s11_top.png', (0, 60, 500), (0, 50, 40), (0, 1, 0))
    for aj, tag in ((lim_hi, 'floor'), (-45.0, 'up45'), (-95.0, 'up95'), (25.0, 'down25')):
        sm.rotationValue = math.radians(aj); adsk.doEvents()
        shot('s11_pose_%s_side.png' % tag, (500, 60, 70), (0, 70, 60)); shot('s11_pose_%s_iso.png' % tag, (340, -240, 250), (0, 60, 60))
    sm.rotationValue = 0.0; adsk.doEvents()
    jl = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Wrist')); jr = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Idle'))
    ml = adsk.fusion.RevoluteJointMotion.cast(jl.jointMotion); mr = adsk.fusion.RevoluteJointMotion.cast(jr.jointMotion)
    ml.rotationValue = math.radians(15); mr.rotationValue = math.radians(-15); adsk.doEvents(); shot('s11_gripper_open.png', (60, 230, 200), (0, 150, 88))
    ml.rotationValue = 0.0; mr.rotationValue = 0.0; adsk.doEvents()
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 final: functional shoulder (right sleeve bearing, servo saddle, joints with limits), upper bridge and PCB shown')
    out.append('views saved; final revision saved; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  try:
    sm.rotationValue = 0.0
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
