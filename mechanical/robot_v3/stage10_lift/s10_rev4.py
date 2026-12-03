"""Stage 10 rev 4 (Fred, 2026-11-01): no horn on the lift joint, servo cradle merged into the tray copy.

Fred kept the lift servo against the right upright (his +9 mm move, case face x 22.17, spline x 22.17..26.17 inside the
upright). Direct drive: Lift arm R gets a d9 boss that runs in a d9.4 hole through the right upright (plain bearing,
takes the side load) and presses straight onto the servo spline (d4.6 press socket, the metal spline cuts its own
teeth) - one M2x10 + DIN 9021 washer from outside into the spline. Removed: lift horn, drive hub, right MR85ZZ, the
2 horn screws, horn centre screw, hub retaining screw, the 2 cradle M3x10 screws and their tray pilots.
Cradle: M3 holes removed, feet added so it overlaps the platform top and the sonar-housing top, relief for the right
P2 screw tip, then Combined into the tray copy body (step_g2).
Exec after s10_build.py, s10_rev2.py, s10_rev3.py in the same namespace.
"""
import math
import os
import adsk.core
import adsk.fusion

BORE_D = 9.4          # right upright P1 hole (plain bearing for the arm R boss)
BOSS_D = 9.0
BOSS_X0 = 22.5        # boss inner end, 0.33 from the servo case face (22.17)
SOCKET_D = 4.6        # press socket on the MG90S spline (d4.9)
SOCKET_X1 = 26.4


def del_feature(comp, feat_name, sketch_name=None):
    gone = []
    f = comp.features.extrudeFeatures.itemByName(feat_name)
    if f:
        f.deleteMe(); gone.append(feat_name)
    if sketch_name:
        sk = comp.sketches.itemByName(sketch_name)
        if sk:
            sk.deleteMe(); gone.append(sketch_name)
        pl = comp.constructionPlanes.itemByName(sketch_name + ' (plane)')
        if pl:
            pl.deleteMe(); gone.append(sketch_name + ' (plane)')
    return gone


def restore_keepers(app, des, parent, keep):
    have = set(o.name for o in parent.occurrences)
    lost = [k for k in keep if k[0] not in have]
    by_name = {}
    for fname, cname in NEW_STEP.items():
        by_name[cname] = fname
    for name, cname, arr, vis in lost:
        comp = next((c for c in des.allComponents if c.name == cname), None)
        if comp is None:
            fname = by_name.get(cname)
            if fname is None:
                raise RuntimeError('cannot restore %s (component %s gone, no STEP)' % (name, cname))
            before = set(o.name for o in parent.occurrences)
            opts = app.importManager.createSTEPImportOptions(os.path.join(STEP_DIR, fname + '.step'))
            try:
                app.importManager.importToTarget(opts, parent)
            except RuntimeError as e:
                if 'results' not in str(e):
                    raise
            io = [o for o in parent.occurrences if o.name not in before][0]
            io.component.name = cname
            comp = io.component
            io.deleteMe()
        m = adsk.core.Matrix3D.create(); m.setWithArray(arr)
        no = parent.occurrences.addExistingComponent(comp, m)
        no.isLightBulbOn = vis
    print('restored %d keepers: %s' % (len(lost), [k[0] for k in lost]))


