import adsk.core, adsk.fusion, traceback, math, sys, os, time
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
STEP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; imp = app.importManager
    P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create; t0 = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def mat(rot, origin):
        m = adsk.core.Matrix3D.create()
        if rot == 'z+x': m.setToRotation(math.radians(90), V(0, 1, 0), P(0, 0, 0))
        elif rot == 'z-x': m.setToRotation(math.radians(-90), V(0, 1, 0), P(0, 0, 0))
        elif rot == 'z+y': m.setToRotation(math.radians(-90), V(1, 0, 0), P(0, 0, 0))
        m.translation = V(origin[0]/10, origin[1]/10, origin[2]/10); return m
    steel = L.appearance('Hardware steel (STEP)', (205, 205, 210)); brass = L.appearance('Hardware brass (STEP)', (200, 160, 80)); bear = L.appearance('Hardware bearing (STEP)', (120, 125, 135))
    plan = [
        ('Bearing_MR85ZZ_5x8x2.5', 'Bearing MR85ZZ 5x8x2.5 (STEP)', bear, [('z+x', (24.95, 64, 77)), ('z+x', (-27.45, 64, 77))]),
        ('Dowel_ISO2338_5m6x10', 'Dowel ISO 2338 5 m6 x 10 (STEP; pressed in the arm left cheek)', steel, [('z+x', (-28.5, 64, 77))]),
        ('Screw_ISO7045_M2x20_pan', 'Screw ISO 7045 M2x20 pan (STEP; shoulder sleeve into the MG90S spline)', steel, [('z+x', (28.75, 64, 77))]),
        ('Screw_ISO7380_M3x8_button', 'Screw ISO 7380 M3x8 button (STEP; uprights to bridge pads)', steel, [('z+x', (27.45, 47.5, 56.0)), ('z+x', (27.45, 51.0, 62.0)), ('z-x', (-27.45, 47.5, 56.0)), ('z-x', (-27.45, 51.0, 62.0))]),
        ('Screw_ISO7045_M2x6_pan', 'Screw ISO 7045 M2x6 pan (STEP; servo tabs into the plate inserts)', steel, [('z-x', (0.0, 44.51, 76.95)), ('z-x', (0.0, 72.51, 76.95))]),
        ('Screw_ISO7045_M2x10_pan', 'Screw ISO 7045 M2x10 pan (STEP; housing ears, thread-forming)', steel, [('z+y', (25.5, 74.0, 49.0)), ('z+y', (-25.5, 74.0, 49.0))]),
        ('Insert_heatset_M3_OD4.0_L5.0', 'Heat-set insert M3 4.0x5.0 (STEP; bridge pads)', brass, [('z+x', (23.5, 47.5, 56.0)), ('z+x', (23.5, 51.0, 62.0)), ('z-x', (-23.5, 47.5, 56.0)), ('z-x', (-23.5, 51.0, 62.0))]),
        ('Insert_heatset_M2_OD3.2_L3.0', 'Heat-set insert M2 3.2x3.0 (STEP; bridge plate, servo tabs)', brass, [('z-x', (2.75, 44.51, 76.95)), ('z-x', (2.75, 72.51, 76.95))]),
    ]
    last = root.occurrences.item(root.occurrences.count - 1)
    out.append('last occurrence from the test: %s, bodies %d, children %d' % (last.name[:40], last.component.bRepBodies.count, last.childOccurrences.count))
    if 'Dowel' in last.name or 'dowel' in last.name.lower() or last.component.bRepBodies.count == 1 and 'STEP' not in last.name:
        bb = last.component.bRepBodies.item(0).boundingBox if last.component.bRepBodies.count else None
        if bb: out.append('   test body box x %.2f..%.2f z %.2f..%.2f (expect 5 dia x 10)' % (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.z*10, bb.maxPoint.z*10))
        last.deleteMe(); out.append('   test import removed')
    new_occs = {}
    for fname, cname, app_, places in plan:
        path = os.path.join(STEP, fname + '.step')
        before = set(root.occurrences.item(i).name for i in range(root.occurrences.count))
        opts = imp.createSTEPImportOptions(path); opts.isViewFit = False
        try: imp.importToTarget(opts, root)
        except Exception as e: out.append('   (import raised %s; checking what was added)' % str(e)[:50])
        added = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name not in before]
        added = [o for o in added if o.component.bRepBodies.count > 0 or o.childOccurrences.count > 0]
        if not added: out.append('import of %s produced no occurrence' % fname); continue
        o = added[0]; comp = o.component; comp.name = cname
        for q in range(comp.bRepBodies.count): L.paint(comp.bRepBodies.item(q), app_)
        o.transform = mat(*places[0]); occs = [o]
        for pl in places[1:]: occs.append(root.occurrences.addExistingComponent(comp, mat(*pl)))
        new_occs[cname] = occs
        out.append('%s: %d bodies, %d instances (%.0f s)' % (cname[:40], comp.bRepBodies.count, len(occs), time.time() - t0))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b hardware: STEP models imported (bearings, dowel, screws, inserts) and placed')
    # retire the dimension-only bodies and the old dowel reference
    for nm in ('Hardware chassis', 'Hardware arm'):
        o = occ(nm)
        if o: o.deleteMe()
    old_dowel = occ('Dowel ISO 2338 5 m6 x 10 (steel; pressed')
    if old_dowel: old_dowel.isLightBulbOn = False; old_dowel.isGrounded = True
    # regroup
    def coll(*occs):
        c = adsk.core.ObjectCollection.create()
        for o in occs:
            if o is not None: c.add(o)
        return c
    for i in range(root.rigidGroups.count - 1, -1, -1):
        g = root.rigidGroups.item(i)
        if g.name.startswith('RG chassis') or g.name.startswith('RG arm') or g.name.startswith('RG archive'): g.deleteMe()
    chassis_names = ['Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_LineSensor', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'Caster REF front', 'Caster REF rear', 'Upper bridge', 'RoboCore_V2:1', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'MG90S:1']
    ch_hw = []
    for cname, occs in new_occs.items():
        if 'Dowel' in cname or 'M2x20' in cname: continue
        ch_hw += occs
    rg = root.rigidGroups.add(coll(occ('Tray'), *[occ(n) for n in chassis_names], *ch_hw), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, bearings, inserts, screws)'
    arm_hw = [o for cname, occs in new_occs.items() for o in occs if 'Dowel' in cname or 'M2x20' in cname]
    arm_names = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'MG90S:2']
    rga = root.rigidGroups.add(coll(*[occ(n) for n in arm_names], *arm_hw), True); rga.name = 'RG arm (boom, horn, sleeve, M2x20, dowel, wrist servo; rotates about the shoulder)'
    arch_names = ['Truss R', 'Truss L', 'Motor plate R', 'Motor plate L', 'Backplate', 'Bezel', 'Caster cup (1):2', 'Caster cup (1):3', 'Peg (1):2', 'Peg (1):3', 'Pin (1):2', 'Crossbar (1)', 'Shoulder peg', 'Servo seat', 'Screw M2x8 (shoulder horn centre)', 'Screws M2x8 (shoulder servo tabs)', 'Dowel ISO 2338 5 m6 x 10 (steel; pressed']
    arch = [occ(n) for n in arch_names if occ(n)]
    for o in arch: o.isGrounded = True
    rgx = root.rigidGroups.add(coll(*arch), True); rgx.name = 'RG archive (obsolete, empty or superseded components, hidden, grounded, not in the build)'
    out.append('rigid groups %d: chassis %d, arm %d, archive %d' % (root.rigidGroups.count, rg.occurrences.count, rga.occurrences.count, rgx.occurrences.count))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b hardware: dimension-only hardware bodies retired; rigid groups updated with the STEP hardware')
    # checks: each hardware instance vs its mating parts
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    tray = body(occ('Tray')); bridge = body(occ('Servo bridge')); arm = body(occ('Arm')); sleeve = body(occ('Shoulder sleeve R')); housing = body(occ('Ultrasonic housing'))
    def inter(a, b):
        c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b); r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    for cname, occs in new_occs.items():
        for o in occs:
            b = body(o); bb = b.boundingBox
            tgt = {'Bearing': [('tray', tray), ('sleeve', sleeve)], 'Dowel': [('arm', arm), ('tray', tray)], 'M2x20': [('sleeve', sleeve), ('arm', arm)], 'M3x8': [('tray', tray), ('bridge', bridge)], 'M2x6': [('bridge', bridge)], 'M2x10': [('housing', housing), ('tray', tray)], 'M3 4.0': [('bridge', bridge)], 'M2 3.2': [('bridge', bridge)]}
            key = next(k for k in tgt if k in cname)
            out.append('   %-28s at x %6.2f..%6.2f: %s' % (cname[:28], bb.minPoint.x*10, bb.maxPoint.x*10, ', '.join('%s d %.2f i %.2f' % (n, dist(b, t), inter(b, t)) for n, t in tgt[key])))
    # views
    saved_sk, saved_pl = [], []
    def walk(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved_sk.append(s); s.isVisible = False
        for i in range(comp.constructionPlanes.count):
            p = comp.constructionPlanes.item(i)
            if p.isLightBulbOn: saved_pl.append(p); p.isLightBulbOn = False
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
    for p in saved_pl: p.isLightBulbOn = True
    out.append('done; timeline %d; modified %s; %.0f s' % (des.timeline.count, doc.isModified, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
