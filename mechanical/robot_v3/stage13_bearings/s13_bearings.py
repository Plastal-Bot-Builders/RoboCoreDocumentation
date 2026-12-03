"""Stage 13 (Fred, 2026-11-01): bearings in the gripper jaws, bearing provision at every other lift pivot.

One bearing size: 683ZZ (3 x 7 x 3), pocket d7.1 (PETG press fit).
* Lift pivots P2, H1, H2, both sides (M3 button screw head outside, nyloc inside, unchanged): pocket d7.1 x 3.0 in the
  moving plate from its outer face (x +-32 -> +-29), web opened to d5.6; a d5.0 boss on the fixed plate (upright for P2,
  head side plate for H1/H2) reaches x +-29.0 through the web, so the screw clamps only the inner ring
  (button head d5.7 < outer-ring shoulder ~6.0; boss d5.0 > inner-ring shoulder ~4.2).
* Jaw L: 683ZZ pressed into both hub ends (z 56.8..59.8, 78.1..81.1), bore opened to d4.4; 0.25 mm d5.0 seats on the
  bottom plate and under the left pivot boss clamp the inner rings on the M3x40 axle (0.1 mm axial play).
* Jaw R: 683ZZ in the hub bottom on an M3x8 button stub from below (old d5 screwdriver hole filled, d3.3 + d6.2
  counterbore like the left); 0.25 mm seat. Servo + horn + centre screw go in before the jaw.
Build pose (lift 0, jaws 0) - the step_pose helpers park and restore Fred's pose.
Exec after ../stage10_lift/s10_build.py in the same namespace (P, Sk, frame, XC, P1, P2, H1, H2, JAW_X, JAW_Y, HD, FO, VI).
"""
import json
import math
import os
import traceback
import adsk.core
import adsk.fusion

HERE13 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage13_bearings/'
STEP13 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
R_POCKET, W_BRG, R_WEB, R_BOSS = 3.55, 3.0, 2.8, 2.5
X_OUT, X_IN = 32.0, 29.0                        # bearing outer / inner face (|x|)
JY = H1[0] + JAW_Y                              # jaw pivot y at the build pose (149)
Z_HUB0, Z_HUB1 = 56.8, 81.1                     # jaw hub bottom / top
Z_PLATE_TOP, Z_BOSS_BOT = 56.5, 81.4            # head bottom plate top, left pivot boss underside
SEAT = 0.25
BRG_NAME = 'Bearing 683ZZ 3x7x3 (STEP; Stage 13 pivots)'
STUB_NAME = 'Screw ISO 7380 M3x8 button (STEP; Stage 13: jaw R lower stub axle)'


def _ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    p10 = next(o for o in root.occurrences if o.component.name.startswith('Stage 10'))
    return app, des, root, p10


def _comp(p10, prefix):
    return next(o.component for o in p10.component.occurrences if o.component.name.startswith(prefix))


def _joints(root, p10):
    J = {j.name: j for j in root.asBuiltJoints}
    for j in p10.component.asBuiltJoints:
        J[j.name] = j
    return J['Stage 10 joint P1 (lift arms - tray, servo axis)'], J['Stage 10 joint jaw R (gear, servo driven)']


def step_pose_park():
    app, des, root, p10 = _ctx()
    p1, jr = _joints(root, p10)
    saved = {'p1': p1.jointMotion.rotationValue, 'jaw': jr.jointMotion.rotationValue}
    json.dump(saved, open(HERE13 + 'pose_saved.json', 'w'))
    p1.jointMotion.rotationValue = 0.0
    jr.jointMotion.rotationValue = 0.0
    return 'parked; saved pose %s (deg %.2f / %.2f)' % (saved, math.degrees(saved['p1']), math.degrees(saved['jaw']))


def step_pose_restore():
    app, des, root, p10 = _ctx()
    p1, jr = _joints(root, p10)
    s = json.load(open(HERE13 + 'pose_saved.json'))
    p1.jointMotion.rotationValue = s['p1']
    jr.jointMotion.rotationValue = s['jaw']
    return 'restored pose %.2f / %.2f deg' % (math.degrees(s['p1']), math.degrees(s['jaw']))


