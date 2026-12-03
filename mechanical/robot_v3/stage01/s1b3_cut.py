import sys, importlib
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
for p in (V2F, ST):
    if p not in sys.path: sys.path.insert(0, p)
def run(context):
    app = adsk.core.Application.get()
    import s1a_layout as LY, checks; importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['before: doc modified %s, timeline %d, version %s' % (doc.isModified, des.timeline.count, doc.dataFile.versionNumber)]
    import rc_lib as L
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tc = tray.component; body0 = tc.bRepBodies.item(0)
    created = []
    try:
        # 2. append-only: plane + sketch at root (origin offset), cut feature in the Tray component on its body only
        pl = L.plane_xy(root, 10.0); pl.name = 'Stage 01B.3 cut plane (z 10, origin offset)'; created.append(pl)
        sk = L.sketch(root, pl, 'Stage 01B.3 S3 front-flank openings (cut profile)'); created.append(sk)
        for name, poly in LY.OPENINGS:
            if name.startswith('S3'): L.rounded_poly(sk, poly, LY.R, z=10.0, plane='xy')
        sk.isComputeDeferred = False
        profs = [sk.profiles.item(i) for i in range(sk.profiles.count)]
        if len(profs) != 2: raise RuntimeError('expected 2 profiles, got %d' % len(profs))
        feats = tc.features.extrudeFeatures
        coll = adsk.core.ObjectCollection.create()
        for p in profs: coll.add(p)
        inp = feats.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByString('5 mm')), adsk.fusion.ExtentDirections.PositiveExtentDirection)
        inp.participantBodies = [body0]
        cut = feats.add(inp); cut.name = 'Stage 01B.3 cut: S3 front-flank openings'; created.append(cut)
        sk.isVisible = False
        out.append('created: plane %s, sketch %s (%d curves, %d profiles), cut %s' % (pl.name, sk.name, sk.sketchCurves.count, sk.profiles.count, cut.name))
    except Exception:
        out.append('CUT FAILED:\n' + traceback.format_exc())
        for e in reversed(created):
            try: e.deleteMe()
            except Exception: pass
        out.append('created items removed; document left at the checkpoint state (unsaved changes: %s)' % doc.isModified)
        print('\n'.join(out)); return
    if any('CUT FAILED' in o for o in out): print('\n'.join(out)); return
    cuts = [tc.features.extrudeFeatures.item(i) for i in range(tc.features.extrudeFeatures.count) if tc.features.extrudeFeatures.item(i).name.startswith('Stage 01B.3')]
    out.append('Stage 01B.3 cut features found: %s' % [c.name for c in cuts])
    if len(cuts) != 1: print('\n'.join(out)); return
    cut = cuts[0]
    names = [des.timeline.item(k).entity.name if hasattr(des.timeline.item(k).entity, 'name') else '?' for k in range(des.timeline.count - 4, des.timeline.count)]
    out.append('last timeline items: %s' % names)
    try: out.append('cut health %d; faces created by the cut %d' % (int(cut.healthState), cut.faces.count))
    except Exception as e: out.append('cut health read: %s' % str(e)[:60])
    body = tc.bRepBodies.item(0)
    exp = 2 * LY.area(dict(LY.OPENINGS)['S3 R']) * 4
    out.append('Tray bodies %d; faces %d; volume %.3f cm3 (before 103.579 -> removed %.0f mm3, expected %.0f)' % (tc.bRepBodies.count, body.faces.count, body.volume, (103.579 - body.volume) * 1000, exp))
    tb = body.createForAssemblyContext(tray)
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    chk = [('S3 R centre (48.5,37,12) empty', (48.5, 37, 12), False), ('S3 L centre (-48.5,37,12) empty', (-48.5, 37, 12), False), ('S3 R inside near edge (43,37,12) empty', (43, 37, 12), False), ('S3 R taper corner kept (54,46,12)', (54, 46, 12), True),
           ('spine band R (40,37,12)', (40, 37, 12), True), ('spine band L (-40,37,12)', (-40, 37, 12), True), ('edge band R (59,40,12)', (59, 40, 12), True), ('edge band L (-59,40,12)', (-59, 40, 12), True), ('edge band R (56,46,12)', (56, 46, 12), True),
           ('C3 R (47,23,12)', (47, 23, 12), True), ('C3 L (-47,23,12)', (-47, 23, 12), True), ('band above S3 R (47,50,12)', (47, 50, 12), True), ('prong floor R (44,56,12)', (44, 56, 12), True), ('prong curb R (51,70,20)', (51, 70, 20), True),
           ('motor wall R top end (36,30,40)', (36, 30, 40), True), ('wall R foot (36,30,16)', (36, 30, 16), True), ('bolt hole R (36,-20,19.1) empty', (36, -20, 19.1), False), ('nut pocket R (35,-20,19.1) empty', (35, -20, 19.1), False),
           ('tie block R (31,40,24)', (31, 40, 24), True), ('tie block L (-31,40,24)', (-31, 40, 24), True), ('truss R chord (25.5,45,20)', (25.5, 45, 20), True), ('truss L chord (-25.5,45,20)', (-25.5, 45, 20), True), ('truss R apex (26,64,84)', (26, 64, 84), True),
           ('line boss R (25.8,40.1,16)', (25.8, 40.1, 16), True), ('line boss L (-25.8,40.1,16)', (-25.8, 40.1, 16), True), ('line recess air (0,40,11.3) empty', (0, 40, 11.3), False), ('nose edge (0,59,12)', (0, 59, 12), True),
           ('floor under holder (0,-28,12)', (0, -28, 12), True), ('rear corner R (46,-68,12)', (46, -68, 12), True), ('rear band (0,-78,12)', (0, -78, 12), True),
           ('S2 R still open (47.8,11.5,12) empty', (47.8, 11.5, 12), False), ('S1 R still open (47.8,-24.5,12) empty', (47.8, -24.5, 12), False), ('S1 L still open (-47.8,-24.5,12) empty', (-47.8, -24.5, 12), False)]
    ok = True
    for nm, p, e in chk:
        got = inside(*p); ok &= (got == e); out.append('   %-44s %s%s' % (nm, 'solid' if got else 'empty', '' if got == e else '  <-- UNEXPECTED'))
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append((k, it.entity.name if hasattr(it.entity, 'name') else '?', int(it.healthState)))
        except Exception: pass
    baseline = {(5, '?', 5), (8, '?', 5), (10, '?', 5), (167, 'Snap slot (8)', 1), (170, 'Snap slot (9)', 1), (173, 'Snap slot (10)', 1), (176, 'Snap slot (11)', 1)}
    new_bad = [b for b in bad if b not in baseline]
    out.append('timeline health: %d non-healthy items (baseline 7), new: %s' % (len(bad), new_bad if new_bad else 'none'))
    out.append('interference (visible parts): ' + checks.interference().replace('\n', ' | '))
    refs = [(root.sketches.item(i).name[:30], root.sketches.item(i).isVisible) for i in range(root.sketches.count) if root.sketches.item(i).name.startswith(('STAGE 01A', 'Stage 01B'))]
    out.append('reference / cut sketches (name, visible): %s' % refs)
    try:
        doc.save('Stage 01B.3: S3 front-flank openings cut (one appended cut feature on the Tray floor, z 10..15; 2 x 268 mm2)')
        out.append('saved: version %s' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:100])
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1)):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = adsk.core.Point3D.create(*[v / 10 for v in eye]); cam.target = adsk.core.Point3D.create(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, 1400, 1000)
    shot('s1b3_top.png', (0, 0, 420), (0, 0, 14), (0, 1, 0)); shot('s1b3_under.png', (60, -40, -330), (0, 0, 10), (0, 1, 0)); shot('s1b3_side.png', (430, 0, 50), (0, 0, 40)); shot('s1b3_iso.png', (270, -240, 210), (0, 0, 35)); shot('s1b3_closeup.png', (170, 110, 100), (48, 37, 14))
    out.append('VALIDATION %s' % ('PASS' if ok and not new_bad and tc.bRepBodies.count == 1 else 'ATTENTION'))
    print('\n'.join(out))
