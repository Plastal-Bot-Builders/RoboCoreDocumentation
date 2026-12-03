import sys, importlib, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
for p in (V2F, ST):
    if p not in sys.path: sys.path.insert(0, p)
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import rc_lib as L, s1a3_layout as L3, checks; importlib.reload(L3); importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d modified %s' % (doc.dataFile.versionNumber, des.timeline.count, doc.isModified)]
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tc = tray.component; body0 = tc.bRepBodies.item(0); v0 = body0.volume
    tb = body0.createForAssemblyContext(tray)
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    x0, y0, x1, y1 = L3.BAY
    pre = all(inside(x, y, z) for x in (x0 + 0.5, 0, x1 - 0.5) for y in (y0 + 0.5, -27.5, y1 - 0.5) for z in (10.7, 14.3)) and all(not inside(x, y, 15.0) for x in (x0 + 0.5, 0, x1 - 0.5) for y in (y0 + 0.5, -27.5, y1 - 0.5))
    out.append('bay extents verified on the current floor (solid z 10.5..14.5, free above): %s; spines beside it solid: %s' % (pre, inside(30, -27.5, 12) and inside(-30, -27.5, 12)))
    if not pre: print('\n'.join(out + ['ABORT: bay region not as expected'])); return
    # hide the commercial holder's case and cell bodies (springs stay visible as the contact reference)
    holder = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('BatteryHolder'))
    for q in range(holder.childOccurrences.count):
        ch = holder.childOccurrences.item(q)
        if ch.name.startswith(('BatteryCasePlastic', 'Battery18650')): ch.isLightBulbOn = False
    for i in range(root.sketches.count):
        sk = root.sketches.item(i)
        if sk.name.startswith('STAGE 01A.3'): sk.isVisible = False
    try: doc.save('Stage 01C checkpoint: before the bay cut (holder case hidden, reference sketches hidden)'); out.append('checkpoint saved')
    except Exception as e: out.append('checkpoint save: %s' % str(e)[:80])
    created = []
    try:
        pl = L.plane_xy(root, 10.0); pl.name = 'Stage 01B.4 cut plane (z 10, origin offset)'; created.append(pl)
        sk = L.sketch(root, pl, 'Stage 01B.4 battery BAY (cut profile)'); created.append(sk)
        L.rounded_poly(sk, L3.OPENINGS[-1][1], L3.R, z=10.0, plane='xy'); sk.isComputeDeferred = False
        profs = [sk.profiles.item(i) for i in range(sk.profiles.count)]
        if len(profs) != 1: raise RuntimeError('expected 1 profile, got %d' % len(profs))
        coll = adsk.core.ObjectCollection.create(); coll.add(profs[0])
        inp = tc.features.extrudeFeatures.createInput(coll, adsk.fusion.FeatureOperations.CutFeatureOperation)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByString('5 mm')), adsk.fusion.ExtentDirections.PositiveExtentDirection)
        inp.participantBodies = [body0]
        cut = tc.features.extrudeFeatures.add(inp); cut.name = 'Stage 01B.4 cut: battery BAY (bottom-loading cassette)'; created.append(cut); sk.isVisible = False
        body = tc.bRepBodies.item(0); B = [body]
        # provisional contact blocks (join) with pockets round the measured springs
        CB = L3.CONTACT_BLOCK; z0, z1 = CB['z']
        for key in ('rear', 'front'):
            bx0, by0, bx1, by1 = CB[key]
            L.box(tc, bx0, by0, z0 - 0.1, bx1, by1, z1, L.JOIN, B, 'Stage 01C contact block %s (provisional)' % key)
            for cx in L3.CELL_X:
                py0, py1 = (by0 + 1.5, by1 + 0.5) if key == 'rear' else (by0 - 0.5, by1 - 1.5)
                L.box(tc, cx - CB['pocket_hw'], py0, CB['pocket_z'][0], cx + CB['pocket_hw'], py1, CB['pocket_z'][1] + 1, L.CUT, B, 'Stage 01C contact pocket %s' % key)
        # bridge peg holes through both motor walls (x +-34.2..38.2)
        BR = L3.BRIDGE
        for s in (-1, 1):
            xa = s * (BR['x_in'] - 0.5)
            sk2 = L.sketch(tc, L.plane_yz(tc, xa), 'Stage 01C bridge peg holes %s' % ('R' if s > 0 else 'L'))
            for py in BR['peg_y']: L.circle(sk2, xa, py, BR['peg_z'], BR['hole_d'])
            L.done(sk2)
            L.extrude(tc, sk2, L.all_profiles(sk2), 5.0, L.CUT, (s, 0, 0), B, 'Stage 01C cut: bridge peg holes %s' % ('R' if s > 0 else 'L'))
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-800:])
        for e in reversed(created):
            try: e.deleteMe()
            except Exception: pass
        print('\n'.join(out)); return
    body = tc.bRepBodies.item(0); tb = body.createForAssemblyContext(tray)
    out.append('tray bodies %d; volume %.3f -> %.3f cm3 (bay cut %.0f mm3 expected %.0f; contact blocks added)' % (tc.bRepBodies.count, v0, body.volume, 0, L3.area(L3.OPENINGS[-1][1]) * 4))
    chk = [('bay centre (0,-27.5,12) empty', (0, -27.5, 12), False), ('bay end (0,-61,12) empty', (0, -61, 12), False), ('bay end (0,6,12) empty', (0, 6, 12), False), ('spine R (30,-27.5,12)', (30, -27.5, 12), True), ('spine L (-30,-27.5,12)', (-30, -27.5, 12), True),
           ('rear contact block (0,-70,25)', (0, -70, 25), True), ('rear pocket round spring (0,-66,25) empty', (0, -66, 25), False), ('rear block wall between pockets (10,-66,25)', (10, -66, 25), True), ('front contact block (0,15,25)', (0, 15, 25), True), ('front pocket (0,11,25) empty', (0, 11, 25), False),
           ('floor under rear block (0,-70,12)', (0, -70, 12), True), ('floor under front block (0,12,12)', (0, 12, 12), True), ('C3 (0,22,12)', (0, 22, 12), True), ('rear band (0,-78,12)', (0, -78, 12), True),
           ('motor wall R (36,-20,30)', (36, -20, 30), True), ('wall R web above bolt (36,-24,44.5) peg hole empty', (36.2, -25, 44.5), False), ('wall R solid beside peg hole (36,-29,44.5)', (36.2, -29, 44.5), True), ('wall R top (36,-29,50)', (36.2, -29, 50), True), ('bolt hole R upper (36,-20,36.9) empty', (36, -20, 36.9), False),
           ('truss R chord (25.5,45,20)', (25.5, 45, 20), True), ('line boss R (25.8,40.1,16)', (25.8, 40.1, 16), True), ('nose edge (0,59,12)', (0, 59, 12), True), ('rear corner R (46,-68,12)', (46, -68, 12), True), ('S1 R open', (47.8, -24.5, 12), False), ('S3 L open', (-48.5, 37, 12), False)]
    ok = True
    for nm, p, e in chk:
        got = inside(*p); ok &= (got == e); out.append('   %-52s %s%s' % (nm, 'solid' if got else 'empty', '' if got == e else '  <-- UNEXPECTED'))
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append(k)
        except Exception: pass
    out.append('timeline %d, non-healthy %d (baseline 7)' % (des.timeline.count, len(bad)))
    out.append('interference: ' + checks.interference().replace('\n', ' | ')[:300])
    try: doc.save('Stage 01B.4: battery BAY cut (x +-28, y -61.8..6.8); provisional contact blocks; bridge peg holes'); out.append('saved version %s' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('BAY STEP %s' % ('PASS' if ok and tc.bRepBodies.count == 1 and len(bad) == 7 else 'ATTENTION'))
    print('\n'.join(out))
