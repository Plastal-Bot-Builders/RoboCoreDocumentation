import adsk.core, adsk.fusion, traceback, math, sys
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    FO = adsk.fusion.FeatureOperations; CUT, JOIN, NEW = FO.CutFeatureOperation, FO.JoinFeatureOperation, FO.NewBodyFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def nbig(o):
        c = o.component; return max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def abig(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def cyl_x(comp, x0, x1, y, z, d, op, bodies=None, name=None):
        sk = L.sketch(comp, L.plane_yz(comp, min(x0, x1)), (name or 'cyl') + ' sk'); L.circle(sk, min(x0, x1), y, z, d); L.done(sk)
        return L.extrude(comp, sk, L.all_profiles(sk), abs(x1 - x0), op, (1, 0, 0), bodies, name)
    def cyl_y(comp, y0, y1, x, z, d, op, bodies=None, name=None):
        sk = L.sketch(comp, L.plane_xz(comp, min(y0, y1)), (name or 'cyl') + ' sk'); L.circle(sk, x, min(y0, y1), z, d); L.done(sk)
        return L.extrude(comp, sk, L.all_profiles(sk), abs(y1 - y0), op, (0, 1, 0), bodies, name)
    def last(comp): return [comp.bRepBodies.item(k) for k in range(comp.bRepBodies.count)][-1]
    steel = L.appearance('Hardware steel (modelled)', (205, 205, 210)); brass = L.appearance('Hardware brass insert (modelled)', (200, 160, 80)); bear = L.appearance('Hardware bearing (modelled)', (120, 125, 135))
    # A. tray: bearing pockets both sides, left bore to 5.3
    tray = occ('Tray'); tc = tray.component; tb = nbig(tray); v0 = tb.volume
    cyl_x(tc, -28.0, -23.0, 64, 77, 5.3, CUT, [tb], 'Stage 09b cut: left shoulder bore 5.3 (dowel clearance; dowel now pressed in the arm cheek)'); tb = nbig(tray)
    cyl_x(tc, 24.85, 28.5, 64, 77, 8.1, CUT, [tb], 'Stage 09b cut: right bearing pocket 8.1 x 2.6 (MR85ZZ 5x8x2.5)'); tb = nbig(tray)
    cyl_x(tc, -28.5, -24.85, 64, 77, 8.1, CUT, [tb], 'Stage 09b cut: left bearing pocket 8.1 x 2.6 (MR85ZZ 5x8x2.5)'); tb = nbig(tray)
    out.append('tray %.3f -> %.3f cm3' % (v0, tb.volume))
    # F. cradle: motor encoder plug notches (PH plug from the inside, header face x +-35.47, y -60.07..-54.57, z 20..36)
    cro = occ('Battery cradle'); cc = cro.component; cb = nbig(cro); vc = cb.volume
    L.box(cc, 26.0, -61.5, 18.0, 29.5, -52.5, 34.0, CUT, [cb], 'Stage 09b cut: right motor encoder JST plug clearance'); cb = nbig(cro)
    L.box(cc, -29.5, -61.5, 18.0, -26.0, -52.5, 34.0, CUT, [cb], 'Stage 09b cut: left motor encoder JST plug clearance'); cb = nbig(cro)
    out.append('cradle %.3f -> %.3f cm3 (notches)' % (vc, cb.volume))
    doc.save('Stage 09b build 1: bearing pockets, left bore, cradle plug notches')
    # B. arm: left cheek bore 5.4 -> 4.9 press fit for the dowel
    arm = occ('Arm'); ac = arm.component; ab = nbig(arm); va = ab.volume
    cyl_x(ac, -21.2, -18.9, 64, 77, 5.6, JOIN, [ab], 'Stage 09b join: fill the left cheek bore (5.4) for the dowel press fit'); ab = nbig(arm)
    cyl_x(ac, -21.6, -18.5, 64, 77, 4.9, CUT, [ab], 'Stage 09b cut: left cheek bore 4.9 (dowel 5 m6 press fit, retain with CA)'); ab = nbig(arm)
    out.append('arm %.3f -> %.3f cm3' % (va, ab.volume))
    # C. bridge: M2 insert pockets at the servo tab pilots
    bro = occ('Servo bridge'); bc = bro.component; bb = nbig(bro); vb = bb.volume
    for y in (44.51, 72.51): cyl_x(bc, 2.6, 5.95, y, 76.95, 3.2, CUT, [bb], 'Stage 09b cut: M2 heat-set insert pocket 3.2 x 3.2 (servo tab, y %.2f)' % y); bb = nbig(bro)
    out.append('bridge %.3f -> %.3f cm3' % (vb, bb.volume))
    doc.save('Stage 09b build 2: arm cheek press bore, bridge M2 insert pockets')
    # D. hardware components
    ho = L.new_component('Hardware chassis (ISO / catalogue dimensions, modelled; swap for McMaster inserts)'); hc = ho.component
    def ring_x(x0, x1, y, z, d_out, d_in, name, app_):
        f = cyl_x(hc, x0, x1, y, z, d_out, NEW, None, name + ' outer'); b = f.bodies.item(0)
        cyl_x(hc, x0 - 0.1, x1 + 0.1, y, z, d_in, CUT, [b], name + ' bore'); b = last(hc); b.name = name; L.paint(b, app_); return b
    for sgn in (1, -1):
        b = ring_x(sgn*24.95, sgn*27.45, 64, 77, 8.0, 5.0, 'Bearing MR85ZZ 5x8x2.5 (%s shoulder)' % ('right' if sgn > 0 else 'left'), bear)
        for xs in (sgn*24.95, sgn*27.45):
            try:
                sk = L.sketch(hc, L.plane_yz(hc, xs - 0.15 if sgn > 0 else xs - 0.15), 'shield sk'); L.circle(sk, xs, 64, 77, 7.0); L.circle(sk, xs, 64, 77, 6.0); L.done(sk)
                prof = [p for p in L.all_profiles(sk) if 0.08 < p.areaProperties().area < 0.12]
                if prof: L.extrude(hc, sk, prof, 0.3, CUT, (1, 0, 0), [b], 'shield groove')
            except Exception: pass
    for sgn, side in ((1, 'right'), (-1, 'left')):
        for (y, z) in ((47.5, 56.0), (51.0, 62.0)):
            ring_x(sgn*18.5, sgn*23.5, y, z, 4.0, 2.5, 'Heat-set insert M3 (4.0 x 5.0, brass) bridge pad %s y%.1f' % (side, y), brass)
            f = cyl_x(hc, sgn*27.45, sgn*19.45, y, z, 3.0, NEW, None, 'M3x8 shank'); b = f.bodies.item(0)
            cyl_x(hc, sgn*27.45, sgn*(27.45 + 1.65), y, z, 5.7, JOIN, [b], 'M3x8 head'); b = last(hc)
            cyl_x(hc, sgn*(27.45 + 1.65 + 0.1), sgn*(27.45 + 0.6), y, z, 2.3, CUT, [b], 'M3x8 socket'); b = last(hc)
            b.name = 'Screw M3x8 button head ISO 7380-1 (bridge pad %s y%.1f)' % (side, y); L.paint(b, steel)
    for y in (44.51, 72.51):
        ring_x(2.75, 5.75, y, 76.95, 3.2, 1.6, 'Heat-set insert M2 (3.2 x 3.0, brass) servo tab y%.2f' % y, brass)
        f = cyl_x(hc, 0.0, 6.0, y, 76.95, 2.0, NEW, None, 'M2x6 shank'); b = f.bodies.item(0)
        cyl_x(hc, -1.6, 0.0, y, 76.95, 4.0, JOIN, [b], 'M2x6 head'); b = last(hc)
        cyl_x(hc, -1.7, -0.8, y, 76.95, 1.6, CUT, [b], 'M2x6 recess'); b = last(hc)
        b.name = 'Screw M2x6 pan head ISO 7045 (servo tab y%.2f)' % y; L.paint(b, steel)
    # housing ear screws only if the ear holes still exist in Fred's reworked housing
    hs = abig(occ('Ultrasonic housing')); ears = []
    for fce in hs.faces:
        g = fce.geometry
        if isinstance(g, adsk.core.Cylinder) and abs(g.axis.y) > 0.99 and abs(g.radius*10 - 1.2) < 0.15 and abs(g.origin.z*10 - 49) < 1.5: ears.append((round(g.origin.x*10, 2), round(fce.boundingBox.minPoint.y*10, 2), round(fce.boundingBox.maxPoint.y*10, 2)))
    out.append('housing ear holes (r1.2, axis y, z~49): %s' % sorted(set(ears)))
    for (x, y0, y1) in sorted(set(ears)):
        yh = y1
        sk = L.sketch(hc, L.plane_xz(hc, yh - 10.0), 'M2x10 sk'); L.circle(sk, x, yh - 10.0, 49.0, 2.0); L.done(sk)
        f = L.extrude(hc, sk, L.all_profiles(sk), 10.0, NEW, (0, 1, 0), None, 'M2x10 shank'); b = f.bodies.item(0)
        sk2 = L.sketch(hc, L.plane_xz(hc, yh), 'M2x10 head sk'); L.circle(sk2, x, yh, 49.0, 4.0); L.done(sk2)
        L.extrude(hc, sk2, L.all_profiles(sk2), 1.6, JOIN, (0, 1, 0), [b], 'M2x10 head'); b = last(hc)
        b.name = 'Screw M2x10 pan head ISO 7045 thread-forming (housing ear x%+.1f)' % x; L.paint(b, steel)
    out.append('hardware chassis bodies: %d' % hc.bRepBodies.count)
    ha = L.new_component('Hardware arm (ISO dimensions, modelled; rotates with the arm)'); hac = ha.component
    f = cyl_x(hac, 8.75, 28.75, 64, 77, 2.0, NEW, None, 'M2x20 shank'); b = f.bodies.item(0)
    cyl_x(hac, 28.75, 30.35, 64, 77, 4.0, JOIN, [b], 'M2x20 head'); b = last(hac)
    cyl_x(hac, 29.6, 30.5, 64, 77, 1.6, CUT, [b], 'M2x20 recess'); b = last(hac)
    b.name = 'Screw M2x20 pan head ISO 7045 (shoulder sleeve / horn centre, into the MG90S spline)'; L.paint(b, steel)
    pin = occ('Shoulder pivot pin'); pin.component.name = 'Dowel ISO 2338 5 m6 x 10 (steel; pressed in the arm left cheek, runs in the left MR85ZZ)'
    # E. remove my placeholders, hide the superseded V2 references
    for nm in ('REF fasteners (placeholders', 'REF fastener M2x20'):
        o = occ(nm)
        if o: o.deleteMe()
    for nm in ('Screws M2x8 (shoulder servo tabs)', 'Screw M2x8 (shoulder horn centre)'):
        o = occ(nm)
        if o: o.isLightBulbOn = False
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b build 3: bearings, heat-set inserts and ISO-dimension screws modelled; placeholders removed')
    # G. regroup
    def coll(*occs):
        c = adsk.core.ObjectCollection.create()
        for o in occs:
            if o is not None: c.add(o)
        return c
    for i in range(root.rigidGroups.count - 1, -1, -1):
        g = root.rigidGroups.item(i)
        if g.name.startswith('RG chassis') or g.name.startswith('RG arm') or g.name.startswith('RG archive'): g.deleteMe()
    chassis_names = ['Servo bridge', 'Ultrasonic housing', 'HCSR04', 'RoboCore_LineSensor', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Battery cells', 'Caster REF front', 'Caster REF rear', 'Upper bridge', 'RoboCore_V2:1', 'DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'MG90S:1', 'Hardware chassis']
    rg = root.rigidGroups.add(coll(occ('Tray'), *[occ(n) for n in chassis_names]), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, bearings, inserts, screws)'
    arm_names = ['Arm', 'Shoulder horn', 'Screws M2x5 (boom to horn)', 'Shoulder sleeve R', 'Screws M2x8 (wrist servo tabs)', 'Screw M3x8 (idle jaw pivot)', 'Hardware arm', 'Dowel ISO 2338', 'MG90S:2']
    rga = root.rigidGroups.add(coll(*[occ(n) for n in arm_names]), True); rga.name = 'RG arm (boom, horn, sleeve, M2x20, dowel, wrist servo; rotates about the shoulder)'
    arch_names = ['Truss R', 'Truss L', 'Motor plate R', 'Motor plate L', 'Backplate', 'Bezel', 'Caster cup (1):2', 'Caster cup (1):3', 'Peg (1):2', 'Peg (1):3', 'Pin (1):2', 'Crossbar (1)', 'Shoulder peg', 'Servo seat', 'Screw M2x8 (shoulder horn centre)', 'Screws M2x8 (shoulder servo tabs)']
    arch = [occ(n) for n in arch_names if occ(n)]
    for o in arch: o.isGrounded = True
    rgx = root.rigidGroups.add(coll(*arch), True); rgx.name = 'RG archive (obsolete, empty or superseded components, hidden, grounded, not in the build)'
    out.append('rigid groups %d: chassis %d, arm %d, archive %d' % (root.rigidGroups.count, rg.occurrences.count, rga.occurrences.count, rgx.occurrences.count))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b build 4: rigid groups updated (hardware in the chassis / arm groups)')
    # quick checks
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    trayA = abig(tray); sl = abig(occ('Shoulder sleeve R')); armA = abig(arm); dw = abig(occ('Dowel ISO 2338'))
    hb = {hc.bRepBodies.item(k).name: hc.bRepBodies.item(k).createForAssemblyContext(ho) for k in range(hc.bRepBodies.count)}
    br = [b for n, b in hb.items() if n.startswith('Bearing')]
    out.append('bearings: to tray %s, to sleeve %s, to dowel %s, to arm %s' % ([round(dist(b, trayA), 3) for b in br], [round(dist(b, sl), 3) for b in br], [round(dist(b, dw), 3) for b in br], [round(dist(b, armA), 3) for b in br]))
    out.append('dowel: to arm %.3f (press), to tray %.3f; sleeve to tray %.3f' % (dist(dw, armA), dist(dw, trayA), dist(sl, trayA)))
    ins = [b for n, b in hb.items() if n.startswith('Heat-set')]; brA = abig(bro)
    out.append('inserts to bridge: %s' % [round(dist(b, brA), 3) for b in ins])
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  print('\n'.join(out))
