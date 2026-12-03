import adsk.core, adsk.fusion
def run(context):
    app = adsk.core.Application.get()
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType')); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out = []
    try:
        pp = tb.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy); c = pp.centerOfMass
        out.append('tray high-accuracy centroid (%.1f %.1f %.1f) volume %.3f' % (c.x*10, c.y*10, c.z*10, pp.volume))
    except Exception as e: out.append('tray centroid failed %s' % str(e)[:60])
    for nm in ('Battery cells', 'Battery cradle', 'Upper bridge'):
        o = occs(nm)[0]; V = 0; cy = 0; cz = 0
        for q in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(q).createForAssemblyContext(o); pp = b.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
            V += pp.volume; cy += pp.volume * pp.centerOfMass.y; cz += pp.volume * pp.centerOfMass.z
        out.append('%s high-acc centroid y %.1f z %.1f (V %.2f)' % (nm, cy/V*10, cz/V*10, V))
    # nose: prong plan at z 12.5 with 0.5 mm resolution in x for y 50..86 step 2
    out.append('--- nose plan z 12.5, x -56..56 step 1, y 86..48 step 2')
    for y in range(86, 47, -2):
        out.append('y %3d |%s|' % (y, ''.join('#' if inside(tb, x, y, 12.5) else '.' for x in range(-56, 57))))
    out.append('--- nose side profile at x 44 (prong), y 50..88 step 1 vs z 8..30 step 1 (rows z top-down)')
    for z in range(30, 7, -1):
        out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, 44, y, z) else '.' for y in range(50, 89))))
    out.append('--- nose side profile at x 0 (centre), y 40..88 step 1 vs z 8..30')
    for z in range(30, 7, -1):
        out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, 0, y, z) else '.' for y in range(40, 89))))
    out.append('--- rear profile at x 0, y -90..-55 step 1 vs z 8..30')
    for z in range(30, 7, -1):
        out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, 0, y, z) else '.' for y in range(-90, -54))))
    out.append('--- rear profile at x 45, y -90..-55')
    for z in range(30, 7, -1):
        out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, 45, y, z) else '.' for y in range(-90, -54))))
    out.append('--- rear plan z 12.5, x -64..64 step 1, y -60..-86 step 1')
    for y in range(-60, -87, -1):
        out.append('y %3d |%s|' % (y, ''.join('#' if inside(tb, x, y, 12.5) else '.' for x in range(-64, 65))))
    # cradle rear/front plate extents on the floor top and the TCRT sensor positions
    cr = occs('Battery cradle')[0]; cb = cr.component.bRepBodies.item(0).createForAssemblyContext(cr)
    out.append('--- cradle plan at z 15.5 (on the floor top), x -34..34 step 1, y 20..-76 step 2')
    for y in range(20, -77, -2):
        out.append('y %3d |%s|' % (y, ''.join('#' if inside(cb, x, y, 15.5) else '.' for x in range(-34, 35))))
    ls = occs('RoboCore_LineSensor')[0]; tc = []
    for q in range(ls.childOccurrences.count):
        ch = ls.childOccurrences.item(q)
        if 'TCRT' in ch.name:
            b = ch.component.bRepBodies.item(0).createForAssemblyContext(ch); bb = b.boundingBox
            tc.append('(%.1f..%.1f, %.1f..%.1f, z %.1f..%.1f)' % (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    out.append('TCRT5000 boxes: %s' % tc)
    # existing hole-like features in the rear band and nose: scan for empty cells inside the floor at z 12.5 with 1 mm resolution, rear band y -62..-82
    holes = [(x, y) for y in range(-82, -61) for x in range(-60, 61) if not inside(tb, x, y, 12.5) and inside(tb, x, y - 3 if y > -79 else y + 3, 12.5) and inside(tb, x + 3, y, 12.5) and inside(tb, x - 3, y, 12.5)]
    out.append('rear band interior empty cells (holes): %s' % holes[:60])
    # data files search (robust)
    try:
        names = []
        folder = doc.dataFile.parentFolder
        for k in range(folder.dataFiles.count):
            df = folder.dataFiles.item(k); names.append(df.name)
        out.append('files in the doc folder: %s' % names)
    except Exception as e: out.append('folder listing failed: %s' % str(e)[:80])
    print('\n'.join(out))
