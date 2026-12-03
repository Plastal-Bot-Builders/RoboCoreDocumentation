"""Stage 11 (Fred, 2026-11-01): fill the back of the tray copy - battery cradle + cells, controller PCB, upper bridge
(+ carry handle, later step).

Parts come from the original V3 assembly (around world x 0), placed on the tray copy by a pure translation of
XC = -225.6 mm (the copy is mirror-symmetric, and a PCB must not be mirrored). Printed parts (battery cradle, upper
bridge) become independent copies ("Paste New") so they can change without touching the original assembly; bought
parts (cells, PCB, screws) are new instances. Exec after stage10_lift/s10_build.py in the same namespace.
"""
import math
import adsk.core
import adsk.fusion

PARENT11 = 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy)'


def _tr(m, dx_mm):
    m2 = m.copy(); t = m2.translation; t.x += dx_mm / 10.0; m2.translation = t
    return m2


def step_k1():
    app, des, root = des_root()
    po = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    par = po.component
    par.name = PARENT11
    occs = par.occurrences
    made = []

    def src(name):
        o = root.occurrences.itemByName(name)
        if o is None:
            raise RuntimeError('missing ' + name)
        return o
    o = src('Battery cradle:1')
    n = occs.addNewComponentCopy(o.component, _tr(o.transform2, XC)); n.component.name = 'Stage 11 Battery cradle (tray copy, PETG)'
    made.append(n)
    o = src('Battery cells (blue, from BatteryHolder3S):1')
    made.append(occs.addExistingComponent(o.component, _tr(o.transform2, XC)))
    o = src('Upper bridge:1')
    n = occs.addNewComponentCopy(o.component, _tr(o.transform2, XC)); n.component.name = 'Stage 11 Upper bridge (tray copy, PETG)'
    made.append(n)
    pcb_src = src('RoboCore_V2:1')
    pcb = occs.addExistingComponent(pcb_src.component, _tr(pcb_src.transform2, XC))
    made.append(pcb)
    for ro in list(root.occurrences):
        nm = ro.name
        bb = ro.boundingBox
        yc = (bb.minPoint.y + bb.maxPoint.y) * 5
        if ('M3x10 button' in nm and 'battery cradle' in nm and yc > -70) \
                or 'controller PCB rear tabs' in nm \
                or ('servo tabs into the plate inserts' in nm and (bb.minPoint.z * 10) < 50 and abs(yc - 26.4) < 3):
            made.append(occs.addExistingComponent(ro.component, _tr(ro.transform2, XC)))
    # xref components come in with a wrong rotation via addExistingComponent: set the real transform on the proxy
    pp = pcb.createForAssemblyContext(po)
    pp.transform2 = _tr(pcb_src.transform2, XC)
    des.snapshots.add()
    for o in made:
        p = o.createForAssemblyContext(po)
        if not p.isLightBulbOn:
            p.isLightBulbOn = True
        bb = p.boundingBox
        print('%-62s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (p.name[:62], bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC,
              bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
    print('timeline', des.timeline.count)


# ---------------------------------------------------------------- step k2: tray copy - board tabs + bridge screw holes
PCB_HOLES = [(-30.5, 26.65), (30.6, 26.25), (-30.95, -26.8), (30.85, -26.95)]


def _tray_ctx():
    app, des, root = des_root()
    tocc = tray_occ(root)
    tcomp = tocc.component
    inv = tocc.transform2.copy(); inv.invert()

    def C(xr, y, z):
        p = P(xr, y, z); p.transformBy(inv); return p
    return app, des, root, tocc, tcomp, C


def _tray_plane(tcomp, C, axis, xr, y, z, name):
    base = {'x': tcomp.yZConstructionPlane, 'z': tcomp.xYConstructionPlane}[axis]
    n = base.geometry.normal
    sgn = (n.x if axis == 'x' else n.z)
    sgn = 1.0 if sgn > 0 else -1.0
    q = C(xr, y, z)
    pi = tcomp.constructionPlanes.createInput()
    pi.setByOffset(base, VI((q.x if axis == 'x' else q.z) * sgn))
    pl = tcomp.constructionPlanes.add(pi)
    pl.name = name; pl.isLightBulbOn = False
    return pl, sgn


def _tray_extrude(tcomp, C, sk, axis, a, b, at, op, body, name):
    """extrude all profiles of sk (plane at world coord a along axis) to world coord b."""
    oc = adsk.core.ObjectCollection.create()
    for pr in sk.profiles:
        oc.add(pr)
    pa = C(*at(a)); pb = C(*at(b))
    base = {'x': tcomp.yZConstructionPlane, 'z': tcomp.xYConstructionPlane}[axis]
    n = base.geometry.normal
    sgn = 1.0 if (n.x if axis == 'x' else n.z) > 0 else -1.0
    d = ((pb.x - pa.x) if axis == 'x' else (pb.z - pa.z)) * sgn
    ei = tcomp.features.extrudeFeatures.createInput(oc, op)
    ei.setDistanceExtent(False, VI(d))
    ei.participantBodies = [body]
    f = tcomp.features.extrudeFeatures.add(ei)
    f.name = name
    return f


def _rect(sk, C, pts3):
    sp = [sk.modelToSketchSpace(C(*p)) for p in pts3]
    lines = sk.sketchCurves.sketchLines
    first = lines.addByTwoPoints(sp[0], sp[1]); prev = first
    for q in sp[2:]:
        prev = lines.addByTwoPoints(prev.endSketchPoint, q)
    lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)


