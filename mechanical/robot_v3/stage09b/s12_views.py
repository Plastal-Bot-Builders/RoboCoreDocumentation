import adsk.core, adsk.fusion, traceback, math, os
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export'
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument
  des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
  js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
  saved_sk, saved_pl = [], []
  try:
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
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
    walk(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    sm.rotationValue = 0.0; adsk.doEvents()
    shot('s12_iso.png', (340, -240, 250), (0, 50, 60)); shot('s12_bearing_R.png', (150, 10, 120), (24, 63, 76)); shot('s12_bearing_R_axis.png', (200, 64, 77), (24, 64, 77), persp=0.3)
    shot('s12_pivot_L.png', (-150, 10, 120), (-23, 63, 76)); shot('s12_pivot_L_axis.png', (-200, 64, 77), (-23, 64, 77), persp=0.3)
    shot('s12_pads_R.png', (120, -40, 70), (28, 50, 58)); shot('s12_tabs.png', (-120, 20, 95), (-2, 58, 76)); shot('s12_bridge_inside.png', (-60, -120, 110), (0, 55, 62))
    shot('s12_motor_plug_R.png', (-40, -160, 90), (32, -57, 28)); shot('s12_motor_plug_R_top.png', (30, -57, 140), (32, -57, 28), (0, 1, 0)); shot('s12_front_axis.png', (0, 330, 77), (0, 64, 77), persp=0.25)
    shot('s12_housing_front.png', (0, 300, 80), (0, 70, 40)); shot('s12_side_R.png', (500, 60, 70), (0, 60, 60))
    lim_hi = math.degrees(sm.rotationLimits.maximumValue)
    for aj, tag in ((lim_hi, 'floor'), (-95.0, 'up95')):
        sm.rotationValue = math.radians(aj); adsk.doEvents(); shot('s12_pose_%s_iso.png' % tag, (340, -240, 250), (0, 60, 60))
    sm.rotationValue = 0.0; adsk.doEvents()
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b final: shoulder on MR85ZZ bearings, heat-set inserts and ISO screws modelled, motor encoder plug clearance in the cradle')
    em = des.exportManager
    for name, sub, fn in (('Tray', 'ready', 'RoboCore_V2_Tray.stl'), ('Servo bridge', 'ready', 'Servo_bridge.stl'), ('Shoulder sleeve R', 'ready', 'Shoulder_sleeve_R_printed.stl'), ('Arm', 'ready', 'Arm_V3copy_relief.stl'), ('Battery cradle', 'provisional', 'Battery_cradle.stl'), ('Ultrasonic housing', 'ready', 'Ultrasonic_housing.stl')):
        o = occ(name); path = os.path.join(R, sub, fn)
        try:
            opts = em.createSTLExportOptions(o.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts); out.append('exported %s (%.0f kB)' % (fn, os.path.getsize(path)/1024))
        except Exception as e: out.append('export %s failed: %s' % (fn, str(e)[:60]))
    out.append('views + final save done; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  try:
    sm.rotationValue = 0.0
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
