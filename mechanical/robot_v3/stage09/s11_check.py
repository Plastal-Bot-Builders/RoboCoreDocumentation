import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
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
                    if b.volume > 0.0001: res.append((path + '/' + c.bRepBodies.item(q).name, b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name)
        walk(o, o.name); return res
    def big(o): return max((b for _, b in bodies(o)), key=lambda b: b.volume)
    out.append('timeline %d, modified %s, name %s' % (des.timeline.count, doc.isModified, doc.name))
    tb = big(occ('Tray')); cr = big(occ('Battery cradle')); sb = big(occ('Servo bridge')); ab = big(occ('Arm'))
    out.append('volumes: tray %.2f cradle %.2f bridge %.2f arm %.2f' % (tb.volume, cr.volume, sb.volume, ab.volume))
    # Fred's edits present?
    ys = [36 + k*0.05 for k in range(0, 201) if inside(tb, 30.5, 36 + k*0.05, 24.0)]
    out.append('side tie at (30.5, z24): y %.2f..%.2f (%.2f thick)' % (min(ys), max(ys), max(ys)-min(ys)+0.05))
    for z in (20, 25, 30, 35, 38, 40, 45, 50):
        ys = [36 + k*0.05 for k in range(0, 201) if inside(tb, 25.5, 36 + k*0.05, z)]
        out.append('   rear post at x 25.5 z %d: y %.2f..%.2f' % (z, min(ys), max(ys)) if ys else '   z %d none' % z)
    out.append('floor at (0,-40,12.5) %s (0,60,12.5) %s; cradle box %s' % (inside(tb, 0, -40, 12.5), inside(tb, 0, 60, 12.5), box(cr)))
    # pivot axis from cylindrical faces
    def cyl_faces(b, rad_lo, rad_hi, axis='x'):
        res = []
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder):
                r = g.radius*10
                if rad_lo <= r <= rad_hi and abs(getattr(g.axis, axis)) > 0.99:
                    bb = f.boundingBox; res.append((round(r, 3), round(g.origin.y*10, 3), round(g.origin.z*10, 3), round(bb.minPoint.x*10, 2), round(bb.maxPoint.x*10, 2)))
        return sorted(set(res))
    out.append('tray cylinders near the pivot (r, y, z, x0, x1): %s' % [c for c in cyl_faces(tb, 2.0, 3.0) if abs(c[1]-64) < 1 and abs(c[2]-77) < 1])
    out.append('arm cylinders about x (r, y, z, x0, x1): %s' % [c for c in cyl_faces(ab, 0.8, 20) if abs(c[1]-64) < 1 and abs(c[2]-77) < 1])
    hb = big(occ('Shoulder horn')); out.append('horn cylinders: %s' % cyl_faces(hb, 0.8, 5))
    pin = big(occ('Shoulder pivot pin')); out.append('pin cylinders: %s box %s' % (cyl_faces(pin, 1, 3), box(pin)))
    sv = occ('MG90S:1')
    for name, b in bodies(sv): out.append('   servo body %s vol %.3f box %s' % (name[-40:], b.volume, box(b)))
    ax = [b for n, b in bodies(sv) if 'axe' in n.lower()]
    if ax: out.append('servo shaft cylinders: %s' % cyl_faces(ax[0], 1, 4))
    # right cheek profile near the pivot: maps at several x
    for xx in (15.0, 16.0, 18.0, 19.0, 19.5, 20.0, 20.5):
        out.append('arm slice x %.1f (y 56..72 step 0.5, z 85..69 step 1):' % xx)
        for z in range(85, 68, -1): out.append('   z %2d |%s|' % (z, ''.join('#' if inside(ab, xx, 56 + k*0.5, z) else '.' for k in range(0, 33))))
    # x-scan along the axis at radii
    for r in (0.0, 1.0, 1.3, 1.8, 2.3, 2.8, 3.5, 4.5, 6.0):
        xs = [10 + k*0.1 for k in range(0, 200) if inside(ab, 10 + k*0.1, 64.0, 77.0 + r)]
        runs = []
        for v in xs:
            if runs and abs(v - runs[-1][1] - 0.1) < 1e-6: runs[-1][1] = v
            else: runs.append([v, v])
        out.append('arm solid along x at r %.1f (z+): %s' % (r, [(round(a, 1), round(b, 1)) for a, b in runs]))
    for r in (0.0, 2.0, 2.6, 2.8, 3.5, 5.0, 7.0, 8.5):
        xs = [22 + k*0.1 for k in range(0, 80) if inside(tb, 22 + k*0.1, 64.0, 77.0 + r)]
        out.append('tray solid along x at r %.1f (z+): %s' % (r, (round(min(xs), 1), round(max(xs), 1)) if xs else None))
    # upright boss outline around the right bore: radius of solid in several directions at x 25.5
    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        rs = [k*0.1 for k in range(0, 150) if inside(tb, 25.5, 64 + k*0.1*math.cos(math.radians(ang)), 77 + k*0.1*math.sin(math.radians(ang)))]
        out.append('   right upright solid at %3d deg: r %.1f..%.1f' % (ang, min(rs), max(rs)) if rs else '   %d none' % ang)
    # servo screws refs
    for nm in ('Screw M2x8 (shoulder horn centre)', 'Screws M2x8 (shoulder servo tabs)', 'Screws M2x5 (boom to horn)'):
        for n, b in bodies(occ(nm)): out.append('   ref %s: cyl %s box %s' % (nm[:28], cyl_faces(b, 0.5, 3), box(b)))
    # bridge map at x -10 (y 40..76, z 82..52) and plate slot
    out.append('bridge slice at x -10 (y 40..76 step 1, z 82..52): B bridge, S servo')
    svb = [b for _, b in bodies(sv)]
    for z in range(82, 51, -2): out.append('   z %2d |%s|' % (z, ''.join('B' if inside(sb, -10, y, z) else ('S' if any(inside(b, -10, y, z) for b in svb) else '.') for y in range(40, 77))))
    out.append('bridge slice at z 66 (x -24..24, y 40..76): B/S')
    for y in range(76, 39, -2): out.append('   y %2d |%s|' % (y, ''.join('B' if inside(sb, x, y, 66) else ('S' if any(inside(b, x, y, 66) for b in svb) else '.') for x in range(-24, 25))))
    # occurrences list (names) for the joints plan
    out.append('root occurrences: ' + '; '.join('%s%s' % ('' if root.occurrences.item(i).isLightBulbOn else '~', root.occurrences.item(i).name[:30]) for i in range(root.occurrences.count)))
    ok = doc.save('Stage 09 implementation checkpoint: before the shoulder bearing, servo saddle, upright tie and joints')
    out.append('checkpoint saved %s, timeline %d' % (ok, des.timeline.count))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
