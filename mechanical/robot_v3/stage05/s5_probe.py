import adsk.core, adsk.fusion, traceback, math, re
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    brd = occs('RoboCore_V2')[0]
    pcb = next(brd.childOccurrences.item(q) for q in range(brd.childOccurrences.count) if brd.childOccurrences.item(q).name.startswith('RoboCore_V2_PCB'))
    pb = pcb.component.bRepBodies.item(0).createForAssemblyContext(pcb)
    out.append('PCB body %s vol %.2f faces %d' % (pcb.name, pb.volume, pb.faces.count))
    holes = sorted(set((round(f.geometry.origin.x*10, 2), round(f.geometry.origin.y*10, 2), round(f.geometry.radius*20, 2)) for f in pb.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.axis.z) > 0.9))
    out.append('PCB cylindrical faces (x, y, dia): %s' % holes)
    zs = sorted(set(round(f.geometry.origin.z*10, 2) for f in pb.faces if isinstance(f.geometry, adsk.core.Plane) and abs(f.geometry.normal.z) > 0.9))
    out.append('PCB planar z levels: %s' % zs)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    # corners: scan near each corner at 0.5 mm
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        pts = [(sx*(34 - a*0.5), sy*(30 - b*0.5)) for a in range(0, 12) for b in range(0, 12) if inside(pb, sx*(34 - a*0.5), sy*(30 - b*0.5), 52.75)]
        out.append('corner (%d,%d): outermost PCB points |x| max %.1f at |y| %.1f; |y| max %.1f at |x| %.1f' % (sx, sy, max(abs(p[0]) for p in pts), abs([p for p in pts if abs(p[0]) == max(abs(q[0]) for q in pts)][0][1]), max(abs(p[1]) for p in pts), abs([p for p in pts if abs(p[1]) == max(abs(q[1]) for q in pts)][0][0])))
    # bodies below the PCB bottom (z < 52) in the board
    low = []
    for q in range(brd.childOccurrences.count):
        ch = brd.childOccurrences.item(q)
        for k in range(ch.component.bRepBodies.count):
            b = ch.component.bRepBodies.item(k).createForAssemblyContext(ch)
            try:
                if b.volume > 0.005 and b.boundingBox.minPoint.z*10 < 51.9: low.append((re.sub(r':\d+$', '', ch.name)[:30], round(b.boundingBox.minPoint.z*10, 1)))
            except Exception: pass
    out.append('board bodies reaching below z 51.9: %s' % sorted(set(low)))
    # chords near the board corners: plan z 47..52 rows x 26..40 step 1, cols y -44..44 step 2 at z 50; and wall inner face x
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def tin(x, y, z): return tb.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    for z in (47, 50, 51.5):
        out.append('--- tray plan z %.1f: rows x 26..40, cols y -46..46 step 2' % z)
        for x in range(26, 41): out.append('   x %2d |%s|' % (x, ''.join('#' if tin(x, y, z) else '.' for y in range(-46, 47, 2))))
    xin = next((33.0 + k*0.05 for k in range(0, 40) if tin(33.0 + k*0.05, 0, 50)), None)
    out.append('wall R inner face at (y 0, z 50): %.2f; chord top: %s' % (xin, next((52.5 - k*0.1 for k in range(0, 30) if tin(36.2, 0, 52.5 - k*0.1)), None)))
    # rear post / front post extents at z 30..52 (for tie slots): section at x 36.2, y -52..-40 and y 26..44
    for (y0, y1, lab) in ((-52, -38, 'rear post'), (24, 46, 'front post')):
        out.append('--- wall R %s section x 36.2: rows z 52..20 step 2, cols y %d..%d' % (lab, y0, y1))
        for z in range(52, 19, -2): out.append('   z %2d |%s|' % (z, ''.join('#' if tin(36.2, y, z) else '.' for y in range(y0, y1 + 1))))
    # upper bridge pads and bar relative to the board underside
    ub = occs('Upper bridge')[0]; ubb = ub.component.bRepBodies.item(0).createForAssemblyContext(ub); bb = ubb.boundingBox
    out.append('upper bridge box x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    out.append('upper bridge plan z 45 (pads): rows x 24..36, cols y -40..-20 step 1')
    for x in range(24, 37): out.append('   x %2d |%s|' % (x, ''.join('#' if inside(ubb, x, y, 45) else '.' for y in range(-40, -19))))
    # checkpoint
    has = any(tray.component.features.extrudeFeatures.item(i).name.startswith('Stage 05') for i in range(tray.component.features.extrudeFeatures.count))
    if not has:
        try: doc.save('Stage 05 checkpoint: before the electronics mounting and cable management work'); out.append('checkpoint saved (timeline %d, tray %.3f)' % (des.timeline.count, tb.volume))
        except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
