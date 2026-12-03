import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    out.append('doc %s, timeline %d, modified %s' % (doc.name, des.timeline.count, doc.isModified))
    for k in range(1318, min(des.timeline.count, 1345)):
        it = des.timeline.item(k)
        try: e = it.entity; nm = e.name; typ = e.objectType.split('::')[-1]
        except Exception: nm, typ = '?', '?'
        extra = ''
        try:
            if typ == 'ExtrudeFeature': extra = ' op=%s' % e.operation
        except Exception: pass
        out.append('  %4d %-16s %s%s' % (k, typ, nm[:80], extra))
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray')); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('tray %.3f cm3; rail region at x 25.5: rows z 72..44 step 1, cols y 40..66 step 0.5' % tb.volume)
    for z in range(72, 43, -1):
        out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, 25.5, 40 + k*0.5, z) else '.' for k in range(0, 53))))
    out.append('same at x -25.5, z 70..50 step 2')
    for z in range(70, 49, -2):
        out.append('z %2d |%s|' % (z, ''.join('#' if inside(tb, -25.5, 40 + k*0.5, z) else '.' for k in range(0, 53))))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-500:])
  print('\n'.join(out))
