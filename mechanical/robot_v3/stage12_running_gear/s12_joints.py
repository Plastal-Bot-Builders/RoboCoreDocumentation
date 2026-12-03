"""Stage 12 joints (Fred, 2026-11-01): running gear + sensors on the tray copy become one robot.

* RG Stage 12 chassis: tray copy + the whole Stage 11 back (battery, cells, PCB, bridge, handle, screws) + every
  static Stage 12 part (motors, M3x25, inserts, caster bridge + saddle, M3x8/M3x10, line sensor + M2x8, HC-SR04);
* RG Stage 12 wheel left/right: wheel + tyre (stretch fit);
* as-built revolute joints wheel <-> motor about the shaft (x axis, y 0, z 28), like the original robot's;
* as-built ball joints caster ball <-> front bridge / rear saddle (ball centre in the socket).
Everything is wrapped so nothing raises (Fred may have unsaved changes open).
"""
import math
import traceback
import adsk.core
import adsk.fusion

XC = -225.6
OUT = []


def say(*a):
    OUT.append(' '.join(str(x) for x in a))


def ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    p11 = next(o for o in root.occurrences if o.component.name.startswith('Stage 11'))
    p12 = next(o for o in root.occurrences if o.component.name.startswith('Stage 12'))
    tray = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
    prox = [o.createForAssemblyContext(p12) for o in p12.component.occurrences]
    return app, des, root, p11, p12, tray, prox


def centre(o):
    bb = o.boundingBox
    return ((bb.minPoint.x + bb.maxPoint.x) * 5 - XC, (bb.minPoint.y + bb.maxPoint.y) * 5, (bb.minPoint.z + bb.maxPoint.z) * 5)


def classify(prox):
    g = {'wheelL': [], 'wheelR': [], 'ballF': None, 'ballR': None, 'static': []}
    for o in prox:
        cn = o.component.name
        x, y, z = centre(o)
        if cn.startswith('Wheel') or cn.startswith('Tyre'):
            g['wheelL' if x < 0 else 'wheelR'].append(o)
        elif cn.startswith('Ball steel'):
            g['ballF' if y > 0 else 'ballR'] = o
        else:
            g['static'].append(o)
    return g


def x_cyl(occ, yz=(0.0, 28.0), tol=0.3):
    best = None
    for b in occ.bRepBodies:
        for f in b.faces:
            gm = f.geometry
            if not isinstance(gm, adsk.core.Cylinder) or abs(abs(gm.axis.x) - 1) > 1e-3:
                continue
            if abs(gm.origin.y * 10 - yz[0]) > tol or abs(gm.origin.z * 10 - yz[1]) > tol:
                continue
            if best is None or gm.radius > best.geometry.radius:
                best = f
    return best


def sphere(occ):
    for b in occ.bRepBodies:
        for f in b.faces:
            if isinstance(f.geometry, adsk.core.Sphere):
                return f
    return None