def _lift_pocket(comp, sg, pivots, tag):
    body = comp.bRepBodies.item(0)
    v0 = body.volume * 1000
    s = Sk(comp, 'x', sg * X_OUT, 'Stage 13 %s sk: 683ZZ pockets' % tag)
    for c in pivots:
        s.circle(c[0], c[1], R_POCKET)
    s.extrude(sg * X_IN, FO.CutFeatureOperation, body, 'Stage 13 %s cut: 683ZZ pockets d7.1 x 3.0 (outer face)' % tag)
    s = Sk(comp, 'x', sg * X_IN, 'Stage 13 %s sk: web holes' % tag)
    for c in pivots:
        s.circle(c[0], c[1], R_WEB)
    s.extrude(sg * (X_IN - 1.6), FO.CutFeatureOperation, comp.bRepBodies.item(0), 'Stage 13 %s cut: web d5.6 (boss passes to the inner ring)' % tag)
    return '%s: %.1f -> %.1f mm3' % (tag, v0, comp.bRepBodies.item(0).volume * 1000)


def _head_bosses(head):
    out = []
    for sg in (-1, 1):
        x_face = sg * 27.6
        body = head.bRepBodies.item(0)
        s = Sk(head, 'x', x_face, 'Stage 13 head sk: H1/H2 bearing bosses %s' % ('L' if sg < 0 else 'R'))
        s.circle(H1[0], H1[1], R_BOSS); s.circle(H2[0], H2[1], R_BOSS)
        s.extrude(sg * X_IN, FO.JoinFeatureOperation, body, 'Stage 13 head: H1/H2 bosses d5.0 to the inner rings (%s)' % ('L' if sg < 0 else 'R'))
        s = Sk(head, 'x', sg * (X_IN + 0.1), 'Stage 13 head sk: boss holes %s' % ('L' if sg < 0 else 'R'))
        s.circle(H1[0], H1[1], 1.65); s.circle(H2[0], H2[1], 1.65)
        s.extrude(sg * 26.0, FO.CutFeatureOperation, head.bRepBodies.item(0), 'Stage 13 head cut: d3.3 through the bosses (%s)' % ('L' if sg < 0 else 'R'))
        out.append('head bosses %s ok' % ('L' if sg < 0 else 'R'))
    return out


def _tray_bosses(root):
    tocc = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
    tcomp = tocc.component
    tb = tocc.bRepBodies.item(0)
    inv = tocc.transform2.copy(); inv.invert()

    def C(xr, y, z):
        p = P(xr, y, z); p.transformBy(inv); return p
    sgn = 1.0 if tcomp.yZConstructionPlane.geometry.normal.x > 0 else -1.0
    out = []
    for sg in (-1, 1):
        # upright outer face at P2: first planar x-face of the tray between |x| 26.5 and 28.5 covering P2
        face_x = None
        for f in tb.faces:
            g = f.geometry
            if not isinstance(g, adsk.core.Plane) or abs(abs(g.normal.x) - 1) > 1e-6:
                continue
            x = f.pointOnFace.x * 10 - XC
            if not (26.5 < sg * x < 28.5):
                continue
            pt = adsk.core.Point3D.create((XC + x) / 10, (P2[0] + 3.2) / 10, P2[1] / 10)
            if f.evaluator.getParameterAtPoint(pt)[0] and f.boundingBox.contains(pt):
                n = f.evaluator.getNormalAtPoint(f.pointOnFace)[1]
                if n.x * sg > 0.99:
                    face_x = x
        if face_x is None:
            raise RuntimeError('no upright outer face found at P2 side %d' % sg)
        v0 = tcomp.bRepBodies.item(0).volume * 1000
        for x_from, x_to, r, op, nm in ((face_x, sg * X_IN, R_BOSS, FO.JoinFeatureOperation, 'boss d5.0'),
                                        (sg * (X_IN + 0.1), face_x - sg * 0.2, 1.7, FO.CutFeatureOperation, 'boss hole d3.4')):
            pi = tcomp.constructionPlanes.createInput()
            pi.setByOffset(tcomp.yZConstructionPlane, VI(C(x_from, P2[0], P2[1]).x * sgn))
            pl = tcomp.constructionPlanes.add(pi); pl.isLightBulbOn = False
            pl.name = 'Stage 13 plane: P2 %s (x %.2f)' % (nm, x_from)
            sk = tcomp.sketches.add(pl); sk.name = 'Stage 13 sk: P2 %s %s' % (nm, 'L' if sg < 0 else 'R')
            sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(C(x_from, P2[0], P2[1])), r / 10.0)
            ei = tcomp.features.extrudeFeatures.createInput(sk.profiles.item(0), op)
            ei.setDistanceExtent(False, VI((C(x_to, P2[0], P2[1]).x - C(x_from, P2[0], P2[1]).x) * sgn))
            ei.participantBodies = [tcomp.bRepBodies.item(0)]
            f = tcomp.features.extrudeFeatures.add(ei)
            f.name = 'Stage 13 tray copy: P2 %s %s (683ZZ inner ring)' % (nm, 'L' if sg < 0 else 'R')
        out.append('tray P2 boss %s: upright face x %.2f, tray %.1f -> %.1f mm3' % ('L' if sg < 0 else 'R', face_x, v0, tcomp.bRepBodies.item(0).volume * 1000))
    return out


