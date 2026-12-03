import adsk.core, adsk.fusion, traceback, math, time, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create; t_start = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o, skip=()):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            if any(s in oc.name for s in skip): return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0005: res.append((path, b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path)
        walk(o, o.name.split(':')[0][:22]); return res
    def box(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10)
    def gap(a, b):
        return math.sqrt(sum(max(0.0, max(a[2*i] - b[2*i+1], b[2*i] - a[2*i+1]))**2 for i in range(3)))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def big(o): return max((b for _, b in bodies(o)), key=lambda b: b.volume)
    # 1. assembly state
    out.append('grounded tray %s; rigid groups %d; as-built joints %d' % (occ('Tray').isGrounded, root.rigidGroups.count, root.asBuiltJoints.count))
    for i in range(root.rigidGroups.count): g = root.rigidGroups.item(i); out.append('   RG: %s (%d)' % (g.name[:70], g.occurrences.count))
    for i in range(root.asBuiltJoints.count):
        j = root.asBuiltJoints.item(i); jm = adsk.fusion.RevoluteJointMotion.cast(j.jointMotion); lim = jm.rotationLimits
        out.append('   joint: %s | %s -> %s | limits %s..%s deg | axis %s at (%.1f, %.1f, %.1f)' % (j.name[:40], j.occurrenceOne.name[:14], j.occurrenceTwo.name[:14], round(math.degrees(lim.minimumValue), 1) if lim.isMinimumValueEnabled else '-', round(math.degrees(lim.maximumValue), 1) if lim.isMaximumValueEnabled else '-', tuple(round(v, 2) for v in (j.geometry.primaryAxisVector.x, j.geometry.primaryAxisVector.y, j.geometry.primaryAxisVector.z)), j.geometry.origin.x*10, j.geometry.origin.y*10, j.geometry.origin.z*10))
    ungrouped = []
    grouped = set()
    for i in range(root.rigidGroups.count):
        g = root.rigidGroups.item(i)
        for k in range(g.occurrences.count): grouped.add(g.occurrences.item(k).name)
    jointed = set()
    for i in range(root.asBuiltJoints.count): jointed.add(root.asBuiltJoints.item(i).occurrenceTwo.name)
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        try: gnd = o.isGrounded
        except Exception: gnd = None; ungrouped.append(o.name[:30] + ' (broken reference, cannot be grouped)'); continue
        if o.name not in grouped and o.name not in jointed and not gnd: ungrouped.append(o.name[:30])
    out.append('root occurrences neither grouped, jointed nor grounded: %s' % ungrouped)
    jw = root.asBuiltJoints.item(1); wm = adsk.fusion.RevoluteJointMotion.cast(jw.jointMotion); w = occ('Wheel (3):1'); b0 = box(big(w)); wm.rotationValue = math.radians(90); adsk.doEvents(); b1 = box(big(w)); wm.rotationValue = 0.0; adsk.doEvents()
    out.append('wheel joint check: bbox at 0 %s, at 90 deg %s (equal => rotation about the x shaft axis)' % (tuple(round(v, 1) for v in b0), tuple(round(v, 1) for v in b1)))
    # 2. shoulder axis coaxiality
    def cyls(b, axis='x', lo=0.5, hi=20):
        res = []
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(getattr(g.axis, axis)) > 0.99 and lo <= g.radius*10 <= hi:
                bb = f.boundingBox; res.append((round(g.radius*10, 2), round(g.origin.y*10, 3), round(g.origin.z*10, 3), round(bb.minPoint.x*10, 2), round(bb.maxPoint.x*10, 2)))
        return sorted(set(res))
    tray = big(occ('Tray')); arm = big(occ('Arm')); sleeve = big(occ('Shoulder sleeve R')); horn = big(occ('Shoulder horn')); pin = big(occ('Shoulder pivot pin')); m20 = big(occ('REF fastener M2x20'))
    axe = next(b for n, b in bodies(occ('MG90S:1')) if True and b.volume < 0.3 and abs(box(b)[0]) < 0.1)
    out.append('--- shoulder axis (r, y, z, x0, x1):')
    for nm, b, filt in (('tray bores', tray, lambda c: abs(c[1]-64) < 1 and abs(c[2]-77) < 1 and c[0] < 3), ('arm', arm, lambda c: abs(c[1]-64) < 1 and abs(c[2]-77) < 1 and c[0] < 3), ('horn', horn, lambda c: True), ('servo shaft', axe, lambda c: c[0] > 2), ('sleeve', sleeve, lambda c: True), ('dowel', pin, lambda c: True), ('M2x20 placeholder', m20, lambda c: True)):
        out.append('   %-18s %s' % (nm, [c for c in cyls(b) if filt(c)]))
    # 3. bearing clearances at 0
    def dist(a, b):
        r = mm.measureMinimumDistance(a, b); return r.value*10
    tray_pts = []
    out.append('--- right bearing at 0 deg: sleeve-tray %.3f, sleeve-arm %.3f, sleeve-horn %.3f, screw-sleeve %.3f, screw-arm %.3f, screw-horn %.3f, screw-tray %.3f, screw-shaft %.3f; left: dowel-arm %.3f, dowel-tray %.3f (press fit), dowel-shaft %.3f' % (dist(sleeve, tray), dist(sleeve, arm), dist(sleeve, horn), dist(m20, sleeve), dist(m20, arm), dist(m20, horn), dist(m20, tray), dist(m20, axe), dist(pin, arm), dist(pin, tray), dist(pin, axe)))
    # flange / upright face gap along x
    xs = [27.0 + k*0.01 for k in range(0, 200) if inside(sleeve, 27.0 + k*0.01, 64.0, 80.5)]; out.append('   flange inner face at x %.2f (upright outer face 27.45 -> axial gap %.2f); upright wall around the 5.3 bore: r 2.65..7.9 = %.2f mm' % (min(xs), min(xs) - 27.45, 7.9 - 2.65))
    # 4. joint-driven sweep
    js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); sm = adsk.fusion.RevoluteJointMotion.cast(js.jointMotion)
    lim = sm.rotationLimits; lo_deg, hi_deg = math.degrees(lim.minimumValue), math.degrees(lim.maximumValue)
    arm_occs = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'REF fastener M2x20', 'MG90S:2', 'Jaw L', 'Jaw R', 'Wrist horn', 'Screws M2x4 (gripper horn)']
    ch_occs = ['Tray', 'Servo bridge', 'Ultrasonic housing', 'HCSR04', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'MG90S:1', 'Upper bridge', 'REF fasteners (placeholders', 'Shoulder pivot pin', 'RoboCore_LineSensor', 'RoboCore_V2:1', 'Caster REF front']
    ch = {}
    for n in ch_occs:
        o = occ(n)
        if o: ch[n.split(':')[0][:18]] = [b for _, b in bodies(o)]
    cols = list(ch.keys())
    table = []; lowest = []
    angles = list(range(int(lo_deg), int(hi_deg) + 1, 5)) + [int(hi_deg)]
    angles = sorted(set(angles))
    for aj in angles:
        sm.rotationValue = math.radians(aj); adsk.doEvents()
        ab = []
        for n in arm_occs:
            o = occ(n)
            if o: ab += [b for _, b in bodies(o)]
        abx = [box(b) for b in ab]; zmin = min(b[4] for b in abx)
        row = {'joint': aj, 'design': -aj, 'zmin': round(zmin, 1)}
        for cn in cols:
            best = 99.0
            for cb in ch[cn]:
                cbx = box(cb)
                for b, bx in zip(ab, abx):
                    if gap(bx, cbx) > 6: continue
                    d = dist(b, cb)
                    if d < best: best = d
            row[cn] = round(best, 2) if best < 99 else None
        table.append(row)
        if time.time() - t_start > 700: out.append('sweep truncated at %d (time)' % aj); break
    sm.rotationValue = 0.0; adsk.doEvents()
    json.dump(table, open(SP + '/s11_sweep.json', 'w'), indent=1)
    out.append('--- joint-driven sweep (joint angle = -design angle; min distances mm, None = > 6 mm):')
    hdr = ['joint', 'design', 'zmin'] + cols; out.append('   ' + ' | '.join('%s' % h[:10] for h in hdr))
    for r in table: out.append('   ' + ' | '.join(str(r.get(h)) for h in hdr))
    out.append('sweep time %.0f s' % (time.time() - t_start))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try:
    adsk.fusion.RevoluteJointMotion.cast(next(adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct).rootComponent.asBuiltJoints.item(i) for i in range(5) if adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct).rootComponent.asBuiltJoints.item(i).name.startswith('Shoulder')).jointMotion).rotationValue = 0.0
  except Exception: pass
  print('\n'.join(out))