def step_g1():
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT_NAME)
    parent = po.component
    occs = parent.occurrences
    # 1) hardware that goes. Fusion pastes each copy from the previous instance, so deleting one can take its
    #    later copies with it: record every keeper first and re-create any that disappear.
    keep = []
    gone = []
    for o in list(occs):
        cn = o.component.name
        bb = o.boundingBox
        xmax = bb.maxPoint.x * 10 - XC
        xc = (bb.minPoint.x + bb.maxPoint.x) * 5 - XC
        yc = (bb.minPoint.y + bb.maxPoint.y) * 5
        kill = False
        if cn.startswith('Bearing MR85ZZ') and xc > 0 and yc < 100:
            kill = True                                           # right bearing
        elif cn.startswith('Stage 10 Lift drive hub'):
            kill = True
        elif cn.startswith('Shoulder horn') and yc < 100:
            kill = True                                           # lift horn
        elif 'horn screws' in cn and yc < 100 and xmax > 20.0:
            kill = True                                           # 2 horn screws + hub retaining screw (tab screws end at x 18)
        elif 'M2x4' in cn and yc < 100:
            kill = True                                           # lift horn centre screw
        elif cn.startswith('Screw ISO 7380 M3x10'):
            kill = True                                           # cradle screws
        if kill:
            gone.append(o)
        else:
            keep.append((o.name, o.component.name, list(o.transform2.asArray()), o.isLightBulbOn))
    names = [o.name for o in gone]
    for o in gone:
        if o.isValid:
            o.deleteMe()
    print('removed occurrences:', names)
    restore_keepers(app, des, parent, keep)
    # 2) tray copy: drop the cradle pilots, open the right P1 hole to d9.4
    tocc = tray_occ(root)
    tcomp = tocc.component
    print('tray: deleted', del_feature(tcomp, 'Stage 10a cut: lift cradle pilot holes d2.5 x 8 (M3x10 thread-forming)',
                                       'Stage 10a sk: lift cradle pilots d2.5'))
    pl0 = tcomp.constructionPlanes.itemByName('Stage 10a plane: platform top z 64.73')
    if pl0:
        pl0.deleteMe()
    body = tcomp.bRepBodies.item(0)
    v0 = body.volume * 1000
    inv = tocc.transform2.copy(); inv.invert()

    def C(xr, y, z):
        p = P(xr, y, z); p.transformBy(inv); return p
    sgn = 1.0 if tcomp.yZConstructionPlane.geometry.normal.x > 0 else -1.0
    xc0 = C(23.3, P1[0], P1[1]).x                                # comp-space x of the plane (cm)
    pi = tcomp.constructionPlanes.createInput()
    pi.setByOffset(tcomp.yZConstructionPlane, VI(xc0 * sgn))
    pl = tcomp.constructionPlanes.add(pi)
    pl.name = 'Stage 10 rev4 plane: right upright inner side (xr 23.3)'; pl.isLightBulbOn = False
    sk = tcomp.sketches.add(pl)
    sk.name = 'Stage 10 rev4 sk: right P1 hole d9.4'
    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(C(23.3, P1[0], P1[1])), BORE_D / 20.0)
    far = C(27.7, P1[0], P1[1]).x
    ei = tcomp.features.extrudeFeatures.createInput(sk.profiles.item(0), FO.CutFeatureOperation)
    ei.setDistanceExtent(False, VI((far - xc0) * sgn))
    ei.participantBodies = [body]
    f = tcomp.features.extrudeFeatures.add(ei)
    f.name = 'Stage 10 rev4 cut: right P1 hole d9.4 through (arm R boss runs here, bearing pocket gone)'
    body = tcomp.bRepBodies.item(0)
    pb = tocc.bRepBodies.item(0)
    print('tray volume %.1f -> %.1f mm3 (-%.1f); probe r4.4 %s, r5.0 %s' % (
        v0, body.volume * 1000, v0 - body.volume * 1000,
        pb.pointContainment(P(25.5, P1[0] + 4.4, P1[1])), pb.pointContainment(P(25.5, P1[0] + 5.0, P1[1]))))
    # 3) cradle: no M3 holes, feet into the platform / housing top, relief for the right P2 screw tip
    cocc = next(o for o in occs if o.component.name.startswith('Stage 10 Lift servo cradle'))
    cr = cocc.component
    dxo = cocc.transform2.translation.x * 10                     # Fred's +9 mm move (occurrence offset, mm)
    print('cradle occurrence offset %.2f mm' % dxo)
    print('cradle: deleted', del_feature(cr, 'Stage 10 cradle cut: M3 clearance d3.4', 'Stage 10 cradle sk: M3 holes'),
          del_feature(cr, 'Stage 10 cradle cut: counterbores d6.4 for M3x10 button', 'Stage 10 cradle sk: M3 counterbores'))
    s = Sk(cr, 'z', 64.6, 'Stage 10 rev4 cradle sk: base foot')
    s.poly(chamf([(-18.0, 47.6), (9.75, 47.6), (9.75, 56.3), (-18.0, 56.3)], 1.0))
    s.extrude(64.8, FO.JoinFeatureOperation, body0(cr), 'Stage 10 rev4 cradle: base foot into the platform top (merge overlap)')
    s = Sk(cr, 'z', 51.9, 'Stage 10 rev4 cradle sk: post foot')
    s.poly([(5.75, 70.4), (9.75, 70.4), (9.75, 76.3), (5.75, 76.3)])
    s.extrude(52.1, FO.JoinFeatureOperation, body0(cr), 'Stage 10 rev4 cradle: front post foot into the housing top')
    print('cradle volume %.3f cm3, bodies %d' % (body0(cr).volume, cr.bRepBodies.count))
    # 4) arm R: boss through the upright onto the spline
    ar = next(o.component for o in occs if o.component.name.startswith('Stage 10 Lift arm R'))
    s = Sk(ar, 'x', BOSS_X0, 'Stage 10 rev4 arm R sk: spline boss')
    s.circle(*P1, BOSS_D / 2)
    s.extrude(32.0, FO.JoinFeatureOperation, body0(ar), 'Stage 10 rev4 arm R: boss d9 (runs in the upright, fills the D-hole)')
    s = Sk(ar, 'x', BOSS_X0 - 0.1, 'Stage 10 rev4 arm R sk: spline socket')
    s.circle(*P1, SOCKET_D / 2)
    s.extrude(SOCKET_X1, FO.CutFeatureOperation, body0(ar), 'Stage 10 rev4 arm R cut: spline press socket d4.6 x 3.9')
    s = Sk(ar, 'x', SOCKET_X1 - 0.1, 'Stage 10 rev4 arm R sk: screw hole')
    s.circle(*P1, 1.1)
    s.extrude(32.1, FO.CutFeatureOperation, body0(ar), 'Stage 10 rev4 arm R cut: M2 clearance d2.2 (screw into the spline)')
    print('arm R volume %.3f cm3, bodies %d' % (body0(ar).volume, ar.bRepBodies.count))
    # 5) M2x10 into the spline (washer stays at x 32..32.8)
    before = set(o.name for o in occs)
    opts = app.importManager.createSTEPImportOptions(os.path.join(STEP_DIR, 'Screw_ISO7045_M2x10_pan.step'))
    try:
        app.importManager.importToTarget(opts, parent)
    except RuntimeError as e:
        if 'results' not in str(e):
            raise
    io = [o for o in occs if o.name not in before][0]
    io.component.name = 'Screw ISO 7045 M2x10 pan (STEP; Stage 10: arm R onto the servo spline)'
    occs.addExistingComponent(io.component, frame(32.8, P1[0], P1[1], (1, 0, 0)))
    io.deleteMe()
    print('timeline', des.timeline.count)


