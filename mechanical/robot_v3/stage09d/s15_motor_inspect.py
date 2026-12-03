import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; mm = app.measureManager
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0002: res.append((path + '/' + c.bRepBodies.item(q).name[:16], b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name[:22])
        walk(o, ''); return res
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    tray = max((b for _, b in bodies(occ('Tray'))), key=lambda b: b.volume)
    mo = occ('DG01D-E motor with encoder:2'); mb = bodies(mo)
    # x-axis cylinders in the motor (mounting holes / bosses)
    out.append('--- right motor x-axis cylinders r 1.2..6 (r, y, z, x0..x1, body):')
    seen = set()
    for n, b in mb:
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(g.axis.x) > 0.99 and 1.2 <= g.radius*10 <= 6.0:
                bb = f.boundingBox; key = (round(g.radius*10, 2), round(g.origin.y*10, 1), round(g.origin.z*10, 1), round(bb.minPoint.x*10, 1), round(bb.maxPoint.x*10, 1), n[-22:])
                if key not in seen: seen.add(key); out.append('   %s' % (key,))
    # vendor screws
    for n, b in mb:
        if 'rew' in n or '9294' in n: out.append('   vendor screw %s box %s' % (n[-30:], box(b)))
    # motor vs wall: slice at x 36 (inside Fred's wall) y -65..20, z 10..52: T tray, M motor
    allm = [b for _, b in mb]
    out.append('--- slice x 36.0 (y -65..20 step 1, z 52..10 step 2): T tray, M motor, X both')
    for z in range(52, 9, -2):
        row = ''
        for y in range(-65, 21):
            t = inside(tray, 36.0, y, z); m = any(inside(b, 36.0, y, z) for b in allm)
            row += 'X' if (t and m) else ('T' if t else ('M' if m else '.'))
        out.append('   z %2d |%s|' % (z, row))
    out.append('--- slice z 28 (x 28..64 step 1, y -65..20 step 2): T tray, M motor')
    for y in range(20, -66, -2):
        row = ''
        for x in range(28, 65):
            t = inside(tray, x, y, 28); m = any(inside(b, x, y, 28) for b in allm)
            row += 'X' if (t and m) else ('T' if t else ('M' if m else '.'))
        out.append('   y %3d |%s|' % (y, row))
    out.append('--- slice y -20 (x 28..64 step 1, z 44..14 step 1): tray/motor at the old bolt line')
    for z in range(44, 13, -1):
        row = ''
        for x in range(28, 65):
            t = inside(tray, x, -20, z); m = any(inside(b, x, -20, z) for b in allm)
            row += 'X' if (t and m) else ('T' if t else ('M' if m else '.'))
        out.append('   z %2d |%s|' % (z, row))
    # motor <-> tray distance / interference
    c = adsk.core.ObjectCollection.create()
    for b in allm: c.add(b)
    c.add(tray); r = des.analyzeInterference(des.createInterferenceInput(c))
    vol = sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0
    c2 = adsk.core.ObjectCollection.create()
    for b in allm: c2.add(b)
    r2 = des.analyzeInterference(des.createInterferenceInput(c2)); self_v = sum(r2.item(k).interferenceBody.volume for k in range(r2.count))*1000 if r2 else 0
    out.append('motor+tray interference %.2f mm3 minus motor self-overlap %.2f = %.2f; min distance motor body <-> tray %.2f' % (vol, self_v, vol - self_v, min(dist(b, tray) for b in allm)))
    out.append('motor occurrence transform translation: %s' % [round(v*10, 2) for v in (mo.transform.translation.x, mo.transform.translation.y, mo.transform.translation.z)])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1000:])
  print('\n'.join(out))
