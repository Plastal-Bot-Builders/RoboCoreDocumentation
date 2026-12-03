import adsk.core, adsk.fusion, traceback, math, time, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
  des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
  js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
  try:
    P = adsk.core.Point3D.create; t0 = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0002: res.append((path + '/' + c.bRepBodies.item(q).name[:28], b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name[:12])
        walk(o, o.name[:16]); return res
    def gap(a, b): return math.sqrt(sum(max(0.0, max(a[2*i] - b[2*i+1], b[2*i] - a[2*i+1]))**2 for i in range(3)))
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    # 1. whole-model interference, body-level names, pruned (visible occurrences only)
    allb = []
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        try:
            if not o.isLightBulbOn: continue
            allb += bodies(o)
        except Exception: continue
    bx = [box(b) for _, b in allb]; found = []
    for i in range(len(allb)):
        for j in range(i+1, len(allb)):
            if allb[i][0].split('/')[0] == allb[j][0].split('/')[0] and 'Hardware' not in allb[i][0]: continue
            if gap(bx[i], bx[j]) > 0.001: continue
            c = adsk.core.ObjectCollection.create(); c.add(allb[i][1]); c.add(allb[j][1])
            try:
                r = des.analyzeInterference(des.createInterferenceInput(c)); v = sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
            except Exception: v = -1
            if v > 0.01 or v < 0: found.append((allb[i][0][-40:], allb[j][0][-40:], round(v, 2)))
            if time.time() - t0 > 420: break
        else: continue
        break
    out.append('--- interference (body pairs across occurrences, mm3): %d in %.0f s' % (len(found), time.time() - t0))
    for f in found: out.append('   %s' % (f,))
    # 2. motor plug envelopes vs the notched cradle (PH housing 8 along -x from the header face, 5.5 y, 14.5 z)
    tmp = adsk.fusion.TemporaryBRepManager.get()
    def env_box(x0, x1, y0, y1, z0, z1):
        ob = adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/20, (y0+y1)/20, (z0+z1)/20), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1-x0)/10, (y1-y0)/10, (z1-z0)/10)
        return tmp.createBox(ob)
    cr = [b for _, b in bodies(occ('Battery cradle'))]; cells = [b for _, b in bodies(occ('Battery cells'))]; tray = [b for _, b in bodies(occ('Tray'))][0]
    for sgn in (1, -1):
        env = env_box(min(sgn*35.47, sgn*27.47), max(sgn*35.47, sgn*27.47), -60.07, -54.57, 20.75, 35.25)
        wires = env_box(min(sgn*27.47, sgn*24.0), max(sgn*27.47, sgn*24.0), -60.07, -54.57, 20.75, 40.0)
        out.append('motor plug (%s): housing envelope -> cradle %.2f, cells %.2f, tray %.2f; wire bend zone -> cradle %.2f, cells %.2f' % ('right' if sgn > 0 else 'left', min(dist(env, c) for c in cr), min(dist(env, c) for c in cells), dist(env, tray), min(dist(wires, c) for c in cr), min(dist(wires, c) for c in cells)))
    # 3. joint-driven sweep vs Fred's reworked housing / bridge (every 5 deg) and the hardware
    arm_occs = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'Hardware arm', 'Dowel ISO 2338', 'MG90S:2', 'Jaw L', 'Jaw R', 'Wrist horn', 'Screws M2x4 (gripper horn)']
    ch_occs = ['Tray', 'Servo bridge', 'Ultrasonic housing', 'HCSR04', 'Front caster bridge', 'Battery cradle', 'MG90S:1', 'Upper bridge', 'Hardware chassis', 'RoboCore_V2:1', 'Caster REF front']
    ch = {}
    for n in ch_occs:
        o = occ(n)
        if o: ch[n.split(':')[0][:14]] = [b for _, b in bodies(o)]
    cols = list(ch.keys()); table = []; lim_hi = math.degrees(sm.rotationLimits.maximumValue)
    for aj in list(range(-95, 46, 5)) + [lim_hi]:
        sm.rotationValue = math.radians(aj); adsk.doEvents()
        ab = []
        for n in arm_occs:
            o = occ(n)
            if o: ab += bodies(o)
        abx = [box(b) for _, b in ab]; low = min(((n, b_[4]) for (n, b), b_ in zip(ab, abx)), key=lambda t: t[1])
        row = {'joint': aj, 'design': -aj, 'zmin': round(low[1], 2)}
        for cn in cols:
            best = 99.0
            for cb in ch[cn]:
                cbx = box(cb)
                for (n, b), x in zip(ab, abx):
                    if gap(x, cbx) > 6: continue
                    d = dist(b, cb)
                    if d < best: best = d
            row[cn] = round(best, 2) if best < 99 else None
        table.append(row)
    sm.rotationValue = 0.0; adsk.doEvents()
    json.dump(table, open(SP + '/s12_sweep.json', 'w'), indent=1)
    hdr = ['joint', 'design', 'zmin'] + cols; out.append('--- sweep (joint = -design; min mm, None > 6):'); out.append('   ' + ' | '.join(h[:10] for h in hdr))
    for r in table: out.append('   ' + ' | '.join(str(r.get(h)) for h in hdr))
    # wrist servo follows; sleeve/dowel/M2x20 rotate with the arm
    sm.rotationValue = math.radians(30); adsk.doEvents()
    w = [b for n, b in bodies(occ('MG90S:2')) if 'base' in n][0]; dw = [b for _, b in bodies(occ('Dowel ISO 2338'))][0]; m20 = [b for _, b in bodies(occ('Hardware arm'))][0]
    out.append('at design -30: wrist servo zmin %.1f (83.2 at 0), dowel box y %.2f..%.2f (61.5..66.5 at 0), M2x20 box y %.2f..%.2f (62..66 at 0)' % (box(w)[4], box(dw)[2], box(dw)[3], box(m20)[2], box(m20)[3]))
    sm.rotationValue = 0.0; adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b validation: interference, motor plug clearance, sweep re-run with the hardware')
    out.append('saved; timeline %d; %.0f s' % (des.timeline.count, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try: sm.rotationValue = 0.0
  except Exception: pass
  print('\n'.join(out))
