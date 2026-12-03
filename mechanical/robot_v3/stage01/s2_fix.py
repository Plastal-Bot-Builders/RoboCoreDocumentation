import sys, importlib
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
    app = adsk.core.Application.get()
    import rc_lib as L, checks; importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray')); tc = tray.component
    out = ['start: version %s timeline %d bodies %d' % (doc.dataFile.versionNumber, des.timeline.count, tc.bRepBodies.count)]
    tl = des.timeline
    for k in range(tl.count - 1, 1176, -1):
        e = tl.item(k).entity
        try: nm = e.name
        except Exception: continue
        if nm.startswith('Stage 02 cut: mid web'):
            e.deleteMe(); out.append('deleted failed feature %s' % nm)
    for nm in ('Stage 02 cut: mid web (front bay merged) R sk', 'Stage 02 cut: mid web (front bay merged) L sk'):
        for i in range(tc.sketches.count - 1, -1, -1):
            if tc.sketches.item(i).name == nm: tc.sketches.item(i).deleteMe()
    stray = [tc.bRepBodies.item(q) for q in range(tc.bRepBodies.count) if tc.bRepBodies.item(q).volume < 1.0]
    for b in stray:
        rf = tc.features.removeFeatures.add(b); rf.name = 'Stage 02 remove: detached mid web piece'
    out.append('stray bodies removed: %d; tray bodies now %d, volume %.3f cm3' % (len(stray), tc.bRepBodies.count, tc.bRepBodies.item(0).volume))
    tb = tc.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    probes = [('mid web gone R (36.2,11,32)', (36.2, 11, 32), False), ('mid web gone L (-36.2,11,32)', (-36.2, 11, 32), False), ('V apex R (36.2,8,45)', (36.2, 8, 45), True), ('front post R (36.2,31,33)', (36.2, 31, 33), True), ('bolt web R (36.2,-20,30)', (36.2, -20, 30), True), ('rear diagonal L (-36.2,-36,33.5)', (-36.2, -36, 33.5), True), ('tie block R (31,40,24)', (31, 40, 24), True)]
    ok = True
    for nm, p, e in probes:
        got = inside(*p); ok &= (got == e); out.append('   %-36s %s%s' % (nm, 'solid' if got else 'empty', '' if got == e else '  <-- UNEXPECTED'))
    sym = all(inside(-36.2, y, z) == inside(36.2, y, z) for y in range(-50, 44, 2) for z in (16, 22, 28, 34, 40, 44, 49))
    bad = 0
    for k in range(tl.count):
        try:
            if tl.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad += 1
        except Exception: pass
    out.append('symmetry %s; timeline %d, non-healthy %d (baseline 7); interference: %s' % (sym, tl.count, bad, checks.interference().replace('\n', ' | ')[:200]))
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1)):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = adsk.core.Point3D.create(*[v / 10 for v in eye]); cam.target = adsk.core.Point3D.create(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, 1400, 1000)
    for i in range(root.sketches.count): root.sketches.item(i).isVisible = False
    shot('s2_iso.png', (270, -240, 210), (0, 0, 35)); shot('s2_side_R.png', (430, 0, 50), (0, 0, 40)); shot('s2_side_L.png', (-430, 0, 50), (0, 0, 40)); shot('s2_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0))
    shot('s2_motor_R.png', (120, -120, 110), (40, -15, 32)); shot('s2_inside_R.png', (-60, -40, 120), (36, -10, 33)); shot('s2_rear_iso.png', (-250, 270, 200), (0, 0, 35)); shot('s2_frame_R.png', (200, -20, 60), (36, -8, 33))
    try: doc.save('Stage 02 final: side frames validated (detached web pieces removed)'); out.append('saved version %s (+1)' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('STAGE 02 %s' % ('PASS' if ok and sym and bad == 7 and tc.bRepBodies.count == 1 else 'ATTENTION'))
    print('\n'.join(out))
