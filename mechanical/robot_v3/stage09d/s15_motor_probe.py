import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; mm = app.measureManager
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o):
        res = []
        def walk(oc):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0002: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    tray = max(bodies(occ('Tray')), key=lambda b: b.volume)
    for sgn, nm in ((1, 'DG01D-E motor with encoder:2'), (-1, 'DG01D-E motor with encoder:1')):
        allm = bodies(occ(nm))
        for xx in (38.5, 39.5, 40.5, 41.2):
            out.append('--- %s motor solid at x %.1f (y -32..16 step 1, z 42..14 step 2): M motor, T tray' % ('right' if sgn > 0 else 'left', sgn*xx))
            for z in range(42, 13, -2): out.append('   z %2d |%s|' % (z, ''.join('M' if any(inside(b, sgn*xx, y, z) for b in allm) else ('T' if inside(tray, sgn*xx, y, z) else '.') for y in range(-32, 17))))
        # inner-most x of the motor near the holes region and the gearbox face
        xs = [k*0.1 for k in range(300, 620) if any(inside(b, sgn*k*0.1, -20.0, 28.0) for b in allm)]
        out.append('motor solid along x at (y -20, z 28): %.1f..%.1f' % (sgn*min(xs), sgn*max(xs)) if xs else 'none')
        xs = [k*0.1 for k in range(300, 620) if any(inside(b, sgn*k*0.1, 0.0, 28.0) for b in allm)]
        out.append('motor solid along x at (y 0, z 28) [shaft line]: %s' % ([round(sgn*v, 1) for v in (min(xs), max(xs))] if xs else None))
        # wall holes full extent along x at (y -20, z 19.1) and (y -20, z 36.9)
        for z in (19.1, 36.9):
            xs = [k*0.1 for k in range(300, 420) if inside(tray, sgn*k*0.1, -20.0, z)]
            out.append('tray solid along x at (y -20, z %.1f): %s (hole open where the wall is absent)' % (z, [round(sgn*v, 1) for v in (min(xs), max(xs))] if xs else 'none -> through hole'))
            ys = [-25 + k*0.1 for k in range(0, 101) if inside(tray, sgn*36.0, -25 + k*0.1, z)]
            gaps = [round(-25 + k*0.1, 1) for k in range(0, 101) if not inside(tray, sgn*36.0, -25 + k*0.1, z)]
            out.append('   wall at x %.0f z %.1f: open y %s..%s' % (sgn*36, z, min(gaps) if gaps else None, max(gaps) if gaps else None))
    # wheel inner faces
    for nm in ('Wheel (3):2', 'Wheel (3):1'):
        bb = max(bodies(occ(nm)), key=lambda b: b.volume).boundingBox; out.append('%s x %.1f..%.1f' % (nm, bb.minPoint.x*10, bb.maxPoint.x*10))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
