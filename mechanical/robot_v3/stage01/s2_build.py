import sys, importlib, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
if V2F not in sys.path: sys.path.insert(0, V2F)
X0, X1 = 34.2, 38.2
def run(context):
    app = adsk.core.Application.get()
    import rc_lib as L, checks; importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray')); tc = tray.component
    v0 = tc.bRepBodies.item(0).volume
    out = ['start: version %s timeline %d tray %.3f' % (doc.dataFile.versionNumber, des.timeline.count, v0)]
    if not any(tc.features.extrudeFeatures.item(i).name.startswith('Stage 02') for i in range(tc.features.extrudeFeatures.count)):
        try: doc.save('Stage 02 checkpoint: before the side-frame redesign of the motor walls'); out.append('checkpoint saved')
        except Exception as e: out.append('checkpoint: %s' % str(e)[:60])
    def B(): return [tc.bRepBodies.item(0)]
    def wcut(y0, z0, y1, z1, s, name):   # box cut through one wall
        xa, xb = sorted((s * (X0 - 0.5), s * (X1 + 0.5)))
        L.box(tc, xa, y0, z0, xb, y1, z1, L.CUT, B(), name)
    def wjoin_poly(pts_yz, s, name):      # plate-thick member from a y-z polygon
        xa = s * X0
        sk = L.sketch(tc, L.plane_yz(tc, xa), name + ' sk'); L.poly(sk, [(xa, y, z) for (y, z) in pts_yz]); L.done(sk)
        L.extrude(tc, sk, L.all_profiles(sk), X1 - X0, L.JOIN, (s, 0, 0), B(), name)
    try:
        for s in (1, -1):
            tag = 'R' if s > 0 else 'L'
            # 1. open the bays: bands between the windows and the chords, the 4 mm mid web, the front bay to one opening
            wcut(-45.0, 21.0, -27.0, 24.5, s, 'Stage 02 cut: rear bay lower band %s' % tag)
            wcut(-45.0, 39.5, -38.0, 46.0, s, 'Stage 02 cut: rear bay upper band %s' % tag)
            wcut(-38.0, 39.5, -27.0, 41.0, s, 'Stage 02 cut: rear bay upper band under the bridge island %s' % tag)
            wcut(-13.0, 21.0, 29.0, 24.5, s, 'Stage 02 cut: front bay lower band %s' % tag)
            wcut(-13.0, 39.5, 29.0, 46.0, s, 'Stage 02 cut: front bay upper band %s' % tag)
            wcut(8.5, 23.5, 13.5, 40.5, s, 'Stage 02 cut: mid web (front bay merged) %s' % tag)
            # 2. members: widened rear post, rising diagonal in the rear bay, inverted-V pair in the front bay
            wjoin_poly([(-47.5, 20.0), (-45.0, 20.0), (-45.0, 47.0), (-47.5, 47.0)], s, 'Stage 02 member: rear post %s' % tag)
            wjoin_poly([(-48.1, 20.0), (-41.9, 20.0), (-23.9, 47.0), (-30.1, 47.0)], s, 'Stage 02 member: rear diagonal %s' % tag)
            wjoin_poly([(-17.1, 20.0), (-10.6, 20.0), (12.1, 47.0), (5.6, 47.0)], s, 'Stage 02 member: front diagonal A %s' % tag)
            wjoin_poly([(26.6, 20.0), (33.1, 20.0), (10.4, 47.0), (3.9, 47.0)], s, 'Stage 02 member: front diagonal B %s' % tag)
        body = tc.bRepBodies.item(0)
        out.append('tray bodies %d, volume %.3f -> %.3f cm3 (walls: %.2f cm3 removed net)' % (tc.bRepBodies.count, v0, body.volume, v0 - body.volume))
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-800:]); print('\n'.join(out)); return
    tb = tc.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    chk = [('bottom chord (36.2,-10,18)', (36.2, -10, 18), True), ('bottom chord (36.2,20,18)', (36.2, 20, 18), True), ('top chord (36.2,-10,49)', (36.2, -10, 49), True), ('top chord (36.2,20,49)', (36.2, 20, 49), True),
           ('bridge island (36.2,-29,42)', (36.2, -29, 42), True), ('bridge hole (36.2,-25,44.5) empty', (36.2, -25, 44.5), False), ('bridge hole (36.2,-33,44.5) empty', (36.2, -33, 44.5), False),
           ('bolt web (36.2,-20,30)', (36.2, -20, 30), True), ('bolt hole lower (36.2,-20,19.1) empty', (36.2, -20, 19.1), False), ('bolt hole upper (36.2,-20,36.9) empty', (36.2, -20, 36.9), False), ('nut pocket (35,-20,19.1) empty', (35.0, -20, 19.1), False),
           ('rear post (36.2,-46.5,33)', (36.2, -46.5, 33), True), ('front post (36.2,31,33)', (36.2, 31, 33), True), ('front extension (36.2,37,24)', (36.2, 37, 24), True), ('tie block (31,40,24)', (31, 40, 24), True), ('truss (25.5,45,20)', (25.5, 45, 20), True),
           ('rear diagonal mid (36.2,-36,33.5)', (36.2, -36, 33.5), True), ('front diag A mid (36.2,-2.5,33.5)', (36.2, -2.5, 33.5), True), ('front diag B mid (36.2,18.5,33.5)', (36.2, 18.5, 33.5), True), ('V apex (36.2,8,45)', (36.2, 8, 45), True),
           ('rear bay opening (36.2,-40,40)', (36.2, -40, 40), False), ('rear bay opening (36.2,-32,25)', (36.2, -32, 25), False), ('front bay opening (36.2,-8,25)', (36.2, -8, 25), False), ('front bay opening (36.2,8,30)', (36.2, 8, 30), False), ('front bay opening (36.2,24,43)', (36.2, 24, 43), False), ('old mid web gone (36.2,11,32)', (36.2, 11, 32), False),
           ('foot slit kept (36.2,4,18) empty', (36.2, 4, 18), False), ('spine floor (31,-10,12)', (31, -10, 12), True), ('bay floor open (0,-27,12)', (0, -27, 12), False),
           ('L bottom chord (-36.2,-10,18)', (-36.2, -10, 18), True), ('L bolt web (-36.2,-20,30)', (-36.2, -20, 30), True), ('L rear diagonal (-36.2,-36,33.5)', (-36.2, -36, 33.5), True), ('L opening (-36.2,8,30)', (-36.2, 8, 30), False), ('L V apex (-36.2,8,45)', (-36.2, 8, 45), True)]
    ok = True
    for nm, p, e in chk:
        got = inside(*p); ok &= (got == e); out.append('   %-44s %s%s' % (nm, 'solid' if got else 'empty', '' if got == e else '  <-- UNEXPECTED'))
    sym = all(inside(-36.2, y, z) == inside(36.2, y, z) for y in range(-50, 44, 2) for z in (16, 22, 28, 34, 40, 44, 49))
    out.append('left/right symmetry on a 2 mm grid: %s' % sym)
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append(k)
        except Exception: pass
    out.append('timeline %d, non-healthy %d (baseline 7)' % (des.timeline.count, len(bad)))
    out.append('interference: ' + checks.interference().replace('\n', ' | ')[:400])
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1)):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = adsk.core.Point3D.create(*[v / 10 for v in eye]); cam.target = adsk.core.Point3D.create(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, 1400, 1000)
    for i in range(root.sketches.count): root.sketches.item(i).isVisible = False
    shot('s2_iso.png', (270, -240, 210), (0, 0, 35)); shot('s2_side_R.png', (430, 0, 50), (0, 0, 40)); shot('s2_side_L.png', (-430, 0, 50), (0, 0, 40)); shot('s2_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0))
    shot('s2_motor_R.png', (120, -120, 110), (40, -15, 32)); shot('s2_inside_R.png', (-60, -40, 120), (36, -10, 33)); shot('s2_rear_iso.png', (-250, 270, 200), (0, 0, 35))
    try: doc.save('Stage 02: motor walls opened into side frames (chords, posts, rear diagonal, inverted-V front; bolt web, bridge island, tie kept)'); out.append('saved version %s (+1)' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('STAGE 02 %s' % ('PASS' if ok and sym and len(bad) == 7 and tc.bRepBodies.count == 1 else 'ATTENTION'))
    print('\n'.join(out))
