import sys, traceback, importlib
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get()
    import rc_lib as L, checks; importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = L.find_occurrence('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    P = adsk.core.Point3D.create
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    for z in (17, 19, 20.5):
        out.append('truss leg R at z %4.1f, x 22..32 step 0.5 (rows y 62..68 step 1):' % z)
        for y in range(62, 69): out.append('   y %d %s' % (y, ''.join('#' if inside(tb, 22 + k*0.5, y, z) else '.' for k in range(21))))
    occ = L.find_occurrence('Front caster bridge'); c = occ.component
    for s in (-1, 1):
        L.box(c, min(s*22.0, s*31.0), 62.0, 15.0, max(s*22.0, s*31.0), 67.5, 22.0, L.CUT, [c.bRepBodies.item(0)], 'Trim: clear the truss front leg (%s)' % ('L' if s < 0 else 'R'))
    body = c.bRepBodies.item(0)
    out.append('bridge after trim 2: bodies %d, %.3f cm3 (%.1f g)' % (c.bRepBodies.count, body.volume, body.volume*1.27))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference (%d pairs): ' % len(lines) + ' | '.join(lines))
    bad = sum(1 for k in range(des.timeline.count) if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState)
    out.append('timeline %d, non-healthy %d (baseline 7)' % (des.timeline.count, bad))
    vp = app.activeViewport
    for i in range(root.sketches.count): root.sketches.item(i).isVisible = False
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
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    try: doc.save('Stage 03 final: supporting wheels validated (front bridge + rear saddle, provisional N20-type casters, tray holes + rear notch)'); out.append('saved (API version %s, i.e. the next one)' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('STAGE 03 %s' % ('PASS' if len(lines) == 1 and bad == 7 else 'ATTENTION'))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
