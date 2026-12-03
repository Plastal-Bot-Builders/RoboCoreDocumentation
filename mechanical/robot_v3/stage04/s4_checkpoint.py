import adsk.core, adsk.fusion, traceback
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    # exact plate faces (0.05 mm) at (y 50, z 45) and (y 64, z 82)
    for (y, z) in ((50, 45), (64, 82), (-1, 0)):
        if y < 0: break
        xin = next((23.0 + k*0.05 for k in range(0, 40) if inside(tb, 23.0 + k*0.05, y, z)), None)
        xout = next((28.0 - k*0.05 for k in range(0, 40) if inside(tb, 28.0 - k*0.05, y, z)), None)
        out.append('plate R faces at (y %d, z %d): inner %.2f outer %.2f' % (y, z, xin, xout))
    # servo occurrence transform (to verify it is untouched later)
    sv = occs('MG90S:1')[0]; m = sv.transform2.asArray()
    out.append('MG90S:1 transform: %s' % [round(v, 4) for v in m])
    out.append('timeline %d tray %.3f' % (des.timeline.count, tray.component.bRepBodies.item(0).volume))
    has = any(tray.component.features.extrudeFeatures.item(i).name.startswith('Stage 04') for i in range(tray.component.features.extrudeFeatures.count))
    vp = app.activeViewport
    hid = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('MG90S:2') and root.occurrences.item(i).isLightBulbOn]
    for o in hid: o.isLightBulbOn = False
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s4_before_side_R.png', (430, 55, 50), (0, 55, 50)); shot('s4_before_upright_R.png', (160, 20, 80), (26, 55, 50)); shot('s4_before_front.png', (0, 420, 60), (0, 0, 45))
    for o in hid: o.isLightBulbOn = True
    if not has:
        try: doc.save('Stage 04 checkpoint: before the upright servo-support redesign'); out.append('checkpoint saved, modified %s' % doc.isModified)
        except Exception as e: out.append('save: %s' % str(e)[:80])
    else: out.append('Stage 04 features already present, no checkpoint')
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-500:])
  print('\n'.join(out))
