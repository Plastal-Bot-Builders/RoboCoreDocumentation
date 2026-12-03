import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    hc = occs('HCSR04')[0]; bodies = []
    def collect(o):
        for q in range(o.component.bRepBodies.count): bodies.append(o.component.bRepBodies.item(q).createForAssemblyContext(o))
        for q in range(o.childOccurrences.count): collect(o.childOccurrences.item(q))
    collect(hc)
    def sin(x, y, z): return any(b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment for b in bodies)
    out.append('--- sensor back side (current pose, PCB back face y 67.0): occupancy at y 66.0 / 64.5 / 63.0, rows z 48..19, cols x -23..23')
    for y in (66.0, 64.5, 63.0):
        out.append('  y %.1f' % y)
        for z in range(48, 18, -1): out.append('   z %2d |%s|' % (z, ''.join('#' if sin(x, y, z) else '.' for x in range(-23, 24))))
    out.append('--- sensor front side at y 69.5 (0.9 ahead of the front face): rows z 48..19, cols x -23..23')
    for z in range(48, 18, -1): out.append('   z %2d |%s|' % (z, ''.join('#' if sin(x, 69.5, z) else '.' for x in range(-23, 24))))
    out.append('--- PCB edges: scan at y 67.8 (in the PCB): x extent at z 30: %s..%s ; z extent at x 0: %s..%s' % (
        min(x/2 for x in range(-50, 51) if sin(x/2, 67.8, 30)), max(x/2 for x in range(-50, 51) if sin(x/2, 67.8, 30)),
        min(z/2 for z in range(30, 100) if sin(0, 67.8, z/2)), max(z/2 for z in range(30, 100) if sin(0, 67.8, z/2))))
    out.append('--- header pins: at y 65.8 x -5..5 step 0.5 at z 45: %s' % ''.join('#' if sin(-5 + k*0.5, 65.8, 45) else '.' for k in range(0, 21)))
    out.append('    pin tops: z scan at (x -3.8, y 65.8): top %s' % max((z/10 for z in range(400, 520) if sin(-3.8, 65.8, z/10)), default=None))
    out.append('    header body y range at (x 0, z 42): %s' % ''.join('#' if sin(0, 60 + k*0.5, 42) else '.' for k in range(0, 30)))
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def tin(x, y, z): return tb.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('--- upright R front face y at x 25.5 for z 20..52 step 2 (first empty y from 60 step 0.25):')
    for z in range(20, 53, 2):
        yf = next((60 + k*0.25 for k in range(0, 60) if not tin(25.5, 60 + k*0.25, z)), None); out.append('   z %2d: front face y %s' % (z, yf))
    out.append('--- crossbar: at x 0 / 15 / 20: y extent at z 12.5: %s' % [(x, min((50 + k*0.25 for k in range(0, 60) if tin(x, 50 + k*0.25, 12.5)), default=None), max((50 + k*0.25 for k in range(0, 60) if tin(x, 50 + k*0.25, 12.5)), default=None)) for x in (0, 15, 20, 22)])
    out.append('    floor at (+-15, 56.75) z 10.5..14.5 solid: %s %s; crossbar top z at (15,56.75): %s' % (tin(15, 56.75, 12.5), tin(-15, 56.75, 12.5), max((10 + k*0.1 for k in range(0, 60) if tin(15, 56.75, 10 + k*0.1)), default=None)))
    br = occs('Front caster bridge')[0]; bb = br.component.bRepBodies.item(0).createForAssemblyContext(br)
    def bin_(x, y, z): return bb.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('--- caster bridge top z at (0,70), (0,65), (20,70), (-18,66): %s' % [(x, y, max((14 + k*0.1 for k in range(0, 80) if bin_(x, y, 14 + k*0.1)), default=None)) for (x, y) in ((0, 70), (0, 65), (20, 70), (-18, 66), (18, 64.5))])
    out.append('    bridge plan at z 20: rows y 84..62 step 2, cols x -50..50 step 2')
    for y in range(84, 61, -2): out.append('   y %2d |%s|' % (y, ''.join('#' if bin_(x, y, 20) else '.' for x in range(-50, 51, 2))))
    sb = occs('Servo bridge')[0]; sbb = sb.component.bRepBodies.item(0).createForAssemblyContext(sb); b3 = sbb.boundingBox
    out.append('--- servo bridge box x %.2f..%.2f y %.1f..%.1f z %.1f..%.1f' % (b3.minPoint.x*10, b3.maxPoint.x*10, b3.minPoint.y*10, b3.maxPoint.y*10, b3.minPoint.z*10, b3.maxPoint.z*10))
    out.append('    servo bridge plate bottom at (4.75, 70): %s' % min((50 + k*0.1 for k in range(0, 60) if sbb.pointContainment(P(0.475, 7.0, (50 + k*0.1)/10)) == adsk.fusion.PointContainment.PointInsidePointContainment), default=None))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
