import adsk.core, adsk.fusion, traceback, math
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
    # 0. checkpoint save of Fred's unsaved edits
    try:
        ok = doc.save("Stage 09 checkpoint: Fred's edits after Stage 08 (timeline %d), before the shoulder inspection" % des.timeline.count)
        out.append('checkpoint saved: %s' % ok)
    except Exception as e: out.append('checkpoint save FAILED: %s' % str(e)[:120])
    # 1. broken occurrences
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        try: c = o.component; ref = o.isReferencedComponent
        except Exception as e: out.append('BROKEN occurrence %d %s: %s' % (i, o.name, str(e)[:80]))
    # 2. Fred's features since 1544
    ops = {0: 'JOIN', 1: 'CUT', 2: 'INTERSECT', 3: 'NEWBODY', 4: 'NEWCOMP'}
    def fbox(faces, occ):
        xs = []; 
        for f in faces:
            try:
                ff = f.createForAssemblyContext(occ) if occ else f
                bb = ff.boundingBox; xs.append((bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
            except Exception: pass
        if not xs: return None
        return (min(a[0] for a in xs), max(a[1] for a in xs), min(a[2] for a in xs), max(a[3] for a in xs), min(a[4] for a in xs), max(a[5] for a in xs))
    out.append('--- features since 1544 (op, faces bbox in world mm, bodies):')
    for k in range(1544, des.timeline.count):
        it = des.timeline.item(k)
        try: e = it.entity; typ = e.objectType.split('::')[-1]
        except Exception: continue
        if typ not in ('ExtrudeFeature', 'MirrorFeature'): continue
        try:
            comp = e.parentComponent; occs = root.allOccurrencesByComponent(comp); occ = occs.item(0) if occs.count else None
            faces = [e.faces.item(q) for q in range(e.faces.count)]
            bb = fbox(faces, occ)
            op = ops.get(e.operation, '?') if typ == 'ExtrudeFeature' else 'MIRROR'
            try: ext = '%.2f' % (e.extentOne.distance.value*10) if typ == 'ExtrudeFeature' else ''
            except Exception: ext = '?'
            bods = [e.bodies.item(q).name for q in range(e.bodies.count)]
            out.append('   %4d %-10s %-9s %-18s ext %-6s faces %2d bbox %s bodies %s' % (k, e.name, op, comp.name[:18], ext, len(faces), None if not bb else 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % bb, bods))
        except Exception as ex: out.append('   %4d %s: %s' % (k, typ, str(ex)[:80]))
    # 3. servo bridge contact with tray, pads vs rail holes
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def body(o): 
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    tb = body(occ('Tray')); sb = body(occ('Servo bridge'))
    r = mm.measureMinimumDistance(sb, tb); out.append('bridge-tray contact at (%.1f, %.1f, %.1f) / (%.1f, %.1f, %.1f)' % (r.positionOne.x*10, r.positionOne.y*10, r.positionOne.z*10, r.positionTwo.x*10, r.positionTwo.y*10, r.positionTwo.z*10))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('--- servo bridge slice at y 50 (x cols -30..30 step 1, z rows 82..52 step 2):')
    for z in range(82, 51, -2): out.append('z %2d |%s|' % (z, ''.join('B' if inside(sb, x, 50, z) else ('#' if inside(tb, x, 50, z) else '.') for x in range(-30, 31))))
    out.append('--- shoulder slice at y 64 (x -32..32 step 1, z 92..50 step 2): T tray, B bridge, S servo, A arm, H horn, P pin')
    sv = occ('MG90S:1'); svb = []
    def walk(oc):
        for q in range(oc.component.bRepBodies.count): svb.append(oc.component.bRepBodies.item(q).createForAssemblyContext(oc))
        for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
    walk(sv); ab = body(occ('Arm')); hb = body(occ('Shoulder horn')); pb = body(occ('Shoulder pivot pin'))
    for z in range(92, 49, -2):
        row = ''
        for x in range(-32, 33):
            ch = '.'
            if inside(tb, x, 64, z): ch = 'T'
            elif inside(sb, x, 64, z): ch = 'B'
            elif any(inside(b, x, 64, z) for b in svb): ch = 'S'
            elif inside(ab, x, 64, z): ch = 'A'
            elif inside(hb, x, 64, z): ch = 'H'
            elif inside(pb, x, 64, z): ch = 'P'
            row += ch
        out.append('z %2d |%s|' % (z, row))
    out.append('--- top slice at z 77 (x -32..32, y 40..92 step 1): same legend')
    for y in range(92, 39, -2):
        row = ''
        for x in range(-32, 33):
            ch = '.'
            if inside(tb, x, y, 77): ch = 'T'
            elif inside(sb, x, y, 77): ch = 'B'
            elif any(inside(b, x, y, 77) for b in svb): ch = 'S'
            elif inside(ab, x, y, 77): ch = 'A'
            elif inside(hb, x, y, 77): ch = 'H'
            elif inside(pb, x, y, 77): ch = 'P'
            row += ch
        out.append('y %2d |%s|' % (y, row))
    # 4. views
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count):
            try: walk2(comp.occurrences.item(i).component, seen)
            except Exception: pass
    walk2(root, set()); out.append('sketches hidden for views: %d' % len(saved)); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s10_iso.png', (340, -240, 250), (0, 50, 60)); shot('s10_rear_iso.png', (-300, 300, 240), (0, 40, 60)); shot('s10_side_R.png', (500, 60, 70), (0, 60, 60)); shot('s10_side_L.png', (-500, 60, 70), (0, 60, 60))
    shot('s10_front.png', (0, 520, 90), (0, 40, 60)); shot('s10_top.png', (0, 60, 500), (0, 50, 40), (0, 1, 0)); shot('s10_shoulder_R.png', (170, 0, 130), (22, 62, 76)); shot('s10_shoulder_L.png', (-170, 0, 130), (-22, 62, 76)); shot('s10_shoulder_front.png', (20, 200, 120), (0, 64, 75)); shot('s10_uprights_rear.png', (-60, -120, 110), (0, 55, 55))
    shot('s10_shoulder_R_front.png', (150, 180, 120), (20, 62, 72)); shot('s10_shoulder_L_front.png', (-150, 180, 120), (-20, 62, 72))
    for s in saved: s.isVisible = True
    out.append('views saved; modified %s' % doc.isModified)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
