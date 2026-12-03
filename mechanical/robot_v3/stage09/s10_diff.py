import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    import sys
    V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
    if V2F not in sys.path: sys.path.insert(0, V2F)
    import checks
    n = des.timeline.count; out.append('timeline %d modified %s' % (n, doc.isModified))
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def traybody():
        t = occ('Tray'); c = t.component
        return max((c.bRepBodies.item(q).createForAssemblyContext(t) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def maps(tb):
        res = {}
        for xx in (25.5, 30.5, 36.2):
            res[('up', xx)] = [''.join('#' if inside(tb, xx, y, z) else '.' for y in range(20, 93)) for z in range(86, 9, -2)]
        res['wall'] = [''.join('#' if inside(tb, 36.2, y, z) else '.' for y in range(-62, 41)) for z in range(56, 9, -2)]
        res['tabs'] = [(p, inside(tb, *p)) for p in [(31, 25, 49), (-31, 25, 49), (31, -27, 50.5), (-31, -27, 50.5), (36, -40, 30), (36, 10, 30), (36, 20, 49), (30.5, 40, 30), (30.5, 40, 20), (30.5, 55, 17)]]
        return res
    now = maps(traybody()); vol_now = traybody().volume
    des.timeline.markerPosition = 1544
    before = maps(traybody()); vol_before = traybody().volume
    des.timeline.markerPosition = des.timeline.count
    out.append('tray volume before %.2f now %.2f cm3' % (vol_before, vol_now))
    for key in [('up', 25.5), ('up', 30.5), ('up', 36.2)]:
        out.append('--- x %.1f  (y 20..92, z 86..10): BEFORE (Stage 08)        |  NOW' % key[1])
        for i, z in enumerate(range(86, 9, -2)): out.append('z %2d |%s|  |%s|' % (z, before[key][i], now[key][i]))
    out.append('--- side wall at x 36.2 (y -62..40, z 56..10): BEFORE | NOW')
    for i, z in enumerate(range(56, 9, -2)): out.append('z %2d |%s|  |%s|' % (z, before['wall'][i], now['wall'][i]))
    out.append('probes (before, now): ' + '; '.join('%s %s/%s' % (p, b, c) for (p, b), (_, c) in zip(before['tabs'], now['tabs'])))
    # RoboCore_V2 subtree visibility
    v2 = occ('RoboCore_V2')
    try:
        out.append('RoboCore_V2:1 lightbulb %s, children:' % v2.isLightBulbOn)
        for q in range(v2.childOccurrences.count):
            ch = v2.childOccurrences.item(q); out.append('   %s %s' % ('VIS' if ch.isLightBulbOn else 'hid', ch.name[:60]))
    except Exception as e: out.append('V2 subtree: %s' % str(e)[:80])
    # interference among visible occurrences
    try:
        res = checks.interference()
        out.append('interference pairs: %d' % len(res))
        for r in (res.items() if hasattr(res, 'items') else res): out.append('   ' + str(r)[:170])
    except Exception as e: out.append('interference failed: %s' % str(e)[:160])
    out.append('marker at end: %s, modified %s' % (des.timeline.markerPosition == des.timeline.count, doc.isModified))
  except Exception:
    try: adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct).timeline.markerPosition = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct).timeline.count
    except Exception: pass
    out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
