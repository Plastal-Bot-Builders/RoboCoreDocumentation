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
        m = adsk.core.Matrix3D.create(); o = P(origin[0]/10, origin[1]/10, origin[2]/10)
        if rot == 'z+z': m.setWithCoordinateSystem(o, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1))
        elif rot == 'z-z': m.setWithCoordinateSystem(o, V(1, 0, 0), V(0, -1, 0), V(0, 0, -1))
        return m
    steel = L.appearance('Hardware steel (STEP)', (205, 205, 210)); brass = L.appearance('Hardware brass (STEP)', (200, 160, 80))
    plan = [
        ('Insert_heatset_M3_OD4.0_L5.0', 'Heat-set insert M3 4.0x5.0 (STEP; front caster bridge pads, from below)', brass, [('z-z', (44, 67, 14.5)), ('z-z', (44, 79, 14.5)), ('z-z', (-44, 67, 14.5)), ('z-z', (-44, 79, 14.5))], 'chassis'),
        ('Screw_ISO7380_M3x8_button', 'Screw ISO 7380 M3x8 button (STEP; floor to caster bridge inserts, from below)', steel, [('z-z', (44, 67, 10.5)), ('z-z', (44, 79, 10.5)), ('z-z', (-44, 67, 10.5)), ('z-z', (-44, 79, 10.5))], 'chassis'),
        ('Screw_ISO7380_M3x10_button', 'Screw ISO 7380 M3x10 button (STEP; thread-forming, floor to rear saddle / battery cradle, from below)', steel, [('z-z', (17, -78.5, 10.5)), ('z-z', (-17, -78.5, 10.5)), ('z-z', (10, -57.5, 10.5)), ('z-z', (-10, -57.5, 10.5)), ('z-z', (10, 22.5, 10.5)), ('z-z', (-10, 22.5, 10.5))], 'chassis'),
        ('Screw_ISO7045_M2x6_pan', 'Screw ISO 7045 M2x6 pan (STEP; controller PCB front tabs, thread-forming)', steel, [('z+z', (-30.5, 26.6, 53.5)), ('z+z', (30.6, 26.2, 53.5))], 'chassis'),
        ('Screw_ISO7045_M2x4_pan', 'Screw ISO 7045 M2x4 pan (STEP; controller PCB rear tabs, thread-forming)', steel, [('z+z', (-30.9, -26.8, 53.5)), ('z+z', (30.9, -26.9, 53.5))], 'chassis'),
        ('Screw_ISO7045_M2x8_pan', 'Screw ISO 7045 M2x8 pan (STEP; line sensor to floor pilots, from below)', steel, [('z-z', (25.5, 40.1, 10.5)), ('z-z', (-25.5, 40.1, 10.5))], 'chassis'),
        ('Screw_ISO7045_M3x16_pan', 'Screw ISO 7045 M3x16 pan (STEP; PROVISIONAL casters to bridge / saddle, from below)', steel, [('z-z', (7.5, 73, 5.5)), ('z-z', (-7.5, 73, 5.5)), ('z-z', (7.5, -82.5, 5.0)), ('z-z', (-7.5, -82.5, 5.0))], 'chassis'),
        ('Nut_ISO4032_M3', 'Nut ISO 4032 M3 (STEP; PROVISIONAL caster screws, in the bridge / saddle)', steel, [('z+z', (7.5, 73, 18.4)), ('z+z', (-7.5, 73, 18.4)), ('z+z', (7.5, -82.5, 18.4)), ('z+z', (-7.5, -82.5, 18.4))], 'chassis'),
    ]
    # reuse already-imported components where the same STEP is in the document
    existing = {}
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if '(STEP' in o.name:
            try: existing.setdefault(o.component.name.split(' (STEP')[0], o.component)
            except Exception: pass
    new_occs = []
    for fname, cname, app_, places, grp in plan:
        base = cname.split(' (STEP')[0]
        comp = next((c for k, c in existing.items() if k.startswith(base.split(' (')[0]) and base.split(' ')[1:3] == k.split(' ')[1:3]), None)
        if comp is None:
            path = os.path.join(STEP, fname + '.step'); before = set(root.occurrences.item(i).name for i in range(root.occurrences.count))
            opts = imp.createSTEPImportOptions(path); opts.isViewFit = False
            try: imp.importToTarget(opts, root)
            except Exception: pass
            added = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name not in before and root.occurrences.item(i).component.bRepBodies.count > 0]
            if not added: out.append('import failed: %s' % fname); continue
            o = added[0]; comp = o.component; comp.name = cname
            for q in range(comp.bRepBodies.count): L.paint(comp.bRepBodies.item(q), app_)
            o.transform = mat(*places[0]); occs = [o]; rest = places[1:]
        else:
            occs = []; rest = places
        for pl in rest: occs.append(root.occurrences.addExistingComponent(comp, mat(*pl)))
        new_occs += occs; out.append('%s: %d instances' % (cname[:48], len(occs)))
    adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    # add to RG chassis: rebuild it with the new members
    def coll(*oc):
        c = adsk.core.ObjectCollection.create()
        for o in oc:
            if o is not None: c.add(o)
        return c
    old = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG chassis')), None)
    members = [old.occurrences.item(k) for k in range(old.occurrences.count)] if old else []
    top = [m for m in members if m.assemblyContext is None]
    if old: old.deleteMe()
    rg = root.rigidGroups.add(coll(*top, *new_occs), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, all chassis hardware)'
    out.append('RG chassis rebuilt: %d occurrences' % rg.occurrences.count)
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b hardware 2: caster bridge inserts and screws, saddle / cradle / PCB / line-sensor screws, provisional caster screws and nuts')
    # checks
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inter(a, b):
        c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b); r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    parts = {n: body(occ(n)) for n in ('Tray', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Caster REF front', 'Caster REF rear')}
    pcb = next(b for n, b in [(oc.name, oc) for oc in [root.occurrences.item(i) for i in range(root.occurrences.count)] if oc.name.startswith('RoboCore_V2:1')] for b in [None]) if False else None
    v2 = occ('RoboCore_V2:1'); pcbb = None
    for q in range(v2.childOccurrences.count):
        ch = v2.childOccurrences.item(q)
        if ch.name.startswith('RoboCore_V2_PCB'): pcbb = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
    ls = occ('RoboCore_LineSensor'); lsb = None
    for q in range(ls.childOccurrences.count):
        ch = ls.childOccurrences.item(q)
        if 'PCB' in ch.name: lsb = ch.component.bRepBodies.item(0).createForAssemblyContext(ch)
    for o in new_occs:
        b = body(o); n = o.name; tg = []
        if 'caster bridge' in n or 'casters to bridge' in n: tg = [('tray', parts['Tray']), ('bridge', parts['Front caster bridge'])] if 'casters' not in n else [('front bridge', parts['Front caster bridge']), ('rear saddle', parts['Rear caster saddle']), ('caster F', parts['Caster REF front']), ('caster R', parts['Caster REF rear'])]
        elif 'Nut' in n: tg = [('front bridge', parts['Front caster bridge']), ('rear saddle', parts['Rear caster saddle'])]
        elif 'saddle / battery' in n: tg = [('tray', parts['Tray']), ('saddle', parts['Rear caster saddle']), ('cradle', parts['Battery cradle'])]
        elif 'controller PCB' in n: tg = [('tray', parts['Tray'])] + ([('PCB', pcbb)] if pcbb else [])
        elif 'line sensor' in n: tg = [('tray', parts['Tray'])] + ([('LS PCB', lsb)] if lsb else [])
        bx = box(b); out.append('   %-30s z %5.1f..%5.1f at (%6.1f,%6.1f): %s' % (n[:30], bx[4], bx[5], (bx[0]+bx[1])/2, (bx[2]+bx[3])/2, ', '.join('%s d%.2f i%.2f' % (k, dist(b, t), inter(b, t)) for k, t in tg if t is not None)))
    out.append('done; timeline %d; %.0f s' % (des.timeline.count, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
