import adsk.core, adsk.fusion, traceback, math, re
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    out.append('doc %s timeline %d modified %s' % (doc.name, des.timeline.count, doc.isModified))
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def fmt(t): return 'x %6.1f..%6.1f y %6.1f..%6.1f z %5.1f..%5.1f' % t
    brd = occs('RoboCore_V2')[0]
    out.append('--- controller board occurrence %s: visible %s, transform %s' % (brd.name, brd.isLightBulbOn, [round(v, 3) for v in brd.transform2.asArray()]))
    # the board's own bodies (PCB) and children
    for q in range(brd.component.bRepBodies.count):
        b = brd.component.bRepBodies.item(q); bp = b.createForAssemblyContext(brd)
        try: vol = bp.volume
        except Exception: vol = -1
        out.append('   board body %-20s vol %7.2f %s faces %d' % (b.name[:20], vol, fmt(box(bp)), bp.faces.count))
        if vol > 2:   # the PCB: holes = cylindrical faces with axis z
            holes = []
            for f in bp.faces:
                g = f.geometry
                if isinstance(g, adsk.core.Cylinder) and abs(g.axis.z) > 0.9 and g.radius*20 < 8:
                    holes.append((round(g.origin.x*10, 2), round(g.origin.y*10, 2), round(g.radius*20, 2)))
            holes = sorted(set(holes))
            out.append('   PCB cylindrical faces (x, y, dia) up to d8: %s' % holes)
            zs = sorted(set(round(f.geometry.origin.z*10, 2) for f in bp.faces if isinstance(f.geometry, adsk.core.Plane) and abs(f.geometry.normal.z) > 0.9))
            out.append('   PCB planar z levels: %s' % zs)
            # outline corners: plan at z mid, scan x at several y
            zc = (box(bp)[4] + box(bp)[5]) / 2
            def inside(x, y, z): return bp.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
            for y in (-29.5, -28, -20, 0, 20, 28, 29.4):
                xs = [x for x in range(-40, 41) if inside(x, y, zc)]
                out.append('   outline at y %5.1f: x %s..%s' % (y, min(xs) if xs else None, max(xs) if xs else None))
            for x in (-33, -30, 0, 30, 33):
                ys = [y for y in range(-40, 41) if inside(x, y, zc)]
                out.append('   outline at x %5.1f: y %s..%s' % (x, min(ys) if ys else None, max(ys) if ys else None))
    # children grouped by footprint name
    groups = {}
    for q in range(brd.childOccurrences.count):
        ch = brd.childOccurrences.item(q); nm = re.sub(r':\d+$', '', ch.name)
        bbs = []
        for k in range(ch.component.bRepBodies.count):
            b = ch.component.bRepBodies.item(k).createForAssemblyContext(ch)
            try:
                if b.volume > 0.005: bbs.append(box(b))
            except Exception: pass
        if not bbs: continue
        t = (min(b[0] for b in bbs), max(b[1] for b in bbs), min(b[2] for b in bbs), max(b[3] for b in bbs), min(b[4] for b in bbs), max(b[5] for b in bbs))
        groups.setdefault(nm, []).append(t)
    keys = [k for k in groups if any(s in k for s in ('USB', 'XT30', 'JST', 'PinHeader', 'PinSocket', 'SW', 'BUZ', 'ESP32', 'LED-SMD', 'SOD', 'Bourns', 'WQFN', 'QFN', 'VSON', 'LGA'))]
    out.append('--- connectors / modules on the board (footprint: n, overall box):')
    for k in sorted(groups):
        if k in keys or len(groups[k]) <= 4:
            for t in groups[k]: out.append('   %-44s %s' % (k[:44], fmt(t)))
    # line sensor board
    ls = occs('RoboCore_LineSensor')[0]
    out.append('--- line sensor occurrence visible %s' % ls.isLightBulbOn)
    for q in range(ls.childOccurrences.count):
        ch = ls.childOccurrences.item(q)
        if any(s in ch.name for s in ('PCB', 'JST', 'TCRT', 'SRSS')):
            for k in range(ch.component.bRepBodies.count):
                b = ch.component.bRepBodies.item(k).createForAssemblyContext(ch)
                if b.volume > 0.01: out.append('   %-40s %s' % (ch.name[:40], fmt(box(b))))
            if 'PCB' in ch.name:
                b = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
                holes = sorted(set((round(f.geometry.origin.x*10, 1), round(f.geometry.origin.y*10, 1), round(f.geometry.radius*20, 2)) for f in b.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.axis.z) > 0.9 and f.geometry.radius*20 < 8))
                out.append('   line sensor PCB holes: %s' % holes)
    # line sensor bosses on the tray: plan at z 13 near the sensor PCB (x -32..32, y 26..56)
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def tin(x, y, z): return tb.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('--- tray plan under/around the line sensor at z 11.5 and 13.5 (rows y 56..26 step 2, cols x -32..32 step 2)')
    for z in (11.5, 13.5):
        out.append('  z %.1f' % z)
        for y in range(56, 25, -2): out.append('   y %3d |%s|' % (y, ''.join('#' if tin(x, y, z) else '.' for x in range(-32, 33, 2))))
    # motor encoder connectors + servo cable exit
    for nm in ('DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2'):
        o = occs(nm)[0]
        for q in range(o.childOccurrences.count):
            ch = o.childOccurrences.item(q)
            if 'S3B' in ch.name or 'PCB' in ch.name:
                bbs = [box(ch.component.bRepBodies.item(k).createForAssemblyContext(ch)) for k in range(ch.component.bRepBodies.count)]
                t = (min(b[0] for b in bbs), max(b[1] for b in bbs), min(b[2] for b in bbs), max(b[3] for b in bbs), min(b[4] for b in bbs), max(b[5] for b in bbs))
                out.append('   %s / %-28s %s' % (nm[-1], ch.name[:28], fmt(t)))
    sv = occs('MG90S:1')[0]
    for q in range(sv.childOccurrences.count):
        ch = sv.childOccurrences.item(q)
        if ch.name.startswith(('Tube', 'Cylindre')) and ch.name in ('Tube:1',):
            out.append('   servo cable (Tube) %s' % fmt(box(ch.component.bRepBodies.item(0).createForAssemblyContext(ch))))
    # space above the chords / around the board: what else is at z 46..66 within x +-40, y -36..36 (coarse)
    others = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).isLightBulbOn and not root.occurrences.item(i).name.startswith(('Tray', 'RoboCore_V2'))]
    def any_in(x, y, z):
        for o in others:
            for q in range(o.component.bRepBodies.count):
                b = o.component.bRepBodies.item(q)
                if b.isLightBulbOn and b.createForAssemblyContext(o).pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment: return o.name[:14]
        return None
    out.append('--- tray plan at z 50 (chord level) rows y 44..-44 step 4, cols x -40..40 step 2')
    for y in range(44, -45, -4): out.append('   y %3d |%s|' % (y, ''.join('#' if tin(x, y, 50) else '.' for x in range(-40, 41, 2))))
    out.append('--- other parts at z 56 (just above the board) rows y 44..-44 step 4, cols x -40..40 step 4')
    for y in range(44, -45, -4): out.append('   y %3d |%s|' % (y, ''.join('#' if any_in(x, y, 56) else '.' for x in range(-40, 41, 4))))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
