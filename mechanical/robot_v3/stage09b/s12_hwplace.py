import adsk.core, adsk.fusion, traceback, math, time
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create; t0 = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    def mat(rot, origin):
        m = adsk.core.Matrix3D.create(); o = P(origin[0]/10, origin[1]/10, origin[2]/10)
        if rot == 'z+x': m.setWithCoordinateSystem(o, V(0, 0, -1), V(0, 1, 0), V(1, 0, 0))
        elif rot == 'z-x': m.setWithCoordinateSystem(o, V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0))
        elif rot == 'z+y': m.setWithCoordinateSystem(o, V(1, 0, 0), V(0, 0, -1), V(0, 1, 0))
        return m
    plan = [
        ('Bearing MR85ZZ', [('z+x', (24.95, 64, 77)), ('z+x', (-27.45, 64, 77))]),
        ('Dowel ISO 2338 5 m6 x 10 (STEP', [('z+x', (-28.5, 64, 77))]),
        ('Screw ISO 7045 M2x20', [('z+x', (28.75, 64, 77))]),
        ('Screw ISO 7380 M3x8', [('z+x', (27.45, 47.5, 56.0)), ('z+x', (27.45, 51.0, 62.0)), ('z-x', (-27.45, 47.5, 56.0)), ('z-x', (-27.45, 51.0, 62.0))]),
        ('Screw ISO 7045 M2x6', [('z-x', (0.0, 44.51, 76.95)), ('z-x', (0.0, 72.51, 76.95))]),
        ('Screw ISO 7045 M2x10', [('z+y', (25.5, 74.0, 49.0)), ('z+y', (-25.5, 74.0, 49.0))]),
        ('Heat-set insert M3', [('z+x', (23.5, 47.5, 56.0)), ('z+x', (23.5, 51.0, 62.0)), ('z-x', (-23.5, 47.5, 56.0)), ('z-x', (-23.5, 51.0, 62.0))]),
        ('Heat-set insert M2', [('z-x', (2.75, 44.51, 76.95)), ('z-x', (2.75, 72.51, 76.95))]),
    ]
    # matrix sanity
    m = mat('z+x', (24.95, 64, 77)); p = P(0, 0, 0.25); p.transformBy(m); q = P(0.4, 0, 0); q.transformBy(m)
    out.append('matrix check z+x: local (0,0,2.5mm) -> (%.2f, %.2f, %.2f) mm; local (4,0,0) -> (%.2f, %.2f, %.2f)' % (p.x*10, p.y*10, p.z*10, q.x*10, q.y*10, q.z*10))
    # drop the groups that hold the hardware, place, snapshot, regroup
    for i in range(root.rigidGroups.count - 1, -1, -1):
        g = root.rigidGroups.item(i)
        if g.name.startswith('RG chassis') or g.name.startswith('RG arm'): g.deleteMe()
    placed = {}
    for prefix, places in plan:
        insts = occs(prefix)
        if len(insts) != len(places): out.append('%s: %d instances vs %d placements' % (prefix, len(insts), len(places)))
        for o, pl in zip(insts, places):
            o.transform = mat(*pl)
        placed[prefix] = insts
    adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    for prefix, insts in placed.items():
        for o in insts: out.append('   %-26s box %s' % (prefix[:26], box(body(o))))
    def coll(*oc):
        c = adsk.core.ObjectCollection.create()
        for o in oc:
            if o is not None: c.add(o)
        return c
    chassis_names = ['Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_LineSensor', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'Caster REF front', 'Caster REF rear', 'Upper bridge', 'RoboCore_V2:1', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'MG90S:1']
    ch_hw = [o for prefix, insts in placed.items() for o in insts if 'Dowel' not in prefix and 'M2x20' not in prefix]
    arm_hw = [o for prefix, insts in placed.items() for o in insts if 'Dowel' in prefix or 'M2x20' in prefix]
    rg = root.rigidGroups.add(coll(occ('Tray'), *[occ(n) for n in chassis_names], *ch_hw), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, bearings, inserts, screws)'
    arm_names = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'MG90S:2']
    rga = root.rigidGroups.add(coll(*[occ(n) for n in arm_names], *arm_hw), True); rga.name = 'RG arm (boom, horn, sleeve, M2x20, dowel, wrist servo; rotates about the shoulder)'
    out.append('rigid groups %d: chassis %d, arm %d' % (root.rigidGroups.count, rg.occurrences.count, rga.occurrences.count))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b hardware: STEP hardware placed (coordinate-system transforms), rigid groups rebuilt')
    # fit checks
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inter(a, b):
        c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b); r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    tray = body(occ('Tray')); bridge = body(occ('Servo bridge')); arm = body(occ('Arm')); sleeve = body(occ('Shoulder sleeve R')); housing = body(occ('Ultrasonic housing'))
    tgt = {'Bearing': [('tray', tray), ('sleeve', sleeve), ('arm', arm)], 'Dowel': [('arm', arm), ('tray', tray)], 'M2x20': [('sleeve', sleeve), ('arm', arm), ('tray', tray)], 'M3x8': [('tray', tray), ('bridge', bridge)], 'M2x6': [('bridge', bridge)], 'M2x10': [('housing', housing), ('tray', tray)], 'insert M3': [('bridge', bridge)], 'insert M2': [('bridge', bridge)]}
    for prefix, insts in placed.items():
        key = next(k for k in tgt if k in prefix)
        for o in insts:
            b = body(o); out.append('   %-20s %s' % (prefix[:20], ', '.join('%s d %.2f i %.2f' % (n, dist(b, t), inter(b, t)) for n, t in tgt[key])))
    # shoulder motion still fine with the hardware in the groups
    js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
    sm.rotationValue = math.radians(30); adsk.doEvents(); d1 = box(body(occs('Dowel ISO 2338 5 m6 x 10 (STEP')[0])); s1 = box(body(occs('Screw ISO 7045 M2x20')[0])); b1 = box(body(occs('Bearing MR85ZZ')[0]))
    sm.rotationValue = 0.0; adsk.doEvents()
    out.append('at design -30: dowel y %.1f..%.1f (rotates), M2x20 y %.1f..%.1f (rotates), bearing R y %.1f..%.1f (fixed)' % (d1[2], d1[3], s1[2], s1[3], b1[2], b1[3]))
    # views
    saved_sk, saved_pl = [], []
    def walk(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved_sk.append(s); s.isVisible = False
        for i in range(comp.constructionPlanes.count):
            p_ = comp.constructionPlanes.item(i)
            if p_.isLightBulbOn: saved_pl.append(p_); p_.isLightBulbOn = False
        for i in range(comp.occurrences.count):
            try: walk(comp.occurrences.item(i).component, seen)
            except Exception: pass
    walk(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = V(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s12h_bearing_R.png', (150, 10, 120), (24, 63, 76)); shot('s12h_pivot_L.png', (-150, 10, 120), (-23, 63, 76)); shot('s12h_pads_R.png', (120, -40, 70), (28, 50, 58)); shot('s12h_tabs.png', (-120, 20, 95), (-2, 58, 76)); shot('s12h_ears.png', (60, 200, 90), (0, 70, 50)); shot('s12h_iso.png', (340, -240, 250), (0, 50, 60)); shot('s12h_bearing_R_axis.png', (120, 64, 77), (24, 64, 77), persp=0.25)
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
    out.append('done; timeline %d; modified %s; %.0f s' % (des.timeline.count, doc.isModified, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
