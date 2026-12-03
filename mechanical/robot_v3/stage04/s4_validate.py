import sys, importlib, math, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
for p in (V2F, SP):
    if p not in sys.path: sys.path.insert(0, p)
SERVO_T = [0.0, 0.0, 1.0, -2.43, 1.0, 0.0, 0.0, 5.8, 0.0, 1.0, 0.0, 7.46, 0.0, 0.0, 0.0, 1.0]
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L, checks, s4_geom as G; importlib.reload(checks); importlib.reload(G)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    tray = L.find_occurrence('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    br = L.find_occurrence('Servo bridge'); bb = br.component.bRepBodies.item(0).createForAssemblyContext(br)
    sv = L.find_occurrence('MG90S'); 
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('timeline %d, tray %.3f cm3 (%d bodies), bridge %.3f cm3' % (des.timeline.count, tb.volume, tray.component.bRepBodies.count, bb.volume))
    # 1. servo untouched
    t = [round(v, 4) for v in sv.transform2.asArray()]
    out.append('servo MG90S:1 transform unchanged: %s' % (t == [round(v, 4) for v in SERVO_T]))
    # 2. pivot and rail holes (both sides): empty inside r, solid just outside
    ok = True
    def hole_ok(x, cy, cz, d):
        r = d / 2
        e = all(not inside(tb, x, cy + r*0.8*math.cos(a), cz + r*0.8*math.sin(a)) for a in (0, 1.57, 3.14, 4.71))
        s_ = all(inside(tb, x, cy + (r + 1.0)*math.cos(a), cz + (r + 1.0)*math.sin(a)) for a in (0, 1.57, 3.14, 4.71))
        return e, s_
    for x in (25.5, -25.5):
        for (cy, cz, d, nm) in [(G.PIVOT[0], G.PIVOT[1], G.PIVOT_D, 'pivot')] + [(h[0], h[1], 3.4, 'rail M3 hole (new)') for h in [(47.5, 56.0), (51.0, 62.0)]]:
            e, s_ = hole_ok(x, cy, cz, d); ok &= e and s_
            out.append('   x %5.1f %-9s (%4.1f,%4.1f) d%.1f: hole %s, rim %s' % (x, nm, cy, cz, d, 'empty' if e else 'BLOCKED', 'solid' if s_ else 'MISSING'))
    # 3. members and openings
    chk = [('bottom chord (25.5,50,17)', (25.5, 50, 17), True), ('rear post low (25.5,40,24)', (25.5, 40, 24), True), ('rear post closed (25.5,40.5,33)', (25.5, 40.5, 33), True), ('tie block (31,40,24)', (31, 40, 24), True),
           ('lower diagonal mid (25.5,52,28)', (25.5, 52, 28), True), ('front column (25.5,63.5,30)', (25.5, 63.5, 30), True), ('front column (25.5,63.5,55)', (25.5, 63.5, 55), True), ('mid tie (25.5,52,42)', (25.5, 52, 42), True),
           ('rail (25.5,46,51)', (25.5, 46, 51), True), ('rail between the new holes (25.5,49.2,59)', (25.5, 49.2, 59), True), ('pivot island (25.5,64,71)', (25.5, 64, 71), True), ('cap (25.5,64,82)', (25.5, 64, 82), True),
           ('opening A1 (25.5,47,36)', (25.5, 47, 36), False), ('opening A2 (25.5,56,23)', (25.5, 56, 23), False), ('opening B (25.5,55,50)', (25.5, 55, 50), False), ('old window still open (25.5,45,30)', (25.5, 45, 30), False),
           ('L front column (-25.5,63.5,30)', (-25.5, 63.5, 30), True), ('L opening B (-25.5,55,50)', (-25.5, 55, 50), False), ('L diagonal (-25.5,52,28)', (-25.5, 52, 28), True),
           ('bridge plate (4.8,42,60)', (4.8, 42, 60), True), ('bridge slot empty (4.8,57.8,77)', (4.8, 57.8, 77), False), ('bridge tab hole empty (4.8,43.8,77)', (4.8, 43.8, 77), False), ('bridge post beside tab (4.8,42.5,79.5)', (4.8, 42.5, 79.5), True),
           ('bridge bar (0,50,58)', (0, 50, 58), True), ('bridge pad R (22,50,58)', (22, 50, 58), True), ('bridge pad R thick (18,50,58)', (18, 50, 58), True), ('bridge insert hole R empty (21,51,62)', (21, 51, 62), False), ('bridge insert hole L empty (-21,47.5,56)', (-21, 47.5, 56), False),
           ('bridge nothing in the upright plane (25.5,51,62)', (25.5, 51, 62), False), ('bridge post top at 80.5: (4.5,42.5,81) empty', (4.5, 42.5, 81), False), ('bridge flat bottom: nothing below z 54 (0,52,53.5)', (0, 52, 53.5), False)]
    for nm, p, e in chk:
        b_ = bb if nm.startswith('bridge') else tb
        got = inside(b_, *p); ok &= (got == e); out.append('   %-52s %s%s' % (nm, 'solid' if got else 'empty', '' if got == e else '  <-- UNEXPECTED'))
    sym = all(inside(tb, -25.5, y, z) == inside(tb, 25.5, y, z) for y in range(36, 72) for z in range(15, 86))
    out.append('upright L/R symmetry on a 1 mm grid: %s' % sym)
    # 4. clearances
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    sb = [sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001')][0]
    svb = sb.component.bRepBodies.item(0).createForAssemblyContext(sb)
    out.append('clearances: bridge-tray %.2f (pads on the uprights), bridge-servo body %.2f (flange on the plate), bridge-cradle %.2f, bridge-upper bridge %.2f' % (dist(bb, tb), dist(bb, svb), dist(bb, L.find_occurrence('Battery cradle').component.bRepBodies.item(0).createForAssemblyContext(L.find_occurrence('Battery cradle'))), dist(bb, L.find_occurrence('Upper bridge').component.bRepBodies.item(0).createForAssemblyContext(L.find_occurrence('Upper bridge')))))
    # 5. arm sweep: temp copies of the hidden arm parts rotated about the pivot axis (x through (64,77))
    tmp = adsk.fusion.TemporaryBRepManager.get()
    names = ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2', 'Screws M2x5', 'Screws M2x8 (wrist', 'Screw M2x8 (shoulder horn')
    parts = []
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if any(o.name.startswith(n) for n in names):
            def walk(oc):
                for q in range(oc.component.bRepBodies.count):
                    b_ = oc.component.bRepBodies.item(q)
                    if b_.volume > 0.005: parts.append((oc.name[:20], tmp.copy(b_.createForAssemblyContext(oc))))
                for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
            walk(o)
    out.append('arm sweep: %d hidden bodies copied' % len(parts))
    axis = adsk.core.Vector3D.create(1, 0, 0); origin = P(0, 6.4, 7.7)
    sweep = []
    for ang in (-35.7, -28.0, -20.0, -10.0, 0.0, 20.0, 45.0, 65.0, 85.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, origin)
        dmin_b = 99.0; dmin_t = 99.0; who = ''
        for (nm, b_) in parts:
            c_ = tmp.copy(b_); tmp.transform(c_, m)
            try:
                db = mm.measureMinimumDistance(c_, bb).value * 10; dt = mm.measureMinimumDistance(c_, tb).value * 10
            except Exception: db = dt = float('nan')
            if db < dmin_b: dmin_b = db; who = nm
            if dt < dmin_t: dmin_t = dt
        sweep.append('%6.1f deg: to bridge %5.2f (%s), to tray %5.2f' % (ang, dmin_b, who, dmin_t))
    out += ['   ' + s_ for s_ in sweep]
    # 6. interference + health
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference (%d pairs): ' % len(lines) + ' | '.join(lines)[:600])
    bad = sum(1 for k in range(des.timeline.count) if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState)
    out.append('timeline %d, non-healthy %d (baseline 7)' % (des.timeline.count, bad))
    out.append('STAGE 04 %s' % ('PASS' if ok and sym and bad == 7 and len(lines) == 1 else 'ATTENTION'))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
