import adsk.core, adsk.fusion
def run(context):
    app = adsk.core.Application.get()
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType')); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    out = []
    # tyre lowest solid z by scanning (tread may be knobbed): x mid-tread, several y around 0
    ty = occs('Tyre (2):2')[0]; tyb = ty.component.bRepBodies.item(0).createForAssemblyContext(ty)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    res = []
    for x in (64.5, 68.6, 72.5):
        for y in (-4, -2, 0, 2, 4):
            zmin = None
            for k in range(0, 80):
                z = k * 0.1
                if inside(tyb, x, y, z): zmin = z; break
            res.append('(%.1f,%d): %s' % (x, y, 'none<8' if zmin is None else '%.1f' % zmin))
    out.append('tyre R lowest solid z along x/y: ' + ', '.join(res))
    # tyre: lowest z around the circumference at x 68.6 (angles) using the axis (0,28): r scan
    import math
    rr = []
    for ang in range(0, 360, 15):
        r = None
        for k in range(300, 230, -1):
            rad = k * 0.1; y = rad * math.sin(math.radians(ang)); z = 28 + rad * (-math.cos(math.radians(ang)))
            if inside(tyb, 68.6, y, z): r = rad; break
        rr.append(r)
    out.append('tyre outer radius every 15 deg from the bottom: %s' % rr)
    # tray underside: scan z at several floor points
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    pts = [(0, -75), (45, -75), (-45, -75), (58, 0), (-58, 0), (44, 56), (-44, 56), (44, 75), (-44, 75), (0, 56), (35, 0), (-35, -40), (0, 20)]
    zz = []
    for (x, y) in pts:
        lo = None; hi = None
        for k in range(80, 200):
            z = k * 0.1
            if inside(tb, x, y, z):
                if lo is None: lo = z
                hi = z
            elif lo is not None: break
        zz.append('(%d,%d): %s..%s' % (x, y, lo, hi))
    out.append('tray solid z range at floor points: ' + ', '.join(zz))
    out.append('tray occurrence transform translation (mm): %s' % [round(v*10, 3) for v in (tray.transform2.translation.x, tray.transform2.translation.y, tray.transform2.translation.z)])
    # centroids of visible bodies per top-level occurrence
    out.append('--- visible occurrences: total volume (cm3) and volume centroid (mm)')
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if not o.isLightBulbOn: continue
        V = 0; cx = cy = cz = 0; n = 0
        def walk(occ):
            nonlocal V, cx, cy, cz, n
            for q in range(occ.component.bRepBodies.count):
                b = occ.component.bRepBodies.item(q)
                if not b.isLightBulbOn: continue
                try:
                    bp = b.createForAssemblyContext(occ); pp = bp.physicalProperties; v = pp.volume; c = pp.centerOfMass
                    V += v; cx += v * c.x; cy += v * c.y; cz += v * c.z; n += 1
                except Exception: pass
            for q in range(occ.childOccurrences.count): walk(occ.childOccurrences.item(q))
        walk(o)
        if V > 0: out.append('   %-46s %3d bodies V %7.2f  c (%6.1f %6.1f %6.1f)' % (o.name[:46], n, V, cx/V*10, cy/V*10, cz/V*10))
    # hidden board + HC-SR04 + arm group centroid too (intended hardware)
    for nm in ('RoboCore_V2', 'HCSR04', 'Arm', 'Jaw L', 'Jaw R'):
        for o in occs(nm):
            V = 0; cx = cy = cz = 0
            def walk2(occ):
                nonlocal V, cx, cy, cz
                for q in range(occ.component.bRepBodies.count):
                    b = occ.component.bRepBodies.item(q)
                    try:
                        bp = b.createForAssemblyContext(occ); pp = bp.physicalProperties; v = pp.volume; c = pp.centerOfMass
                        V += v; cx += v * c.x; cy += v * c.y; cz += v * c.z
                    except Exception: pass
                for q in range(occ.childOccurrences.count): walk2(occ.childOccurrences.item(q))
            walk2(o)
            if V > 0: out.append('   HIDDEN %-39s V %7.2f  c (%6.1f %6.1f %6.1f)' % (o.name[:39], V, cx/V*10, cy/V*10, cz/V*10))
    print('\n'.join(out))
