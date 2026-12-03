"""Stage 10 display poses: move the Stage 10 occurrences (proxies) to lift angle theta and jaw angle delta,
remembering the theta = 0 build transforms in s10_pose_saved.json so restore() puts everything back exactly."""
import json
import math
import os
import adsk.core
import adsk.fusion

XC = -225.6; P1 = (64.0, 77.0); P2 = (64.9, 59.0); L = 66.0; JAW_X = 10.0; JAW_Y = 19.0
PARENT_NAME = 'Stage 10 Lift + gripper (tray copy)'
SAVED = os.path.join(os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else
                     '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage10_lift',
                     's10_pose_saved.json')


def proxies():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    po = [o for o in des.rootComponent.occurrences if o.component.name == PARENT_NAME][0]
    return des, po, [o.createForAssemblyContext(po) for o in po.component.occurrences]


def group(o):
    cn = o.component.name
    bb = o.boundingBox
    xc = (bb.minPoint.x + bb.maxPoint.x) * 5 - XC
    yc = (bb.minPoint.y + bb.maxPoint.y) * 5
    zc = (bb.minPoint.z + bb.maxPoint.z) * 5
    if cn.startswith('Stage 10 Lift arm') or 'drive hub' in cn or 'Dowel' in cn or 'sleeve' in cn or 'M2x20' in cn or cn.startswith('Washer'):
        return 'YOKE'
    if cn.startswith('Stage 10 Lift link'):
        return 'LINK'
    if cn.startswith('Stage 10 Jaw R') or cn.startswith('Stage 10 Jaw pad R'):
        return 'JAW_R'
    if cn.startswith('Stage 10 Jaw L') or cn.startswith('Stage 10 Jaw pad L'):
        return 'JAW_L'
    if cn.startswith('Shoulder horn'):
        return 'YOKE' if yc < 100 else 'JAW_R'
    if 'horn screws' in cn:
        if yc < 100:
            return 'YOKE' if bb.maxPoint.x * 10 - XC > 20 else 'FIXED'
        return 'JAW_R' if zc < 88 else 'HEAD'
    if 'horn centre' in cn:
        return 'YOKE' if yc < 100 else 'JAW_R'
    if cn.startswith('Stage 10 Lift servo cradle') or 'Bearing' in cn or 'cradle' in cn:
        return 'FIXED'
    if 'MG90S' in o.name:
        return 'FIXED' if yc < 100 else 'HEAD'
    if yc > 100:
        return 'HEAD'
    return 'FIXED'


def mats(theta, delta):
    t = math.radians(theta)
    rot1 = adsk.core.Matrix3D.create()
    rot1.setToRotation(t, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, P1[0] / 10, P1[1] / 10))
    rot2 = adsk.core.Matrix3D.create()
    rot2.setToRotation(t, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, P2[0] / 10, P2[1] / 10))
    tr = adsk.core.Matrix3D.create()
    tr.translation = adsk.core.Vector3D.create(0, L * (math.cos(t) - 1) / 10, L * math.sin(t) / 10)
    out = {'YOKE': rot1, 'LINK': rot2, 'HEAD': tr, 'FIXED': None}
    for key, sg in (('JAW_R', 1), ('JAW_L', -1)):
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(sg * delta), adsk.core.Vector3D.create(0, 0, 1),
                        adsk.core.Point3D.create((XC + sg * JAW_X) / 10, (P1[0] + L + JAW_Y) / 10, 0))
        m.transformBy(tr)
        out[key] = m
    return out


def pose(theta, delta):
    des, po, prox = proxies()
    if not os.path.exists(SAVED):
        json.dump({o.name: list(o.transform2.asArray()) for o in prox}, open(SAVED, 'w'))
    base = json.load(open(SAVED))
    gm = mats(theta, delta)
    n = 0
    for o in prox:
        g = group(o)
        if gm.get(g) is None:
            continue
        m = adsk.core.Matrix3D.create(); m.setWithArray(base[o.name])
        m.transformBy(gm[g])
        o.transform2 = m
        n += 1
    print('posed theta %+d delta %+d: %d occurrences moved' % (theta, delta, n))


def restore():
    des, po, prox = proxies()
    base = json.load(open(SAVED))
    for o in prox:
        m = adsk.core.Matrix3D.create(); m.setWithArray(base[o.name])
        o.transform2 = m
    print('restored %d occurrences to the theta 0 build pose' % len(prox))
