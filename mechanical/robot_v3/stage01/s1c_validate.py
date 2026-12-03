import sys, importlib, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
for p in (V2F, ST):
    if p not in sys.path: sys.path.insert(0, p)
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import rc_lib as L, checks; importlib.reload(checks)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d' % (doc.dataFile.versionNumber, des.timeline.count)]
    def occs(prefix): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(prefix)]
    cass, cells, rets, bridge, pegs, tray = occs('Battery cassette')[0], occs('Cells 18650')[0], occs('Cassette retainer'), occs('Upper bridge')[0], occs('Bridge peg'), occs('Tray')[0]
    X, Y = adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0)
    def tight(ent):
        ob = mm.getOrientedBoundingBox(ent, X, Y); c = ob.centerPoint
        return (c.x*10 - ob.length*5, c.y*10 - ob.width*5, c.z*10 - ob.height*5, c.x*10 + ob.length*5, c.y*10 + ob.width*5, c.z*10 + ob.height*5)
    def body(o): return o.component.bRepBodies.item(0).createForAssemblyContext(o)
    cb, tb, bb = body(cass), body(tray), body(bridge)
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    out.append('cassette seated: tight %s' % ['%.1f' % v for v in tight(cb)])
    out.append('  cassette <-> tray %.2f mm (flange on the floor underside, barbs 0.1 above the floor top by design)' % dist(cb, tb))
    out.append('  cassette <-> bridge %.2f; bridge <-> tray %.2f (pads on the wall faces 0.2 by design); cells <-> bridge %.2f; retainer <-> bridge %.2f' % (dist(cb, bb), dist(bb, tb), min(dist(cells.component.bRepBodies.item(q).createForAssemblyContext(cells), bb) for q in range(3)), dist(body(rets[0]), bb)))
    springs = []
    for h in occs('BatteryHolder'):
        for q in range(h.childOccurrences.count):
            ch = h.childOccurrences.item(q)
            if ch.name.startswith('BatteryCaseSpring') and ch.isLightBulbOn: springs.append(body(ch))
    out.append('  cells <-> springs min %.2f; cassette <-> springs min %.2f; cassette <-> motor walls (tray x>=34) see interference' % (min(dist(cells.component.bRepBodies.item(q).createForAssemblyContext(cells), s) for q in range(3) for s in springs), min(dist(cb, s) for s in springs)))
    # interference, seated
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference seated (%d pairs):' % len(lines)); out += ['   ' + ln for ln in lines]
    # states 2 and 3: move the cassette group down; check interference of the group against everything
    group = [cass, cells] + rets
    orig = {o.name: (o.transform2 if hasattr(o, 'transform2') else o.transform).copy() for o in group + [bridge] + pegs}
    def put(o, dx, dy, dz):
        m = orig[o.name].copy(); tr = m.translation; tr.x += dx / 10; tr.y += dy / 10; tr.z += dz / 10; m.translation = tr
        if hasattr(o, 'transform2'): o.transform2 = m
        else: o.transform = m
    vp = app.activeViewport
    def shot(name, eye, target, up=(0, 0, 1)):
        cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
        cam.eye = adsk.core.Point3D.create(*[v / 10 for v in eye]); cam.target = adsk.core.Point3D.create(*[v / 10 for v in target])
        cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, 1400, 1000)
    for tag, dz in (('passing (barbs at the floor edge)', -4.0), ('aligned below', -30.0), ('removed', -70.0)):
        for o in group: put(o, 0, 0, dz)
        res = checks.interference(subjects=['Battery cassette', 'Cells 18650', 'Cassette retainer']); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
        out.append('state %s (dz %.0f): cassette group interference %d: %s' % (tag, dz, len(lines), ' | '.join(lines)[:300]))
        out.append('   cassette <-> tray %.2f mm' % dist(body(cass), tb))
        if dz == -30.0: shot('s1c_state_aligned.png', (230, -230, 120), (0, -27, 0)); shot('s1c_state_aligned_under.png', (60, -80, -300), (0, -27, -10), (0, 1, 0))
        if dz == -70.0: shot('s1c_state_removed.png', (260, -250, 150), (0, -27, -10))
    # exploded view
    put(cass, 0, 0, -48); put(cells, 0, 0, -28); 
    for r in rets: put(r, 0, 0, -8)
    put(bridge, 0, 0, 26)
    for pg in pegs:
        s = 1 if orig[pg.name].translation.x > 0 else -1; put(pg, s * 12, 0, 26)
    shot('s1c_exploded_iso.png', (260, -260, 190), (0, -27, 20)); shot('s1c_exploded_front.png', (0, -320, 40), (0, -27, 15))
    for o in group + [bridge] + pegs:
        if hasattr(o, 'transform2'): o.transform2 = orig[o.name]
        else: o.transform = orig[o.name]
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    # final views (sketches hidden)
    for i in range(root.sketches.count): root.sketches.item(i).isVisible = False
    shot('s1c_final_iso.png', (270, -240, 210), (0, 0, 35)); shot('s1c_final_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0)); shot('s1c_final_under.png', (60, -40, -330), (0, 0, 10), (0, 1, 0))
    shot('s1c_final_front.png', (0, 420, 70), (0, 0, 40)); shot('s1c_final_side.png', (430, 0, 50), (0, 0, 40)); shot('s1c_final_rear_iso.png', (-250, 270, 200), (0, 0, 35)); shot('s1c_final_bay.png', (120, -150, 110), (0, -27, 25))
    # volumes, health
    vols = [('Tray', tb.volume), ('Battery cassette', cb.volume), ('Cassette retainer (x2)', body(rets[0]).volume), ('Upper bridge', bb.volume), ('Bridge peg (x4)', body(pegs[0]).volume)]
    out += ['vol %-24s %7.2f cm3 = %5.1f g PETG solid' % (n, v, v * 1.27) for n, v in vols]
    bad = []
    for k in range(des.timeline.count):
        it = des.timeline.item(k)
        try:
            if it.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append((k, it.entity.name if hasattr(it.entity, 'name') else '?'))
        except Exception: pass
    out.append('timeline %d, non-healthy %d (baseline 7): %s' % (des.timeline.count, len(bad), [b for b in bad if b[0] > 180]))
    out.append('tray bodies %d; cassette bodies %d; bridge bodies %d' % (tray.component.bRepBodies.count, cass.component.bRepBodies.count, bridge.component.bRepBodies.count))
    try: doc.save('Stage 01C validated: bay, cassette, retainers, bridge, pegs; views taken; sketches hidden'); out.append('saved version %s (+1 = the new version number)' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    print('\n'.join(out))
