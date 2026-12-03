import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; mm = app.measureManager
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    fb = body(occ('Front caster bridge')); sb = body(occ('Rear caster saddle')); tb = body(occ('Tray')); hs = body(occ('Ultrasonic housing'))
    out.append('bridge box %s vol %.2f; saddle box %s vol %.2f' % (box(fb), fb.volume, box(sb), sb.volume))
    for nm in ('Caster REF front', 'Caster REF rear'):
        o = occ(nm); out.append('%s: lightbulb %s, bodies %s' % (nm, o.isLightBulbOn, [(o.component.bRepBodies.item(q).name, box(o.component.bRepBodies.item(q).createForAssemblyContext(o))) for q in range(o.component.bRepBodies.count)]))
    for lbl, b, y0 in (('bridge', fb, 73.0), ('saddle', sb, -82.5)):
        out.append('--- %s slice at y %.1f (x -20..20 step 1, z 24..0): # part, T tray, H housing' % (lbl, y0))
        for z in range(24, -1, -1): out.append('   z %2d |%s|' % (z, ''.join('#' if inside(b, x, y0, z) else ('T' if inside(tb, x, y0, z) else ('H' if inside(hs, x, y0, z) else '.')) for x in range(-20, 21))))
        out.append('--- %s slice at x 0 (y %.0f..%.0f step 1, z 24..0)' % (lbl, y0 - 14, y0 + 14))
        for z in range(24, -1, -1): out.append('   z %2d |%s|' % (z, ''.join('#' if inside(b, 0, y0 - 14 + k, z) else ('T' if inside(tb, 0, y0 - 14 + k, z) else ('H' if inside(hs, 0, y0 - 14 + k, z) else '.')) for k in range(0, 29))))
        out.append('--- %s top view at z 19 (x -20..20, y %.0f..%.0f): holes / pockets' % (lbl, y0 - 14, y0 + 14))
        for k in range(28, -1, -2): out.append('   y %5.1f |%s|' % (y0 - 14 + k, ''.join('#' if inside(b, x, y0 - 14 + k, 19) else '.' for x in range(-20, 21))))
    # what is above the bridge span at (0,73): housing bottom
    zs = [z*0.1 for z in range(200, 300) if inside(hs, 0, 73, z*0.1)]
    out.append('housing solid above (0,73): z from %.1f' % (min(zs) if zs else -1))
    zs = [z*0.1 for z in range(200, 300) if inside(hs, 0, 80, z*0.1)]; out.append('housing solid above (0,80): z from %.1f' % (min(zs) if zs else -1))
    # tray below/near the rear saddle at (0,-82.5)
    out.append('tray at (0,-82.5,z): %s' % ''.join('T' if inside(tb, 0, -82.5, z) else '.' for z in range(0, 25)))
    out.append('tray at (0,73,z): %s' % ''.join('T' if inside(tb, 0, 73, z) else '.' for z in range(0, 25)))
    # my provisional hardware occurrences to remove later
    out.append('provisional hardware: %s' % [root.occurrences.item(i).name[:40] for i in range(root.occurrences.count) if 'PROVISIONAL caster' in root.occurrences.item(i).name])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
