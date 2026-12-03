import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0002: res.append((path + '/' + c.bRepBodies.item(q).name, b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name[:26])
        walk(o, ''); return res
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    cr = [b for _, b in bodies(occ('Battery cradle'))]; cells = [b for _, b in bodies(occ('Battery cells'))]; tray = [b for _, b in bodies(occ('Tray'))][0]
    for mo in ('DG01D-E motor with encoder:2', 'DG01D-E motor with encoder:1'):
        o = occ(mo); bs = bodies(o)
        out.append('--- %s: %d bodies' % (mo, len(bs)))
        for n, b in sorted(bs, key=lambda t: box(t[1])[0] if 'encoder:2' in mo else -box(t[1])[1]):
            bx = box(b); out.append('   %-44s vol %7.3f box %s  cradle %.2f cells %.2f tray %.2f' % (n[-44:], b.volume, bx, min(dist(b, c) for c in cr), min(dist(b, c) for c in cells), dist(b, tray)))
    # inner-end geometry: probe the right motor at its inner end
    o = occ('DG01D-E motor with encoder:2'); bs = [b for _, b in bodies(o)]
    out.append('right motor inner-end solid map (x 28..40 step 0.5 across, z 16..42 step 2 down) at y -20 and at y -5 and y 10:')
    for yy in (-20, -5, 5, 12):
        out.append('  y %d' % yy)
        for z in range(42, 14, -2): out.append('   z %2d |%s|' % (z, ''.join('M' if any(inside(b, 28 + k*0.5, yy, z) for b in bs) else ('C' if any(inside(c, 28 + k*0.5, yy, z) for c in cr) else ('T' if inside(tray, 28 + k*0.5, yy, z) else '.')) for k in range(0, 25))))
    out.append('cradle wall at (x, y 0, z 25): %s' % ''.join('C' if any(inside(c, 26 + k*0.25, 0, 25) for c in cr) else '.' for k in range(0, 24)))
    out.append('cradle box %s; cells boxes %s' % ([box(b) for b in cr], [box(b) for b in cells]))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
