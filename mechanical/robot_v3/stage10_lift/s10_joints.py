"""Stage 10 joints (Fred, 2026-11-01): make the lift and the jaws draggable in Fusion.

* tray copy grounded; rigid groups bind every bought part to the printed part it moves with
  (both lift arms move as one body, both follower links as one body - they always share the lift angle);
* as-built revolute joints: P1 (arms - tray), P2 (links - tray), H1 (arms - head), H2 (links - head): one four-bar
  loop; jaw R - head and jaw L - head;
* limits: lift -50..+40 deg (from the level build pose), jaw R -25..+18 deg;
* motion link jaw R <-> jaw L, 1:1 reversed (the m1.25 z16 gear pair).
Exec after s10_build.py in the same namespace.
"""
import math
import adsk.core
import adsk.fusion


def _ctx():
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT_NAME)
    prox = [o.createForAssemblyContext(po) for o in po.component.occurrences]
    return app, des, root, po, prox


def _c(o):
    bb = o.boundingBox
    return ((bb.minPoint.x + bb.maxPoint.x) * 5 - XC, (bb.minPoint.y + bb.maxPoint.y) * 5,
            (bb.minPoint.z + bb.maxPoint.z) * 5, bb.maxPoint.x * 10 - XC)


def groups(prox):
    g = {'chassis': [], 'arms': [], 'links': [], 'head': [], 'jawR': [], 'jawL': []}
    for o in prox:
        cn = o.component.name
        xc, yc, zc, xmax = _c(o)
        if cn.startswith('Stage 10 Lift arm') or 'Dowel' in cn or 'M2x10' in cn or cn.startswith('Washer'):
            k = 'arms'
        elif cn.startswith('Stage 10 Lift link'):
            k = 'links'
        elif cn.startswith('Stage 10 Jaw R') or cn.startswith('Stage 10 Jaw pad R'):
            k = 'jawR'
        elif cn.startswith('Stage 10 Jaw L') or cn.startswith('Stage 10 Jaw pad L'):
            k = 'jawL'
        elif cn.startswith('Shoulder horn') or 'horn centre' in cn:
            k = 'jawR' if yc > 100 else 'chassis'
        elif 'horn screws' in cn and yc > 100:
            k = 'jawR' if zc < 88 else 'head'
        elif yc > 100:
            k = 'head'
        else:
            k = 'chassis'
        g[k].append(o)
    return g


def cyl_face(occ, radius_mm, axis, centre_yz=None, centre_xy=None, tol=0.05):
    for b in occ.bRepBodies:
        for f in b.faces:
            gm = f.geometry
            if not gm.objectType.endswith('Cylinder') or abs(gm.radius * 10 - radius_mm) > tol:
                continue
            a = (gm.axis.x, gm.axis.y, gm.axis.z)
            if abs(abs(a['xyz'.index(axis)]) - 1) > 1e-3:
                continue
            o = gm.origin
            if centre_yz and (abs(o.y * 10 - centre_yz[0]) > 0.1 or abs(o.z * 10 - centre_yz[1]) > 0.1):
                continue
            if centre_xy and (abs(o.x * 10 - XC - centre_xy[0]) > 0.1 or abs(o.y * 10 - centre_xy[1]) > 0.1):
                continue
            return f
    raise RuntimeError('no %.2f mm %s-cylinder found on %s' % (radius_mm, axis, occ.name))


def step_j1():
    app, des, root, po, prox = _ctx()
    tray = tray_occ(root)
    tray.isGrounded = True
    g = groups(prox)
    g['chassis'].insert(0, tray)
    made = []
    for k, label in (('chassis', 'tray copy, lift servo, left bearing, tab + P2 screws'), ('arms', 'lift arms L+R, dowel, M2x10, washer'),
                     ('links', 'follower links L+R'), ('head', 'gripper head, gripper servo, H1/H2 + axle hardware'),
                     ('jawR', 'jaw R, pad, gripper horn + screws'), ('jawL', 'jaw L, pad')):
        oc = adsk.core.ObjectCollection.create()
        for o in g[k]:
            oc.add(o)
        if oc.count < 2:
            print('group %s has %d member(s) - no rigid group needed' % (k, oc.count))
            continue
        rg = root.rigidGroups.add(oc, True)
        rg.name = 'RG Stage 10 %s (%s)' % (k, label)
        made.append((rg.name, oc.count))
    print('grounded', tray.name, '| rigid groups:', made)


def step_j2():
    app, des, root, po, prox = _ctx()
    tray = tray_occ(root)
    g = groups(prox)
    armL = next(o for o in g['arms'] if o.component.name.startswith('Stage 10 Lift arm L'))
    linkL = next(o for o in g['links'] if o.component.name.startswith('Stage 10 Lift link L'))
    head = next(o for o in g['head'] if o.component.name.startswith('Stage 10 Gripper head'))
    jawR = next(o for o in g['jawR'] if o.component.name.startswith('Stage 10 Jaw R'))
    jawL = next(o for o in g['jawL'] if o.component.name.startswith('Stage 10 Jaw L'))
    jy = H1[0] + JAW_Y
    spec = [('Stage 10 joint P1 (lift arms - tray, servo axis)', armL, tray, cyl_face(armL, 2.45, 'x', P1)),
            ('Stage 10 joint P2 (follower links - tray)', linkL, tray, cyl_face(linkL, 1.65, 'x', P2)),
            ('Stage 10 joint H1 (lift arms - gripper head)', armL, head, cyl_face(armL, 1.65, 'x', H1)),
            ('Stage 10 joint H2 (follower links - gripper head)', linkL, head, cyl_face(linkL, 1.65, 'x', H2)),
            ('Stage 10 joint jaw R (gear, servo driven)', jawR, head, cyl_face(jawR, 2.3, 'z', centre_xy=(JAW_X, jy))),
            ('Stage 10 joint jaw L (gear, M3 axle)', jawL, head, cyl_face(jawL, 1.65, 'z', centre_xy=(-JAW_X, jy)))]
    out = []
    for name, o1, o2, face in spec:
        geo = adsk.fusion.JointGeometry.createByNonPlanarFace(face, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint)
        ji = root.asBuiltJoints.createInput(o1, o2, geo)
        ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
        j = root.asBuiltJoints.add(ji)
        j.name = name
        out.append(name)
    print('joints:', out)


