"""Stage 15 build steps (run one per call; each logs to s15_log.txt and never raises).

Version component 'RoboCore V3 lift robot - V-wheel version (Stage 15)' at x -225.6 mm from the lift robot. Inside:
shared instances of the tray copy, Stage 10, Stage 11 and the Stage 12 parts except the casters, plus the new printed
parts and V-wheel hardware (s15_make_parts.py).
"""
import json
import math
import os
import traceback
import adsk.core
import adsk.fusion

XC = -225.6
SHIFT = -22.56                                   # cm
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage15_vwheels/'
VNAME = 'RoboCore V3 lift robot - V-wheel version (Stage 15)'
SKIP12 = ('Stage 12 Front caster bridge', 'Stage 12 Rear caster saddle', 'Ball steel')
PARTS = {'front_bracket_R': 'Stage 15 Front wheel bracket R (PETG)', 'front_bracket_L': 'Stage 15 Front wheel bracket L (PETG)',
         'rear_beam': 'Stage 15 Rear wheel beam (PETG)', 'vwheel_24_625zz': 'V-slot wheel POM 24 mm with 2 x 625ZZ (bought)',
         'screw_ISO7380_M5x20': 'Screw ISO 7380 M5x20 button (Stage 15 wheel axle, head inboard)',
         'washer_DIN125_M5': 'Washer DIN 125 M5 (Stage 15 wheel)', 'nut_ISO4032_M5': 'Nut ISO 4032 M5 (Stage 15, captive in the bracket)'}


def log(lines):
    txt = '\n'.join(lines)
    open(D + 's15_log.txt', 'a').write(txt + '\n')
    return txt


def ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    return app, des, des.rootComponent


def version(root):
    return next((o for o in root.occurrences if o.component.name == VNAME), None)


def step_instances():
    out = ['--- step_instances']
    try:
        app, des, root = ctx()
        if version(root):
            out.append('version exists - skipped'); return log(out)
        m = adsk.core.Matrix3D.create(); m.translation = adsk.core.Vector3D.create(SHIFT, 0, 0)
        vo = root.occurrences.addNewComponent(m)
        vc = vo.component
        vc.name = VNAME
        tray = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
        p10 = next(o for o in root.occurrences if o.component.name.startswith('Stage 10'))
        p11 = next(o for o in root.occurrences if o.component.name.startswith('Stage 11'))
        p12 = next(o for o in root.occurrences if o.component.name.startswith('Stage 12'))
        made = {}
        for o in (tray, p10, p11):
            n = vc.occurrences.addExistingComponent(o.component, o.transform2)
            made[o.name] = n.name
        for o in p12.component.occurrences:
            if o.component.name.startswith(SKIP12) or not o.isLightBulbOn:
                continue
            n = vc.occurrences.addExistingComponent(o.component, o.transform2)
            made['S12/' + o.name] = n.name
        json.dump(made, open(D + 's15_instances.json', 'w'), indent=1)
        out.append('version %s with %d instances; timeline %d' % (vo.name, len(made), des.timeline.count))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def centre(o):
    bb = o.boundingBox
    return ((bb.minPoint.x + bb.maxPoint.x) * 5, (bb.minPoint.y + bb.maxPoint.y) * 5, (bb.minPoint.z + bb.maxPoint.z) * 5)


def step_verify_instances():
    """Compare each instance (world) with its original + shift; report misplaced ones."""
    out = ['--- step_verify_instances']
    try:
        app, des, root = ctx()
        vo = version(root)
        made = json.load(open(D + 's15_instances.json'))
        byname = {o.name: o for o in vo.childOccurrences}
        p12 = next(o for o in root.occurrences if o.component.name.startswith('Stage 12'))
        orig = {o.name: o for o in root.occurrences}
        orig.update({'S12/' + o.name: o for o in p12.childOccurrences})
        bad = 0
        for src, new in made.items():
            a = centre(orig[src]); b = centre(byname[new])
            d = (b[0] - a[0] - SHIFT * 10, b[1] - a[1], b[2] - a[2])
            err = math.sqrt(sum(v * v for v in d))
            if err > 0.05:
                bad += 1
                out.append('MISPLACED %-50s off by (%.2f, %.2f, %.2f) mm' % (new[:50], d[0], d[1], d[2]))
        out.append('checked %d instances, misplaced %d' % (len(made), bad))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_fix_instances():
    """Set each instance's world transform (proxy) = its source's world transform shifted by SHIFT in x."""
    out = ['--- step_fix_instances']
    try:
        app, des, root = ctx()
        vo = version(root)
        made = json.load(open(D + 's15_instances.json'))
        p12 = next(o for o in root.occurrences if o.component.name.startswith('Stage 12'))
        src = {o.name: o for o in root.occurrences}
        src.update({'S12/' + o.name: o for o in p12.childOccurrences})
        nat = {o.name: o for o in vo.component.occurrences}
        n = 0
        for s, newname in made.items():
            m = src[s].transform2.copy()
            t = m.translation; t.x += SHIFT; m.translation = t
            p = nat[newname].createForAssemblyContext(vo)
            p.transform2 = m
            n += 1
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
        out.append('re-set %d instance transforms' % n)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_import_parts():
    out = ['--- step_import_parts']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        imported = json.load(open(D + 's15_imported.json')) if os.path.exists(D + 's15_imported.json') else {}
        for f, name in PARTS.items():
            if name in imported:
                continue
            before = set(o.name for o in vc.occurrences)
            opts = app.importManager.createSTEPImportOptions(os.path.join(D, 'step', f + '.step'))
            try:
                app.importManager.importToTarget(opts, vc)
            except RuntimeError as e:
                if 'results' not in str(e):
                    raise
            new = [o for o in vc.occurrences if o.name not in before][0]
            new.component.name = name
            imported[name] = new.name
            json.dump(imported, open(D + 's15_imported.json', 'w'), indent=1)
            out.append('imported %s as %s' % (f, new.name))
        out.append('timeline %d' % des.timeline.count)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def frame_world(xr, y, z, zdir):
    zv = adsk.core.Vector3D.create(*zdir); zv.normalize()
    xv = adsk.core.Vector3D.create(0, 1, 0) if abs(zv.y) < 0.9 else adsk.core.Vector3D.create(1, 0, 0)
    yv = zv.crossProduct(xv); yv.normalize()
    xv = yv.crossProduct(zv); xv.normalize()
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(adsk.core.Point3D.create((XC + xr) / 10 + SHIFT, y / 10, z / 10), xv, yv, zv)
    return m


