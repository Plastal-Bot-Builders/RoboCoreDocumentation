import adsk.core, adsk.fusion, traceback, math, sys
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    FO = adsk.fusion.FeatureOperations; JOIN = FO.JoinFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def abody(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    sv = occ('MG90S:1'); case = None
    for q in range(sv.childOccurrences.count):
        ch = sv.childOccurrences.item(q)
        if ch.name.startswith('base'): case = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
    bro = occ('Servo bridge'); brc = bro.component; brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume); brA = brn.createForAssemblyContext(bro)
    # measure the case: y faces at x -10 / z 77 and z 72; bottom at several (x, y); x end at z 72 / y 58
    def span(pred, lo, hi, step):
        v = [lo + k*step for k in range(int((hi-lo)/step) + 1) if pred(lo + k*step)]; return (round(min(v), 2), round(max(v), 2)) if v else None
    out.append('case y-span at (x-10, z77): %s; at (x-10, z72): %s; at (x-16, z72): %s' % (span(lambda y: inside(case, -10, y, 77), 40, 76, 0.05), span(lambda y: inside(case, -10, y, 72), 40, 76, 0.05), span(lambda y: inside(case, -16, y, 72), 40, 76, 0.05)))
    out.append('case z-span at (x-10, y58): %s; (x-16, y50): %s; (x-4, y50): %s' % (span(lambda z: inside(case, -10, 58, z), 68, 86, 0.05), span(lambda z: inside(case, -16, 50, z), 68, 86, 0.05), span(lambda z: inside(case, -4, 50, z), 68, 86, 0.05)))
    out.append('case x-span at (y58, z72): %s; (y50, z72): %s; (y50, z80): %s' % (span(lambda x: inside(case, x, 58, 72), -20, 12, 0.05), span(lambda x: inside(case, x, 50, 72), -20, 12, 0.05), span(lambda x: inside(case, x, 50, 80), -20, 12, 0.05)))
    out.append('bridge cross bar: z-span at (x-10, y50): %s; y-span at (x-10, z60): %s; x-span at (y50, z60): %s' % (span(lambda z: inside(brA, -10, 50, z), 50, 72, 0.05), span(lambda y: inside(brA, -10, y, 60), 40, 60, 0.05), span(lambda x: inside(brA, x, 50, 60), -25, 25, 0.05)))
    # derive the saddle from the measurements
    ys = span(lambda y: inside(case, -10, y, 72), 40, 76, 0.05); zs = span(lambda z: inside(case, -10, 58, z), 68, 86, 0.05); xsp = span(lambda x: inside(case, x, 50, 72), -20, 12, 0.05)
    bar = span(lambda z: inside(brA, -10, 50, z), 50, 72, 0.05)
    y_rear = ys[0]; z_bot = zs[0]; x_end = xsp[0]; z_bar = bar[1]
    pad_top = z_bot - 0.2; x0 = x_end + 0.3; x1 = -2.0; y0 = 46.0; y1 = 54.0
    lip_y1 = y_rear - 0.2; lip_y0 = min(46.0, lip_y1 - 1.5); lip_top = z_bot + 3.0
    stop_x1 = x_end - 0.2; stop_x0 = stop_x1 - 1.5
    out.append('saddle: pad x %.2f..%.2f y %.1f..%.1f z %.2f..%.2f; lip y %.2f..%.2f to z %.2f; end stop x %.2f..%.2f' % (x0, x1, y0, y1, z_bar - 0.1, pad_top, lip_y0, lip_y1, lip_top, stop_x0, stop_x1))
    v0 = brn.volume
    L.box(brc, x0, y0, z_bar - 0.1, x1, y1, pad_top, JOIN, [brn], 'Stage 09 join: servo saddle pad on the cross bar (0.2 under the MG90S case)')
    brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume)
    L.box(brc, x0, lip_y0, pad_top - 0.1, x1, lip_y1, lip_top, JOIN, [brn], 'Stage 09 join: servo saddle rear lip (0.2 behind the case)')
    brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume)
    L.box(brc, stop_x0, lip_y0, z_bar - 0.1, stop_x1, y1, lip_top, JOIN, [brn], 'Stage 09 join: servo saddle end stop (0.2 outside the case end)')
    brn = max((brc.bRepBodies.item(q) for q in range(brc.bRepBodies.count)), key=lambda b: b.volume)
    out.append('bridge bodies %d, volume %.3f -> %.3f cm3' % (brc.bRepBodies.count, v0, brn.volume))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 build 2: servo saddle (pad + rear lip + end stop) appended to the servo bridge')
    brA = brn.createForAssemblyContext(bro)
    def dist(a, b):
        r = mm.measureMinimumDistance(a, b); return '%.3f at (%.1f, %.1f, %.1f)' % (r.value*10, r.positionOne.x*10, r.positionOne.y*10, r.positionOne.z*10)
    out.append('bridge <-> servo case: %s' % dist(brA, case))
    for nm in ('Screws M2x8 (shoulder servo tabs)', 'Arm', 'Tray', 'Shoulder horn'):
        o = occ(nm)
        bs = []
        for q in range(o.component.bRepBodies.count): bs.append(o.component.bRepBodies.item(q).createForAssemblyContext(o))
        out.append('bridge <-> %s: %s' % (nm[:24], min((dist(brA, b) for b in bs), key=lambda s: float(s.split()[0]))))
    # servo lift-out path: copy the case translated +z 3, 8, 15 and check vs bridge
    tmp = adsk.fusion.TemporaryBRepManager.get()
    for dz in (3.0, 8.0, 15.0):
        cp = tmp.copy(case); m = adsk.core.Matrix3D.create(); m.translation = adsk.core.Vector3D.create(0, 0, dz/10); cp.transform(m)
        out.append('   case lifted %+.0f mm: to bridge %.2f' % (dz, mm.measureMinimumDistance(cp, brA).value*10))
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
