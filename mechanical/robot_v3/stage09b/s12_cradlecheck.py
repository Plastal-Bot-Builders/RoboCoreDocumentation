import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument
  des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
  try:
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def cradle():
        o = occ('Battery cradle'); c = o.component; b = max((c.bRepBodies.item(k) for k in range(c.bRepBodies.count)), key=lambda b: b.volume); return b.createForAssemblyContext(o)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    pts = [(x, y, z) for x in (24, 26, 28, 28.8) for y in (-62, -58, -55, -51, -47, -44, -40, -20, 0, 10, 20, 27) for z in (12, 15, 19, 25, 30, 32.5)]
    res = {}
    for label, pos in (('checkpoint 1881', 1881), ('before my cuts 1986', 1986), ('now', des.timeline.count)):
        des.timeline.markerPosition = pos; adsk.doEvents()
        cb = cradle(); res[label] = (round(cb.volume, 3), set(p for p in pts if inside(cb, *p)))
        out.append('%s: volume %.3f, solid probes %d of %d' % (label, cb.volume, len(res[label][1]), len(pts)))
    des.timeline.markerPosition = des.timeline.count; adsk.doEvents()
    a, b, c = res['checkpoint 1881'][1], res['before my cuts 1986'][1], res['now'][1]
    out.append('probes solid at the checkpoint but not before my cuts (would be damage): %s' % sorted(a - b))
    out.append('probes solid before my cuts but not now (my plug zones): %s' % sorted(b - c))
    out.append('probes gained: %s' % sorted((c - b) | (b - a)))
    out.append('marker restored to %d; modified %s' % (des.timeline.markerPosition, doc.isModified))
  except Exception:
    try: des.timeline.markerPosition = des.timeline.count
    except Exception: pass
    out.append('FAILED:\n' + traceback.format_exc()[-1000:])
  print('\n'.join(out))
