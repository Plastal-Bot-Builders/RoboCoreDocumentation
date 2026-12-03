"""Stage 12 fit check (read-only): running gear + sensors vs the tray copy, Stage 10 and Stage 11 parts, and each other.
Writes s12_fit_results.txt."""
import adsk.core
import adsk.fusion

LOG = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage12_running_gear/s12_fit_results.txt'


def run_fit():
    f = open(LOG, 'w')

    def lp(s):
        f.write(s + '\n'); f.flush()
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()
    par = {k: [o for o in root.occurrences if o.component.name.startswith(k)][0] for k in ('Stage 10', 'Stage 11', 'Stage 12')}
    tray = [o for o in root.occurrences if o.name.startswith('Ultrasonic housing(Mirror)')][0].bRepBodies.item(0)

    def walk(o):
        out = list(o.bRepBodies)
        for c in o.childOccurrences:
            out += walk(c)
        return out
    new = [(o.name[:40], walk(o)) for o in par['Stage 12'].childOccurrences]
    others = [('tray copy', [tray])] + [(o.name[:40], walk(o)) for k in ('Stage 10', 'Stage 11') for o in par[k].childOccurrences]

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
    for i, (n1, bl1) in enumerate(new):
        for n2, bl2 in new[i + 1:] + others:
            tot = 0.0; cnt = 0
            for b1 in bl1:
                for b2 in bl2:
                    if gap(b1.boundingBox, b2.boundingBox) > 0.05:
                        continue
                    v = inter(b1, b2)
                    if v > 0.01:
                        tot += v; cnt += 1
            if cnt:
                lp('CLASH %-40s x %-40s %.2f mm3 (%d)' % (n1, n2, tot, cnt))
        lp('checked %s' % n1)
    lp('DONE')
    f.close()
