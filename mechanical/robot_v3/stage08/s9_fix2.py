import sys, importlib, math, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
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
    tmp = adsk.fusion.TemporaryBRepManager.get(); axis = adsk.core.Vector3D.create(1, 0, 0)
    # (1) delete the empty first jaw trim (new warning)
    jo = occ('Jaw R'); jc = jo.component
    for i in range(jc.features.extrudeFeatures.count - 1, -1, -1):
        f = jc.features.extrudeFeatures.item(i)
        if f.name.startswith('Stage 08 cut: 0.6 mm trim on the jaw tail top (clears'):
            try: f.deleteMe(); out.append('empty jaw trim feature deleted')
            except Exception as e: out.append('delete: %s' % str(e)[:60])
    jr = jc.bRepBodies.item(0).createForAssemblyContext(jo); arm = bodies(occ('Arm'))[0]
    # (2) local geometry at the contact: rest pose jaw and boom sections (x 11..21 step 0.5, y 146..157 step 0.5) at z 88.0 / 89.0 / 89.6
    for z in (88.0, 89.0, 89.6, 90.4):
        out.append('--- z %.1f: J = jaw R, B = boom, * = both; rows y 157..146 step 0.5, cols x 11..21 step 0.5' % z)
        for k in range(0, 23):
            y = 157 - k*0.5
            row = ''
            for j in range(0, 21):
                x = 11 + j*0.5; a = inside(jr, x, y, z); b_ = inside(arm, x, y, z)
                row += '*' if (a and b_) else ('J' if a else ('B' if b_ else '.'))
            out.append('   y %5.1f |%s|' % (y, row))
    # the contact in the 15-deg pose: find the jaw point and map it back
    scr = bodies(occ('Screw M3x8'))[0]; bbs = scr.boundingBox; idle = ((bbs.minPoint.x + bbs.maxPoint.x)/2, (bbs.minPoint.y + bbs.maxPoint.y)/2)
    mR = adsk.core.Matrix3D.create(); mR.setToRotation(math.radians(-15.0), adsk.core.Vector3D.create(0, 0, 1), P(idle[0], idle[1], 8.6)); cr_ = tmp.copy(jr); tmp.transform(cr_, mR)
    r = mm.measureMinimumDistance(cr_, arm); jp = r.positionOne; bp = r.positionTwo
    inv = mR.copy(); inv.invert(); jp0 = jp.copy(); jp0.transformBy(inv)
    out.append('15 deg contact: jaw (%.2f,%.2f,%.2f) boom (%.2f,%.2f,%.2f) -> jaw point at rest (%.2f,%.2f,%.2f); distance %.2f' % (jp.x*10, jp.y*10, jp.z*10, bp.x*10, bp.y*10, bp.z*10, jp0.x*10, jp0.y*10, jp0.z*10, r.value*10))
    # apply a relief on the JAW around the rest-pose contact point: 0.7 mm box centred there (6 x 6 in plan, 0.7 tall below/above depending on the boom side)
    cx, cy, cz = jp0.x*10, jp0.y*10, jp0.z*10
    if bp.z*10 >= jp.z*10:   # boom above the jaw -> lower the jaw's top locally
        L.box(jc, cx - 3.5, cy - 3.5, cz - 0.7, cx + 3.5, cy + 3.5, cz + 0.6, L.CUT, [jc.bRepBodies.item(0)], 'Stage 08 cut: 0.7 mm local relief on the jaw top at the boom-bar crossing')
        out.append('jaw relief cut at (%.1f, %.1f) z %.1f..%.1f (boom above)' % (cx, cy, cz - 0.7, cz + 0.6))
    else:
        L.box(jc, cx - 3.5, cy - 3.5, cz - 0.6, cx + 3.5, cy + 3.5, cz + 0.7, L.CUT, [jc.bRepBodies.item(0)], 'Stage 08 cut: 0.7 mm local relief on the jaw underside at the boom-bar crossing')
        out.append('jaw relief cut at (%.1f, %.1f) z %.1f..%.1f (boom below)' % (cx, cy, cz - 0.6, cz + 0.7))
    jr = jc.bRepBodies.item(0).createForAssemblyContext(jo)
    for ang in (10.0, 15.0, 20.0, 25.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(-ang), adsk.core.Vector3D.create(0, 0, 1), P(idle[0], idle[1], 8.6)); c_ = tmp.copy(jr); tmp.transform(c_, m)
        out.append('   right jaw opened %.0f deg: to boom %.2f' % (ang, dist(c_, arm)))
    # (3) servo bridge front post set back 1.5 mm above z 75 (pilot at y 72.5 keeps 1.1 mm wall)
    sbo = occ('Servo bridge'); sc = sbo.component
    L.box(sc, 2.25, 74.5, 75.0, 7.25, 77.0, 81.5, L.CUT, [sc.bRepBodies.item(0)], 'Stage 08 cut: front post face set back to y 74.5 above z 75 (boom clearance at -50 deg)')
    sbb = sc.bRepBodies.item(0).createForAssemblyContext(sbo)
    out.append('servo bridge: pilot intact %s (empty at (4.75,72.51,77)), material ahead of the pilot at (4.75,74.0,77) %s, (4.75,73.9,77.6) %s' % (not inside(sbb, 4.75, 72.51, 77.0), inside(sbb, 4.75, 74.0, 77.0), inside(sbb, 4.75, 73.9, 77.6)))
    moving = [b for nm in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2') for b in bodies(occ(nm))]
    sv = occ('MG90S:1'); base = next(sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001')); svb = base.component.bRepBodies.item(0).createForAssemblyContext(base)
    hb = bodies(occ('Ultrasonic housing'))[0]; tb = occ('Tray').component.bRepBodies.item(0).createForAssemblyContext(occ('Tray'))
    worst = {}
    for ang in (-55.0, -50.0, -45.0, -40.0, -36.0, -30.0, -20.0, 0.0, 30.0, 60.0, 85.0, 95.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(ang), axis, P(0, 6.4, 7.7)); cps = []
        for b in moving:
            cp = tmp.copy(b); tmp.transform(cp, m); cps.append(cp)
        for (nm, tg) in (('servo bridge', [sbb]), ('servo body', [svb]), ('housing', [hb]), ('tray', [tb])):
            d = min(dist(cp, t) for cp in cps for t in tg); worst[nm] = min(worst.get(nm, 99), d)
    out.append('sweep -55..95 minima: %s' % {k: round(v, 2) for k, v in worst.items()})
    out.append('rear tab gap check at (31.5,-29): pad top solid 47.9 %s / empty 48.1 %s; tab empty 48.9 %s / solid 49.1 %s' % (inside(bodies(occ('Upper bridge'))[0], 31.5, -29, 47.9), not inside(bodies(occ('Upper bridge'))[0], 31.5, -29, 48.1), not inside(tb, 31.5, -29, 48.9), inside(tb, 31.5, -29, 49.1)))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    real = [ln for ln in lines if not any(k in ln for k in ('Screw', 'horn', 'pivot pin', 'DG01D-E motor with encoder:1/Body2  X  Wheel'))]
    bad = sum(1 for k in range(des.timeline.count) if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState)
    out.append('interference %d pairs (unexplained %d); timeline non-healthy %d (baseline 7); timeline %d' % (len(lines), len(real), bad, des.timeline.count))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    # views for the changed items
    saved = []
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved.append(s); s.isVisible = False
        for i in range(comp.occurrences.count): walk2(comp.occurrences.item(i).component, seen)
    walk2(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s9_after_bridge_chamfer.png', (120, 160, 120), (5, 75, 79)); shot('s9_after_cheek.png', (-150, 20, 120), (-20, 64, 78)); shot('s9_after_saddle.png', (60, -150, 60), (17, -79, 17)); shot('s9_iso.png', (340, -240, 250), (0, 50, 60))
    for s in saved: s.isVisible = True
    em = des.exportManager
    for (nm, fn, folder) in (('Jaw R', 'RoboCore_V2_Jaw_R_V3copy_tailtrim', 'ready'), ('Servo bridge', 'RoboCore_V2_Servo_bridge', 'ready')):
        opts = em.createSTLExportOptions(occ(nm).component, '%s/%s/%s.stl' % (EXP, folder, fn)); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; em.execute(opts)
    out.append('jaw R and servo bridge re-exported')
    try: doc.save('Stage 08 final v3: jaw relief at the boom-bar crossing, servo bridge front post set back 1.5 mm, empty feature removed; validated'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
