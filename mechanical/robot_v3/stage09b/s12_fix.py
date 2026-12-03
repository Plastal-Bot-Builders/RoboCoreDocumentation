import adsk.core, adsk.fusion, traceback, math, sys
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  saved_sk, saved_pl = [], []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    FO = adsk.fusion.FeatureOperations; CUT = FO.CutFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def cyl_x(comp, x0, x1, y, z, d, op, bodies=None, name=None):
        sk = L.sketch(comp, L.plane_yz(comp, min(x0, x1)), (name or 'cyl') + ' sk'); L.circle(sk, min(x0, x1), y, z, d); L.done(sk)
        return L.extrude(comp, sk, L.all_profiles(sk), abs(x1 - x0), op, (1, 0, 0), bodies, name)
    # 1. left bearing and left M3 insert bores: the 0.1 mm end webs
    ho = occ('Hardware chassis'); hc = ho.component
    def nb(prefix, side=None):
        return [hc.bRepBodies.item(k) for k in range(hc.bRepBodies.count) if hc.bRepBodies.item(k).name.startswith(prefix) and (side is None or side in hc.bRepBodies.item(k).name)]
    lb = nb('Bearing', 'left')[0]; cyl_x(hc, -27.7, -24.7, 64, 77, 5.0, CUT, [lb], 'Stage 09b fix: left bearing bore through')
    for b in nb('Heat-set insert M3', 'left'):
        bb = b.boundingBox; y = (bb.minPoint.y + bb.maxPoint.y)*5; z = (bb.minPoint.z + bb.maxPoint.z)*5
        cyl_x(hc, -23.7, -18.3, y, z, 2.5, CUT, [b], 'Stage 09b fix: left insert bore through')
    # 2. cradle: what is left inside the plug envelope?
    cro = occ('Battery cradle'); cc = cro.component; cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume); cA = cb.createForAssemblyContext(cro)
    out.append('cradle solid inside the right plug zone (x 27..30 step 0.5 across; rows z 36..17; at y -57):')
    for z in range(36, 16, -1): out.append('   z %2d |%s|' % (z, ''.join('C' if inside(cA, 27 + k*0.5, -57, z) else '.' for k in range(0, 7))))
    out.append('cradle solid at x 28, y -64..-49 (cols) x z 36..17 (rows):')
    for z in range(36, 16, -1): out.append('   z %2d |%s|' % (z, ''.join('C' if inside(cA, 28, y, z) else '.' for y in range(-64, -48))))
    out.append('cradle solid at z 25, x 20..30 (cols step 0.5) x y -64..-49 (rows):')
    for y in range(-64, -48): out.append('   y %3d |%s|' % (y, ''.join('C' if inside(cA, 20 + k*0.5, y, 25) else '.' for k in range(0, 21))))
    # cut the full plug housing zone + wire bend zone from the cradle if anything remains (x 24..29.5, y -61..-53.5, z 19.5..36), both sides
    v0 = cb.volume
    L.box(cc, 24.0, -61.0, 19.5, 29.6, -53.5, 36.0, CUT, [cb], 'Stage 09b cut: right motor encoder JST plug + wire clearance (full zone)'); cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume)
    L.box(cc, -29.6, -61.0, 19.5, -24.0, -53.5, 36.0, CUT, [cb], 'Stage 09b cut: left motor encoder JST plug + wire clearance (full zone)'); cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume)
    out.append('cradle %.3f -> %.3f cm3' % (v0, cb.volume)); cA = cb.createForAssemblyContext(cro)
    tmp = adsk.fusion.TemporaryBRepManager.get()
    def env_box(x0, x1, y0, y1, z0, z1):
        ob = adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/20, (y0+y1)/20, (z0+z1)/20), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1-x0)/10, (y1-y0)/10, (z1-z0)/10)
        return tmp.createBox(ob)
    cells = []
    o = occ('Battery cells')
    for q in range(o.component.bRepBodies.count): cells.append(o.component.bRepBodies.item(q).createForAssemblyContext(o))
    for sgn in (1, -1):
        env = env_box(min(sgn*35.47, sgn*27.47), max(sgn*35.47, sgn*27.47), -60.07, -54.57, 20.75, 35.25); wires = env_box(min(sgn*27.47, sgn*24.5), max(sgn*27.47, sgn*24.5), -60.07, -54.57, 20.75, 40.0)
        out.append('motor plug (%s): housing -> cradle %.2f, cells %.2f; wire bend zone -> cradle %.2f, cells %.2f' % ('right' if sgn > 0 else 'left', dist(env, cA), min(dist(env, c) for c in cells), dist(wires, cA), min(dist(wires, c) for c in cells)))
    # re-check the hardware fits
    dw = occ('Dowel ISO 2338'); dA = dw.component.bRepBodies.item(0).createForAssemblyContext(dw)
    lbA = nb('Bearing', 'left')[0].createForAssemblyContext(ho)
    coll = adsk.core.ObjectCollection.create(); coll.add(dA); coll.add(lbA); r = des.analyzeInterference(des.createInterferenceInput(coll))
    out.append('dowel / left bearing interference now %.2f mm3' % (sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0))
    for b in nb('Heat-set insert M3'):
        bA = b.createForAssemblyContext(ho); scr = min((s for s in nb('Screw M3x8')), key=lambda s: ((s.boundingBox.minPoint.y - b.boundingBox.minPoint.y)**2 + (s.boundingBox.minPoint.z - b.boundingBox.minPoint.z)**2 + (s.boundingBox.minPoint.x - b.boundingBox.minPoint.x)**2))
        coll = adsk.core.ObjectCollection.create(); coll.add(bA); coll.add(scr.createForAssemblyContext(ho)); r = des.analyzeInterference(des.createInterferenceInput(coll))
        out.append('   insert %s vs its screw: %.2f mm3 (thread engagement, expected 8.6)' % (b.name[-14:], sum(r.item(k).interferenceBody.volume for k in range(r.count))*1000 if r else 0))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b fix: left bearing / insert bores through, cradle plug zones cut fully')
    # re-shoot the motor plug views and the iso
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
        cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target]); cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = persp
        vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
    shot('s12_motor_plug_R.png', (-20, -170, 80), (31, -57, 28)); shot('s12_motor_plug_R_top.png', (30, -57, 140), (31, -57, 28), (0, 1, 0)); shot('s12_motor_plug_L.png', (20, -170, 80), (-31, -57, 28)); shot('s12_iso.png', (340, -240, 250), (0, 50, 60))
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
    saved_sk, saved_pl = [], []
    em = des.exportManager
    import os
    path = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export/provisional/Battery_cradle.stl'
    opts = em.createSTLExportOptions(cro.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts)
    out.append('cradle STL re-exported; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1500:])
  try:
    for s in saved_sk: s.isVisible = True
    for p in saved_pl: p.isLightBulbOn = True
  except Exception: pass
  print('\n'.join(out))
