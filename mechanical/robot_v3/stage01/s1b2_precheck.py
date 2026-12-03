import sys, importlib
import adsk.core, adsk.fusion
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
if ST not in sys.path: sys.path.insert(0, ST)
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import s1a_layout as LY; importlib.reload(LY)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType')); root = des.rootComponent
    out = ['doc saved %s modified %s timeline %d version %s' % (doc.isSaved, doc.isModified, des.timeline.count, doc.dataFile.versionNumber)]
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tc = tray.component; tb = tc.bRepBodies.item(0).createForAssemblyContext(tray)
    out.append('Tray bodies %d faces %d volume %.3f cm3 (01B.1 result 107.473)' % (tc.bRepBodies.count, tb.faces.count, tb.volume))
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    ok = True
    for n, poly in [(n, p) for n, p in LY.OPENINGS if n.startswith('S1')]:
        cx = sum(q[0] for q in poly) / len(poly); cy = sum(q[1] for q in poly) / len(poly)
        pts = poly + [(cx, cy)] + [((poly[i][0] + poly[(i + 1) % len(poly)][0]) / 2, (poly[i][1] + poly[(i + 1) % len(poly)][1]) / 2) for i in range(len(poly))]
        a = all(inside(x, y, z) for x, y in pts for z in (10.7, 12.5, 14.3)); b = all(not inside(x, y, z) for x, y in pts for z in (15.0, 18.0, 24.0)); c = all(not inside(x, y, 10.3) for x, y in pts)
        ok &= a and b and c
        out.append('%s: %d points: floor solid %s; nothing above (z 15/18/24) %s; nothing below %s' % (n, len(pts), a, b, c))
    probes = [('spine band R (40,-24.5,12)', (40, -24.5, 12), True), ('wall foot R (36,-24.5,16)', (36, -24.5, 16), True), ('wall between windows R (36,-20,30)', (36, -20, 30), True),
              ('perimeter R (57,-24.5,12)', (57, -24.5, 12), True), ('floor to the edge (61.5,-24.5,12)', (61.5, -24.5, 12), True), ('arch air (63,-24.5,12)', (63, -24.5, 12), False),
              ('C1 R (47,-49,12)', (47, -49, 12), True), ('C1 R (47,-47,12)', (47, -47, 12), True), ('C2 R (47,-2,12)', (47, -2, 12), True),
              ('bolt hole R lower (36,-20,19.1) empty', (36, -20, 19.1), False), ('bolt hole R upper (36,-20,36.9) empty', (36, -20, 36.9), False), ('nut pocket R (35,-20,19.1) empty', (35, -20, 19.1), False), ('nut pocket wall behind (37.5,-20,19.1)', (37.5, -20, 19.1), False),
              ('wall slit R (36,-40,18) empty (Fred)', (36, -40, 18), False), ('wall beside the slit (36,-37,18)', (36, -37, 18), True),
              ('rear corner island R (46,-60,12)', (46, -60, 12), True), ('rear corner R (50,-70,12)', (50, -70, 12), True),
              ('spine band L (-40,-24.5,12)', (-40, -24.5, 12), True), ('perimeter L (-57,-24.5,12)', (-57, -24.5, 12), True), ('C1 L (-47,-49,12)', (-47, -49, 12), True), ('C2 L (-47,-2,12)', (-47, -2, 12), True), ('bolt hole L (-36,-20,19.1) empty', (-36, -20, 19.1), False),
              ('S2 R already open (47.8,11.5,12) empty', (47.8, 11.5, 12), False), ('S2 L already open (-47.8,11.5,12) empty', (-47.8, 11.5, 12), False)]
    out.append('--- surroundings (expected -> found):')
    for nm, p, e in probes:
        got = inside(*p); ok &= (got == e); out.append('   %-48s %s -> %s%s' % (nm, 'solid' if e else 'empty', 'solid' if got else 'empty', '' if got == e else '  <-- MISMATCH'))
    X, Y = adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0)
    def occ(prefix): return next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(prefix))
    def zmin_in_region(o, x0, x1, y0, y1):
        zs = []
        def walk(oo):
            for q in range(oo.component.bRepBodies.count):
                b = oo.component.bRepBodies.item(q)
                if b.isVisible:
                    ob = mm.getOrientedBoundingBox(b.createForAssemblyContext(oo), X, Y); c = ob.centerPoint
                    bx = (c.x*10 - ob.length*5, c.y*10 - ob.width*5, c.z*10 - ob.height*5, c.x*10 + ob.length*5, c.y*10 + ob.width*5)
                    if bx[3] > x0 and bx[0] < x1 and bx[4] > y0 and bx[1] < y1: zs.append(bx[2])
            for q in range(oo.childOccurrences.count): walk(oo.childOccurrences.item(q))
        walk(o); return min(zs) if zs else None
    for nm in ('DG01D-E motor with encoder:2', 'DG01D-E motor with encoder:1'):
        z = zmin_in_region(occ(nm), -54, 54, -46, -3); out.append('   %s bodies over the S1 footprint: lowest z %.1f (floor top 14.5) %s' % (nm, z, 'clear' if z >= 14.5 else 'CONFLICT'))
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append((k, it.entity.name if hasattr(it.entity, 'name') else '?', int(it.healthState)))
        except Exception: pass
    out.append('timeline non-healthy items: %d (baseline 7)' % len(bad))
    out.append('PRECHECK %s' % ('PASS' if ok and len(bad) == 7 and tc.bRepBodies.count == 1 else 'ATTENTION'))
    print('\n'.join(out))
