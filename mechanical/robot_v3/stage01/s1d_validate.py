import sys, importlib
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import checks; importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d' % (doc.dataFile.versionNumber, des.timeline.count)]
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    cradle, cells, bridge, tray = occs('Battery cradle')[0], occs('Battery cells')[0], occs('Upper bridge')[0], occs('Tray')[0]
    def body(o): return o.component.bRepBodies.item(0).createForAssemblyContext(o)
    cb, tb, bb = body(cradle), body(tray), body(bridge)
    cellb = [cells.component.bRepBodies.item(q).createForAssemblyContext(cells) for q in range(cells.component.bRepBodies.count)]
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    bbx = cb.boundingBox
    out.append('cradle box (%.1f %.1f %.1f)..(%.1f %.1f %.1f); lowest point z %.1f (floor underside 10.5, ground 0)' % (bbx.minPoint.x*10, bbx.minPoint.y*10, bbx.minPoint.z*10, bbx.maxPoint.x*10, bbx.maxPoint.y*10, bbx.maxPoint.z*10, bbx.minPoint.z*10))
    out.append('cradle <-> tray %.2f (end plates rest on the floor top); cradle <-> bridge %.2f; cells <-> bridge %.2f; bridge <-> tray %.2f; cells <-> cradle %.2f' % (dist(cb, tb), dist(cb, bb), min(dist(x, bb) for x in cellb), dist(bb, tb), min(dist(x, cb) for x in cellb)))
    springs = []
    for h in occs('BatteryHolder'):
        for q in range(h.childOccurrences.count):
            ch = h.childOccurrences.item(q)
            if ch.name.startswith('BatteryCaseSpring') and ch.isLightBulbOn: springs.append(body(ch))
    out.append('cells <-> springs min %.2f; cradle <-> springs min %.2f' % (min(dist(x, s) for x in cellb for s in springs), min(dist(cb, s) for s in springs)))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference (%d pairs):' % len(lines)); out += ['   ' + ln for ln in lines]
    # ground clearance: lowest visible point of the printed parts and the robot (excluding tyres)
    c1 = cellb[0]; ends = []
    for (yy, lab) in ((5.2, '+y end'), (-60.4, '-y end')):
        inc = c1.pointContainment(adsk.core.Point3D.create(-19.8/10, yy/10, 24.7/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
        inr = c1.pointContainment(adsk.core.Point3D.create((-19.8 + 6.5)/10, yy/10, 24.7/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
        ends.append('%s: centre %s, r6.5 %s' % (lab, 'solid' if inc else 'empty', 'solid' if inr else 'empty'))
    out.append('cell 1 end geometry 0.1 mm inside each end: %s' % ends)
    out.append('bridge box z %.1f..%.1f; cells z %.1f..%.1f' % (bb.boundingBox.minPoint.z*10, bb.boundingBox.maxPoint.z*10, min(x.boundingBox.minPoint.z for x in cellb)*10, max(x.boundingBox.maxPoint.z for x in cellb)*10))
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1)):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = adsk.core.Point3D.create(*[v / 10 for v in eye]); cam.target = adsk.core.Point3D.create(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, 1400, 1000)
    for i in range(root.sketches.count): root.sketches.item(i).isVisible = False
    shot('s1d_iso.png', (270, -240, 210), (0, 0, 35)); shot('s1d_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0)); shot('s1d_side.png', (430, 0, 50), (0, 0, 40))
    shot('s1d_under.png', (60, -40, -330), (0, 0, 10), (0, 1, 0)); shot('s1d_bay.png', (120, -150, 110), (0, -27, 25)); shot('s1d_front.png', (0, 420, 70), (0, 0, 40)); shot('s1d_rear_iso.png', (-250, 270, 200), (0, 0, 35))
    group = [cradle, cells, bridge]; orig = {o.name: (o.transform2 if hasattr(o, 'transform2') else o.transform).copy() for o in group}
    def put(o, dz):
        m = orig[o.name].copy(); tr = m.translation; tr.z += dz / 10; m.translation = tr
        if hasattr(o, 'transform2'): o.transform2 = m
        else: o.transform = m
    put(cradle, -45); put(cells, -20); put(bridge, 28)
    shot('s1d_exploded_iso.png', (260, -260, 190), (0, -27, 15)); shot('s1d_exploded_front.png', (0, -330, 30), (0, -27, 10))
    for o in group:
        if hasattr(o, 'transform2'): o.transform2 = orig[o.name]
        else: o.transform = orig[o.name]
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    vols = [('Tray', tb.volume), ('Battery cradle', cb.volume), ('Upper bridge', bb.volume)]
    out += ['vol %-16s %7.2f cm3 = %5.1f g PETG solid' % (n, v, v * 1.27) for n, v in vols]
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append((k, it.entity.name if hasattr(it.entity, 'name') else '?'))
        except Exception: pass
    out.append('timeline %d, non-healthy %d (baseline 7): %s' % (des.timeline.count, len(bad), [b for b in bad if b[0] > 180]))
    out.append('bodies: tray %d cradle %d bridge %d cells %d' % (tray.component.bRepBodies.count, cradle.component.bRepBodies.count, bridge.component.bRepBodies.count, cells.component.bRepBodies.count))
    try: doc.save('Stage 01D validated: screw-mounted cradle, blue cells, refined bridge; presentation views'); out.append('saved version %s (+1)' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    print('\n'.join(out))