def hw_placements():
    out = []
    for sg in (1, -1):
        s = 'R' if sg > 0 else 'L'
        for pos, (xw, xh, xn, y, z) in (('front', (56.27, 55.27, 68.8, 73.0, 12.0)), ('rear', (62.27, 61.27, 74.8, -80.0, 12.5))):
            out.append(('wheel %s %s' % (pos, s), PARTS['vwheel_24_625zz'], frame_world(sg * xw, y, z, (sg, 0, 0))))
            out.append(('washer %s %s' % (pos, s), PARTS['washer_DIN125_M5'], frame_world(sg * xh, y, z, (sg, 0, 0))))
            out.append(('screw %s %s' % (pos, s), PARTS['screw_ISO7380_M5x20'], frame_world(sg * xh, y, z, (-sg, 0, 0))))
            out.append(('nut %s %s' % (pos, s), PARTS['nut_ISO4032_M5'], frame_world(sg * xn, y, z, (sg, 0, 0))))
    return out


def step_create_hw():
    """Templates become the first placement; the other three of each are new instances (positions fixed next call)."""
    out = ['--- step_create_hw']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        imported = json.load(open(D + 's15_imported.json'))
        by = {o.name: o for o in vc.occurrences}
        used = set(); placed = []
        for lab, cname, m in hw_placements():
            if cname not in used:
                used.add(cname)
                placed.append((lab, imported[cname]))
                continue
            o = vc.occurrences.addExistingComponent(by[imported[cname]].component, adsk.core.Matrix3D.create())
            placed.append((lab, o.name))
        json.dump(placed, open(D + 's15_hw.json', 'w'), indent=1)
        out.append('hardware occurrences: %d' % len(placed))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_place_all():
    """World transforms via proxies: printed parts = pure shift; hardware = frames."""
    out = ['--- step_place_all']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        imported = json.load(open(D + 's15_imported.json'))
        by = {o.name: o for o in vc.occurrences}
        shift = adsk.core.Matrix3D.create(); shift.translation = adsk.core.Vector3D.create(SHIFT, 0, 0)
        for key in ('front_bracket_R', 'front_bracket_L', 'rear_beam'):
            by[imported[PARTS[key]]].createForAssemblyContext(vo).transform2 = shift
        placed = dict(json.load(open(D + 's15_hw.json')))
        for lab, cname, m in hw_placements():
            by[placed[lab]].createForAssemblyContext(vo).transform2 = m
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
        out.append('placed 3 printed parts + %d hardware' % len(placed))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_check():
    out = ['--- step_check']
    try:
        app, des, root = ctx()
        vo = version(root)
        tbm = adsk.fusion.TemporaryBRepManager.get()
        mm = app.measureManager
        newnames = set(PARTS.values())
        allb = []

        def walk(o, tag, isnew):
            if not o.isLightBulbOn:
                return
            for b in o.bRepBodies:
                if b.isLightBulbOn:
                    allb.append((tag, b, isnew))
            for c in o.childOccurrences:
                walk(c, tag, isnew)
        for o in vo.childOccurrences:
            walk(o, o.name[:34], o.component.name in newnames)
        for tag, b, isnew in allb:
            if not isnew:
                continue
            bb = b.boundingBox
            hits = []
            for t2, b2, n2 in allb:
                if t2 == tag:
                    continue
                q = b2.boundingBox
                if max(q.minPoint.x - bb.maxPoint.x, bb.minPoint.x - q.maxPoint.x, q.minPoint.y - bb.maxPoint.y, bb.minPoint.y - q.maxPoint.y,
                       q.minPoint.z - bb.maxPoint.z, bb.minPoint.z - q.maxPoint.z) > 0.03:
                    continue
                t = tbm.copy(b); tbm.booleanOperation(t, tbm.copy(b2), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                v = t.volume * 1000 if t else 0.0
                d = mm.measureMinimumDistance(b, b2).value * 10
                if v > 0.01 or d < 0.3:
                    hits.append('%s %s' % (t2[:26], ('OVERLAP %.2f' % v) if v > 0.01 else ('gap %.2f' % d)))
            out.append('%-34s xr %.1f..%.1f y %.1f..%.1f z %.2f..%.2f | %s' % (tag, bb.minPoint.x * 10 - XC - SHIFT * 10, bb.maxPoint.x * 10 - XC - SHIFT * 10,
                       bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10, '; '.join(sorted(set(hits))) or 'clear'))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)
