"""Stage 10 read-only verification: sweep the four-bar (theta) and the jaws (delta) with temporary body copies,
report clashes (intersection volume) and minimum clearances between moving groups and the fixed chassis."""
import math
import adsk.core
import adsk.fusion

XC = -225.6; P1 = (64.0, 77.0); P2 = (64.9, 59.0); L = 66.0; JAW_X = 10.0; JAW_Y = 19.0
PARENT_NAME = 'Stage 10 Lift + gripper (tray copy)'


def all_bodies(occ):
    out = list(occ.bRepBodies)
    for ch in occ.childOccurrences:
        out += all_bodies(ch)
    return out


def classify(name):
    n = name
    if n.startswith('Stage 10 Lift arm') or 'drive hub' in n or 'Dowel' in n or 'sleeve' in n or 'M2x20' in n or n.startswith('Washer'):
        return 'YOKE'
    if n.startswith('Stage 10 Lift link L'):
        return 'LINK_L'
    if n.startswith('Stage 10 Lift link R'):
        return 'LINK_R'
    if n.startswith('Stage 10 Jaw R') or n.startswith('Stage 10 Jaw pad R'):
        return 'JAW_R'
    if n.startswith('Stage 10 Jaw L') or n.startswith('Stage 10 Jaw pad L'):
        return 'JAW_L'
    return None


def run_verify(thetas=(-50, -35, -20, 0, 20, 40), deltas=(-25, -12, 0, 10, 18), pairs_only=None):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()
    parent_occ = [o for o in root.occurrences if o.component.name == PARENT_NAME][0]
    tray = [o for o in root.occurrences if o.name.startswith('Ultrasonic housing(Mirror)')][0]
    groups = {'FIXED': [('tray copy', tray.bRepBodies.item(0))]}
    for o in parent_occ.childOccurrences:
        cn = o.component.name
        bb = o.boundingBox
        yc = (bb.minPoint.y + bb.maxPoint.y) * 5
        g = classify(cn)
        xc = (bb.minPoint.x + bb.maxPoint.x) * 5 - XC
        xmax = bb.maxPoint.x * 10 - XC
        if ('horn screws' in cn and xmax > 20 and yc < 100) or ('horn centre' in cn and yc < 100):
            g = 'YOKE'
        elif cn.startswith('Shoulder horn'):
            g = 'YOKE' if yc < 100 else 'HEAD'
        elif cn.startswith('MG90S') or cn.startswith('Assembly Micro Servo') or 'MG90S' in cn:
            g = 'FIXED' if yc < 100 else 'HEAD'
        elif g is None:
            zc = (bb.minPoint.z + bb.maxPoint.z) * 5
            if cn.startswith('Stage 10 Gripper head') or yc > 100:
                g = 'HEAD'
            else:
                g = 'FIXED'
        for b in all_bodies(o):
            groups.setdefault(g, []).append((cn[:40] + '/' + b.name, b))
    print('groups:', {k: len(v) for k, v in groups.items()})

    def xf_rot(theta_deg, piv):
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(theta_deg), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, piv[0] / 10, piv[1] / 10))
        return m

    def xf_tr(theta_deg):
        t = math.radians(theta_deg)
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(0, L * (math.cos(t) - 1) / 10, L * math.sin(t) / 10)
        return m

    def xf_jaw(sg, delta_deg, theta_deg):
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(sg * delta_deg), adsk.core.Vector3D.create(0, 0, 1),
                        adsk.core.Point3D.create((XC + sg * JAW_X) / 10, (P1[0] + L + JAW_Y) / 10, 0))
        m.transformBy(xf_tr(theta_deg))
        return m

    def copies(items, m):
        out = []
        for nm, b in items:
            c = tbm.copy(b)
            if m is not None:
                tbm.transform(c, m)
            out.append((nm, c))
        return out

    def bbox_gap(a, b):
        A, B = a.boundingBox, b.boundingBox
        d = 0.0
        for lo1, hi1, lo2, hi2 in ((A.minPoint.x, A.maxPoint.x, B.minPoint.x, B.maxPoint.x),
                                   (A.minPoint.y, A.maxPoint.y, B.minPoint.y, B.maxPoint.y),
                                   (A.minPoint.z, A.maxPoint.z, B.minPoint.z, B.maxPoint.z)):
            g = max(lo2 - hi1, lo1 - hi2, 0.0)
            d = max(d, g)
        return d * 10

    def clash(set1, set2, label, report_min=True):
        worst = []
        for n1, b1 in set1:
            for n2, b2 in set2:
                if bbox_gap(b1, b2) > 3.0:
                    continue
                t = tbm.copy(b1)
                tbm.booleanOperation(t, tbm.copy(b2), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                v = t.volume * 1000 if t else 0.0
                dmin = None
                if v < 0.01 and report_min:
                    try:
                        r = app.measureManager.measureMinimumDistance(b1, b2)
                        dmin = r.value * 10
                    except Exception:
                        dmin = None
                worst.append((v, dmin if dmin is not None else 99, n1, n2))
        hits = [w for w in worst if w[0] >= 0.01]
        near = sorted([w for w in worst if w[0] < 0.01], key=lambda w: w[1])[:3]
        print('  %-16s clashes %d %s | nearest %s' % (label, len(hits),
              ['%.2fmm3 %s x %s' % (h[0], h[2][:30], h[3][:30]) for h in hits[:4]],
              ['%.2f %s x %s' % (w[1], w[2][:28], w[3][:28]) for w in near]))

    fixed = groups.get('FIXED', [])
    for th in thetas:
        print('theta %+d deg' % th)
        Y = copies(groups.get('YOKE', []), xf_rot(th, P1))
        LL = copies(groups.get('LINK_L', []), xf_rot(th, P2))
        LR = copies(groups.get('LINK_R', []), xf_rot(th, P2))
        Hd = copies(groups.get('HEAD', []), xf_tr(th))
        JR = copies(groups.get('JAW_R', []), xf_jaw(1, 0, th))
        JL = copies(groups.get('JAW_L', []), xf_jaw(-1, 0, th))
        moving_head = Hd + JR + JL
        clash(fixed, Y, 'fixed x yoke')
        clash(fixed, LL + LR, 'fixed x links')
        clash(fixed, moving_head, 'fixed x head')
        clash(Y, LL + LR, 'yoke x links')
        clash(Y, moving_head, 'yoke x head')
        clash(LL + LR, moving_head, 'links x head')
        zmin = min(b.boundingBox.minPoint.z for _, b in Y + LL + LR + moving_head) * 10
        print('  lowest moving point z %.1f (bbox)' % zmin)
    print('jaw sweep at theta 0')
    Hd = copies(groups.get('HEAD', []), None)
    for dl in deltas:
        JR = copies(groups.get('JAW_R', []), xf_jaw(1, dl, 0))
        JL = copies(groups.get('JAW_L', []), xf_jaw(-1, dl, 0))
        print('delta %+d deg' % dl)
        clash(JR, JL, 'jaw R x jaw L')
        clash(JR + JL, Hd, 'jaws x head')
