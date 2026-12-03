import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    hc = occs('HCSR04')[0]
    out.append('HC-SR04 occurrence %s visible %s, transform %s' % (hc.name, hc.isLightBulbOn, [round(v, 3) for v in hc.transform2.asArray()]))
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def fmt(t): return 'x %6.1f..%6.1f y %6.1f..%6.1f z %5.1f..%5.1f' % t
    def walk(o, depth):
        for q in range(o.component.bRepBodies.count):
            b = o.component.bRepBodies.item(q); bp = b.createForAssemblyContext(o)
            try: vol = bp.volume
            except Exception: vol = -1
            out.append('  %s%-26s %-10s vol %6.2f %s faces %d' % ('  '*depth, o.name[:26], b.name[:10], vol, fmt(box(bp)), bp.faces.count))
            cyl = sorted(set((round(f.geometry.radius*20, 2), 'x' if abs(f.geometry.axis.x) > .9 else 'y' if abs(f.geometry.axis.y) > .9 else 'z', round(f.geometry.origin.x*10, 1), round(f.geometry.origin.y*10, 1), round(f.geometry.origin.z*10, 1)) for f in bp.faces if isinstance(f.geometry, adsk.core.Cylinder)))
            big = [c for c in cyl if c[0] >= 1.5]
            out.append('      cylinders (dia, axis, origin) d>=1.5: %s' % big[:30])
            pl = sorted(set(round(f.geometry.origin.y*10, 2) for f in bp.faces if isinstance(f.geometry, adsk.core.Plane) and abs(f.geometry.normal.y) > .9))
            out.append('      planar faces normal y at y: %s' % pl[:12])
        for q in range(o.childOccurrences.count): walk(o.childOccurrences.item(q), depth + 1)
    walk(hc, 0)
    # sections of the whole sensor: side (x=0) and plan at the transducer centre
    bodies = []
    def collect(o):
        for q in range(o.component.bRepBodies.count): bodies.append(o.component.bRepBodies.item(q).createForAssemblyContext(o))
        for q in range(o.childOccurrences.count): collect(o.childOccurrences.item(q))
    collect(hc)
    def inside(x, y, z): return any(b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment for b in bodies)
    out.append('--- sensor side section at x 0: rows z 90..40 step 1, cols y 55..95 step 0.5')
    for z in range(90, 39, -1): out.append('z %2d |%s|' % (z, ''.join('#' if inside(0, 55 + k*0.5, z) else '.' for k in range(0, 81))))
    out.append('--- sensor side section at x -13 (transducer): rows z 90..40 step 1, cols y 55..95 step 0.5')
    for z in range(90, 39, -1): out.append('z %2d |%s|' % (z, ''.join('#' if inside(-13, 55 + k*0.5, z) else '.' for k in range(0, 81))))
    out.append('--- sensor front elevation at y 66 (through the cans): rows z 84..44 step 1, cols x -26..26 step 1')
    for z in range(84, 43, -1): out.append('z %2d |%s|' % (z, ''.join('#' if inside(x, 66, z) else '.' for x in range(-26, 27))))
    out.append('--- sensor PCB plan at z 64 (PCB mid-height): cols x -26..26 step 1, rows y 72..58 step 0.5')
    for k in range(0, 29): out.append('y %5.1f |%s|' % (72 - k*0.5, ''.join('#' if inside(x, 72 - k*0.5, 64) else '.' for x in range(-26, 27))))
    # checkpoint
    tray = occs('Tray')[0]
    has = any(tray.component.features.extrudeFeatures.item(i).name.startswith('Stage 06') for i in range(tray.component.features.extrudeFeatures.count))
    if not has:
        try: doc.save('Stage 06 checkpoint: before the ultrasonic housing and front-end integration'); out.append('checkpoint saved (timeline %d)' % des.timeline.count)
        except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
