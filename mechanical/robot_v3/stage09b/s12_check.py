import adsk.core, adsk.fusion, traceback, math, time
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create; t0 = time.time()
    ok = doc.save("Stage 09b checkpoint: Fred's edits after Stage 09 (bridge, housing, arm, tray; timeline %d), before the hardware pass" % des.timeline.count)
    out.append('checkpoint saved %s, timeline %d' % (ok, des.timeline.count))
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.isVisible and b.volume > 0.0002: res.append((path, b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name[:30])
        walk(o, o.name[:14]); return res
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    # 1. line sensor connector vs the battery cradle
    ls = bodies(occ('RoboCore_LineSensor')); cr = [b for _, b in bodies(occ('Battery cradle'))]
    out.append('--- line sensor parts (box; dist to cradle):')
    for n, b in ls: out.append('   %-40s %s  cradle %.2f' % (n[-40:], box(b), min(dist(b, c) for c in cr)))
    tmp = adsk.fusion.TemporaryBRepManager.get()
    def env_box(x0, x1, y0, y1, z0, z1):
        ob = adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/20, (y0+y1)/20, (z0+z1)/20), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1-x0)/10, (y1-y0)/10, (z1-z0)/10)
        return tmp.createBox(ob)
    tall = [(n, b) for n, b in ls if box(b)[5] > 14.6]
    for n, b in tall:
        bx = box(b)
        env_up = env_box(bx[0]-0.5, bx[1]+0.5, bx[2]-0.5, bx[3]+0.5, bx[5], bx[5]+7)
        env_rear = env_box(bx[0]-0.5, bx[1]+0.5, bx[2]-8, bx[2], bx[4], bx[5]+0.5)
        env_front = env_box(bx[0]-0.5, bx[1]+0.5, bx[3], bx[3]+8, bx[4], bx[5]+0.5)
        tray = [b2 for _, b2 in bodies(occ('Tray'))][0]
        out.append('   plug on %s: top-entry envelope -> cradle %.2f, tray %.2f; rear-entry (-y) -> cradle %.2f, tray %.2f; front-entry (+y) -> cradle %.2f, tray %.2f' % (n[-30:], min(dist(env_up, c) for c in cr), dist(env_up, tray), min(dist(env_rear, c) for c in cr), dist(env_rear, tray), min(dist(env_front, c) for c in cr), dist(env_front, tray)))
    # cradle end plate near the sensor
    out.append('cradle solid at (0, 28, z) for z 12..34: %s' % ''.join('#' if any(inside(c, 0, 28.0, z) for c in cr) else '.' for z in range(12, 35)))
    out.append('cradle solid at (10, y, 20) for y 10..32 step 1: %s' % ''.join('#' if any(inside(c, 10, y, 20) for c in cr) else '.' for y in range(10, 33)))
    # 2. shoulder neighbourhood after Fred's edits
    sv = [b for n, b in bodies(occ('MG90S:1')) if 'base' in n][0]; brg = [b for _, b in bodies(occ('Servo bridge'))][0]; arm = [b for _, b in bodies(occ('Arm'))][0]; hs = [b for _, b in bodies(occ('Ultrasonic housing'))][0]; tray = [b for _, b in bodies(occ('Tray'))][0]
    out.append('servo case box %s; bridge box %s; housing box %s; arm box %s' % (box(sv), box(brg), box(hs), box(arm)))
    out.append('bridge-servo %.3f, bridge-tray %.3f, bridge-arm %.3f, bridge-housing %.3f, housing-tray %.3f, housing-sensor %.3f, arm-tray %.3f, arm-sleeve %.3f' % (dist(brg, sv), dist(brg, tray), dist(brg, arm), dist(brg, hs), dist(hs, tray), min(dist(hs, b) for _, b in bodies(occ('HCSR04'))), dist(arm, tray), dist(arm, [b for _, b in bodies(occ('Shoulder sleeve R'))][0])))
    out.append('bridge slice at y 50 (x -30..30, z 82..46 step 2): B bridge S servo T tray')
    for z in range(82, 45, -2): out.append('   z %2d |%s|' % (z, ''.join('B' if inside(brg, x, 50, z) else ('S' if inside(sv, x, 50, z) else ('T' if inside(tray, x, 50, z) else '.')) for x in range(-30, 31))))
    out.append('bridge slice at x -10 (y 38..80, z 82..46 step 2):')
    for z in range(82, 45, -2): out.append('   z %2d |%s|' % (z, ''.join('B' if inside(brg, -10, y, z) else ('S' if inside(sv, -10, y, z) else ('T' if inside(tray, -10, y, z) else '.')) for y in range(38, 81))))
    # arm left cheek region after Fred's cuts: slice at y 64 (x -24..-14, z 70..86)
    out.append('arm left cheek at y 64 (x -24..-14 step 0.5, z 85..69): A arm, D dowel, T tray')
    dw = [b for _, b in bodies(occ('Shoulder pivot pin'))][0]
    for z in range(85, 68, -1): out.append('   z %2d |%s|' % (z, ''.join('A' if inside(arm, -24 + k*0.5, 64, z) else ('D' if inside(dw, -24 + k*0.5, 64, z) else ('T' if inside(tray, -24 + k*0.5, 64, z) else '.')) for k in range(0, 21))))
    # 3. whole-model interference scan (visible root occurrences, bbox pruned), self-overlap subtracted
    names = []; bods = {}
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        try:
            if not o.isLightBulbOn: continue
            bs = [b for _, b in bodies(o)]
        except Exception: continue
        if bs: names.append(o.name); bods[o.name] = bs
    def obox(bs):
        bx = [box(b) for b in bs]; return (min(b[0] for b in bx), max(b[1] for b in bx), min(b[2] for b in bx), max(b[3] for b in bx), min(b[4] for b in bx), max(b[5] for b in bx))
    ob = {n: obox(bods[n]) for n in names}
    def overlap(a, b): return a[0] <= b[1] and b[0] <= a[1] and a[2] <= b[3] and b[2] <= a[3] and a[4] <= b[5] and b[4] <= a[5]
    def ivol(bs):
        if len(bs) < 1: return 0.0
        c = adsk.core.ObjectCollection.create()
        for b in bs: c.add(b)
        try:
            r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
        except Exception: return -1.0
    selfv = {n: (ivol(bods[n]) if len(bods[n]) > 1 else 0.0) for n in names}
    found = []
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            a, b = names[i], names[j]
            if not overlap(ob[a], ob[b]): continue
            v = ivol(bods[a] + bods[b]) - selfv[a] - selfv[b]
            if v > 0.01: found.append((a[:34], b[:34], round(v, 2)))
            if time.time() - t0 > 500: break
    out.append('--- interference pairs (self-overlap subtracted, mm3): %d' % len(found))
    for f in found: out.append('   %s' % (f,))
    out.append('time %.0f s' % (time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
