import adsk.core, adsk.fusion, traceback
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    hid = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('MG90S:2') and root.occurrences.item(i).isLightBulbOn]
    for o in hid: o.isLightBulbOn = False
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s3_under.png', (30, -20, -520), (0, 0, 10), (0, 1, 0)); shot('s3_under_iso.png', (230, -260, -230), (0, -5, 10))
    for o in hid: o.isLightBulbOn = True
    out.append('under views re-shot; doc modified %s (view changes only)' % doc.isModified)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-400:])
  print('\n'.join(out))
