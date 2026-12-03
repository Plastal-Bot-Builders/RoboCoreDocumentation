"""Stage 11 fit check (read-only): new back parts vs the tray copy, the Stage 10 parts near the back, and each other.
Writes s11_fit_results.txt next to this file."""
import adsk.core
import adsk.fusion

XC = -225.6
LOG = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage11_back/s11_fit_results.txt'


def run_fit():
    f = open(LOG, 'w')

    def lp(s):
        f.write(s + '\n'); f.flush()
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()
    p11 = [o for o in root.occurrences if o.component.name.startswith('Stage 11')][0]
    p10 = [o for o in root.occurrences if o.component.name.startswith('Stage 10 Lift + gripper')][0]
    tray = [o for o in root.occurrences if o.name.startswith('Ultrasonic housing(Mirror)')][0].bRepBodies.item(0)

    def walk(o):
        out = list(o.bRepBodies)
        for c in o.childOccurrences:
            out += walk(c)
        return out
    new = [(o.name[:34], walk(o)) for o in p11.childOccurrences]
    others = [('tray copy', [tray])]
    for o in p10.childOccurrences:
        if o.boundingBox.minPoint.y * 10 < 45:
            others.append((o.name[:34], walk(o)))

    def gap(A, B):
        d = 0
        for a0, a1, b0, b1 in ((A.minPoint.x, A.maxPoint.x, B.minPoint.x, B.maxPoint.x),
                               (A.minPoint.y, A.maxPoint.y, B.minPoint.y, B.maxPoint.y),
                               (A.minPoint.z, A.maxPoint.z, B.minPoint.z, B.maxPoint.z)):
            d = max(d, b0 - a1, a0 - b1)
        return d * 10

    def inter(a, b):
        c = tbm.copy(a)
        tbm.booleanOperation(c, tbm.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return c.volume * 1000 if c else 0.0
    lp('new parts: %s' % [(n, len(b)) for n, b in new])
    for i, (n1, bl1) in enumerate(new):
        targets = new[i + 1:] + others
        for n2, bl2 in targets:
            tot = 0.0; cnt = 0
            for b1 in bl1:
                for b2 in bl2:
                    if gap(b1.boundingBox, b2.boundingBox) > 0.05:
                        continue
                    v = inter(b1, b2)
                    if v > 0.01:
                        tot += v; cnt += 1
            if cnt:
                lp('CLASH %-34s x %-34s %.2f mm3 (%d body pairs)' % (n1, n2, tot, cnt))
        lp('checked %s' % n1)
    lp('DONE')
    f.close()