def step_k2():
    app, des, root, tocc, tcomp, C = _tray_ctx()
    body = tcomp.bRepBodies.item(0)
    v0 = body.volume * 1000
    # board tabs (as Stage 05/08 on the original tray): front z 46..52, rear z 49..52, joined into the side-frame chords
    for nm, z0, z1, x0, x1, y0, y1 in (('front', 46.0, 52.0, 27.5, 34.7, 18.0, 31.0), ('rear', 49.0, 52.0, 28.5, 34.7, -31.3, -22.3)):
        pl, _ = _tray_plane(tcomp, C, 'z', 0, 0, z0, 'Stage 11 plane: board %s tabs z %.0f' % (nm, z0))
        sk = tcomp.sketches.add(pl); sk.name = 'Stage 11 sk: board %s tabs' % nm
        for sg in (-1, 1):
            _rect(sk, C, [(sg * x0, y0, z0), (sg * x1, y0, z0), (sg * x1, y1, z0), (sg * x0, y1, z0)])
        _tray_extrude(tcomp, C, sk, 'z', z0, z1, lambda z: (0, 0, z), FO.JoinFeatureOperation, tcomp.bRepBodies.item(0),
                      'Stage 11 join: controller board %s tabs (x +-%.1f..%.1f, z %.0f..%.0f)' % (nm, x0, x1, z0, z1))
    pl, _ = _tray_plane(tcomp, C, 'z', 0, 0, 52.1, 'Stage 11 plane: board pilots z 52.1')
    sk = tcomp.sketches.add(pl); sk.name = 'Stage 11 sk: board pilots d1.7'
    for (x, y) in PCB_HOLES:
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(C(x, y, 52.1)), 0.085)
    _tray_extrude(tcomp, C, sk, 'z', 52.1, 45.8, lambda z: (0, 0, z), FO.CutFeatureOperation, tcomp.bRepBodies.item(0),
                  'Stage 11 cut: board pilots d1.7 (M2 thread-forming)')
    # bridge: patch the 2 mm side-frame slot at the rear screw, then d3.4 holes on both pilot axes
    pl, _ = _tray_plane(tcomp, C, 'z', 0, 0, 43.5, 'Stage 11 plane: bridge slot patch z 43.5')
    sk = tcomp.sketches.add(pl); sk.name = 'Stage 11 sk: side-frame slot patch at the rear bridge screw'
    for sg in (-1, 1):
        _rect(sk, C, [(sg * 34.2, -35.0, 43.5), (sg * 37.8, -35.0, 43.5), (sg * 37.8, -31.0, 43.5), (sg * 34.2, -31.0, 43.5)])
    _tray_extrude(tcomp, C, sk, 'z', 43.5, 46.5, lambda z: (0, 0, z), FO.JoinFeatureOperation, tcomp.bRepBodies.item(0),
                  'Stage 11 join: side-frame slot patch (rear upper-bridge screw)')
    sk = tcomp.sketches.add(tcomp.yZConstructionPlane); sk.name = 'Stage 11 sk: upper bridge screw holes d3.4'
    for y in (-33.0, -25.1):
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(C(0, y, 44.5)), 0.17)
    oc = adsk.core.ObjectCollection.create()
    for pr in sk.profiles:
        oc.add(pr)
    ei = tcomp.features.extrudeFeatures.createInput(oc, FO.CutFeatureOperation)
    ei.setSymmetricExtent(VI(8.0), True)
    ei.participantBodies = [tcomp.bRepBodies.item(0)]
    f = tcomp.features.extrudeFeatures.add(ei)
    f.name = 'Stage 11 cut: upper bridge screw holes d3.4 through both side frames (y -33 / -25.1, z 44.5)'
    body = tcomp.bRepBodies.item(0)
    pb = tocc.bRepBodies.item(0)
    st = {0: 'MAT', 1: 'surf', 2: 'air'}
    probes = [('front tab', 31.5, 24.0, 49.0), ('rear tab', 31.5, -26.0, 50.5), ('pilot', -30.5, 26.65, 49.0),
              ('patch', 36.0, -33.0, 46.8), ('hole -33', 36.0, -33.0, 44.5), ('hole -25.1', -36.0, -25.1, 44.5)]
    print('tray bodies %d, volume %.1f -> %.1f mm3; probes %s' % (tcomp.bRepBodies.count, v0, body.volume * 1000,
          [(n, st[pb.pointContainment(P(x, y, z))]) for n, x, y, z in probes]))


