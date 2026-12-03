import sys, importlib, math, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
EXP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L, checks; importlib.reload(checks)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o):
        res = []
        def walk(oc):
            for q in range(oc.component.bRepBodies.count):
                b = oc.component.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.005: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    # (i) upper bridge visibility
    ub = occ('Upper bridge'); out.append('upper bridge visible before: %s' % ub.isLightBulbOn); ub.isLightBulbOn = True
    # (vi) which timeline item is the new unhealthy one
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                try: nm = it.entity.name
                except Exception: nm = '?'
                bad.append('%d:%s' % (k, nm[:60]))
        except Exception: pass
    out.append('non-healthy timeline items (%d): %s' % (len(bad), bad))
    # (ii) saddle: rebuild with d2.5 pilots for thread-forming M3 (no nuts, no inserts)
    REAR_Y_C, BASE_Y, H = -82.5, 16.0, 16.0; seat_r = H; top_r = 21.0; BOT = 14.5
    L.delete_component('Rear caster saddle'); apc = L.appearance('Stage 03 carrier (orange)', (236, 120, 40))
    o2 = L.new_component('Rear caster saddle'); c2 = o2.component
    def K2(): return [max((c2.bRepBodies.item(q) for q in range(c2.bRepBodies.count)), key=lambda b: b.volume)]
    L.box(c2, -12.5, REAR_Y_C - BASE_Y/2 - 1.0, seat_r, 12.5, REAR_Y_C + BASE_Y/2 + 1.0, top_r, L.NEW, None, 'Span over the notch (caster seat underneath, PROVISIONAL)')
    L.box(c2, -21.5, -81.5, seat_r, 21.5, -74.5, top_r, L.JOIN, K2(), 'Web between the lugs')
    L.box(c2, -21.5, -81.5, BOT, -12.5, -74.5, top_r, L.JOIN, K2(), 'Lug L (on the floor, 7 mm long, Stage 08)')
    L.box(c2, 12.5, -81.5, BOT, 21.5, -74.5, top_r, L.JOIN, K2(), 'Lug R (on the floor, 7 mm long, Stage 08)')
    L.cyl_z(c2, [(-17.0, -78.5), (17.0, -78.5)], 2.5, BOT - 0.5, BOT + 6.5, L.CUT, K2(), 'M3 thread-forming pilots d2.5 x 6.5 (screws from below the floor; Stage 08 replaces the inserts)')
    sk = L.sketch(c2, L.plane_xy(c2, top_r - 2.6), 'Caster nut pocket sk'); R = 5.7 / math.sqrt(3)
    for sx in (-1, 1): L.poly(sk, [(sx*7.5 + R*math.cos(math.radians(a)), REAR_Y_C + R*math.sin(math.radians(a)), top_r - 2.6) for a in range(30, 390, 60)])
    L.done(sk); L.extrude(c2, sk, L.all_profiles(sk), 3.0, L.CUT, (0, 0, 1), K2(), 'M3 nut pockets for the caster screws (PROVISIONAL pitch)')
    L.cyl_z(c2, [(-7.5, REAR_Y_C), (7.5, REAR_Y_C)], 3.4, seat_r - 1, top_r + 1, L.CUT, K2(), 'Caster screw holes d3.4 (PROVISIONAL pitch)')
    sb = K2()[0]; sb.name = 'Rear caster saddle'; L.paint(sb, apc); sbp = sb.createForAssemblyContext(o2)
    ys = [(-85 + k*0.05) for k in range(0, 220) if inside(sbp, 17.0, -85 + k*0.05, 16.0)]
    out.append('saddle rebuilt %.3f cm3; lug y %.2f..%.2f -> pilot walls %.2f / %.2f' % (sb.volume, min(ys), max(ys), -78.5 - 1.25 - min(ys), max(ys) + 78.5 - 1.25))
    # (iii) arm relief over the whole cheek ring
    arm_o = occ('Arm'); ac = arm_o.component
    L.box(ac, -18.95, 48.0, 64.0, -18.0, 82.0, 94.0, L.CUT, [ac.bRepBodies.item(0)], 'Stage 08 cut: shoulder relief +0.3 over the whole left cheek ring (x -18.95..)')
    arm = ac.bRepBodies.item(0).createForAssemblyContext(arm_o)
    # (iv) jaw R tail trim, corrected box (rest-pose location of the contact)
    jo = occ('Jaw R'); jc = jo.component
    L.box(jc, 12.5, 148.5, 88.6, 19.5, 156.0, 89.4, L.CUT, [jc.bRepBodies.item(0)], 'Stage 08 cut: 0.6 mm trim on the jaw top where it passes under the boom bar (rest-pose region)')
    jr = jc.bRepBodies.item(0).createForAssemblyContext(jo)
    # (v) servo bridge: locate the -50 deg contact and extend the chamfer
    sbo = occ('Servo bridge'); sc = sbo.component; sbb = sc.bRepBodies.item(0).createForAssemblyContext(sbo)
    tmp = adsk.fusion.TemporaryBRepManager.get(); axis = adsk.core.Vector3D.create(1, 0, 0)
    for ang in (-50.0, -45.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); cp = tmp.copy(arm); tmp.transform(cp, m)
        r = mm.measureMinimumDistance(cp, sbb); out.append('   arm at %.0f <-> servo bridge %.2f at arm (%.1f,%.1f,%.1f) / bridge (%.1f,%.1f,%.1f)' % (ang, r.value*10, r.positionOne.x*10, r.positionOne.y*10, r.positionOne.z*10, r.positionTwo.x*10, r.positionTwo.y*10, r.positionTwo.z*10))
    sk = L.sketch(sc, L.plane_yz(sc, 2.0), 'Front post chamfer 2 sk'); L.poly(sk, [(2.0, 76.5, 76.0), (2.0, 76.5, 81.0), (2.0, 71.5, 81.0)]); L.done(sk)
    L.extrude(sc, sk, L.all_profiles(sk), 5.5, L.CUT, (1, 0, 0), [sc.bRepBodies.item(0)], 'Stage 08 cut: front post chamfer extended to 5 mm (pilot at y 72.5 z 77 stays clear)')
    sbb = sc.bRepBodies.item(0).createForAssemblyContext(sbo)
    chk_pilot = not inside(sbb, 4.75, 72.51, 77.0) and inside(sbb, 4.75, 72.51, 75.5) and inside(sbb, 4.75, 72.0, 78.5)
    out.append('servo bridge chamfer extended; tab pilot intact with material above it: %s' % chk_pilot)
    # (vii) re-validate
    sv = occ('MG90S:1'); base = next(sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001')); svb = base.component.bRepBodies.item(0).createForAssemblyContext(base)
    moving = [b for nm in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2') for b in bodies(occ(nm))]
    hb = bodies(occ('Ultrasonic housing'))[0]; tray = occ('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray); cbb = bodies(occ('Front caster bridge'))[0]
    worst = {}
    for ang in (-55.0, -50.0, -45.0, -40.0, -36.0, -30.0, -20.0, -10.0, 0.0, 20.0, 45.0, 70.0, 85.0, 95.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); cps = []
        for b in moving:
            cp = tmp.copy(b); tmp.transform(cp, m); cps.append(cp)
        for (nm, tg) in (('servo bridge', [sbb]), ('servo body', [svb]), ('housing', [hb]), ('tray', [tb]), ('caster bridge', [cbb])):
            d = min(dist(cp, t) for cp in cps for t in tg); worst[nm] = min(worst.get(nm, 99), d)
    out.append('sweep -55..95 minima: %s' % {k: round(v, 2) for k, v in worst.items()})
    scr = bodies(occ('Screw M3x8'))[0]; bbs = scr.boundingBox; idle = ((bbs.minPoint.x + bbs.maxPoint.x)/2, (bbs.minPoint.y + bbs.maxPoint.y)/2)
    for ang in (10.0, 15.0, 20.0):
        mR = adsk.core.Matrix3D.create(); mR.setToRotation(math.radians(-ang), adsk.core.Vector3D.create(0, 0, 1), P(idle[0], idle[1], 8.6)); cr_ = tmp.copy(jr); tmp.transform(cr_, mR)
        out.append('   right jaw opened %.0f deg: to boom %.2f' % (ang, dist(cr_, arm)))
    out.append('rear tab gap: bridge pad top solid at (31,-27,47.9) %s, empty at 48.1 %s; tab empty at 48.9 %s, solid at 49.1 %s' % (inside(bodies(ub)[0], 31, -27, 47.9), not inside(bodies(ub)[0], 31, -27, 48.1), not inside(tb, 31, -27, 48.9), inside(tb, 31, -27, 49.1)))
    out.append('left line-sensor pilot: open %s, chord x %s' % (not inside(tb, -25.5, 40.1, 17.0), [round(-29 + k*0.05, 2) for k in range(0, 140) if inside(tb, -29 + k*0.05, 40.1, 17.0)][::139]))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    real = [ln for ln in lines if not any(k in ln for k in ('Screw', 'horn', 'pivot pin', 'DG01D-E motor with encoder:1/Body2  X  Wheel'))]
    out.append('interference: %d pairs, unexplained: %s' % (len(lines), real[:3]))
    bad2 = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
                try: nm = it.entity.name
                except Exception: nm = '?'
                bad2.append('%d:%s' % (k, nm[:50]))
        except Exception: pass
    out.append('non-healthy now (%d): %s' % (len(bad2), bad2[-3:]))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    em = des.exportManager
    for (nm, fn, folder) in (('Rear caster saddle', 'RoboCore_V2_Rear_caster_saddle_PROVISIONAL_caster', 'provisional'), ('Arm', 'RoboCore_V2_Arm_V3copy_relief', 'ready'), ('Jaw R', 'RoboCore_V2_Jaw_R_V3copy_tailtrim', 'ready'), ('Servo bridge', 'RoboCore_V2_Servo_bridge', 'ready')):
        try:
            opts = em.createSTLExportOptions(occ(nm).component, '%s/%s/%s.stl' % (EXP, folder, fn)); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; em.execute(opts)
        except Exception as e: out.append('export %s failed: %s' % (nm, str(e)[:50]))
    out.append('changed parts re-exported')
    try: doc.save('Stage 08 final v2: saddle pilots d2.5 (thread-forming M3), full cheek relief, jaw trim corrected, bridge chamfer 5 mm, upper bridge shown; STLs re-exported'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
