import adsk.core, adsk.fusion, traceback
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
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
    hid = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('MG90S:2') and root.occurrences.item(i).isLightBulbOn]
    for o in hid: o.isLightBulbOn = False
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s4_iso.png', (270, -240, 210), (0, 5, 35)); shot('s4_rear_iso.png', (-250, 270, 200), (0, 5, 35))
    shot('s4_front.png', (0, 420, 60), (0, 0, 45)); shot('s4_rear.png', (0, -420, 60), (0, 0, 45))
    shot('s4_side_R.png', (430, 0, 50), (0, 0, 45)); shot('s4_side_L.png', (-430, 0, 50), (0, 0, 45))
    shot('s4_after_side_R.png', (430, 55, 50), (0, 55, 50)); shot('s4_after_upright_R.png', (160, 20, 80), (26, 55, 50))
    shot('s4_upright_L.png', (-160, 20, 80), (-26, 55, 50)); shot('s4_servo_bridge.png', (120, -40, 130), (0, 58, 68)); shot('s4_servo_bridge_rear.png', (-110, -90, 120), (0, 58, 68))
    shot('s4_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0))
    for (s, v) in saved: s.isVisible = v
    for o in hid: o.isLightBulbOn = True
    out.append('views saved (%d sketches re-shown)' % len(saved))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-500:])
  print('\n'.join(out))
