"""Read-only: stack along every Stage 10 pivot axis (which body sits where, at which radius) for the bearing provision."""
import math
import adsk.core
import adsk.fusion

XC = -225.6; P1 = (64.0, 77.0); P2 = (64.9, 59.0); L = 66.0


def survey(log):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    p10 = next(o for o in root.occurrences if o.component.name.startswith('Stage 10'))
    tray = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
    bodies = [('TRAY', tray.bRepBodies.item(0))]

    def walk(o, tag):
        for b in o.bRepBodies:
            if b.isLightBulbOn:
                bodies.append((tag, b))
        for c in o.childOccurrences:
            walk(c, tag)
    for o in p10.childOccurrences:
        if o.isLightBulbOn:
            walk(o, o.component.name.replace('Stage 10 ', '').split(' (')[0][:18])
    # current pose from the head H1 bore: assume level unless the links say otherwise
    lk = next(o for o in p10.childOccurrences if o.component.name.startswith('Stage 10 Lift link R'))
    th = 0.0
    for b in lk.bRepBodies:
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(g.radius * 10 - 1.65) < 0.2:
                y, z = g.origin.y * 10, g.origin.z * 10
                if abs(math.hypot(y - P2[0], z - P2[1]) - L) < 2:
                    th = math.degrees(math.atan2(z - P2[1], y - P2[0]))
    t = math.radians(th)
    H1 = (P1[0] + L * math.cos(t), P1[1] + L * math.sin(t)); H2 = (P2[0] + L * math.cos(t), P2[1] + L * math.sin(t))
    J = (149.0 + L * (math.cos(t) - 1), 77 + L * math.sin(t))   # jaw pivot y (head frame), z unused
    joints = [('P1', 'x', P1, (-40, 40)), ('P2', 'x', P2, (-40, 40)), ('H1', 'x', H1, (-40, 40)), ('H2', 'x', H2, (-40, 40)),
              ('jaw L', 'z', (-10.0, J[0]), (40, 110)), ('jaw R', 'z', (10.0, J[0]), (40, 110))]
    out = ['lift angle %.2f' % th]
    radii = (0.0, 1.4, 2.0, 2.6, 3.2, 3.8, 4.6, 5.4, 6.2)
    for name, ax, c, (a0, a1) in joints:
        out.append('== %s axis %s at %s; columns r = %s' % (name, ax, tuple(round(v, 2) for v in c), radii))
        prev = None; start = a0
        a = a0
        while a <= a1 + 1e-9:
            row = []
            for r in radii:
                if ax == 'x':
                    pt = adsk.core.Point3D.create((XC + a) / 10, (c[0] + r) / 10, c[1] / 10)
                else:
                    pt = adsk.core.Point3D.create((XC + c[0] + r) / 10, c[1] / 10, a / 10)
                hit = '.'
                for tag, b in bodies:
                    bb = b.boundingBox
                    if not bb.contains(pt):
                        continue
                    if b.pointContainment(pt) == adsk.fusion.PointContainment.PointInsidePointContainment:
                        hit = tag; break
                row.append(hit)
            key = tuple(row)
            if key != prev:
                if prev is not None:
                    out.append('  %6.2f..%6.2f  %s' % (start, a, ' | '.join(prev)))
                prev = key; start = a
            a += 0.25
        out.append('  %6.2f..%6.2f  %s' % (start, a1, ' | '.join(prev)))
    txt = '\n'.join(out)
    open(log, 'w').write(txt + '\n')
    return txt
