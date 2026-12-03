"""Read-only-ish survey (only the lift pose is parked and restored): large planar faces on the lift robot's printed parts."""
import json
import math
import adsk.core
import adsk.fusion

XC = -225.6
PARTS = [('tray', None, 'Ultrasonic housing(Mirror)'), ('head', 'Stage 10', 'Stage 10 Gripper head'),
         ('jawL', 'Stage 10', 'Stage 10 Jaw L'), ('jawR', 'Stage 10', 'Stage 10 Jaw R'), ('armL', 'Stage 10', 'Stage 10 Lift arm L'),
         ('linkL', 'Stage 10', 'Stage 10 Lift link L'), ('cradle', 'Stage 11', 'Stage 11 Battery cradle'),
         ('handle', 'Stage 11', 'Stage 11 Upper bridge'), ('fbridge', 'Stage 12', 'Stage 12 Front caster bridge'),
         ('saddle', 'Stage 12', 'Stage 12 Rear caster saddle'), ('wheelR', 'Stage 12', 'Wheel (3)')]


def survey(path, min_area=120.0):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    p10 = next(o for o in root.occurrences if o.component.name.startswith('Stage 10'))
    J = {j.name: j for j in root.asBuiltJoints}
    p1 = J['Stage 10 joint P1 (lift arms - tray, servo axis)']
    saved = p1.jointMotion.rotationValue
    p1.jointMotion.rotationValue = 0.0
    out = {}
    try:
        tops = {o.component.name.split(' ')[0] + ' ' + o.component.name.split(' ')[1]: o for o in root.occurrences if o.component.name.startswith('Stage 1')}
        for key, parent, prefix in PARTS:
            if parent is None:
                occ = next(o for o in root.occurrences if o.component.name.startswith(prefix))
            else:
                po = tops[parent]
                cands = [o for o in po.childOccurrences if o.component.name.startswith(prefix)]
                if key == 'wheelR':
                    cands = [o for o in cands if (o.boundingBox.minPoint.x * 10 - XC) > 0]
                occ = cands[0]
            b = occ.bRepBodies.item(0)
            rows = []
            for f in b.faces:
                if not isinstance(f.geometry, adsk.core.Plane) or f.area * 100 < min_area:
                    continue
                n = f.evaluator.getNormalAtPoint(f.pointOnFace)[1]
                c = f.centroid
                fb = f.boundingBox
                rows.append({'area': round(f.area * 100, 1), 'n': [round(n.x, 3), round(n.y, 3), round(n.z, 3)],
                             'c': [round(c.x * 10 - XC, 2), round(c.y * 10, 2), round(c.z * 10, 2)],
                             'bb': [round(fb.minPoint.x * 10 - XC, 2), round(fb.minPoint.y * 10, 2), round(fb.minPoint.z * 10, 2),
                                    round(fb.maxPoint.x * 10 - XC, 2), round(fb.maxPoint.y * 10, 2), round(fb.maxPoint.z * 10, 2)],
                             'loops': f.loops.count})
            rows.sort(key=lambda r: -r['area'])
            out[key] = {'occ': occ.fullPathName, 'faces': rows[:14]}
    finally:
        p1.jointMotion.rotationValue = saved
    json.dump(out, open(path, 'w'), indent=1)
    lines = []
    for k, v in out.items():
        lines.append('== %s (%s)' % (k, v['occ'][:60]))
        for r in v['faces']:
            lines.append('  %7.1f mm2 n%-20s c%-26s bb %s loops %d' % (r['area'], r['n'], r['c'], r['bb'], r['loops']))
    return '\n'.join(lines)
