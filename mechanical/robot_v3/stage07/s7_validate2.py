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
    tmp = adsk.fusion.TemporaryBRepManager.get(); axis = adsk.core.Vector3D.create(1, 0, 0)
    tray = occ('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    arm = bodies(occ('Arm'))[0]
    sbb = occ('Servo bridge').component.bRepBodies.item(0).createForAssemblyContext(occ('Servo bridge'))
    moving = [b for nm in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2') for b in bodies(occ(nm))]
    targets = [('servo bridge', [sbb]), ('housing', bodies(occ('Ultrasonic housing'))), ('sensor', bodies(occ('HCSR04'))), ('tray', [tb]), ('caster bridge', bodies(occ('Front caster bridge'))), ('caster REF', bodies(occ('Caster REF front')))]
    out.append('--- deep sweep: ground contact search (lowest point z; ground = 0)')
    for ang in (-45.0, -47.0, -49.0, -50.0, -51.0, -53.0, -55.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); cps = []
        for b in moving:
            cp = tmp.copy(b); tmp.transform(cp, m); cps.append(cp)
        row = ['%s %.1f' % (nm, min(dist(cp, t) for cp in cps for t in tg)) for (nm, tg) in targets]
        zmin = min(cp.boundingBox.minPoint.z*10 for cp in cps); low = min(((cp.boundingBox.minPoint.z*10, i) for i, cp in enumerate(cps)))
        out.append('   %6.1f deg: %s | lowest z %.1f (part #%d), reach y %.1f' % (ang, ', '.join(row), zmin, low[1], max(cp.boundingBox.maxPoint.y*10 for cp in cps)))
    # driver access: d4.5 cylinder along x from x 20 to 45 through the right bore
    cyl = tmp.createCylinderOrCone(P(2.0, 6.4, 7.7), 0.225, P(4.5, 6.4, 7.7), 0.225)
    out.append('driver d4.5 along x (x 20..45) through the right upright bore: to tray %.2f, to arm %.2f, to horn screw %.2f' % (dist(cyl, tb), dist(cyl, arm), dist(cyl, bodies(occ('Screw M2x8 (shoulder horn'))[0])))
    # gripper opening: both signs, report tip spread and tail-to-boom clearance
    jl, jr = bodies(occ('Jaw L'))[0], bodies(occ('Jaw R'))[0]
    scr = bodies(occ('Screw M3x8'))[0]; bbs = scr.boundingBox; idle = ((bbs.minPoint.x + bbs.maxPoint.x)/2, (bbs.minPoint.y + bbs.maxPoint.y)/2)
    ws = occ('MG90S:2'); wax = next(ws.childOccurrences.item(q) for q in range(ws.childOccurrences.count) if ws.childOccurrences.item(q).name.startswith('axe'))
    wa = [f.geometry for f in wax.component.bRepBodies.item(0).createForAssemblyContext(wax).faces if isinstance(f.geometry, adsk.core.Cylinder)][0]
    wsb = bodies(ws)
    def tipx(cp):   # x of the jaw's front-most point: sample the bbox corner at max y
        bb = cp.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.maxPoint.y*10)
    for sign in (1, -1):
        for ang in (5.0, 10.0, 15.0, 20.0):
            mR = adsk.core.Matrix3D.create(); mR.setToRotation(math.radians(-sign*ang), adsk.core.Vector3D.create(0, 0, 1), P(idle[0], idle[1], 8.6))
            mL = adsk.core.Matrix3D.create(); mL.setToRotation(math.radians(sign*ang), wa.axis, wa.origin)
            cr = tmp.copy(jr); tmp.transform(cr, mR); cl = tmp.copy(jl); tmp.transform(cl, mL)
            out.append('   jaws rotated %s%.0f deg: R-jaw x %.1f..%.1f, L-jaw x %.1f..%.1f (tip spread %.1f), R/L to boom %.1f / %.1f, L to wrist servo %.1f' % ('+' if sign > 0 else '-', ang, tipx(cr)[0], tipx(cr)[1], tipx(cl)[0], tipx(cl)[1], tipx(cr)[1] - tipx(cl)[0], dist(cr, arm), dist(cl, arm), min(dist(cl, b) for b in wsb)))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('--- interference (%d pairs), full list:' % len(lines)); out += ['   ' + ln[:160] for ln in lines]
    # one more pose render at the ground-contact angle (-50)
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count): walk2(comp.occurrences.item(i).component, seen)
    walk2(root, set())
    show = [occ(n) for n in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2', 'Screws M2x4', 'Screws M2x5', 'Screw M2x8 (shoulder horn', 'Screws M2x8 (wrist', 'Screw M3x8') if occ(n)]
    orig = [(o, o.transform2.copy()) for o in show]
    rot = adsk.core.Matrix3D.create(); rot.setToRotation(math.radians(-50.0), axis, P(0, 6.4, 7.7))
    for (o, t0) in orig:
        t1 = t0.copy(); t1.transformBy(rot); o.transform2 = t1
    shot('s7_pose_ground_side.png', (500, 70, 60), (0, 80, 55)); shot('s7_pose_ground_iso.png', (320, 60, 220), (0, 90, 50))
    for (o, t0) in orig: o.transform2 = t0
    for s in saved: s.isVisible = True
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    try: doc.save('Stage 07 final: arm module integrated and validated (ground pose -50 deg checked)'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('timeline %d' % des.timeline.count)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
