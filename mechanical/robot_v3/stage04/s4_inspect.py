import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    if not doc.name.startswith('RoboCore V3 Robot'):
        doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot')); doc.activate()
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out.append('doc %s timeline %d modified %s' % (doc.name, des.timeline.count, doc.isModified))
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    # 1. truss plate R in its own plane x 25.5: y 20..92 (step 1) x z 10..92 (step 1), rows z top-down
    for xx in (25.5, -25.5):
        out.append('--- upright at x %.1f: cols y 20..92 step 1, rows z 92..10 step 2' % xx)
        for z in range(92, 9, -2):
            out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, xx, y, z) else '.' for y in range(20, 93))))
    # 2. plate thickness / x extent at a few points
    for (y, z) in ((50, 40), (64, 70), (45, 25), (60, 50)):
        xs = ''.join('#' if inside(tb, 20 + k*0.5, y, z) else '.' for k in range(0, 31))
        out.append('x-scan at (y %d, z %d), x 20..35 step 0.5: %s' % (y, z, xs))
    # 3. tie blocks truss<->wall: plan at z 22 and z 45, x 22..40 step 1, y 30..50 step 1
    for z in (18, 22, 30, 45):
        out.append('--- tie zone plan z %d: rows x 22..40, cols y 30..50' % z)
        for x in range(22, 41):
            out.append('x %2d |%s|' % (x, ''.join('#' if inside(tb, x, y, z) else '.' for y in range(30, 51))))
    # 4. servo MG90S:1 geometry: cylindrical faces (holes, shaft)
    sv = occs('MG90S:1')[0]
    cyls = []
    def walk(o):
        for q in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(q).createForAssemblyContext(o)
            for f in b.faces:
                g = f.geometry
                if isinstance(g, adsk.core.Cylinder):
                    ax = g.axis; cyls.append((o.name.split('/')[-1][:14], round(g.radius*20, 2), round(g.origin.x*10, 1), round(g.origin.y*10, 1), round(g.origin.z*10, 1), 'x' if abs(ax.x) > 0.9 else ('y' if abs(ax.y) > 0.9 else 'z')))
        for q in range(o.childOccurrences.count): walk(o.childOccurrences.item(q))
    walk(sv)
    seen = set(); lines = []
    for c in cyls:
        key = (c[0], c[1], c[5], round(c[3]), round(c[4]))
        if key in seen: continue
        seen.add(key); lines.append(c)
    out.append('--- MG90S:1 cylinders (body, dia, origin x y z, axis): %s' % lines[:40])
    for q in range(sv.childOccurrences.count):
        ch = sv.childOccurrences.item(q); b = ch.component.bRepBodies.item(0).createForAssemblyContext(ch); bb = b.boundingBox
        if b.volume > 0.1: out.append('   %-12s box x %6.1f..%6.1f y %6.1f..%6.1f z %6.1f..%6.1f' % (ch.name[:12], bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    # 5. hidden arm-related parts: boxes
    for nm in ('Arm', 'Shoulder peg', 'Shoulder horn', 'Servo seat', 'Crossbar', 'Peg (1)', 'Screws M2x8 (shoulder', 'Screw M2x8 (shoulder', 'Screws M2x5', 'Jaw L', 'MG90S:2'):
        for o in occs(nm):
            for q in range(o.component.bRepBodies.count):
                b = o.component.bRepBodies.item(q).createForAssemblyContext(o); bb = b.boundingBox
                out.append('   HID %-34s %-8s x %6.1f..%6.1f y %6.1f..%6.1f z %6.1f..%6.1f' % (o.name[:34], b.name[:8], bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    # 6. holes in the upright R: scan for empty cells inside the plate outline at x 25.5 (1 mm), report clusters
    cells = [(y, z) for y in range(20, 93) for z in range(10, 93) if not inside(tb, 25.5, y, z) and inside(tb, 25.5, y + 3, z) and inside(tb, 25.5, y - 3, z) and inside(tb, 25.5, y, z + 3) and inside(tb, 25.5, y, z - 3)]
    out.append('upright R interior empty cells (hole seeds): %s' % cells)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