def _jaws_and_seats(p10):
    out = []
    head = _comp(p10, 'Stage 10 Gripper head')
    jl = _comp(p10, 'Stage 10 Jaw L')
    jr = _comp(p10, 'Stage 10 Jaw R')
    for comp, sg, ends in ((jl, -1, ('bottom', 'top')), (jr, 1, ('bottom',))):
        tag = 'jaw ' + ('L' if sg < 0 else 'R')
        v0 = comp.bRepBodies.item(0).volume * 1000
        for end in ends:
            z0, z1 = (Z_HUB0 - 0.1, Z_HUB0 + W_BRG) if end == 'bottom' else (Z_HUB1 + 0.1, Z_HUB1 - W_BRG)
            s = Sk(comp, 'z', z0, 'Stage 13 %s sk: 683ZZ pocket (%s)' % (tag, end))
            s.circle(sg * JAW_X, JY, R_POCKET)
            s.extrude(z1, FO.CutFeatureOperation, comp.bRepBodies.item(0), 'Stage 13 %s cut: 683ZZ pocket d7.1 x 3.0 (hub %s)' % (tag, end))
        if sg < 0:
            s = Sk(comp, 'z', Z_HUB0, 'Stage 13 jaw L sk: bore clearance')
            s.circle(sg * JAW_X, JY, 2.2)
            s.extrude(Z_HUB1, FO.CutFeatureOperation, comp.bRepBodies.item(0), 'Stage 13 jaw L cut: bore d4.4 (jaw rides on the bearings, not the axle)')
        out.append('%s: %.1f -> %.1f mm3' % (tag, v0, comp.bRepBodies.item(0).volume * 1000))
    hv0 = head.bRepBodies.item(0).volume * 1000
    # fill the old d5 driver hole under jaw R, then d3.3 + d6.2 counterbore like the left
    s = Sk(head, 'z', 53.0, 'Stage 13 head sk: fill jaw R driver hole')
    s.circle(JAW_X, JY, 2.6)
    s.extrude(Z_PLATE_TOP, FO.JoinFeatureOperation, head.bRepBodies.item(0), 'Stage 13 head: fill the d5 driver hole (jaw R now has a lower bearing)')
    # seats on the bottom plate (both jaws) and under the left pivot boss
    s = Sk(head, 'z', Z_PLATE_TOP, 'Stage 13 head sk: lower bearing seats')
    s.circle(-JAW_X, JY, R_BOSS); s.circle(JAW_X, JY, R_BOSS)
    s.extrude(Z_PLATE_TOP + SEAT, FO.JoinFeatureOperation, head.bRepBodies.item(0), 'Stage 13 head: 0.25 mm d5.0 seats for the lower inner rings')
    s = Sk(head, 'z', Z_BOSS_BOT, 'Stage 13 head sk: upper bearing seat (jaw L)')
    s.circle(-JAW_X, JY, R_BOSS)
    s.extrude(Z_BOSS_BOT - SEAT, FO.JoinFeatureOperation, head.bRepBodies.item(0), 'Stage 13 head: 0.25 mm d5.0 seat under the left pivot boss')
    s = Sk(head, 'z', 52.9, 'Stage 13 head sk: seat holes + jaw R stub hole')
    s.circle(-JAW_X, JY, 1.65); s.circle(JAW_X, JY, 1.65)
    s.extrude(Z_PLATE_TOP + SEAT + 0.1, FO.CutFeatureOperation, head.bRepBodies.item(0), 'Stage 13 head cut: d3.3 through the lower seats (jaw L axle, jaw R stub)')
    s = Sk(head, 'z', Z_BOSS_BOT - SEAT - 0.1, 'Stage 13 head sk: upper seat hole')
    s.circle(-JAW_X, JY, 1.65)
    s.extrude(Z_BOSS_BOT + 0.5, FO.CutFeatureOperation, head.bRepBodies.item(0), 'Stage 13 head cut: d3.3 through the upper seat')
    s = Sk(head, 'z', 52.9, 'Stage 13 head sk: jaw R stub counterbore')
    s.circle(JAW_X, JY, 3.1)
    s.extrude(54.8, FO.CutFeatureOperation, head.bRepBodies.item(0), 'Stage 13 head cut: counterbore d6.2 (M3x8 stub from below)')
    out.append('head seats/fill: %.1f -> %.1f mm3, bodies %d' % (hv0, head.bRepBodies.item(0).volume * 1000, head.bRepBodies.count))
    return out


