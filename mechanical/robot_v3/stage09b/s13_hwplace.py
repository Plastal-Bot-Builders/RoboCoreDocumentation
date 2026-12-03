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
        if rot == 'z+z': m.setWithCoordinateSystem(o, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1))
        elif rot == 'z-z': m.setWithCoordinateSystem(o, V(1, 0, 0), V(0, -1, 0), V(0, 0, -1))
        elif rot == 'z+x': m.setWithCoordinateSystem(o, V(0, 0, -1), V(0, 1, 0), V(1, 0, 0))
        elif rot == 'z-x': m.setWithCoordinateSystem(o, V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0))
        return m
    plan = [
        ('Heat-set insert M3 4.0x5.0 (STEP; front caster', [('z-z', (44, 67, 14.5)), ('z-z', (44, 79, 14.5)), ('z-z', (-44, 67, 14.5)), ('z-z', (-44, 79, 14.5))]),
        ('Screw ISO 7380 M3x8 button (STEP; floor to caster', [('z-z', (44, 67, 10.5)), ('z-z', (44, 79, 10.5)), ('z-z', (-44, 67, 10.5)), ('z-z', (-44, 79, 10.5))]),
        ('Screw ISO 7380 M3x10 button', [('z-z', (17, -78.5, 10.5)), ('z-z', (-17, -78.5, 10.5)), ('z-z', (10, -57.5, 10.5)), ('z-z', (-10, -57.5, 10.5)), ('z-z', (10, 22.5, 10.5)), ('z-z', (-10, 22.5, 10.5))]),
        ('Screw ISO 7045 M2x6 pan (STEP; controller', [('z+z', (-30.5, 26.6, 53.5)), ('z+z', (30.6, 26.2, 53.5))]),
        ('Screw ISO 7045 M2x4 pan', [('z+z', (-30.9, -26.8, 53.5)), ('z+z', (30.9, -26.9, 53.5))]),
        ('Screw ISO 7045 M2x8 pan', [('z-z', (25.5, 40.1, 10.5)), ('z-z', (-25.5, 40.1, 10.5))]),
        ('Screw ISO 7045 M3x16 pan', [('z-z', (7.5, 73, 5.5)), ('z-z', (-7.5, 73, 5.5)), ('z-z', (7.5, -82.5, 5.0)), ('z-z', (-7.5, -82.5, 5.0))]),
        ('Nut ISO 4032 M3', [('z+z', (7.5, 73, 18.4)), ('z+z', (-7.5, 73, 18.4)), ('z+z', (7.5, -82.5, 18.4)), ('z+z', (-7.5, -82.5, 18.4))]),
    ]
    old = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG chassis')), None)
    members = [old.occurrences.item(k) for k in range(old.occurrences.count)] if old else []
    top = [m for m in members if m.assemblyContext is None]
    if old: old.deleteMe()
    placed = {}
    for prefix, places in plan:
        insts = occs(prefix)
        # the M3x8 / M2x6 / M3 insert prefixes also match the Stage 09b shoulder/bridge instances: keep only those not already on the x axis of the earlier placements
        if len(insts) != len(places): out.append('%s: %d instances for %d placements' % (prefix[:40], len(insts), len(places)))
        for o, pl in zip(insts, places): o.transform = mat(*pl)
        placed[prefix] = insts[:len(places)]
    adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def coll(*oc):
        c = adsk.core.ObjectCollection.create()
        for o in oc:
            if o is not None: c.add(o)
        return c
    allnew = [o for insts in placed.values() for o in insts]
    rg = root.rigidGroups.add(coll(*top, *allnew), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, all chassis hardware)'
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b hardware 2: all chassis hardware placed (caster bridge, saddle, cradle, PCBs, provisional casters)')
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inter(a, b):
        c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b); r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    parts = {n: body(occ(n)) for n in ('Tray', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Caster REF front', 'Caster REF rear')}
    v2 = occ('RoboCore_V2:1'); pcbb = None
    for q in range(v2.childOccurrences.count):
        ch = v2.childOccurrences.item(q)
        if ch.name.startswith('RoboCore_V2_PCB'): pcbb = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
    ls = occ('RoboCore_LineSensor'); lsb = None
    for q in range(ls.childOccurrences.count):
        ch = ls.childOccurrences.item(q)
        if 'PCB' in ch.name: lsb = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
    tg = {0: [('tray', parts['Tray']), ('bridge', parts['Front caster bridge'])], 1: [('tray', parts['Tray']), ('bridge', parts['Front caster bridge'])], 2: [('tray', parts['Tray']), ('saddle', parts['Rear caster saddle']), ('cradle', parts['Battery cradle'])], 3: [('tray', parts['Tray']), ('PCB', pcbb)], 4: [('tray', parts['Tray']), ('PCB', pcbb)], 5: [('tray', parts['Tray']), ('LS PCB', lsb)], 6: [('bridge', parts['Front caster bridge']), ('saddle', parts['Rear caster saddle']), ('caster F', parts['Caster REF front']), ('caster R', parts['Caster REF rear'])], 7: [('bridge', parts['Front caster bridge']), ('saddle', parts['Rear caster saddle'])]}
    for idx, (prefix, places) in enumerate(plan):
        for o in placed[prefix]:
            b = body(o); bx = box(b)
            out.append('   %-28s z %5.1f..%5.1f at (%6.1f,%6.1f): %s' % (prefix[:28], bx[4], bx[5], (bx[0]+bx[1])/2, (bx[2]+bx[3])/2, ', '.join('%s d%.2f i%.2f' % (k, dist(b, t), inter(b, t)) for k, t in tg[idx] if t is not None)))
    # ground clearance of the lowest hardware
    low = min((box(body(o))[4], o.name[:30]) for o in allnew); out.append('lowest hardware point z %.1f (%s); tyre contact plane z 0' % low)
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
    shot('s13_underside.png', (120, -80, -220), (0, 0, 15), (0, 1, 0)); shot('s13_nose_below.png', (80, 160, -120), (0, 70, 15), (0, 1, 0)); shot('s13_pcb_screws.png', (120, 120, 200), (0, 0, 53)); shot('s13_caster_front.png', (90, 150, 60), (0, 73, 18)); shot('s13_cradle_below.png', (-60, -30, -150), (0, -20, 12), (0, 1, 0)); shot('s13_iso.png', (340, -240, 250), (0, 50, 60))
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
    out.append('done; timeline %d; modified %s; %.0f s' % (des.timeline.count, doc.isModified, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
