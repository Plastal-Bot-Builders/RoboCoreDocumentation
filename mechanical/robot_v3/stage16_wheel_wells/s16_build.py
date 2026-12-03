"""Stage 16 Fusion steps (run one per call; each logs to s16_log.txt and never raises).

In the V-wheel version component: replace the shared tray-copy instance by the V-wheel version's own frame with the
four wheel wells (frame16_native.step from s16_frame.py, imported at identity, then placed by the version shift),
remove the front brackets, rear beam, their inserts/screws and the M5 washers, and move the wheels, M5x20 screws and
captive nuts into the wells. The old rigid group is deleted first and a new one is made at the end.
"""
import json
import os
import traceback
import adsk.core
import adsk.fusion

XC = -225.6
SHIFT = -22.56                                   # cm, version offset along x
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage16_wheel_wells/'
D15 = D.replace('stage16_wheel_wells', 'stage15_vwheels')
VNAME = 'RoboCore V3 lift robot - V-wheel version (Stage 15)'
FRAME_NAME = 'Stage 16 Frame with wheel wells (V-wheel version, PETG)'
RG15 = 'RG Stage 15 V-wheel version'
RG16 = 'RG Stage 16 V-wheel version (frame with wheel wells, back, running gear, wheels)'
CFG = json.load(open(D + 's16_frame.json'))
# V-wheel version children made obsolete by the wells (name prefixes)
DROP = ('Ultrasonic housing(Mirror)', 'Stage 15 Front wheel bracket', 'Stage 15 Rear wheel beam', 'Washer DIN 125 M5')
DROP_AT = (('Heat-set insert M3 4.0x5.0 (STEP; bridge pads)', 44.0, (67.0, 79.0)),     # front bracket inserts
           ('Screw ISO 7380 M3x8 button', 44.0, (67.0, 79.0)),                         # front bracket screws
           ('Screw ISO 7380 M3x10 button (STEP; thread-forming', 17.0, (-78.5,)))      # rear beam screws


def log(lines):
    txt = '\n'.join(lines)
    open(D + 's16_log.txt', 'a').write(txt + '\n')
    return txt


def ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    return app, des, des.rootComponent


def version(root):
    return next((o for o in root.occurrences if o.component.name == VNAME), None)


def xr_box(o):
    bb = o.boundingBox
    return (bb.minPoint.x * 10 - XC - SHIFT * 10, bb.maxPoint.x * 10 - XC - SHIFT * 10, bb.minPoint.y * 10, bb.maxPoint.y * 10,
            bb.minPoint.z * 10, bb.maxPoint.z * 10)