def step_n1():
    try:
        app, des, root, p11, p12, tray, prox = ctx()
        g = classify(prox)
        have = {r.name for r in root.rigidGroups}
        # chassis rigid group
        name = 'RG Stage 12 chassis (tray copy, Stage 11 back, motors, casters, sensors, all their hardware)'
        if name not in have:
            oc = adsk.core.ObjectCollection.create()
            for o in [tray, p11] + g['static']:
                oc.add(o)
            try:
                rg = root.rigidGroups.add(oc, True)
                rg.name = name
                say('made', name, oc.count, 'members')
            except Exception as e:
                say('chassis group with the tray failed (%s); grounding the members instead' % e)
                for o in [p11] + g['static']:
                    o.isGrounded = True
        for side, k in (('left', 'wheelL'), ('right', 'wheelR')):
            nm = 'RG Stage 12 wheel %s (wheel + tyre)' % side
            if nm in have:
                continue
            oc = adsk.core.ObjectCollection.create()
            for o in g[k]:
                oc.add(o)
            rg = root.rigidGroups.add(oc, True)
            rg.name = nm
            say('made', nm, [o.name for o in g[k]])
        # joints
        jn = {j.name for j in root.asBuiltJoints} | {j.name for j in p12.component.asBuiltJoints}
        motors = {('left' if centre(o)[0] < 0 else 'right'): o for o in g['static'] if o.component.name.startswith('DG01D-E')}
        for side, k in (('left', 'wheelL'), ('right', 'wheelR')):
            nm = 'Stage 12 wheel revolute %s (about the motor shaft)' % side
            if nm in jn:
                continue
            wheel = next(o for o in g[k] if o.component.name.startswith('Wheel'))
            f = x_cyl(wheel)
            if f is None:
                say('no x cylinder on', wheel.name)
                continue
            geo = adsk.fusion.JointGeometry.createByNonPlanarFace(f, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint)
            ji = root.asBuiltJoints.createInput(motors[side], wheel, geo)
            ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
            j = root.asBuiltJoints.add(ji)
            j.name = nm
            say('joint', nm, 'face r %.2f' % (f.geometry.radius * 10))
        for k, holder, nm in (('ballF', 'Front caster bridge', 'Stage 12 caster ball front (ball joint in the bridge socket)'),
                              ('ballR', 'Rear caster saddle', 'Stage 12 caster ball rear (ball joint in the saddle socket)')):
            if nm in jn:
                continue
            ball = g[k]
            h = next(o for o in g['static'] if o.component.name.startswith(holder))
            f = sphere(ball)
            if f is None:
                say('no sphere on', ball.name)
                continue
            geo = adsk.fusion.JointGeometry.createByNonPlanarFace(f, adsk.fusion.JointKeyPointTypes.CenterKeyPoint)
            ji = root.asBuiltJoints.createInput(ball, h, geo)
            ji.setAsBallJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection, adsk.fusion.JointDirections.XAxisJointDirection)
            j = root.asBuiltJoints.add(ji)
            j.name = nm
            say('joint', nm, 'ball r %.2f' % (f.geometry.radius * 10))
    except Exception:
        say('FAILED', traceback.format_exc())
    return '\n'.join(OUT)


def step_n2():
    """Test drive: each wheel 90 deg (centre and extents must not move), then back to 0."""
    try:
        app, des, root, p11, p12, tray, prox = ctx()
        g = classify(prox)
        J = {j.name: j for j in root.asBuiltJoints}
        for j in p12.component.asBuiltJoints:
            J[j.name] = j
        for side, k in (('left', 'wheelL'), ('right', 'wheelR')):
            j = J.get('Stage 12 wheel revolute %s (about the motor shaft)' % side)
            if j is None:
                say('missing joint', side)
                continue
            gm = j.geometry
            ax = gm.thirdAxisVector if gm else None
            wheel = next(o for o in g[k] if o.component.name.startswith('Wheel'))
            tyre = next(o for o in g[k] if o.component.name.startswith('Tyre'))
            c0, t0 = centre(wheel), centre(tyre)
            j.jointMotion.rotationValue = math.radians(90)
            c1, t1 = centre(wheel), centre(tyre)
            j.jointMotion.rotationValue = 0.0
            c2 = centre(wheel)
            say('%s: wheel c %s -> %s -> %s | tyre c %s -> %s | joint z %s' % (
                side, tuple(round(v, 2) for v in c0), tuple(round(v, 2) for v in c1), tuple(round(v, 2) for v in c2),
                tuple(round(v, 2) for v in t0), tuple(round(v, 2) for v in t1),
                None if ax is None else tuple(round(v, 3) for v in ax.asArray())))
        for nm in ('Stage 12 caster ball front (ball joint in the bridge socket)', 'Stage 12 caster ball rear (ball joint in the saddle socket)'):
            j = J.get(nm)
            say(nm, 'present' if j else 'MISSING', '' if j is None else j.timelineObject.healthState)
        say('rigid groups:', [(r.name[:40], r.occurrences.count) for r in root.rigidGroups if 'Stage 12' in r.name])
    except Exception:
        say('FAILED', traceback.format_exc())
    return '\n'.join(OUT)
