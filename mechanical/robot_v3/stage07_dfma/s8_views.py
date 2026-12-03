import adsk.core, adsk.fusion, traceback
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count): walk2(comp.occurrences.item(i).component, seen)
    walk2(root, set())
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = V(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    # finding close-ups
    shot('s8_find_ear.png', (90, 150, 80), (26, 76, 49)); shot('s8_find_saddle.png', (60, -150, 60), (17, -79, 17)); shot('s8_find_tabgap.png', (120, -100, 75), (31, -27, 48)); shot('s8_find_keeper.png', (-60, -30, 70), (21, 71, 24))
    # exploded assembly: translate groups, shoot, restore
    groups = [(('Wheel (3):1', 'Tyre (2):1'), (-45, 0, 0)), (('Wheel (3):2', 'Tyre (2):2'), (45, 0, 0)), (('DG01D-E motor with encoder:1',), (-25, 0, 20)), (('DG01D-E motor with encoder:2',), (25, 0, 20)),
              (('Battery cells',), (0, 0, 40)), (('Battery cradle',), (0, 0, 22)), (('Upper bridge',), (0, 0, 60)), (('RoboCore_V2',), (0, 0, 80)), (('Servo bridge', 'MG90S:1', 'Screws M2x8 (shoulder servo tabs)'), (0, 0, 45)),
              (('Ultrasonic housing', 'HCSR04'), (0, 40, 10)), (('Front caster bridge', 'Caster REF front'), (0, 20, -35)), (('Rear caster saddle', 'Caster REF rear'), (0, -25, -35)), (('RoboCore_LineSensor',), (0, 0, -30)),
              (('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2', 'Screws M2x4', 'Screws M2x5', 'Screw M2x8 (shoulder horn', 'Screws M2x8 (wrist', 'Screw M3x8', 'Shoulder pivot pin'), (0, 30, 60)), (('BatteryHolder3S',), (0, 0, 40))]
    moved = []
    for names, (dx, dy, dz) in groups:
        for nm in names:
            for o in occs(nm):
                t0 = o.transform2.copy(); t1 = t0.copy(); tr = t1.translation; tr.x += dx/10; tr.y += dy/10; tr.z += dz/10; t1.translation = tr; o.transform2 = t1; moved.append((o, t0))
    shot('s8_exploded_iso.png', (420, -380, 330), (0, 0, 60)); shot('s8_exploded_side.png', (650, 0, 90), (0, 0, 60)); shot('s8_exploded_front.png', (0, 600, 120), (0, 0, 60))
    for (o, t0) in moved: o.transform2 = t0
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    for s in saved: s.isVisible = True
    out.append('views saved, %d occurrences restored' % len(moved))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
