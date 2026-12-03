import sys, importlib
import adsk.core, adsk.fusion
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
if ST not in sys.path: sys.path.insert(0, ST)
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import s1a_layout as LY, s1a3_layout as L3; importlib.reload(LY); importlib.reload(L3)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType')); root = des.rootComponent
    out = ['doc %s saved %s modified %s timeline %d version %s' % (doc.name, doc.isSaved, doc.isModified, des.timeline.count, doc.dataFile.versionNumber)]
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tc = tray.component; tb = tc.bRepBodies.item(0).createForAssemblyContext(tray)
    out.append('Tray bodies %d faces %d volume %.3f cm3 (01B.2 result 103.579)' % (tc.bRepBodies.count, tb.faces.count, tb.volume))
    # reference sketches present and matching the layout (bay sketch bbox vs BAY)
    for i in range(root.sketches.count):
        sk = root.sketches.item(i)
        if sk.name.startswith('STAGE 01A.3'):
            bb = sk.boundingBox
            out.append('ref sketch "%s": curves %d, bbox x %.1f..%.1f y %.1f..%.1f, visible %s' % (sk.name[:45], sk.sketchCurves.count, bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, sk.isVisible))
    out.append('layout BAY x %.1f..%.1f y %.1f..%.1f (bay sketch must match within 0.1)' % L3.BAY)
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    ok = True
    for n, poly in [(n, p) for n, p in LY.OPENINGS if n.startswith('S3')]:
        cx = sum(q[0] for q in poly) / len(poly); cy = sum(q[1] for q in poly) / len(poly)
        pts = poly + [(cx, cy)] + [((poly[i][0] + poly[(i + 1) % len(poly)][0]) / 2, (poly[i][1] + poly[(i + 1) % len(poly)][1]) / 2) for i in range(len(poly))]
        a = all(inside(x, y, z) for x, y in pts for z in (10.7, 12.5, 14.3)); b = all(not inside(x, y, z) for x, y in pts for z in (15.0, 18.0, 24.0)); c = all(not inside(x, y, 10.3) for x, y in pts)
        ok &= a and b and c
        out.append('%s: %d points (bbox x %.1f..%.1f y %.1f..%.1f): floor solid %s; nothing above %s; nothing below %s' % (n, len(pts), min(q[0] for q in poly), max(q[0] for q in poly), min(q[1] for q in poly), max(q[1] for q in poly), a, b, c))
    probes = [('spine band R beside S3 (40,37,12)', (40, 37, 12), True), ('motor wall R top end (36,30,40)', (36, 30, 40), True), ('wall R foot at y 30 (36,30,16)', (36, 30, 16), True), ('wall ends before y 33 (36,34,20) empty', (36, 34, 20), False),
              ('tie block R (31,40,24)', (31, 40, 24), True), ('truss R chord (25.5,45,20)', (25.5, 45, 20), True), ('line boss R (25.8,40.1,16)', (25.8, 40.1, 16), True), ('line recess air (0,40,11.3) empty', (0, 40, 11.3), False),
              ('C3 R (47,23,12)', (47, 23, 12), True), ('C3 R (47,25,12)', (47, 25, 12), True), ('band above S3 (47,50,12)', (47, 50, 12), True), ('prong floor (44,56,12)', (44, 56, 12), True), ('nose edge (0,59,12)', (0, 59, 12), True),
              ('edge band at y 33 (59,33,12)', (59, 33, 12), True), ('edge band at y 40 (59,40,12)', (59, 40, 12), True), ('edge band at y 46 (56,46,12)', (56, 46, 12), True), ('outline air (61,46,12) empty', (61, 46, 12), False), ('outline air (63.5,33,12) empty', (63.5, 33, 12), False),
              ('prong curb R (51,70,20)', (51, 70, 20), True), ('S2 R open (47.8,11.5,12) empty', (47.8, 11.5, 12), False), ('S1 R open (47.8,-24.5,12) empty', (47.8, -24.5, 12), False),
              ('spine band L (-40,37,12)', (-40, 37, 12), True), ('tie block L (-31,40,24)', (-31, 40, 24), True), ('line boss L (-25.8,40.1,16)', (-25.8, 40.1, 16), True), ('C3 L (-47,23,12)', (-47, 23, 12), True), ('edge band L (-59,40,12)', (-59, 40, 12), True)]
    out.append('--- surroundings (expected -> found):')
    for nm, p, e in probes:
        got = inside(*p); ok &= (got == e); out.append('   %-46s %s -> %s%s' % (nm, 'solid' if e else 'empty', 'solid' if got else 'empty', '' if got == e else '  <-- MISMATCH'))
    # nearby hardware over the S3 footprint (x 41.5..55.5, y 26..48): anything visible with z < 15?
    X, Y = adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0)
    low = []
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if not o.isLightBulbOn or o.name.startswith('Tray'): continue
        def walk(oo):
            for q in range(oo.component.bRepBodies.count):
                b = oo.component.bRepBodies.item(q)
                if b.isVisible:
                    ob = mm.getOrientedBoundingBox(b.createForAssemblyContext(oo), X, Y); c = ob.centerPoint
                    bx = (c.x*10 - ob.length*5, c.y*10 - ob.width*5, c.z*10 - ob.height*5, c.x*10 + ob.length*5, c.y*10 + ob.width*5)
                    if bx[3] > 41.5 and bx[0] < 55.5 and bx[4] > 26 and bx[1] < 48 and bx[2] < 15: low.append((o.name, round(bx[2], 1)))
                    if bx[3] > -55.5 and bx[0] < -41.5 and bx[4] > 26 and bx[1] < 48 and bx[2] < 15: low.append((o.name, round(bx[2], 1)))
            for q in range(oo.childOccurrences.count): walk(oo.childOccurrences.item(q))
        walk(o)
    out.append('visible hardware bodies below z 15 over the S3 footprints: %s' % (low if low else 'none'))
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append((k, it.entity.name if hasattr(it.entity, 'name') else '?', int(it.healthState)))
        except Exception: pass
    out.append('timeline non-healthy items: %d (baseline 7)' % len(bad))
    out.append('dependency note: the cut is appended after item %d; Fred face-based planes/projected sketches are all upstream and untouched' % (des.timeline.count - 1))
    out.append('PRECHECK %s' % ('PASS' if ok and len(bad) == 7 and tc.bRepBodies.count == 1 and not low else 'ATTENTION'))
    print('\n'.join(out))
