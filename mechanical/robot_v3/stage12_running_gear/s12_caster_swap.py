"""Stage 12 caster swap (Fred, 2026-11-01): the lift robot's CG is always ahead of the axle, so the FRONT ball should
touch and the REAR ball should be the 0.5 mm backstop (Stage 09c had it the other way round).

Fred's caster parts are shared with the original robot, so this robot gets its own copies (addNewComponentCopy):
* front bridge copy placed 0.5 mm lower; combine-cut by the tray copy (re-seats on the two pads, 0.5 mm off the seat);
  the four insert pockets deepened 0.5 mm so the inserts and M3x8 screws stay where they are;
* rear saddle copy placed 0.5 mm higher; combine-cut by the tray copy (0.5 mm off its top), flange underside extruded
  0.5 mm back down onto the floor (M3x10 screws unchanged);
* the two balls follow their sockets; old instances, their ball joints deleted.
Run p1 only on a saved, unmodified document: any exception reverts to that save.
"""
import math
import adsk.core
import adsk.fusion

XC = -225.6
D = 0.05                                    # 0.5 mm in cm
FO = adsk.fusion.FeatureOperations
VI = adsk.core.ValueInput
INSERTS = [(44.0, 67.0), (44.0, 79.0), (-44.0, 67.0), (-44.0, 79.0)]
NAME_F = 'Stage 12 Front caster bridge (lift robot copy: ball touching, 0.5 lower)'
NAME_R = 'Stage 12 Rear caster saddle (lift robot copy: ball 0.5 up, backstop)'


def ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    p12 = next(o for o in root.occurrences if o.component.name.startswith('Stage 12'))
    tray = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
    return app, des, root, p12, tray


def wpt(p, m):
    q = p.copy(); q.transformBy(m); return q


def centres(p12):
    out = {}
    for o in p12.childOccurrences:
        bb = o.boundingBox
        out[o.name] = tuple(round((bb.minPoint.asArray()[i] + bb.maxPoint.asArray()[i]) * 5, 3) for i in range(3))
    return out


def face_cut(comp, body, face, dist_cm, name):
    """Extrude a planar face as a cut/join; try both directions, keep the one that changes the volume."""
    for direction in (adsk.fusion.ExtentDirections.NegativeExtentDirection, adsk.fusion.ExtentDirections.PositiveExtentDirection):
        v0 = body.volume
        try:
            inp = comp.features.extrudeFeatures.createInput(face, FO.CutFeatureOperation)
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByReal(dist_cm)), direction)
            inp.participantBodies = [body]
            f = comp.features.extrudeFeatures.add(inp)
        except Exception as e:
            print('   cut try failed (%s)' % str(e).splitlines()[0][:80])
            continue
        if abs(comp.bRepBodies.item(0).volume - v0) > 1e-6:
            f.name = name
            return f, (v0 - comp.bRepBodies.item(0).volume) * 1000
        f.deleteMe()
    raise RuntimeError('could not cut ' + name)


def step_p1():
    app, des, root, p12, tray = ctx()
    if app.activeDocument.isModified:
        print('document has unsaved changes - nothing done')
        return
    pc = p12.component
    before = centres(p12)
    old_b = next(o for o in pc.occurrences if o.component.name == 'Front caster bridge')
    old_s = next(o for o in pc.occurrences if o.component.name == 'Rear caster saddle')
    tb = old_b.transform2.copy(); t = tb.translation; t.z -= D; tb.translation = t
    ts = old_s.transform2.copy(); t = ts.translation; t.z += D; ts.translation = t
    nb = pc.occurrences.addNewComponentCopy(old_b.component, tb); nb.component.name = NAME_F
    ns = pc.occurrences.addNewComponentCopy(old_s.component, ts); ns.component.name = NAME_R
    for j in list(pc.asBuiltJoints):
        if j.name.startswith('Stage 12 caster ball'):
            j.deleteMe()
    names = set(o.name for o in pc.occurrences)
    gone = {old_b.name, old_s.name}
    old_b.deleteMe(); old_s.deleteMe()
    after = set(o.name for o in pc.occurrences)
    if after != names - gone:
        raise RuntimeError('deleting the old caster instances removed more: %s' % sorted(names - gone - after))
    # balls follow their sockets
    for o in pc.occurrences:
        if not o.component.name.startswith('Ball steel'):
            continue
        p = o.createForAssemblyContext(p12)
        bb = p.boundingBox
        dz = -D if (bb.minPoint.y + bb.maxPoint.y) > 0 else D
        m = p.transform2.copy(); t = m.translation; t.z += dz; m.translation = t
        p.transform2 = m
    try:
        des.snapshots.add()
    except Exception as e:
        print('snapshot:', str(e)[:60])
    now = centres(p12)
    moved = [(k, before[k], now[k]) for k in now if k in before and max(abs(now[k][i] - before[k][i]) for i in range(3)) > 0.001
             and not k.startswith('Ball steel')]
    print('other Stage 12 parts moved by the copy:', moved if moved else 'none')
    print('timeline', des.timeline.count)