def head_h1():
    app, des, root, po, prox = _ctx()
    head = next(o for o in prox if o.component.name.startswith('Stage 10 Gripper head'))
    bb = head.boundingBox
    return (bb.minPoint.y * 10 + 6.0, bb.minPoint.z * 10 + 24.0)       # head bbox starts at H1 - (6, 24)


def jaw_tip_x(name):
    app, des, root, po, prox = _ctx()
    o = next(x for x in prox if x.component.name.startswith(name))
    bb = o.boundingBox
    return (bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC)


def step_j3():
    """Limits (sign found by a test drive), jaw motion link, then back to the build pose."""
    app, des, root, po, prox = _ctx()
    J = {j.name: j for j in root.asBuiltJoints if j.name.startswith('Stage 10 joint')}
    for j in po.component.asBuiltJoints:                       # joints between parts inside the Stage 10 assembly live there
        if j.name.startswith('Stage 10 joint'):
            J[j.name] = j
    p1 = J['Stage 10 joint P1 (lift arms - tray, servo axis)']
    y0, z0 = head_h1()
    p1.jointMotion.rotationValue = math.radians(20)
    y1, z1 = head_h1()
    up = 1.0 if z1 > z0 else -1.0
    p1.jointMotion.rotationValue = 0.0
    lim = p1.jointMotion.rotationLimits
    lo, hi = sorted((math.radians(-50) * up, math.radians(40) * up))
    lim.isMinimumValueEnabled = True; lim.minimumValue = lo
    lim.isMaximumValueEnabled = True; lim.maximumValue = hi
    print('P1 test +20 deg: head H1 z %.1f -> %.1f (%s), limits %.0f..%.0f deg' % (z0, z1, 'up' if up > 0 else 'down',
          math.degrees(lo), math.degrees(hi)))
    jr = J['Stage 10 joint jaw R (gear, servo driven)']
    jl = J['Stage 10 joint jaw L (gear, M3 axle)']
    xr0 = jaw_tip_x('Stage 10 Jaw R')
    jr.jointMotion.rotationValue = math.radians(10)
    xr1 = jaw_tip_x('Stage 10 Jaw R')
    close = 1.0 if xr1[1] < xr0[1] else -1.0                         # closing pulls jaw R's outer blade face towards -x (gear side stays put)
    jr.jointMotion.rotationValue = 0.0
    lim = jr.jointMotion.rotationLimits
    lo, hi = sorted((math.radians(-25) * close, math.radians(18) * close))
    lim.isMinimumValueEnabled = True; lim.minimumValue = lo
    lim.isMaximumValueEnabled = True; lim.maximumValue = hi
    print('jaw R test +10 deg: outer x %.2f -> %.2f (%s), limits %.0f..%.0f deg' % (xr0[1], xr1[1], 'closing' if close > 0 else 'opening',
          math.degrees(lo), math.degrees(hi)))
    mlc = po.component.motionLinks                             # both jaw joints are in the Stage 10 assembly
    mi = mlc.createInput(jr, jl)
    mi.valueOne = adsk.core.ValueInput.createByString('360 deg')
    mi.valueTwo = adsk.core.ValueInput.createByString('360 deg')
    mi.isReversed = True
    ml = mlc.add(mi)
    ml.name = 'Stage 10 jaw gears 1:1 (m1.25 z16 pair)'
    jl0 = jaw_tip_x('Stage 10 Jaw L')
    jr.jointMotion.rotationValue = math.radians(12) * close
    jl1 = jaw_tip_x('Stage 10 Jaw L')
    print('motion link test (jaw R closes 12 deg): jaw L x %.2f..%.2f -> %.2f..%.2f (%s)' % (
        jl0[0], jl0[1], jl1[0], jl1[1], 'closes too' if jl1[0] > jl0[0] else 'WRONG WAY'))
    if jl1[0] <= jl0[0]:
        ml.isReversed = not ml.isReversed
        jr.jointMotion.rotationValue = 0.0
        jr.jointMotion.rotationValue = math.radians(12) * close
        jl2 = jaw_tip_x('Stage 10 Jaw L')
        print('  flipped: jaw L outer x %.2f -> %.2f' % (jl0[0], jl2[0]))
    jr.jointMotion.rotationValue = 0.0
    p1.jointMotion.rotationValue = math.radians(-50) * up
    yf, zf = head_h1()
    p1.jointMotion.rotationValue = math.radians(40) * up
    yc, zc = head_h1()
    p1.jointMotion.rotationValue = 0.0
    print('lift drive: H1 at -50 (y %.1f z %.1f; expect 106.4 26.4), +40 (y %.1f z %.1f; expect 114.6 119.4)' % (yf, zf, yc, zc))
