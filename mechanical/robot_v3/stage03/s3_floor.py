import adsk.core, adsk.fusion
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType')); root = des.rootComponent
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    P = adsk.core.Point3D.create
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out = []
    # 1. planar faces of the tray pointing down (-z): z levels and areas -> underside planarity
    downs = {}
    for f in tray.component.bRepBodies.item(0).faces:
        g = f.geometry
        if isinstance(g, adsk.core.Plane):
            n = g.normal
            if abs(n.z + 1) < 1e-6:
                z = round(g.origin.z * 10, 2); downs[z] = downs.get(z, 0) + f.area * 100
    out.append('tray down-facing planar faces (z mm: area mm2): ' + ', '.join('%.2f: %.0f' % (k, v) for k, v in sorted(downs.items())))
    # 2. tyre geometry: cylindrical faces about x
    for nm in ('Tyre (2):1', 'Tyre (2):2', 'Wheel (3):1', 'Wheel (3):2'):
        o = occs(nm)[0]; b = o.component.bRepBodies.item(0).createForAssemblyContext(o); cyl = []
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(abs(g.axis.x) - 1) < 1e-6: cyl.append((round(g.radius*10, 2), round(g.origin.y*10, 2), round(g.origin.z*10, 2)))
        cyl = sorted(set(cyl), reverse=True)
        out.append('%s cylinders about x (r, axis y, axis z): %s' % (nm, cyl[:4]))
    # 3. floor plan occupancy at several heights (x -72..72 step 2, y -84..86 step 2)
    xs = list(range(-72, 73, 2)); ys = list(range(86, -85, -2))
    for z, lab in ((12.5, 'inside the floor plate (z 12.5)'), (8.0, 'below the floor (z 8): anything hanging'), (17.0, 'just above the floor (z 17): walls/ribs/bosses'), (22.0, 'z 22')):
        out.append('--- tray occupancy %s; rows y %d..%d, cols x %d..%d step 2' % (lab, ys[0], ys[-1], xs[0], xs[-1]))
        for y in ys:
            out.append('y %4d |%s|' % (y, ''.join('#' if inside(tb, x, y, z) else '.' for x in xs)))
    # 4. all visible components except the tray at z 8 and z 12.5: who else occupies the floor level in the corners
    others = []
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if not o.isLightBulbOn or o.name.startswith('Tray'): continue
        others.append(o)
    def any_inside(x, y, z):
        for o in others:
            for q in range(o.component.bRepBodies.count):
                b = o.component.bRepBodies.item(q)
                if not b.isLightBulbOn: continue
                try:
                    if inside(b.createForAssemblyContext(o), x, y, z): return True
                except Exception: pass
        return False
    out.append('--- other visible parts at z 12.5 (coarse step 4): rows y 86..-84, cols x -72..72')
    for y in range(86, -85, -4):
        out.append('y %4d |%s|' % (y, ''.join('#' if any_inside(x, y, 12.5) else '.' for x in range(-72, 73, 4))))
    out.append('--- other visible parts at z 20 (coarse step 4)')
    for y in range(86, -85, -4):
        out.append('y %4d |%s|' % (y, ''.join('#' if any_inside(x, y, 20) else '.' for x in range(-72, 73, 4))))
    # 5. project data files with caster in the name
    try:
        names = []
        def walk(folder, depth):
            if depth > 3: return
            for k in range(folder.dataFiles.count):
                df = folder.dataFiles.item(k)
                if 'caster' in df.name.lower() or 'ball' in df.name.lower() or 'wheel' in df.name.lower(): names.append(df.name)
            for k in range(folder.dataFolders.count): walk(folder.dataFolders.item(k), depth + 1)
        walk(app.data.activeProject.rootFolder, 0)
        out.append('project data files matching caster/ball/wheel: %s' % names)
    except Exception as e: out.append('data search failed: %s' % str(e)[:80])
    print('\n'.join(out))
