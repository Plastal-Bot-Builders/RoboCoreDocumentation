import adsk.core, adsk.fusion
def run(context):
    app = adsk.core.Application.get()
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType')); root = des.rootComponent
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out = ['version %s timeline %d tray %.3f cm3' % (doc.dataFile.versionNumber, des.timeline.count, tb.volume)]
    ys = list(range(-52, 46, 2))
    for z in (16, 18, 22, 26, 32, 38, 41, 44.5, 47, 51):
        out.append('wall R occupancy at z %5.1f, x 36.2 (y -52..44 step 2): %s' % (z, ''.join('#' if inside(36.2, y, z) else '.' for y in ys)))
    out.append('--- the wall-to-truss zone, plan at z 24 and z 45 (rows x 26..40 step 1, cols y 28..46 step 1):')
    for z in (24, 45):
        out.append('  z %d' % z)
        for x in range(26, 41):
            out.append('   x %2d %s' % (x, ''.join('#' if inside(x, y, z) else '.' for y in range(28, 47))))
    # inner-face features: nut pockets and bolt holes
    for (y, z) in ((-20, 19.1), (-20, 36.9)):
        out.append('bolt line y %d z %.1f: solid along x 33..39 step 0.5: %s' % (y, z, ''.join('#' if inside(x/2, y, z) else '.' for x in range(66, 79))))
    for (y, z, nm) in ((-25, 44.5, 'bridge hole'), (-33, 44.5, 'bridge hole'), (-40, 18, 'foot slit'), (4, 18, 'foot slit')):
        out.append('%s at y %d z %.1f: %s' % (nm, y, z, 'EMPTY' if not inside(36.2, y, z) else 'solid'))
    # left wall symmetric check at a few points
    sym = all(inside(-36.2, y, z) == inside(36.2, y, z) for y in range(-50, 34, 3) for z in (16, 26, 38, 47))
    out.append('left wall mirrors right: %s' % sym)
    print('\n'.join(out))