def step_import():
    out = ['--- step_import']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        rg = next((g for g in vc.rigidGroups if g.name.startswith(RG15)), None)
        if rg:
            rg.deleteMe(); out.append('deleted rigid group %s' % RG15)
        if any(o.component.name == FRAME_NAME for o in vc.occurrences):
            out.append('frame already imported'); return log(out)
        before = set(o.name for o in vc.occurrences)
        opts = app.importManager.createSTEPImportOptions(D + 'frame16_native.step')
        try:
            app.importManager.importToTarget(opts, vc)
        except RuntimeError as e:
            if 'results' not in str(e):
                raise
        new = [o for o in vc.occurrences if o.name not in before]
        new[0].component.name = FRAME_NAME
        out.append('imported %s (bodies %d); timeline %d' % (new[0].name, new[0].component.bRepBodies.count, des.timeline.count))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_place_frame():
    """World transform = version shift; ground it; give its body the old tray body's appearance."""
    out = ['--- step_place_frame']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        fo = next(o for o in vc.occurrences if o.component.name == FRAME_NAME)
        shift = adsk.core.Matrix3D.create(); shift.translation = adsk.core.Vector3D.create(SHIFT, 0, 0)
        fo.createForAssemblyContext(vo).transform2 = shift
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
        old = next((o for o in vo.childOccurrences if o.component.name.startswith('Ultrasonic housing(Mirror)')), None)
        if old is not None:
            ob = old.bRepBodies.item(0)
            ap = old.appearance or ob.appearance
            fo.component.bRepBodies.item(0).appearance = ap
            out.append('appearance %s' % (ap.name if ap else None))
        out.append('frame at xr %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % xr_box(fo.createForAssemblyContext(vo)))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_delete():
    """Delete the obsolete children; report component instance counts before/after (lift robot must keep its own)."""
    out = ['--- step_delete']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        kill = []
        for o in vc.occurrences:
            n = o.component.name
            if n.startswith(DROP):
                kill.append(o); continue
            b = xr_box(o.createForAssemblyContext(vo))
            cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
            if any(n.startswith(pre) and abs(abs(cx) - X) < 1.0 and min(abs(cy - y) for y in Ys) < 1.0 for pre, X, Ys in DROP_AT):
                kill.append(o)
        comps = {o.component.name: o.component for o in kill}
        cnt0 = {k: root.allOccurrencesByComponent(c).count for k, c in comps.items()}
        names = [o.name for o in kill]
        for o in kill:
            try:
                if o.isValid:
                    o.deleteMe()
            except Exception as e:
                out.append('delete %s: %s' % (o.name, str(e)[:60]))
        for k, c in comps.items():
            out.append('%-60s instances %d -> %d' % (k[:60], cnt0[k], root.allOccurrencesByComponent(c).count))
        out.append('deleted %d: %s' % (len(names), ', '.join(names)))
        out.append('lift robot tray copy still in root: %s' % any(o.component.name.startswith('Ultrasonic housing(Mirror)') for o in root.occurrences))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def frame_world(xr, y, z, sx):
    """Hardware frames: local Z along sx*x (STEP parts are built along +Z), local X up (+z) so nut corners point up/down."""
    zv = adsk.core.Vector3D.create(sx, 0, 0)
    xv = adsk.core.Vector3D.create(0, 0, 1)
    yv = zv.crossProduct(xv)
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(adsk.core.Point3D.create((XC + xr) / 10 + SHIFT, y / 10, z / 10), xv, yv, zv)
    return m


def hw_targets():
    t = {}
    for pos, key in (('front', 'FRONT'), ('rear', 'REAR')):
        c = CFG[key]
        for sx, s in ((1, 'R'), (-1, 'L')):
            t['wheel %s %s' % (pos, s)] = frame_world(sx * c['wheel'][0], c['ya'], c['za'], sx)
            t['screw %s %s' % (pos, s)] = frame_world(sx * c['wall'][1], c['ya'], c['za'], sx)
            t['nut %s %s' % (pos, s)] = frame_world(sx * (c['rib'][0] + 1.1), c['ya'], c['za'], sx)
    return t


def step_move_hw():
    out = ['--- step_move_hw']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        placed = dict(json.load(open(D15 + 's15_hw.json')))
        by = {o.name: o for o in vc.occurrences}
        n = 0
        for lab, m in hw_targets().items():
            o = by.get(placed[lab])
            if o is None:
                out.append('missing %s (%s)' % (lab, placed[lab])); continue
            o.createForAssemblyContext(vo).transform2 = m
            n += 1
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
        out.append('moved %d hardware occurrences' % n)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_check():
    """Overlaps of the new frame and the wheel hardware with everything else in the version (bbox prefilter)."""
    out = ['--- step_check']
    try:
        app, des, root = ctx()
        vo = version(root)
        tbm = adsk.fusion.TemporaryBRepManager.get()
        mm = app.measureManager
        focus = (FRAME_NAME, 'V-slot wheel', 'Screw ISO 7380 M5x20', 'Nut ISO 4032 M5')
        allb = []

        def walk(o, tag, isf):
            if not o.isLightBulbOn:
                return
            for b in o.bRepBodies:
                if b.isLightBulbOn:
                    allb.append((tag, b, isf))
            for c in o.childOccurrences:
                walk(c, tag, isf)
        for o in vo.childOccurrences:
            walk(o, o.name[:40], o.component.name.startswith(focus))
        for tag, b, isf in allb:
            if not isf:
                continue
            bb = b.boundingBox
            hits = []
            for t2, b2, f2 in allb:
                if t2 == tag:
                    continue
                q = b2.boundingBox
                if max(q.minPoint.x - bb.maxPoint.x, bb.minPoint.x - q.maxPoint.x, q.minPoint.y - bb.maxPoint.y, bb.minPoint.y - q.maxPoint.y,
                       q.minPoint.z - bb.maxPoint.z, bb.minPoint.z - q.maxPoint.z) > 0.05:
                    continue
                t = tbm.copy(b); tbm.booleanOperation(t, tbm.copy(b2), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                v = t.volume * 1000 if t else 0.0
                d = mm.measureMinimumDistance(b, b2).value * 10
                if v > 0.01 or d < 0.5:
                    hits.append('%s %s' % (t2[:30], ('OVERLAP %.2f' % v) if v > 0.01 else ('gap %.2f' % d)))
            x0 = bb.minPoint.x * 10 - XC - SHIFT * 10; x1 = bb.maxPoint.x * 10 - XC - SHIFT * 10
            out.append('%-40s xr %.1f..%.1f y %.1f..%.1f z %.2f..%.2f | %s' % (tag, x0, x1, bb.minPoint.y * 10, bb.maxPoint.y * 10,
                       bb.minPoint.z * 10, bb.maxPoint.z * 10, '; '.join(sorted(set(hits))) or 'clear'))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_rigid():
    """Ground the new frame; one rigid group for everything else except the grounded lift."""
    out = ['--- step_rigid']
    try:
        app, des, root = ctx()
        vo = version(root); vc = vo.component
        fo = next(o for o in vc.occurrences if o.component.name == FRAME_NAME)
        fo.createForAssemblyContext(vo).isGrounded = True                   # sub-component occurrences ground via proxies
        col = adsk.core.ObjectCollection.create()
        for o in vc.occurrences:
            if o.component.name.startswith('Stage 10'):                     # the lift stays grounded on its own
                continue
            col.add(o)
        try:
            g = vc.rigidGroups.add(col, True)
        except RuntimeError:
            prox = adsk.core.ObjectCollection.create()
            for o in col:
                prox.add(o.createForAssemblyContext(vo))
            g = vc.rigidGroups.add(prox, True)
        g.name = RG16
        out.append('grounded frame; rigid group of %d occurrences' % col.count)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)