# ---------------------------------------------------------------- step k3: carry handle on the upper bridge copy + screws
def step_k3():
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT11)
    bo = next(o for o in po.component.occurrences if 'Upper bridge' in o.component.name)
    bcomp = bo.component
    nb = bcomp.bRepBodies.item(0).boundingBox
    pb = bo.createForAssemblyContext(po).bRepBodies.item(0).boundingBox
    dx = (pb.minPoint.x - nb.minPoint.x) * 10                    # world offset of the bridge copy (mm), = XC
    print('bridge comp offset %.2f mm' % dx)

    def L(xr, y, z):                                              # world (xr, y, z) -> bridge component space
        return adsk.core.Point3D.create((XC + xr - dx) / 10.0, y / 10.0, z / 10.0)

    def plane(base, off_mm, name, idx):
        n = base.geometry.normal
        v = (n.x, n.y, n.z)[idx]
        pi = bcomp.constructionPlanes.createInput()
        pi.setByOffset(base, VI(off_mm / 10.0 * (1.0 if v > 0 else -1.0)))
        pl = bcomp.constructionPlanes.add(pi); pl.name = name; pl.isLightBulbOn = False
        return pl, (1.0 if v > 0 else -1.0)

    def poly(sk, pts):
        sp = [sk.modelToSketchSpace(L(*p)) for p in pts]
        lines = sk.sketchCurves.sketchLines
        first = lines.addByTwoPoints(sp[0], sp[1]); prev = first
        for q in sp[2:]:
            prev = lines.addByTwoPoints(prev.endSketchPoint, q)
        lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)

    def ext(sk, dist_mm, sgn, op, name, profiles=None):
        oc = adsk.core.ObjectCollection.create()
        for pr in (profiles or sk.profiles):
            oc.add(pr)
        ei = bcomp.features.extrudeFeatures.createInput(oc, op)
        ei.setDistanceExtent(False, VI(dist_mm / 10.0 * sgn))
        ei.participantBodies = [bcomp.bRepBodies.item(0)]
        f = bcomp.features.extrudeFeatures.add(ei); f.name = name
        return f
    v0 = bcomp.bRepBodies.item(0).volume
    # arch plate behind the PCB (y -35..-31), x +-31, z 34..82, chamfered; hand / USB-C opening x +-22, z 49..72
    pl, sg = plane(bcomp.xZConstructionPlane, -35.0, 'Stage 11 plane: handle plate back (y -35)', 1)
    sk = bcomp.sketches.add(pl); sk.name = 'Stage 11 sk: carry handle arch'
    outer = chamf([(-31.0, 34.0), (31.0, 34.0), (31.0, 82.0), (-31.0, 82.0)], 4.0)
    poly(sk, [(x, -35.0, z) for x, z in outer])
    ext(sk, 4.0, sg, FO.JoinFeatureOperation, 'Stage 11 join: carry handle arch plate (y -35..-31, x +-31, z 34..82)')
    pl2, sg2 = plane(bcomp.xZConstructionPlane, -35.1, 'Stage 11 plane: handle opening (y -35.1)', 1)
    sk = bcomp.sketches.add(pl2); sk.name = 'Stage 11 sk: handle opening'
    poly(sk, [(x, -35.1, z) for x, z in chamf([(-22.0, 49.0), (22.0, 49.0), (22.0, 72.0), (-22.0, 72.0)], 3.0)])
    ext(sk, 4.2, sg2, FO.CutFeatureOperation, 'Stage 11 cut: hand + USB-C opening (x +-22, z 49..72)')
    # grip: chamfered 8 x 10 bar on top (y -39..-31, z 72..82) along x +-22
    pl3, sg3 = plane(bcomp.yZConstructionPlane, XC - 22.0 - dx, 'Stage 11 plane: grip start (xr -22)', 0)
    sk = bcomp.sketches.add(pl3); sk.name = 'Stage 11 sk: grip section'
    grip = chamf([(-39.0, 72.0), (-31.0, 72.0), (-31.0, 82.0), (-39.0, 82.0)], 2.5)
    poly(sk, [(-22.0, y, z) for y, z in grip])
    ext(sk, 44.0, sg3, FO.JoinFeatureOperation, 'Stage 11 join: chamfered grip bar 8 x 10 (y -39..-31, z 72..82)')
    b = bcomp.bRepBodies.item(0)
    print('bridge+handle bodies %d, volume %.2f -> %.2f cm3' % (bcomp.bRepBodies.count, v0, b.volume))
    bcomp.name = 'Stage 11 Upper bridge + carry handle (tray copy, PETG)'
    # 4 x M3x10 button from outside into the bridge pad pilots
    import os
    occs = po.component.occurrences
    before = set(o.name for o in occs)
    opts = app.importManager.createSTEPImportOptions(os.path.join(STEP_DIR, 'Screw_ISO7380_M3x10_button.step'))
    try:
        app.importManager.importToTarget(opts, po.component)
    except RuntimeError as e:
        if 'results' not in str(e):
            raise
    io = [o for o in occs if o.name not in before][0]
    io.component.name = 'Screw ISO 7380 M3x10 button (STEP; Stage 11: upper bridge to side frames)'
    for sgx in (-1, 1):
        for y in (-33.0, -25.1):
            occs.addExistingComponent(io.component, frame(sgx * 37.8, y, 44.5, (sgx, 0, 0)))
    io.deleteMe()
    print('timeline', des.timeline.count)


