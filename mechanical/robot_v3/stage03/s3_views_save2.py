import adsk.core, adsk.fusion, traceback, time
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  app = adsk.core.Application.get()
  doc = None
  try:
    doc = app.activeDocument; out.append('activeDocument: %s, modified %s' % (doc.name, doc.isModified))
  except Exception as e: out.append('activeDocument failed: %s' % str(e)[:80])
  if doc is None or not doc.name.startswith('RoboCore V3 Robot'):
    try:
      doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot')); doc.activate(); out.append('found via documents')
    except Exception as e: out.append('documents failed: %s' % str(e)[:80]); print('\n'.join(out)); return
  try:
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out.append('timeline %d, occurrences %d' % (des.timeline.count, root.occurrences.count))
    P = adsk.core.Point3D.create
    saved = []
    def walk(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append((s, True)); s.isVisible = False
        for i in range(comp.occurrences.count): walk(comp.occurrences.item(i).component, seen)
    walk(root, set())
    hid = []
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if o.name.startswith('MG90S:2') and o.isLightBulbOn: o.isLightBulbOn = False; hid.append(o)
    out.append('hidden for the views: %d sketches, %d floating servo' % (len(saved), len(hid)))
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    gp = next((root.constructionPlanes.item(i) for i in range(root.constructionPlanes.count) if root.constructionPlanes.item(i).name.startswith('Ground reference')), None)
    shot('s3_iso.png', (270, -240, 210), (0, 0, 30)); shot('s3_rear_iso.png', (-250, 270, 200), (0, 0, 30))
    shot('s3_under.png', (60, -40, -330), (0, 0, 10), (0, 1, 0)); shot('s3_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0))
    if gp: gp.isLightBulbOn = True
    shot('s3_side_ground.png', (430, 0, 40), (0, 0, 30)); shot('s3_front_low.png', (0, 420, 25), (0, 0, 25))
    if gp: gp.isLightBulbOn = False
    shot('s3_front_mount.png', (110, 160, 90), (0, 73, 18)); shot('s3_front_mount_under.png', (80, 140, -70), (0, 73, 12), (0, 0, 1))
    shot('s3_rear_mount.png', (-110, -170, 90), (0, -80, 18)); shot('s3_rear_mount_under.png', (90, -170, -70), (0, -80, 10), (0, 0, 1))
    for (s, v) in saved: s.isVisible = v
    for o in hid: o.isLightBulbOn = True
    out.append('views re-rendered, visibility restored')
  except Exception: out.append('views FAILED:\n' + traceback.format_exc()[-500:])
  for attempt in range(2):
    try:
      doc.save('Stage 03 final: supporting wheels validated (front bridge + rear saddle, provisional N20-type casters, tray holes + rear notch)')
      out.append('saved on attempt %d; modified now %s' % (attempt + 1, doc.isModified)); break
    except Exception as e:
      out.append('save attempt %d: %s' % (attempt + 1, str(e)[:90])); time.sleep(10)
  try: out.append('API version now %s' % doc.dataFile.versionNumber)
  except Exception as e: out.append('dataFile still unavailable: %s' % str(e)[:60])
  print('\n'.join(out))
