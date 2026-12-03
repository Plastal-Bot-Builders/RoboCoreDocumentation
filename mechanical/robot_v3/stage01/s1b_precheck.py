import sys, importlib
import adsk.core, adsk.fusion
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
if ST not in sys.path: sys.path.insert(0, ST)
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import s1a_layout as LY; importlib.reload(LY)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType')); root = des.rootComponent
    out = ['doc %s saved %s modified %s timeline %d' % (doc.name, doc.isSaved, doc.isModified, des.timeline.count)]
    try: out.append('dataFile version %s (id %s)' % (doc.dataFile.versionNumber, doc.dataFile.id))
    except Exception as e: out.append('dataFile not readable: %s' % str(e)[:60])
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tc = tray.component; tb = tc.bRepBodies.item(0).createForAssemblyContext(tray)
    out.append('Tray component bodies %d; body faces %d volume %.3f cm3' % (tc.bRepBodies.count, tb.faces.count, tb.volume))
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    S2 = {n: p for n, p in LY.OPENINGS if n.startswith('S2')}
    for n, poly in S2.items():
        cx = sum(q[0] for q in poly) / len(poly); cy = sum(q[1] for q in poly) / len(poly)
        pts = poly + [(cx, cy)]
        floor_ok = all(inside(x, y, 12.5) for x, y in pts) and all(inside(x, y, 10.7) for x, y in pts) and all(inside(x, y, 14.3) for x, y in pts)
        above_clear = all(not inside(x, y, 15.0) for x, y in pts) and all(not inside(x, y, 18.0) for x, y in pts)
        below_clear = all(not inside(x, y, 10.3) for x, y in pts)
        out.append('%s: vertices %d, centre (%.1f, %.1f): floor solid at all points (z 10.7/12.5/14.3) %s; nothing above z 15/18 %s; nothing below z 10.3 %s' % (n, len(poly), cx, cy, floor_ok, above_clear, below_clear))
    # bands around S2 (right side; left symmetric)
    probes = [('spine band beside the wall (40,11.5,12)', (40, 11.5, 12), True), ('motor wall outer face region (38.5,11.5,12)', (38.5, 11.5, 12), True), ('motor wall itself (36,11.5,30)', (36, 11.5, 30), True),
              ('perimeter band (57,11.5,12)', (57, 11.5, 12), True), ('floor edge at the arch (59.5,11.5,12)', (59.5, 11.5, 12), True), ('arch air (61,11.5,12)', (61, 11.5, 12), False),
              ('C2 crossmember (47,0,12)', (47, 0, 12), True), ('C2 (47,-2.5,12)', (47, -2.5, 12), True), ('C3 crossmember (47,23,12)', (47, 23, 12), True), ('C3 (47,25.5,12)', (47, 25.5, 12), True),
              ('motor bolt hole lower (36,-20,19.1) empty', (36, -20, 19.1), False), ('motor bolt hole upper (36,-20,36.9) empty', (36, -20, 36.9), False), ('nut pocket (35,-20,19.1) empty', (35, -20, 19.1), False),
              ('wall cut-out at floor line (36,4,18) empty', (36, 4, 18), False), ('wall solid above it (36,4,22)', (36, 4, 22), True),
              ('truss R chord (25.5,45,20)', (25.5, 45, 20), True), ('tie block (31,40,24)', (31, 40, 24), True), ('line boss (25.8,40.1,16)', (25.8, 40.1, 16), True), ('line pocket air (0,40,13)', (0, 40, 13), False)]
    out.append('--- surroundings (expected -> found):')
    allok = True
    for nm, p, exp in probes:
        got = inside(*p); allok &= (got == exp)
        out.append('   %-48s %s -> %s %s' % (nm, 'solid' if exp else 'empty', 'solid' if got else 'empty', '' if got == exp else '  <-- MISMATCH'))
    # distances from the S2 right polygon to hardware: motor R bodies, wheel R, truss R
    X, Y = adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0)
    def occ(prefix): return next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(prefix))
    def boxes(o, acc):
        for q in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(q)
            if b.isVisible:
                ob = mm.getOrientedBoundingBox(b.createForAssemblyContext(o), X, Y); c = ob.centerPoint
                acc.append((c.x*10 - ob.length*5, c.y*10 - ob.width*5, c.z*10 - ob.height*5, c.x*10 + ob.length*5, c.y*10 + ob.width*5, c.z*10 + ob.height*5))
        for q in range(o.childOccurrences.count): boxes(o.childOccurrences.item(q), acc)
    for nm in ('DG01D-E motor with encoder:2', 'Wheel (3):2', 'Tyre (2):2'):
        bl = []; boxes(occ(nm), bl); zmin = min(b[2] for b in bl)
        out.append('   %s: lowest point z %.1f (floor top 14.5) -> %s' % (nm, zmin, 'above the floor, clear' if zmin >= 14.5 else 'reaches into the floor band'))
    # the reference sketch
    refs = [root.sketches.item(i).name for i in range(root.sketches.count) if root.sketches.item(i).name.startswith('STAGE 01A')]
    out.append('reference sketches present: %s' % refs)
    # timeline health
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            hs = it.healthState
            if hs != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append((k, it.entity.name if hasattr(it.entity, 'name') else '?', hs))
        except Exception: pass
    out.append('timeline items not healthy: %s' % (bad if bad else 'none'))
    out.append('PRECHECK %s' % ('PASS' if allok else 'ATTENTION'))
    print('\n'.join(out))
