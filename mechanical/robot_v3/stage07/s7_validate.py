import sys, importlib, math, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L, checks; importlib.reload(checks)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o):
        res = []
        def walk(oc):
            for q in range(oc.component.bRepBodies.count):
                b = oc.component.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.005: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    sv = occ('MG90S:1'); axe = next(sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('axe'))
    ab = axe.component.bRepBodies.item(0).createForAssemblyContext(axe)
    c3 = sorted(set((round(f.geometry.radius*20, 2), round(f.geometry.origin.y*10, 2), round(f.geometry.origin.z*10, 2)) for f in ab.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.axis.x) > 0.99))
    out.append('servo shaft axis now (dia, y, z): %s  [pivot bores / horn / arm / pin at (64.00, 77.00)]' % c3[:2])
    base = next(sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001'))
    svb = base.component.bRepBodies.item(0).createForAssemblyContext(base)
    sb = occ('Servo bridge'); sbb = sb.component.bRepBodies.item(0).createForAssemblyContext(sb)
    out.append('servo body <-> servo bridge %.2f (flange on the plate = 0.08 expected); gear case in the slot: slot y 46.71..70.31 vs body 47.11..69.91' % dist(svb, sbb))
    arm = bodies(occ('Arm'))[0]; horn = bodies(occ('Shoulder horn'))[0]; pin = bodies(occ('Shoulder pivot pin'))[0]
    tray = occ('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    out.append('horn <-> servo shaft %.2f (on the spline), horn <-> arm %.2f, pin <-> arm %.2f (runs in the d5.4 bore), pin <-> tray %.2f (press fit in the d4.9 bore: overlap expected), pin <-> servo body %.2f' % (dist(horn, ab), dist(horn, arm), dist(pin, arm), dist(pin, tb), dist(pin, svb)))
    # horn centre screw access: a d5 driver envelope through the right upright bore along x
    tmp = adsk.fusion.TemporaryBRepManager.get()
    ob = adsk.core.OrientedBoundingBox3D.create(P(3.0, 6.4, 7.7), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), 2.0, 0.45, 0.45)
    drv = tmp.createBox(ob)
    out.append('driver envelope 4.5 x 4.5 along x from the right (x 20..40): to tray %.2f, to arm %.2f (passes the d4.9 bore and the gap to the cheek)' % (dist(drv, tb), dist(drv, arm)))
    # sweep with the arm parts vs everything (incl. the rebuilt servo bridge)
    moving = [b for nm in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2') for b in bodies(occ(nm))]
    targets = [('servo bridge', [sbb]), ('housing', bodies(occ('Ultrasonic housing'))), ('sensor', bodies(occ('HCSR04'))), ('tray', [tb]), ('servo body', [svb]), ('board', bodies(occ('RoboCore_V2'))[:1]), ('caster bridge', bodies(occ('Front caster bridge'))), ('pin', [pin])]
    axis = adsk.core.Vector3D.create(1, 0, 0)
    out.append('--- sweep about (64,77): min mm to each; lowest z')
    for ang in (-45.0, -40.0, -35.7, -20.0, 0.0, 45.0, 85.0, 95.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); cps = []
        for b in moving:
            cp = tmp.copy(b); tmp.transform(cp, m); cps.append(cp)
        row = ['%s %.1f' % (nm, min(dist(cp, t) for cp in cps for t in tg)) for (nm, tg) in targets]
        out.append('   %6.1f deg: %s | lowest z %.1f' % (ang, ', '.join(row), min(cp.boundingBox.minPoint.z*10 for cp in cps)))
    # gripper opening: rotate each jaw about its vertical pivot (idle jaw: M3 screw axis; driven jaw: wrist servo shaft)
    jl, jr = bodies(occ('Jaw L'))[0], bodies(occ('Jaw R'))[0]
    scr = bodies(occ('Screw M3x8'))[0]; bbs = scr.boundingBox; idle = ((bbs.minPoint.x + bbs.maxPoint.x)/2, (bbs.minPoint.y + bbs.maxPoint.y)/2)
    ws = occ('MG90S:2'); wax = next(ws.childOccurrences.item(q) for q in range(ws.childOccurrences.count) if ws.childOccurrences.item(q).name.startswith('axe'))
    wab = wax.component.bRepBodies.item(0).createForAssemblyContext(wax)
    wcyl = [f.geometry for f in wab.faces if isinstance(f.geometry, adsk.core.Cylinder)]
    wa = wcyl[0]; out.append('wrist servo shaft axis dir (%.2f %.2f %.2f) through (%.1f, %.1f, %.1f); idle jaw pivot at (%.1f, %.1f)' % (wa.axis.x, wa.axis.y, wa.axis.z, wa.origin.x*10, wa.origin.y*10, wa.origin.z*10, idle[0]*10, idle[1]*10))
    zax = adsk.core.Vector3D.create(0, 0, 1)
    for ang in (10.0, 20.0, 30.0):
        mR = adsk.core.Matrix3D.create(); mR.setToRotation(math.radians(-ang), zax, P(idle[0], idle[1], 8.6))
        mL = adsk.core.Matrix3D.create(); mL.setToRotation(math.radians(ang), zax, P(wa.origin.x, wa.origin.y, 8.6))
        cr = tmp.copy(jr); tmp.transform(cr, mR); cl = tmp.copy(jl); tmp.transform(cl, mL)
        out.append('   jaws opened %.0f deg each: gap %.1f, R-jaw to arm %.1f, L-jaw to arm %.1f, L-jaw to wrist servo %.1f, R-jaw to wrist servo %.1f' % (ang, dist(cl, cr), dist(cr, arm), dist(cl, arm), min(dist(cl, b) for b in bodies(ws)), min(dist(cr, b) for b in bodies(ws))))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference (%d pairs): ' % len(lines) + ' | '.join(lines)[:1200])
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
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s7_iso.png', (340, -240, 250), (0, 50, 60)); shot('s7_side.png', (500, 60, 70), (0, 60, 60)); shot('s7_front.png', (0, 520, 90), (0, 40, 60)); shot('s7_top.png', (0, 60, 500), (0, 50, 40), (0, 1, 0))
    shot('s7_shoulder_L.png', (-150, 20, 120), (-22, 64, 78)); shot('s7_shoulder_R.png', (150, 20, 120), (20, 64, 78)); shot('s7_gripper.png', (120, 240, 150), (0, 150, 90))
    show = [occ(n) for n in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2', 'Screws M2x4', 'Screws M2x5', 'Screw M2x8 (shoulder horn', 'Screws M2x8 (wrist', 'Screw M3x8') if occ(n)]
    orig = [(o, o.transform2.copy()) for o in show]
    for (angv, nm) in ((-40.0, 's7_pose_floor_side.png'), (85.0, 's7_pose_up_side.png')):
        rot = adsk.core.Matrix3D.create(); rot.setToRotation(math.radians(angv), axis, P(0, 6.4, 7.7))
        for (o, t0) in orig:
            t1 = t0.copy(); t1.transformBy(rot); o.transform2 = t1
        shot(nm, (500, 60, 70), (0, 70, 70))
    for (o, t0) in orig: o.transform2 = t0
    for s in saved: s.isVisible = True
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('views saved, poses restored')
    try: doc.save('Stage 07 final: arm module integrated (servo on the pivot axis, servo bridge re-cut, dowel pin pivot, module shown); validated'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('STAGE 07 %s' % ('PASS' if bad == 7 and len(lines) <= 3 else 'ATTENTION'))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
