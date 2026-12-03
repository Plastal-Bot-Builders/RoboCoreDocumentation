import adsk.core, adsk.fusion, traceback, math, re
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    out.append('doc %s timeline %d modified %s' % (doc.name, des.timeline.count, doc.isModified))
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def fmt(t): return 'x %6.1f..%6.1f y %6.1f..%6.1f z %5.1f..%5.1f' % t
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    ARM = ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2', 'Screws M2x4', 'Screws M2x5', 'Screw M2x8 (shoulder horn', 'Screws M2x8 (wrist', 'Screws M2x8 (shoulder servo', 'Screw M3x8', 'Shoulder peg', 'Servo seat', 'Crossbar', 'Peg (1)')
    out.append('--- arm-related occurrences (hidden = hid):')
    parts = {}
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if any(o.name.startswith(n) for n in ARM):
            bods = []
            def walk(oc):
                for q in range(oc.component.bRepBodies.count):
                    b = oc.component.bRepBodies.item(q).createForAssemblyContext(oc)
                    try: v = b.volume
                    except Exception: v = 0
                    if v > 0.005: bods.append(b)
                for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
            walk(o); parts[o.name] = bods
            if bods:
                t = (min(box(b)[0] for b in bods), max(box(b)[1] for b in bods), min(box(b)[2] for b in bods), max(box(b)[3] for b in bods), min(box(b)[4] for b in bods), max(box(b)[5] for b in bods))
                out.append('   %s %-36s %2d bodies %6.2f cm3 %s' % ('VIS' if o.isLightBulbOn else 'hid', o.name[:36], len(bods), sum(b.volume for b in bods), fmt(t)))
    # shoulder: Arm body cylinders with axis x near the pivot; servo shaft; peg; horn
    arm = parts['Arm:1'][0]
    cyl = sorted(set((round(f.geometry.radius*20, 2), round(f.geometry.origin.y*10, 2), round(f.geometry.origin.z*10, 2)) for f in arm.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.axis.x) > 0.99 and abs(f.geometry.origin.y*10 - 64) < 6 and abs(f.geometry.origin.z*10 - 77) < 6))
    out.append('arm bores about x near the pivot (dia, y, z): %s' % cyl)
    for nm in ('Shoulder peg:1', 'Shoulder horn:1'):
        b = parts[nm][0]
        c2 = sorted(set((round(f.geometry.radius*20, 2), round(f.geometry.origin.y*10, 2), round(f.geometry.origin.z*10, 2), round(box(b)[0], 1), round(box(b)[1], 1)) for f in b.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.axis.x) > 0.99))
        out.append('%s cylinders about x (dia, y, z, xmin, xmax): %s' % (nm, c2[:8]))
    sv = occs('MG90S:1')[0]
    for q in range(sv.childOccurrences.count):
        ch = sv.childOccurrences.item(q)
        if ch.name.startswith('axe'):
            b = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
            c3 = sorted(set((round(f.geometry.radius*20, 2), round(f.geometry.origin.y*10, 2), round(f.geometry.origin.z*10, 2)) for f in b.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.axis.x) > 0.99))
            out.append('servo shaft cylinders (dia, y, z): %s ; shaft x %.1f..%.1f' % (c3, box(b)[0], box(b)[1]))
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def tin(x, y, z): return tb.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    for x in (25.5, -25.5):
        ys = [64 + k*0.05 for k in range(-80, 81) if not tin(x, 64 + k*0.05, 77.0)]; zs = [77 + k*0.05 for k in range(-80, 81) if not tin(x, 64.0, 77 + k*0.05)]
        out.append('upright bore at x %.1f: y %.2f..%.2f (centre %.2f), z %.2f..%.2f (centre %.2f)' % (x, min(ys), max(ys), (min(ys)+max(ys))/2, min(zs), max(zs), (min(zs)+max(zs))/2))
    # arm cheeks: x extents of the Arm body around the pivot
    out.append('arm section at (y 64, z 72..84): x occupancy step 0.5 from -28..28: ' + ''.join('#' if arm.pointContainment(P((-28 + k*0.5)/10, 6.4, 7.3)) == adsk.fusion.PointContainment.PointInsidePointContainment else '.' for k in range(0, 113)))
    out.append('arm section at (y 64, z 82): ' + ''.join('#' if arm.pointContainment(P((-28 + k*0.5)/10, 6.4, 8.2)) == adsk.fusion.PointContainment.PointInsidePointContainment else '.' for k in range(0, 113)))
    # sweep: all arm parts vs the chassis parts, min distance per angle (pivot at (64,77) about x)
    tmp = adsk.fusion.TemporaryBRepManager.get(); axis = adsk.core.Vector3D.create(1, 0, 0)
    moving = [b for nm in ('Arm:1', 'Jaw L:1', 'Jaw R:1', 'Shoulder horn:1', 'Wrist horn:1', 'MG90S:2') for b in parts.get(nm, [])]
    def bod(nm):
        o = occs(nm)[0]; return o.component.bRepBodies.item(0).createForAssemblyContext(o)
    targets = [('servo bridge', bod('Servo bridge')), ('ultrasonic housing', bod('Ultrasonic housing')), ('tray (uprights etc.)', tb), ('board PCB', [occs('RoboCore_V2')[0].childOccurrences.item(q) for q in range(occs('RoboCore_V2')[0].childOccurrences.count) if occs('RoboCore_V2')[0].childOccurrences.item(q).name.startswith('RoboCore_V2_PCB')][0].component.bRepBodies.item(0).createForAssemblyContext([occs('RoboCore_V2')[0].childOccurrences.item(q) for q in range(occs('RoboCore_V2')[0].childOccurrences.count) if occs('RoboCore_V2')[0].childOccurrences.item(q).name.startswith('RoboCore_V2_PCB')][0])),
               ('caster bridge', bod('Front caster bridge')), ('battery cradle', bod('Battery cradle')), ('upper bridge', bod('Upper bridge')), ('shoulder servo body', [sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001')][0].component.bRepBodies.item(0).createForAssemblyContext([sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001')][0]))]
    hcb = []
    hc = occs('HCSR04')[0]
    def walk2(oc):
        for q in range(oc.component.bRepBodies.count): hcb.append(oc.component.bRepBodies.item(q).createForAssemblyContext(oc))
        for q in range(oc.childOccurrences.count): walk2(oc.childOccurrences.item(q))
    walk2(hc)
    out.append('--- sweep (pivot (64,77), angle from the stored pose; + = up): min distance (mm) to each part; jaw tip lowest z')
    for ang in (-40.0, -35.7, -30.0, -20.0, -10.0, 0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 85.0, 95.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7))
        cps = []
        for b in moving:
            cp = tmp.copy(b); tmp.transform(cp, m); cps.append(cp)
        row = []
        for (nm, tg) in targets: row.append('%s %.1f' % (nm.split(' ')[0], min(dist(cp, tg) for cp in cps)))
        row.append('sensor %.1f' % min(dist(cp, s_) for cp in cps for s_ in hcb))
        zmin = min(cp.boundingBox.minPoint.z*10 for cp in cps); ymax = max(cp.boundingBox.maxPoint.y*10 for cp in cps)
        out.append('   %6.1f deg: %s | lowest z %.1f, reach y %.1f' % (ang, ', '.join(row), zmin, ymax))
    # which part is lowest at the floor pose
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(-35.7), axis, P(0, 6.4, 7.7))
    for nm in ('Arm:1', 'Jaw L:1', 'Jaw R:1', 'MG90S:2', 'Wrist horn:1'):
        for b in parts.get(nm, []):
            cp = tmp.copy(b); tmp.transform(cp, m); out.append('   floor pose: %-16s z %.1f..%.1f y %.1f..%.1f' % (nm, cp.boundingBox.minPoint.z*10, cp.boundingBox.maxPoint.z*10, cp.boundingBox.minPoint.y*10, cp.boundingBox.maxPoint.y*10))
    # jaws: gap between the jaw bodies (open state) and the wrist servo relation
    jl, jr = parts['Jaw L:1'][0], parts['Jaw R:1'][0]
    out.append('jaws: L %s | R %s | gap between jaws %.1f mm (stored state)' % (fmt(box(jl)), fmt(box(jr)), dist(jl, jr)))
    out.append('wrist servo MG90S:2 to Arm %.2f, to Jaw L %.2f, to Jaw R %.2f' % (min(dist(b, arm) for b in parts['MG90S:2']), min(dist(b, jl) for b in parts['MG90S:2']), min(dist(b, jr) for b in parts['MG90S:2'])))
    out.append('shoulder horn to arm %.2f, shoulder peg to arm %.2f, peg to tray %.2f, horn to servo shaft: see cylinders' % (dist(parts['Shoulder horn:1'][0], arm), dist(parts['Shoulder peg:1'][0], arm), dist(parts['Shoulder peg:1'][0], tb)))
    # views with the arm shown (stored pose) then floor pose via temporary occurrence rotation
    show = [occs(n)[0] for n in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'Shoulder peg', 'MG90S:2', 'Screws M2x4', 'Screws M2x5', 'Screw M2x8 (shoulder horn', 'Screws M2x8 (wrist', 'Screw M3x8') if occs(n)]
    was = [(o, o.isLightBulbOn) for o in show]
    for o in show: o.isLightBulbOn = True
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s7_arm_iso.png', (330, -230, 240), (0, 50, 60)); shot('s7_arm_side.png', (480, 60, 70), (0, 60, 60)); shot('s7_arm_shoulder.png', (150, 20, 120), (0, 64, 80)); shot('s7_arm_gripper.png', (120, 230, 150), (0, 150, 90))
    # floor pose: rotate the occurrences temporarily
    rot = adsk.core.Matrix3D.create(); rot.setToRotation(math.radians(-35.7), axis, P(0, 6.4, 7.7))
    orig = [(o, o.transform2.copy()) for o in show]
    for (o, t0) in orig:
        t1 = t0.copy(); t1.transformBy(rot); o.transform2 = t1
    shot('s7_arm_floor_side.png', (480, 80, 60), (0, 80, 50)); shot('s7_arm_floor_iso.png', (330, 20, 200), (0, 90, 50))
    for (o, t0) in orig: o.transform2 = t0
    for (o, v) in was: o.isLightBulbOn = v
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('views saved; arm visibility and poses restored')
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
