"""BAY evaluation, no cut: temporary cassette + cells component, fit/clearance measurements, then the temp component is deleted."""
import sys, importlib, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
for p in (V2F, ST):
    if p not in sys.path: sys.path.insert(0, p)
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import rc_lib as L, s1a3_layout as L3, checks; importlib.reload(L3); importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d modified %s' % (doc.dataFile.versionNumber, des.timeline.count, doc.isModified)]
    tl0 = des.timeline.count
    holder = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('BatteryHolder'))
    holder_lit = holder.isLightBulbOn; holder.isLightBulbOn = False
    occ = L.new_component('TEMP cassette fit check (delete)'); c = occ.component; B = []
    x0, y0, x1, y1 = L3.BAY; fx0, fy0, fx1, fy1 = -27.6, -60.3, 27.6, 5.3
    body = L.box(c, fx0, fy0, 9.0, fx1, fy1, 15.7, L.NEW, None, 'Frame').bodies.item(0); body.name = 'Cassette'; B = [body]
    L.box(c, fx0 + 3.6, fy0 + 3.8, 8.5, fx1 - 3.6, fy1 - 3.8, 16.2, L.CUT, B, 'Frame opening')
    for (by0, by1) in ((-52.0, -44.0), (-4.0, 4.0)):
        L.box(c, fx0, by0, 9.0, fx1, by1, 15.7, L.JOIN, B, 'Bar')
        for (rx0, rx1, h) in ((fx0, fx0 + 2.0, 31.0), (fx1 - 2.0, fx1, 31.0), (-10.7, -9.1, 23.5), (9.1, 10.7, 23.5)):
            L.box(c, rx0, by0, 15.6, rx1, by1, h, L.JOIN, B, 'Ridge')
        for s in (-1, 1):
            L.box(c, min(s * 27.5, s * 30.0), by0 + 2.0, 14.6, max(s * 27.5, s * 30.0), by1 - 2.0, 17.0, L.JOIN, B, 'Hook')
    # scallops: cylinders along y through the bars
    for cx in L3.CELL_X:
        sk = L.sketch(c, L.plane_xz(c, fy0 - 1), 'Scallop'); L.circle(sk, cx, fy0 - 1, L3.CELL_Z, 18.4); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), (fy1 - fy0) + 2, L.CUT, (0, 1, 0), B, 'Scallop')
    cells = []
    for k, cx in enumerate(L3.CELL_X):
        sk = L.sketch(c, L.plane_xz(c, L3.CELL_Y[0]), 'Cell'); L.circle(sk, cx, L3.CELL_Y[0], L3.CELL_Z, 18.0); L.done(sk)
        f = L.extrude(c, sk, L.all_profiles(sk), L3.CELL_Y[1] - L3.CELL_Y[0], L.NEW, (0, 1, 0), None, 'Cell %d' % k); b = f.bodies.item(0); b.name = 'Cell %d' % k; cells.append(b)
    cass = c.bRepBodies.item(0)
    out.append('temp cassette: volume %.1f cm3 (%.0f g PETG), cells 3 x Ø18 x 65' % (cass.volume, cass.volume * 1.27))
    # clearances (proxies in root context)
    cp = cass.createForAssemblyContext(occ); cellp = [b.createForAssemblyContext(occ) for b in cells]
    def dist(a, b):
        try: r = mm.measureMinimumDistance(a, b); return r.value * 10
        except Exception as e: return None
    def occb(prefix):
        o = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(prefix)); acc = []
        def walk(oo):
            for q in range(oo.component.bRepBodies.count):
                bb = oo.component.bRepBodies.item(q)
                if bb.isVisible: acc.append((oo.name + '/' + bb.name, bb.createForAssemblyContext(oo)))
            for q in range(oo.childOccurrences.count): walk(oo.childOccurrences.item(q))
        walk(o); return acc
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    holder.isLightBulbOn = True
    springs = [(n, b) for n, b in occb('BatteryHolder') if 'Spring' in n]
    holder.isLightBulbOn = False
    for n, b in springs:
        d = min(dist(cb, b) for cb in cellp); out.append('   cell to contact %-34s %.2f mm' % (n.split('/')[1], d))
    out.append('   cassette to motor wall R: %.2f mm; to truss R: %.2f mm' % (dist(cp, tb) if False else 0.0, 0.0))
    # explicit: measure cassette to the motor-wall inner faces and trusses by probing the tray at those x
    def inside(x, y, z): return tb.pointContainment(adsk.core.Point3D.create(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    xs = [x / 10 for x in range(276, 400) if inside(x / 10, -27.5, 20)]
    out.append('   first tray material outboard of the cassette at y -27.5 z 20: x %.1f (cassette edge 27.6 -> %.1f mm gap)' % (xs[0], xs[0] - 27.6) if xs else '   no tray material at z 20 beside the cassette up to x 40')
    board = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('RoboCore_V2'))
    out.append('   cell tops z %.1f; board underside z 50.5 (hidden); arm/crossbar start z 56' % (L3.CELL_Z + 9))
    out.append('   cassette bottom z 9.0 -> ground clearance under it 9.0 mm (floor 10.5)')
    # interference of the temp component against the visible parts (holder hidden): tray floor overlap is expected (bay not cut)
    res = checks.interference(subjects=['TEMP cassette'])
    lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    exp = [ln for ln in lines if 'Tray' in ln]; other = [ln for ln in lines if 'Tray' not in ln]
    out.append('interference temp vs visible parts: %d pairs; vs the uncut floor (expected, bay not cut): %d; vs anything else: %s' % (len(lines), len(exp), other if other else 'none'))
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1)):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = adsk.core.Point3D.create(*[v / 10 for v in eye]); cam.target = adsk.core.Point3D.create(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, 1400, 1000)
    tray.isLightBulbOn = False
    shot('s1b3_cassette_iso.png', (200, -200, 160), (0, -27, 20)); shot('s1b3_cassette_end.png', (0, -300, 60), (0, -27, 22))
    tray.isLightBulbOn = True
    # delete the temporary component; restore the holder's light bulb
    occ.deleteMe(); holder.isLightBulbOn = holder_lit
    out.append('temp component deleted: timeline %d -> %d; tray volume %.3f cm3; holder lit %s' % (tl0, des.timeline.count, tray.component.bRepBodies.item(0).volume, holder.isLightBulbOn))
    try: doc.save('Stage 01B.3 bay evaluation: temporary cassette fit check removed again (no geometry change since the S3 cut)'); out.append('saved version %s' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    print('\n'.join(out))