def step_features():
    out = []
    try:
        app, des, root, p10 = _ctx()
        for prefix, sg in (('Stage 10 Lift link L', -1), ('Stage 10 Lift link R', 1)):
            out.append(_lift_pocket(_comp(p10, prefix), sg, (P2, H2), prefix[9:20]))
        for prefix, sg in (('Stage 10 Lift arm L', -1), ('Stage 10 Lift arm R', 1)):
            out.append(_lift_pocket(_comp(p10, prefix), sg, (H1,), prefix[9:19]))
        out += _head_bosses(_comp(p10, 'Stage 10 Gripper head'))
        out += _jaws_and_seats(p10)
        out += _tray_bosses(root)
        out.append('timeline %d' % des.timeline.count)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    txt = '\n'.join(out)
    open(HERE13 + 's13_features_log.txt', 'w').write(txt + '\n')
    return txt


def _import(app, parent, fname, name):
    occs = parent.occurrences
    have = next((o for o in occs if o.component.name == name), None)
    if have:
        return have.component
    before = set(o.name for o in occs)
    opts = app.importManager.createSTEPImportOptions(os.path.join(STEP13, fname))
    try:
        app.importManager.importToTarget(opts, parent)
    except RuntimeError as e:
        if 'results' not in str(e):
            raise
    new = [o for o in occs if o.name not in before][0]
    new.component.name = name
    return new.component


def step_import():
    out = []
    try:
        app, des, root, p10 = _ctx()
        _import(app, p10.component, 'Bearing_683ZZ_3x7x3.step', BRG_NAME)
        _import(app, p10.component, 'Screw_ISO7380_M3x8_button.step', STUB_NAME)
        out.append('imported; timeline %d' % des.timeline.count)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return '\n'.join(out)


def placements():
    out = []
    for sg in (-1, 1):
        s = 'L' if sg < 0 else 'R'
        for nm, c in (('P2', P2), ('H1', H1), ('H2', H2)):
            out.append(('brg %s %s' % (nm, s), BRG_NAME, frame(sg * X_IN, c[0], c[1], (sg, 0, 0))))
    out.append(('brg jaw L bottom', BRG_NAME, frame(-JAW_X, JY, Z_HUB0, (0, 0, 1))))
    out.append(('brg jaw L top', BRG_NAME, frame(-JAW_X, JY, Z_HUB1 - W_BRG, (0, 0, 1))))
    out.append(('brg jaw R bottom', BRG_NAME, frame(JAW_X, JY, Z_HUB0, (0, 0, 1))))
    out.append(('stub jaw R', STUB_NAME, frame(JAW_X, JY, 54.8, (0, 0, -1))))
    return out


def step_place():
    """The imported template becomes the first placement (deleting it could cascade the CopyPaste chain)."""
    out = []
    try:
        app, des, root, p10 = _ctx()
        occs = p10.component.occurrences
        comps = {o.component.name: o.component for o in occs}
        templates = {o.component.name: o for o in occs if o.component.name in (BRG_NAME, STUB_NAME)}
        made = []
        moved = []
        for lab, cname, m in placements():
            t = templates.pop(cname, None)
            if t is not None:
                p = t.createForAssemblyContext(p10)
                p.isLightBulbOn = True
                p.transform2 = m
                moved.append(p)
                made.append((lab, t.name))
                continue
            o = occs.addExistingComponent(comps[cname], m)
            o.isLightBulbOn = True
            made.append((lab, o.name))
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
        json.dump(made, open(HERE13 + 'placed.json', 'w'))
        out.append('placed %d: %s' % (len(made), made))
        out.append('timeline %d' % des.timeline.count)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return '\n'.join(out)


