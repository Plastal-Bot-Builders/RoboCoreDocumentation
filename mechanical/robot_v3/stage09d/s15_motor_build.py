import adsk.core, adsk.fusion, traceback, math, sys, os, time
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
STEP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export'
def run(context):
  out = []
  saved_sk, saved_pl = [], []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; imp = app.importManager
    FO = adsk.fusion.FeatureOperations; CUT, JOIN = FO.CutFeatureOperation, FO.JoinFeatureOperation
    P = adsk.core.Point3D.create; V = adsk.core.Vector3D.create; t0 = time.time()
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    def nbig(o): return max((o.component.bRepBodies.item(q) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def cyl_x(comp, x0, x1, y, z, d, op, bodies=None, name=None):
        sk = L.sketch(comp, L.plane_yz(comp, min(x0, x1)), (name or 'cyl') + ' sk'); L.circle(sk, min(x0, x1), y, z, d); L.done(sk)
        return L.extrude(comp, sk, L.all_profiles(sk), abs(x1 - x0), op, (1, 0, 0), bodies, name)
    tray = occ('Tray'); tc = tray.component; tb = nbig(tray); v0 = tb.volume
    PAD_OUT = 40.45
    for sgn, side in ((1, 'right'), (-1, 'left')):
        x0, x1 = sorted((sgn*37.7, sgn*PAD_OUT))
        L.box(tc, x0, -28.0, 14.4, x1, -12.0, 40.5, JOIN, [tb], 'Stage 09d join: motor mounting pad on the wall (%s)' % side); tb = nbig(tray)
        for z in (19.1, 36.9):
            cyl_x(tc, sgn*(PAD_OUT + 0.1), sgn*35.45, -20.0, z, 4.0, CUT, [tb], 'Stage 09d cut: M3 heat-set insert pocket 4.0 x 5 (%s motor, z %.1f)' % (side, z)); tb = nbig(tray)
    out.append('tray %.3f -> %.3f cm3 (pads + pockets)' % (v0, tb.volume))
    doc.save('Stage 09d build 1: motor mounting pads and insert pockets on the side walls')
    # hardware: import the M3x25 once, make all occurrences first, then place everything in one pass
    path = os.path.join(STEP, 'Screw_ISO7380_M3x25_button.step'); before = set(root.occurrences.item(i).name for i in range(root.occurrences.count))
    opts = imp.createSTEPImportOptions(path); opts.isViewFit = False
    try: imp.importToTarget(opts, root)
    except Exception: pass
    added = [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name not in before and root.occurrences.item(i).component.bRepBodies.count > 0]
    so = added[0]; sc = so.component; sc.name = 'Screw ISO 7380 M3x25 button (STEP; motor gearbox to wall inserts, from the wheel side)'
    L.paint(sc.bRepBodies.item(0), L.appearance('Hardware steel (STEP)', (205, 205, 210)))
    screws = [so] + [root.occurrences.addExistingComponent(sc, adsk.core.Matrix3D.create()) for _ in range(3)]
    ins_comp = occs('Heat-set insert M3')[0].component
    inserts = [root.occurrences.addExistingComponent(ins_comp, adsk.core.Matrix3D.create()) for _ in range(4)]
    def mat(rot, origin):
        m = adsk.core.Matrix3D.create(); o = P(origin[0]/10, origin[1]/10, origin[2]/10)
        if rot == 'z+x': m.setWithCoordinateSystem(o, V(0, 0, -1), V(0, 1, 0), V(1, 0, 0))
        elif rot == 'z-x': m.setWithCoordinateSystem(o, V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0))
        return m
    places_s = [('z-x', (59.4, -20.0, 19.1)), ('z-x', (59.4, -20.0, 36.9)), ('z+x', (-59.4, -20.0, 19.1)), ('z+x', (-59.4, -20.0, 36.9))]
    places_i = [('z-x', (PAD_OUT, -20.0, 19.1)), ('z-x', (PAD_OUT, -20.0, 36.9)), ('z+x', (-PAD_OUT, -20.0, 19.1)), ('z+x', (-PAD_OUT, -20.0, 36.9))]
    for o, pl in zip(screws, places_s): o.transform = mat(*pl)
    for o, pl in zip(inserts, places_i): o.transform = mat(*pl)
    adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    def coll(*oc):
        c = adsk.core.ObjectCollection.create()
        for o in oc:
            if o is not None: c.add(o)
        return c
    old = next((root.rigidGroups.item(i) for i in range(root.rigidGroups.count) if root.rigidGroups.item(i).name.startswith('RG chassis')), None)
    top = [old.occurrences.item(k) for k in range(old.occurrences.count) if old.occurrences.item(k).assemblyContext is None] if old else []
    if old: old.deleteMe()
    rg = root.rigidGroups.add(coll(*top, *screws, *inserts), True); rg.name = 'RG chassis (grounded: tray, bridges, housing, sensors, cradle, motors, shoulder servo, all chassis hardware, caster balls)'
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09d build 2: motor mounting screws M3x25 and inserts placed')
    # checks
    def body(o): return max((o.component.bRepBodies.item(q).createForAssemblyContext(o) for q in range(o.component.bRepBodies.count)), key=lambda b: b.volume)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def bodies(o):
        res = []
        def walk(oc):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0002: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inter(a, b):
        c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b); r = des.analyzeInterference(des.createInterferenceInput(c)); return sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0.0
    tA = tb.createForAssemblyContext(tray)
    for sgn, mo_name, wh_name in ((1, 'DG01D-E motor with encoder:2', 'Wheel (3):2'), (-1, 'DG01D-E motor with encoder:1', 'Wheel (3):1')):
        mb = bodies(occ(mo_name)); wb = body(occ(wh_name)); gear = max(mb, key=lambda b: b.volume)
        out.append('%s: pad <-> gearbox %.2f (interference %.2f), pad <-> motor parts min %.2f' % ('right' if sgn > 0 else 'left', dist(tA, gear), inter(tA, gear), min(dist(tA, b) for b in mb)))
        for o in screws:
            bx = box(body(o))
            if (bx[0] > 0) == (sgn > 0):
                b = body(o); out.append('   screw x %.1f..%.1f z %.1f: gearbox d %.2f i %.2f, wheel d %.2f, tray d %.2f i %.2f' % (bx[0], bx[1], (bx[4]+bx[5])/2, dist(b, gear), inter(b, gear), dist(b, wb), dist(b, tA), inter(b, tA)))
        for o in inserts:
            bx = box(body(o))
            if (bx[0] > 0) == (sgn > 0): b = body(o); out.append('   insert x %.1f..%.1f z %.1f: tray d %.2f i %.2f, gearbox d %.2f' % (bx[0], bx[1], (bx[4]+bx[5])/2, dist(b, tA), inter(b, tA), dist(b, gear)))
    # views
    def walk2(comp, seen):
        if comp.id in seen: return
        seen.add(comp.id)
        for i in range(comp.sketches.count):
            s = comp.sketches.item(i)
            if s.isVisible: saved_sk.append(s); s.isVisible = False
        for i in range(comp.constructionPlanes.count):
            p_ = comp.constructionPlanes.item(i)
            if p_.isLightBulbOn: saved_pl.append(p_); p_.isLightBulbOn = False
        for i in range(comp.occurrences.count):
            try: walk2(comp.occurrences.item(i).component, seen)
            except Exception: pass
    walk2(root, set()); vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1), w=1600, h=1100, persp=0.4):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = V(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    wR = occ('Wheel (3):2'); tR = occ('Tyre (2):2'); wR.isLightBulbOn = False; tR.isLightBulbOn = False
    shot('s15_motor_mount_R.png', (140, -90, 60), (48, -20, 28)); shot('s15_motor_mount_R_axis.png', (160, -20, 28), (40, -20, 28), persp=0.25)
    wR.isLightBulbOn = True; tR.isLightBulbOn = True
    shot('s15_motor_inside_R.png', (-10, -60, 70), (36, -20, 28)); shot('s15_rear_iso.png', (-300, -300, 220), (0, -30, 40)); shot('s15_iso.png', (340, -240, 250), (0, 50, 60))
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09d final: motors attached to the side walls (pads, M3 inserts, M3x25 from the wheel side)')
    em = des.exportManager; p = os.path.join(R, 'ready', 'RoboCore_V2_Tray.stl'); o_ = em.createSTLExportOptions(tc, p); o_.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; o_.sendToPrintUtility = False; em.execute(o_)
    out.append('tray STL re-exported; timeline %d; modified %s; %.0f s' % (des.timeline.count, doc.isModified, time.time() - t0))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try:
    for s in saved_sk: s.isVisible = True
    for p_ in saved_pl: p_.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