def step_k4():
    """Handle plate 0.5 mm further back (clear of the rear board tabs), rear bridge pilots re-drilled through the plate."""
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT11)
    bo = next(o for o in po.component.occurrences if 'Upper bridge' in o.component.name)
    bcomp = bo.component
    nb = bcomp.bRepBodies.item(0).boundingBox
    pbb = bo.createForAssemblyContext(po).bRepBodies.item(0).boundingBox
    dx = (pbb.minPoint.x - nb.minPoint.x) * 10
    for old, new_y, new_name in (('Stage 11 plane: handle plate back (y -35)', -35.5, 'Stage 11 plane: handle plate back (y -35.5)'),
                                 ('Stage 11 plane: handle opening (y -35.1)', -35.6, 'Stage 11 plane: handle opening (y -35.6)')):
        pl = bcomp.constructionPlanes.itemByName(old)
        n = bcomp.xZConstructionPlane.geometry.normal
        sg = 1.0 if n.y > 0 else -1.0
        pl.definition.offset.value = new_y / 10.0 * sg
        pl.name = new_name
    yn = bcomp.xZConstructionPlane.geometry.normal.y
    for side in (-1, 1):
        n = bcomp.yZConstructionPlane.geometry.normal
        sg = 1.0 if n.x > 0 else -1.0
        xs = side * 27.5
        pi = bcomp.constructionPlanes.createInput()
        pi.setByOffset(bcomp.yZConstructionPlane, VI((XC + xs - dx) / 10.0 * sg))
        pl = bcomp.constructionPlanes.add(pi); pl.isLightBulbOn = False
        pl.name = 'Stage 11 plane: rear pilot re-drill (xr %+.1f)' % xs
        sk = bcomp.sketches.add(pl); sk.name = 'Stage 11 sk: rear bridge pilot re-drill (%s)' % ('L' if side < 0 else 'R')
        c = adsk.core.Point3D.create((XC + xs - dx) / 10.0, -3.3, 4.45)
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(c), 0.125)
        ei = bcomp.features.extrudeFeatures.createInput(sk.profiles.item(0), FO.CutFeatureOperation)
        ei.setDistanceExtent(False, VI(0.66 * side * sg))
        ei.participantBodies = [bcomp.bRepBodies.item(0)]
        f = bcomp.features.extrudeFeatures.add(ei)
        f.name = 'Stage 11 cut: rear bridge pilot d2.5 re-drilled through the handle plate (%s)' % ('L' if side < 0 else 'R')
    b = bcomp.bRepBodies.item(0)
    print('bridge+handle bodies %d vol %.2f cm3' % (bcomp.bRepBodies.count, b.volume))