def step_verify():
    """Positions of the placed parts and their overlaps / gaps with every nearby body (Stage 10 + tray copy)."""
    out = []
    try:
        app, des, root, p10 = _ctx()
        tbm = adsk.fusion.TemporaryBRepManager.get()
        mm = app.measureManager
        tray = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
        others = [('TRAY', tray.bRepBodies.item(0))]

        def walk(o, tag):
            for b in o.bRepBodies:
                if b.isLightBulbOn:
                    others.append((tag, b))
            for c in o.childOccurrences:
                walk(c, tag)
        mine = []
        for o in p10.childOccurrences:
            if not o.isLightBulbOn:
                continue
            if o.component.name in (BRG_NAME, STUB_NAME):
                mine.append(o)
            else:
                walk(o, o.component.name.replace('Stage 10 ', '').split(' (')[0][:22])
        exp = {lab: m.translation for lab, cname, m in placements()}
        placed = dict((n, lab) for lab, n in json.load(open(HERE13 + 'placed.json')))
        for o in mine:
            lab = placed.get(o.name, '?')
            bb = o.boundingBox
            c = ((bb.minPoint.x + bb.maxPoint.x) * 5 - XC, (bb.minPoint.y + bb.maxPoint.y) * 5, (bb.minPoint.z + bb.maxPoint.z) * 5)
            hits = []
            for b in o.bRepBodies:
                for tag, ob in others:
                    q = ob.boundingBox
                    if max(q.minPoint.x - bb.maxPoint.x, bb.minPoint.x - q.maxPoint.x, q.minPoint.y - bb.maxPoint.y,
                           bb.minPoint.y - q.maxPoint.y, q.minPoint.z - bb.maxPoint.z, bb.minPoint.z - q.maxPoint.z) > 0.05:
                        continue
                    t = tbm.copy(b); tbm.booleanOperation(t, tbm.copy(ob), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    v = t.volume * 1000 if t else 0.0
                    d = mm.measureMinimumDistance(b, ob).value * 10
                    if v > 0.005 or d < 0.3:
                        hits.append('%s %s' % (tag, ('OVERLAP %.2f mm3' % v) if v > 0.005 else ('gap %.2f' % d)))
            out.append('%-17s c(%.2f, %.2f, %.2f) size %.2f x %.2f x %.2f | %s' % (lab, c[0], c[1], c[2],
                       (bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10,
                       '; '.join(sorted(set(hits)))))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    txt = '\n'.join(out)
    open(HERE13 + 's13_verify_log.txt', 'w').write(txt + '\n')
    return txt


def lift_angle(p10):
    lk = next(o for o in p10.childOccurrences if o.component.name.startswith('Stage 10 Lift link R'))
    for b in lk.bRepBodies:
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(g.radius * 10 - 1.65) < 0.2:
                y, z = g.origin.y * 10, g.origin.z * 10
                if abs(math.hypot(y - P2[0], z - P2[1]) - L) < 2:
                    return math.degrees(math.atan2(z - P2[1], y - P2[0]))
    # H2 hole was replaced by the 683ZZ pocket: use the pocket cylinder (r 3.55)
    for b in lk.bRepBodies:
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(g.radius * 10 - R_POCKET) < 0.05:
                y, z = g.origin.y * 10, g.origin.z * 10
                if abs(math.hypot(y - P2[0], z - P2[1]) - L) < 2:
                    return math.degrees(math.atan2(z - P2[1], y - P2[0]))
    raise RuntimeError('lift angle not found')


def posed(lab, m, th):
    """Build-pose placement -> current lift pose (arms about P1, links about P2, head parts translate)."""
    r = adsk.core.Matrix3D.create()
    if lab.startswith('brg H1') :
        r.setToRotation(math.radians(th), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, P1[0] / 10, P1[1] / 10))
    elif lab.startswith('brg H2') or lab.startswith('brg P2'):
        r.setToRotation(math.radians(th), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, P2[0] / 10, P2[1] / 10))
    else:
        t = math.radians(th)
        r.translation = adsk.core.Vector3D.create(0, L * (math.cos(t) - 1) / 10, L * math.sin(t) / 10)
    out = m.copy()
    out.transformBy(r)
    return out


def step_place_posed():
    out = []
    try:
        app, des, root, p10 = _ctx()
        th = lift_angle(p10)
        placed = dict((lab, n) for lab, n in json.load(open(HERE13 + 'placed.json')))
        byname = {o.name: o for o in p10.component.occurrences}
        for lab, cname, m in placements():
            mm_ = posed(lab, m, th)
            p = byname[placed[lab]].createForAssemblyContext(p10)
            p.transform2 = mm_
            o = mm_.translation
            out.append('%-17s -> origin (%.2f, %.2f, %.2f)' % (lab, o.x * 10 - XC, o.y * 10, o.z * 10))
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
        out.insert(0, 'lift angle %.2f deg' % th)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return '\n'.join(out)