def step_p1b():
    """Second call (proxies of the new copies are only valid once the creating script has finished)."""
    app, des, root, p12, tray = ctx()
    pc = p12.component
    nb = next(o for o in pc.occurrences if o.component.name == NAME_F)
    ns = next(o for o in pc.occurrences if o.component.name == NAME_R)
    # front bridge copy: re-seat on the pads, deepen the insert pockets
    nbp = nb.createForAssemblyContext(p12)
    fb_comp = nb.component
    body = fb_comp.bRepBodies.item(0)
    v0 = body.volume * 1000
    tools = adsk.core.ObjectCollection.create(); tools.add(tray.bRepBodies.item(0))
    ci = fb_comp.features.combineFeatures.createInput(nbp.bRepBodies.item(0), tools)
    ci.operation = FO.CutFeatureOperation
    ci.isKeepToolBodies = True
    cf = fb_comp.features.combineFeatures.add(ci)
    cf.name = 'Stage 12 casters: re-seat on the tray pads (bridge 0.5 lower)'
    body = fb_comp.bRepBodies.item(0)
    print('front bridge copy: seat cut %.2f mm3 (bodies %d)' % (v0 - body.volume * 1000, fb_comp.bRepBodies.count))
    M = nbp.transform2
    for (x, y) in INSERTS:
        best = None
        for f in body.faces:
            g = f.geometry
            if not isinstance(g, adsk.core.Plane):
                continue
            c = wpt(f.centroid, M)
            n = f.evaluator.getNormalAtPoint(f.pointOnFace)[1]
            n.transformBy(M)
            if abs(c.x * 10 - XC - x) < 2.6 and abs(c.y * 10 - y) < 2.6 and n.z < -0.99 and 15.0 < c.z * 10 < 21.0:
                if best is None or c.z > best[1]:
                    best = (f, c.z)
        if best is None:
            raise RuntimeError('no insert pocket ceiling at %s' % ((x, y),))
        f, vol = face_cut(fb_comp, body, best[0], D, 'Stage 12 casters: insert pocket +0.5 (x %.0f y %.0f)' % (x, y))
        body = fb_comp.bRepBodies.item(0)
        print('  pocket at x %+.0f y %.0f: ceiling was z %.2f, cut %.2f mm3' % (x, y, best[1] * 10, vol))
    # rear saddle copy: cut its top by the tray, extrude the flange underside back onto the floor
    nsp = ns.createForAssemblyContext(p12)
    rs_comp = ns.component
    body = rs_comp.bRepBodies.item(0)
    v0 = body.volume * 1000
    tbm = adsk.fusion.TemporaryBRepManager.get()
    t = tbm.copy(nsp.bRepBodies.item(0))
    tbm.booleanOperation(t, tbm.copy(tray.bRepBodies.item(0)), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    ov = t.volume * 1000 if t else 0.0
    if ov > 0.01:
        tools = adsk.core.ObjectCollection.create(); tools.add(tray.bRepBodies.item(0))
        ci = rs_comp.features.combineFeatures.createInput(nsp.bRepBodies.item(0), tools)
        ci.operation = FO.CutFeatureOperation
        ci.isKeepToolBodies = True
        cf = rs_comp.features.combineFeatures.add(ci)
        cf.name = 'Stage 12 casters: top trimmed by the tray (saddle 0.5 higher)'
        body = rs_comp.bRepBodies.item(0)
        print('rear saddle copy: top cut %.2f mm3' % (v0 - body.volume * 1000))
    else:
        print('rear saddle copy: no overlap with the tray after the lift (%.3f mm3) - no top cut' % ov)
    M = nsp.transform2
    flange = None
    for f in body.faces:
        if not isinstance(f.geometry, adsk.core.Plane):
            continue
        n = f.evaluator.getNormalAtPoint(f.pointOnFace)[1]
        n.transformBy(M)
        z = wpt(f.pointOnFace, M).z * 10
        if n.z < -0.99 and abs(z - 15.0) < 0.05 and (flange is None or f.area > flange.area):
            flange = f
    if flange is None:
        raise RuntimeError('no flange underside at z 15.0 on the saddle copy')
    v0 = body.volume * 1000
    farea = flange.area * 100
    inp = rs_comp.features.extrudeFeatures.createInput(flange, FO.JoinFeatureOperation)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByReal(D)), adsk.fusion.ExtentDirections.PositiveExtentDirection)
    inp.participantBodies = [body]
    ef = rs_comp.features.extrudeFeatures.add(inp)
    ef.name = 'Stage 12 casters: flange underside +0.5 back onto the floor'
    body = rs_comp.bRepBodies.item(0)
    print('  flange area %.1f mm2, join %.2f mm3, saddle z %.2f..%.2f' % (farea, body.volume * 1000 - v0,
          nsp.bRepBodies.item(0).boundingBox.minPoint.z * 10, nsp.bRepBodies.item(0).boundingBox.maxPoint.z * 10))
    print('timeline', des.timeline.count)


