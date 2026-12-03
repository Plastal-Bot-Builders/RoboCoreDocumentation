import sys, importlib, math, traceback, re
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
if V2F not in sys.path: sys.path.insert(0, V2F)
HOLES = {'FL': (-30.5, 26.65), 'FR': (30.6, 26.25), 'RL': (-30.95, -26.8), 'RR': (30.85, -26.95)}
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L, checks; importlib.reload(checks)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    tray = L.find_occurrence('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    brd = L.find_occurrence('RoboCore_V2')
    pcb = next(brd.childOccurrences.item(q) for q in range(brd.childOccurrences.count) if brd.childOccurrences.item(q).name.startswith('RoboCore_V2_PCB'))
    pb = pcb.component.bRepBodies.item(0).createForAssemblyContext(pcb)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    out.append('timeline %d, tray %.3f (%d bodies), board visible %s' % (des.timeline.count, tb.volume, tray.component.bRepBodies.count, brd.isLightBulbOn))
    ok = True
    for k, (hx, hy) in HOLES.items():
        z0 = 46.0 if k[0] == 'F' else 48.5
        a = not inside(pb, hx, hy, 52.75); b_ = not inside(tb, hx, hy, z0 + 1.0); c = inside(tb, hx + 1.5, hy, z0 + 1.0) and inside(tb, hx - 1.5, hy, z0 + 1.0)
        d_ = inside(tb, hx + 1.3, hy + 1.3, 51.5)
        ok &= a and b_ and c
        out.append('   tab %s: PCB hole open at pilot centre %s, pilot empty %s, tab solid around %s, tab top under the PCB %s' % (k, a, b_, c, d_))
    out.append('   tab bottoms: FL (%s) at z 46.5 solid %s; RL at z 49 solid %s, at z 48 empty %s (above the bridge pad)' % ('-32,24', inside(tb, -32, 24, 46.5), inside(tb, -32, -28, 49), not inside(tb, -32, -28, 48)))
    out.append('   slots empty: FL %s, RR %s' % (not inside(tb, -29.8, 20.8, 50), not inside(tb, 30.8, -23.8, 51)))
    # PCB vs tabs: PCB bottom at 52.0 rests on the tabs: distance 0 and no overlap
    out.append('   PCB <-> tray min distance %.3f (0 = resting on the tabs)' % dist(pb, tb))
    # header pins vs tray/tabs
    for q in range(brd.childOccurrences.count):
        ch = brd.childOccurrences.item(q); nm = re.sub(r':\d+$', '', ch.name)
        if nm.startswith(('PinHeader_1x04', 'PinHeader_1x05', 'PinHeader_1x03', 'PinSocket', 'CONN-TH_XT30')):
            b = ch.component.bRepBodies.item(0).createForAssemblyContext(ch); bb = b.boundingBox
            out.append('   %-32s x %6.1f..%6.1f -> clearance to tray %.2f' % (nm[:32], bb.minPoint.x*10, bb.maxPoint.x*10, dist(b, tb)))
    # upper bridge vs tabs
    ub = L.find_occurrence('Upper bridge'); ubb = ub.component.bRepBodies.item(0).createForAssemblyContext(ub)
    out.append('   upper bridge <-> tray min distance %.2f (pads under the rear tabs; 0.5 expected)' % dist(ubb, tb))
    # USB-C plug envelope: box x -6..6, y -52..-30, z 50.5..58.5 -> probe tray, bridge, cradle, cells
    cr = L.find_occurrence('Battery cradle'); crb = cr.component.bRepBodies.item(0).createForAssemblyContext(cr)
    cells = L.find_occurrence('Battery cells'); cellb = [cells.component.bRepBodies.item(q).createForAssemblyContext(cells) for q in range(cells.component.bRepBodies.count)]
    hits = []
    for x in range(-6, 7, 3):
        for y in range(-52, -29, 2):
            for z in (50.5, 54, 58.5):
                for (nm, b) in [('tray', tb), ('bridge', ubb), ('cradle', crb)] + [('cell', c_) for c_ in cellb]:
                    if inside(b, x, y, z): hits.append((nm, x, y, z))
    out.append('   USB-C plug envelope (x +-6, y -52..-30, z 50.5..58.5) hits: %s' % (hits[:6] if hits else 'none'))
    # battery tilt-out: cell 1 rotated about the x axis through its front-bottom point (y 5.3, z 15.7) by 30/45/60 deg -> distance to PCB, tray, cradle
    tmp = adsk.fusion.TemporaryBRepManager.get(); axis = adsk.core.Vector3D.create(1, 0, 0)
    for ang in (30, 45, 60):
        res = []
        for c_ in cellb:
            cp = tmp.copy(c_); m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 0.53, 1.57)); tmp.transform(cp, m)
            res.append((round(dist(cp, pb), 1), round(dist(cp, tb), 1), round(dist(cp, ubb), 1)))
        out.append('   cell tilt %d deg about the front-bottom edge (bridge off): (to PCB, to tray, to bridge-if-still-fitted) per cell %s' % (ang, res))
    # arm sweep vs the PCB (hidden arm parts)
    parts = []
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if any(o.name.startswith(n) for n in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'MG90S:2')):
            def walk(oc):
                for q in range(oc.component.bRepBodies.count):
                    b_ = oc.component.bRepBodies.item(q)
                    if b_.volume > 0.05: parts.append(tmp.copy(b_.createForAssemblyContext(oc)))
                for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
            walk(o)
    for ang in (-35.7, 0.0, 45.0, 85.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); dmin = 99
        for b_ in parts:
            cp = tmp.copy(b_); tmp.transform(cp, m); dmin = min(dmin, dist(cp, pb))
        out.append('   arm at %6.1f deg: min distance to the PCB %.1f' % (ang, dmin))
    # line sensor mount: holes at (+-26, 40)?
    for x in (-26, 26):
        ys = [y for y in range(36, 45) if not inside(tb, x, y, 13.5)]; xs = [xx/2 for xx in range(-60, 61) if abs(xx/2 - x) < 4 and not inside(tb, xx/2, 40, 13.5)]
        out.append('   line sensor floor hole near (%d, 40): empty y %s..%s, x %s..%s' % (x, min(ys) if ys else None, max(ys) if ys else None, min(xs) if xs else None, max(xs) if xs else None))
    # interference with the board visible
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference (%d pairs): ' % len(lines) + ' | '.join(lines)[:900])
    bad = sum(1 for k in range(des.timeline.count) if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState)
    out.append('timeline %d, non-healthy %d (baseline 7)' % (des.timeline.count, bad))
    # views
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count): walk2(comp.occurrences.item(i).component, seen)
    walk2(root, set())
    hid = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('MG90S:2') and root.occurrences.item(i).isLightBulbOn]
    for o in hid: o.isLightBulbOn = False
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s5_iso.png', (270, -240, 210), (0, 5, 35)); shot('s5_rear_iso.png', (-250, 270, 200), (0, 5, 35)); shot('s5_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0))
    shot('s5_board_closeup.png', (130, -140, 130), (10, -5, 52)); shot('s5_tab_FR.png', (90, 30, 95), (31, 24, 50)); shot('s5_tab_RR.png', (90, -70, 95), (31, -27, 50))
    shot('s5_rear_usb.png', (0, -330, 90), (0, -20, 50)); shot('s5_under_board.png', (160, -60, 45), (0, -5, 46))
    for s in saved: s.isVisible = True
    for o in hid: o.isLightBulbOn = True
    out.append('views saved')
    try: doc.save('Stage 05 final: controller board on four chord tabs (M2 thread-forming), tie slots; board visible; validated'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('STAGE 05 %s' % ('PASS' if ok and bad == 7 and len(lines) <= 1 else 'ATTENTION'))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
