import adsk.core, adsk.fusion, traceback, math, time
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def bodies(o):
        res = []
        def walk(oc):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.isVisible and b.volume > 0.001: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    # 1. joints
    out.append('joints: root %d, asBuilt %d, rigidGroups %d; allComponents %d' % (root.joints.count, root.asBuiltJoints.count, root.rigidGroups.count, des.allComponents.count))
    for i in range(root.joints.count): out.append('   joint %s' % root.joints.item(i).name)
    # 2. ties
    t = occ('Tray'); tb = max((t.component.bRepBodies.item(q).createForAssemblyContext(t) for q in range(t.component.bRepBodies.count)), key=lambda b: b.volume)
    for z in (24.0, 42.0):
        ys = [36 + k*0.1 for k in range(0, 101) if inside(tb, 30.5, 36 + k*0.1, z)]
        out.append('tie at x 30.5 z %.0f: y %.1f..%.1f' % (z, min(ys), max(ys)) if ys else 'tie at z %.0f: none' % z)
    zs = [14 + k*0.25 for k in range(0, 129) if inside(tb, 30.5, 41.0, 14 + k*0.25)]
    runs = []; 
    for zz in zs:
        if runs and abs(zz - runs[-1][1] - 0.25) < 1e-6: runs[-1][1] = zz
        else: runs.append([zz, zz])
    out.append('tie column at (30.5, 41): z runs %s' % [(round(a, 2), round(b, 2)) for a, b in runs])
    xs = [23 + k*0.1 for k in range(0, 121) if inside(tb, 23 + k*0.1, 41.0, 24.0)]
    out.append('tie/post extent in x at (y 41, z 24): x %.1f..%.1f' % (min(xs), max(xs)))
    # rear post y range at x 25.5 z 30
    ys = [36 + k*0.1 for k in range(0, 101) if inside(tb, 25.5, 36 + k*0.1, 30.0)]
    out.append('upright rear post at x 25.5 z 30: y %.1f..%.1f' % (min(ys), max(ys)))
    # side frame front end at x 36.2 z 49 and z 42
    for z in (49.0, 42.0, 30.0):
        ys = [20 + k*0.1 for k in range(0, 251) if inside(tb, 36.2, 20 + k*0.1, z)]
        out.append('side frame at x 36.2 z %.0f: solid y %s..%s' % (z, round(min(ys), 1) if ys else None, round(max(ys), 1) if ys else None))
    # 3. horn centre screw geometry
    sc = occ('Screw M2x8 (shoulder horn centre)'); sb = bodies(sc)[0]
    cyls = sorted(set((round(f.geometry.radius*20, 2), round(box(f)[0], 2), round(box(f)[1], 2)) for f in sb.faces if isinstance(f.geometry, adsk.core.Cylinder)))
    out.append('horn centre screw cylinders (dia, x0, x1): %s; box x %.2f..%.2f' % (cyls, box(sb)[0], box(sb)[1]))
    hb = bodies(occ('Shoulder horn'))[0]; out.append('horn box x %.2f..%.2f; arm right cheek: ' % (box(hb)[0], box(hb)[1]))
    ab = bodies(occ('Arm'))[0]
    xs = [10 + k*0.1 for k in range(0, 150) if inside(ab, 10 + k*0.1, 64.0, 83.0)]
    out.append('arm cheeks at (y 64, z 83): x solid %s' % ([round(v, 1) for v in xs[:1] + xs[-1:]]))
    xs = [-25 + k*0.1 for k in range(0, 150) if inside(ab, -25 + k*0.1, 64.0, 83.0)]
    out.append('arm left cheek at (y 64, z 83): x solid %s' % ([round(v, 1) for v in xs[:1] + xs[-1:]]))
    # arm right cheek bore at (64,77): scan radius
    for xx in (17.5, 20.0):
        rs = [r*0.1 for r in range(0, 80) if not inside(ab, xx, 64.0 + r*0.1, 77.0)]
        out.append('arm bore at x %.1f: empty radius up to %.1f (first solid at r %.1f)' % (xx, max([r for r in rs if r < 3.5] or [0]), min([r*0.1 for r in range(0, 80) if inside(ab, xx, 64.0 + r*0.1, 77.0)] or [99])))
    # upright right bore
    rs = [r*0.05 for r in range(0, 120) if inside(tb, 25.5, 64.0 + r*0.05, 77.0)]
    out.append('right upright bore radius: %.2f' % min(rs))
    # 4. line sensor + ultrasonic header
    ls = occ('RoboCore_LineSensor'); lb = bodies(ls)
    if lb:
        bx = [box(b) for b in lb]; out.append('line sensor bodies %d: x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (len(lb), min(b[0] for b in bx), max(b[1] for b in bx), min(b[2] for b in bx), max(b[3] for b in bx), min(b[4] for b in bx), max(b[5] for b in bx)))
        tall = [b for b in bx if b[5] > 14.5]; out.append('   parts above the floor top (z>14.5): %s' % [tuple(round(v, 1) for v in b) for b in tall][:6])
    # 5. pairwise interference (visible root occurrences, bbox pruned), skipping broken refs
    names = []; bods = {}
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if not o.isLightBulbOn: continue
        try: bs = bodies(o)
        except Exception: continue
        if bs: names.append(o.name); bods[o.name] = bs
    def obox(n):
        bx = [box(b) for b in bods[n]]; return (min(b[0] for b in bx), max(b[1] for b in bx), min(b[2] for b in bx), max(b[3] for b in bx), min(b[4] for b in bx), max(b[5] for b in bx))
    ob = {n: obox(n) for n in names}
    def overlap(a, b): return a[0] <= b[1] and b[0] <= a[1] and a[2] <= b[3] and b[2] <= a[3] and a[4] <= b[5] and b[4] <= a[5]
    t0 = time.time(); found = []
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            a, b = names[i], names[j]
            if not overlap(ob[a], ob[b]): continue
            try:
                coll = adsk.core.ObjectCollection.create()
                for x in bods[a]: coll.add(x)
                for x in bods[b]: coll.add(x)
                inp = des.createInterferenceInput(coll); res = des.analyzeInterference(inp)
                vol = sum(res.item(k).interferenceBody.volume for k in range(res.count)) * 1000 if res and res.count else 0
                if vol > 0.001: found.append((a[:38], b[:38], round(vol, 2)))
            except Exception as e: found.append((a[:38], b[:38], 'ERR ' + str(e)[:40]))
            if time.time() - t0 > 400: found.append(('TIMEOUT', '', '')); break
        else: continue
        break
    out.append('interference pairs (mm3): %d in %.0f s' % (len(found), time.time() - t0))
    for f in found: out.append('   %s' % (f,))
    out.append('modified %s' % doc.isModified)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