def step_g2():
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT_NAME)
    tocc = tray_occ(root)
    tcomp = tocc.component
    cocc = next(o for o in po.component.occurrences if o.component.name.startswith('Stage 10 Lift servo cradle'))
    tgt = tocc.bRepBodies.item(0)
    tool = cocc.createForAssemblyContext(po).bRepBodies.item(0)
    v0 = tgt.volume * 1000; vt = tool.volume * 1000
    tools = adsk.core.ObjectCollection.create(); tools.add(tool)
    ci = tcomp.features.combineFeatures.createInput(tgt, tools)
    ci.operation = FO.JoinFeatureOperation
    ci.isKeepToolBodies = False
    cf = tcomp.features.combineFeatures.add(ci)
    cf.name = 'Stage 10 rev4 combine: lift servo cradle merged into the tray copy'
    cocc.component.name = 'Stage 10 Lift servo cradle (merged into the tray copy - empty)'
    body = tcomp.bRepBodies.item(0)
    inv = tocc.transform2.copy(); inv.invert()

    def C(xr, y, z):
        p = P(xr, y, z); p.transformBy(inv); return p
    sgn = 1.0 if tcomp.yZConstructionPlane.geometry.normal.x > 0 else -1.0
    x0 = C(17.4, P2[0], P2[1]).x; x1 = C(18.9, P2[0], P2[1]).x
    pi = tcomp.constructionPlanes.createInput()
    pi.setByOffset(tcomp.yZConstructionPlane, VI(x0 * sgn))
    pl = tcomp.constructionPlanes.add(pi)
    pl.name = 'Stage 10 rev4 plane: P2 relief (xr 17.4)'; pl.isLightBulbOn = False
    sk = tcomp.sketches.add(pl)
    sk.name = 'Stage 10 rev4 sk: P2 screw relief'
    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(C(17.4, P2[0], P2[1])), 0.35)
    ei = tcomp.features.extrudeFeatures.createInput(sk.profiles.item(0), FO.CutFeatureOperation)
    ei.setDistanceExtent(False, VI((x1 - x0) * sgn))
    ei.participantBodies = [body]
    f = tcomp.features.extrudeFeatures.add(ei)
    f.name = 'Stage 10 rev4 cut: relief in the merged cradle gusset for the right P2 screw tip'
    b = tocc.bRepBodies
    print('tray bodies %d, volume %.1f -> %.1f mm3 (cradle %.1f, overlap %.1f)' % (b.count, v0, b.item(0).volume * 1000, vt,
          v0 + vt - b.item(0).volume * 1000))
    print('timeline', des.timeline.count)
