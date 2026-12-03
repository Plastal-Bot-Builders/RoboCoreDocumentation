"""Dump every visible body of the tray-copy robot (tray + Stage 10/11/12) with volume, centroid, material and the
lift group it moves with (from the Stage 10 rigid groups), for the balance study (read-only)."""
import json
import math
import adsk.core
import adsk.fusion

XC = -225.6; P2 = (64.9, 59.0); L = 66.0


def current_theta(p10):
    lk = next(o for o in p10.childOccurrences if o.component.name.startswith('Stage 10 Lift link R'))
    for b in lk.bRepBodies:
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(g.radius * 10 - 1.7) < 0.15:
                y, z = g.origin.y * 10, g.origin.z * 10
                if abs(math.hypot(y - P2[0], z - P2[1]) - L) < 2.0:
                    return math.degrees(math.atan2(z - P2[1], y - P2[0]))


def dump(path):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tops = [o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)')
            or o.component.name.startswith('Stage 10') or o.component.name.startswith('Stage 11')
            or o.component.name.startswith('Stage 12')]
    p10 = next(o for o in tops if o.component.name.startswith('Stage 10'))
    member = {}
    for coll in (root.rigidGroups, p10.component.rigidGroups):
        for rg in coll:
            if not rg.name.startswith('RG Stage 10'):
                continue
            key = rg.name.split()[3]
            for o in rg.occurrences:
                member[o.fullPathName] = key
    rows = []

    def visit(o, grp):
        if not o.isLightBulbOn:
            return
        grp = member.get(o.fullPathName, grp)
        for b in o.bRepBodies:
            if not b.isLightBulbOn or not b.isSolid:
                continue
            pp = b.getPhysicalProperties(adsk.fusion.CalculationAccuracy.LowCalculationAccuracy)
            c = pp.centerOfMass
            bb = b.boundingBox
            rows.append({'path': o.fullPathName, 'comp': o.component.name, 'body': b.name,
                         'mat': b.material.name if b.material else '', 'vol': pp.volume,
                         'c': [c.x * 10 - XC, c.y * 10, c.z * 10], 'grp': grp,
                         'bb': [bb.minPoint.x * 10 - XC, bb.minPoint.y * 10, bb.minPoint.z * 10,
                                bb.maxPoint.x * 10 - XC, bb.maxPoint.y * 10, bb.maxPoint.z * 10]})
        for ch in o.childOccurrences:
            visit(ch, grp)
    for t in tops:
        visit(t, 'chassis')
    out = {'theta0': current_theta(p10), 'rows': rows}
    json.dump(out, open(path, 'w'), indent=0)
    return 'theta0 %.2f, %d bodies' % (out['theta0'], len(rows))