def report():
    app, des, root, p12, tray = ctx()
    mm = app.measureManager
    tb = tray.bRepBodies.item(0)
    tbm = adsk.fusion.TemporaryBRepManager.get()
    kids = list(p12.childOccurrences)
    for o in kids:
        if o.component.name.startswith('Ball steel'):
            for f in o.bRepBodies.item(0).faces:
                if isinstance(f.geometry, adsk.core.Sphere):
                    g = f.geometry
                    print('ball y %.2f: centre z %.3f, bottom z %.3f' % (g.origin.y * 10, g.origin.z * 10, (g.origin.z - g.radius) * 10))
                    break
    cop = [o for o in kids if o.component.name in (NAME_F, NAME_R)]
    for o in cop:
        b = o.bRepBodies.item(0)
        bb = b.boundingBox
        print('%s: %.3f cm3, z %.2f..%.2f, to tray %.3f mm' % (o.component.name[:40], b.volume, bb.minPoint.z * 10, bb.maxPoint.z * 10,
              mm.measureMinimumDistance(b, tb).value * 10))
        t = tbm.copy(b); tbm.booleanOperation(t, tbm.copy(tb), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        print('   overlap with tray %.3f mm3' % ((t.volume * 1000) if t else 0))
        for k in kids:
            if k in cop or k.component.name.startswith('Wheel') or k.component.name.startswith('Tyre') or k.component.name.startswith('DG01'):
                continue
            for kb in k.bRepBodies:
                if max(kb.boundingBox.minPoint.y - bb.maxPoint.y, bb.minPoint.y - kb.boundingBox.maxPoint.y, kb.boundingBox.minPoint.z - bb.maxPoint.z, bb.minPoint.z - kb.boundingBox.maxPoint.z,
                       kb.boundingBox.minPoint.x - bb.maxPoint.x, bb.minPoint.x - kb.boundingBox.maxPoint.x) > 0.05:
                    continue
                t = tbm.copy(b); tbm.booleanOperation(t, tbm.copy(kb), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                v = t.volume * 1000 if t else 0
                d = mm.measureMinimumDistance(b, kb).value * 10
                print('   vs %-44s overlap %.3f mm3, gap %.3f' % (k.name[:44], v, d))
