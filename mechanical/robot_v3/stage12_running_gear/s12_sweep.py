"""Stage 12 lift sweep vs the running gear + sensors (read-only).

The lift may be posed anywhere (Fred drags it), so the current angle is read from the H2 hole of Lift link R and every
target pose is reached by a RELATIVE rotation/translation from there.
"""
import math
import adsk.core
import adsk.fusion

XC = -225.6; P1 = (64.0, 77.0); P2 = (64.9, 59.0); L = 66.0


def walk(o):
    out = list(o.bRepBodies)
    for c in o.childOccurrences:
        out += walk(c)
    return out


def current_theta(p10):
    lk = next(o for o in p10.childOccurrences if o.component.name.startswith('Stage 10 Lift link R'))
    best = None
    for b in lk.bRepBodies:
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(g.radius * 10 - 1.7) < 0.15:
                y, z = g.origin.y * 10, g.origin.z * 10
                # the H2 hole is the one ~L from P2 (the P2 hole sits on P2)
                d = math.hypot(y - P2[0], z - P2[1])
                if abs(d - L) < 2.0:
                    best = math.degrees(math.atan2(z - P2[1], y - P2[0]))
    return best


def sweep(targets=(-50, -40, -30, -20, -10, 0, 20, 40), log=None):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()
    mm = app.measureManager
    p10 = next(o for o in root.occurrences if o.component.name.startswith('Stage 10'))
    p12 = next(o for o in root.occurrences if o.component.name.startswith('Stage 12'))
    th0 = current_theta(p10)
    lines = ['current lift angle %.2f deg' % th0]
    grp = {'arm': [], 'link': [], 'head': []}
    for o in p10.childOccurrences:
        cn = o.component.name
        if cn.startswith('Stage 10 Lift arm'):
            grp['arm'] += [(cn[:22], b) for b in walk(o)]
        elif cn.startswith('Stage 10 Lift link'):
            grp['link'] += [(cn[:22], b) for b in walk(o)]
        else:
            bb = o.boundingBox
            yc = (bb.minPoint.y + bb.maxPoint.y) * 5
            if yc > 100 or cn.startswith('Stage 10 Gripper') or cn.startswith('Stage 10 Jaw'):
                grp['head'] += [(cn[:22], b) for b in walk(o)]
    new = [(o.name[:30], b) for o in p12.childOccurrences for b in walk(o)]

    def rot(dth, piv):
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(dth), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, piv[0] / 10, piv[1] / 10))
        return m

    def trn(th):
        a, b = math.radians(th0), math.radians(th)
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(0, L * (math.cos(b) - math.cos(a)) / 10, L * (math.sin(b) - math.sin(a)) / 10)
        return m
    for th in targets:
        mov = [('arm ' + n, b, rot(th - th0, P1)) for n, b in grp['arm']] + \
              [('link ' + n, b, rot(th - th0, P2)) for n, b in grp['link']] + \
              [('head ' + n, b, trn(th)) for n, b in grp['head']]
        hits, best = [], (99.0, '', '')
        for lab, b0, m in mov:
            c = tbm.copy(b0); tbm.transform(c, m)
            cb = c.boundingBox
            for nn, b in new:
                bb = b.boundingBox
                gap = max(bb.minPoint.x - cb.maxPoint.x, cb.minPoint.x - bb.maxPoint.x, bb.minPoint.y - cb.maxPoint.y,
                          cb.minPoint.y - bb.maxPoint.y, bb.minPoint.z - cb.maxPoint.z, cb.minPoint.z - bb.maxPoint.z, 0) * 10
                if gap > 5:
                    continue
                t = tbm.copy(c)
                tbm.booleanOperation(t, tbm.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                v = t.volume * 1000 if t else 0
                if v > 0.01:
                    q = t.boundingBox
                    hits.append('%s x %s %.1f mm3 @y %.1f..%.1f z %.1f..%.1f' % (lab, nn, v, q.minPoint.y * 10, q.maxPoint.y * 10,
                                                                          q.minPoint.z * 10, q.maxPoint.z * 10))
                    continue
                d = mm.measureMinimumDistance(c, b).value * 10
                if d < best[0]:
                    best = (round(d, 2), lab, nn)
        lines.append('theta %+d: %d clash %s | closest clear %s' % (th, len(hits), hits[:6], best))
    txt = '\n'.join(lines)
    if log:
        open(log, 'w').write(txt + '\n')
    return txt
