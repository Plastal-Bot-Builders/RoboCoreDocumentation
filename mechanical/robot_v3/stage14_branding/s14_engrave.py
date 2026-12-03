"""Stage 14 (Fred, 2026-11-01: "A, B, C, D"): deboss the brand marks into the lift robot.

Tools from s14_make_tools.py (local X = reading direction, Y = up, Z = outward normal, z -depth..+1) are imported at
the root, placed on their zones and combine-cut into the target bodies (tools consumed).
A sonar brow (tray copy), B handle rear face (Stage 11 upper bridge copy), C front-tower rear slope (tray copy),
D underside rear strip (tray copy). Steps run in separate calls (fresh proxies); nothing raises.
"""
import json
import math
import os
import traceback
import adsk.core
import adsk.fusion

XC = -225.6
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage14_branding/'
NAMES = {'A': 'Stage 14 branding tool A (sonar brow: RoboCore word) - consumed',
         'B': 'Stage 14 branding tool B (handle rear: RoboCore Zambia lockup) - consumed',
         'C': 'Stage 14 branding tool C (tower rear slope: Geared Ring + RoboCore) - consumed',
         'D': 'Stage 14 branding tool D (underside: lockup + designed and built in Zambia) - consumed'}
ZONE = {'A': 'Z3 ', 'B': 'Z1 ', 'C': 'Z12 ', 'D': 'Z7 '}
FRAME = {'A': ((-1, 0, 0), None), 'B': ((1, 0, 0), (0, 0, 1)), 'C': ((1, 0, 0), None), 'D': ((-1, 0, 0), (0, 1, 0))}


def V(*a):
    return adsk.core.Vector3D.create(*a)


def ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    return app, des, des.rootComponent


def _first_body(o):
    if o.bRepBodies.count:
        return o.bRepBodies.item(0)
    for c in o.childOccurrences:
        b = _first_body(c)
        if b is not None:
            return b
    return None


def _all_bodies(o):
    out = list(o.bRepBodies)
    for c in o.childOccurrences:
        out += _all_bodies(c)
    return out


def step_import():
    out = []
    try:
        app, des, root = ctx()
        for k in 'ABCD':
            if any(o.component.name == NAMES[k] for o in root.occurrences):
                continue
            before = set(o.name for o in root.occurrences)
            opts = app.importManager.createSTEPImportOptions(os.path.join(D, 'tools', 'tool_%s.step' % k))
            try:
                app.importManager.importToTarget(opts, root)
            except RuntimeError as e:
                if 'results' not in str(e):
                    raise
            new = [o for o in root.occurrences if o.name not in before]
            new[0].component.name = NAMES[k]
            out.append('imported %s as %s (body found: %s)' % (k, new[0].name, _first_body(new[0]) is not None))
            open(D + 's14_import_log.txt', 'a').write(out[-1] + '\n')
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
        open(D + 's14_import_log.txt', 'a').write(out[-1] + '\n')
    return '\n'.join(out)


def frames():
    zones = json.load(open(D + 's14_zones.json'))
    res = {}
    for k in 'ABCD':
        z = next(z for z in zones if z['name'].startswith(ZONE[k]))
        n = V(*z['n']); n.normalize()
        u = V(*FRAME[k][0]); u.normalize()
        v = n.crossProduct(u); v.normalize()
        if FRAME[k][1] is not None:
            v = V(*FRAME[k][1])
        o = adsk.core.Point3D.create(*z['centre_world_cm'])
        m = adsk.core.Matrix3D.create()
        m.setWithCoordinateSystem(o, u, v, n)
        res[k] = (m, z)
    return res


def step_place():
    out = []
    try:
        app, des, root = ctx()
        F = frames()
        for k in 'ABCD':
            o = next(o for o in root.occurrences if o.component.name == NAMES[k])
            o.transform2 = F[k][0]
            out.append('placed %s at %s' % (k, F[k][1]['centre']))
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return '\n'.join(out)


def step_cut():
    out = []
    try:
        app, des, root = ctx()
        tray = next(o for o in root.occurrences if o.component.name.startswith('Ultrasonic housing(Mirror)'))
        p11 = next(o for o in root.occurrences if o.component.name.startswith('Stage 11'))
        handle = next(o for o in p11.childOccurrences if o.component.name.startswith('Stage 11 Upper bridge'))
        tbm = adsk.fusion.TemporaryBRepManager.get()
        for k in 'ABCD':
            to = next(o for o in root.occurrences if o.component.name == NAMES[k])
            bodies = _all_bodies(to)
            if not bodies:
                out.append('%s: already consumed' % k); continue
            tgt_occ = handle if k == 'B' else tray
            tgt = tgt_occ.bRepBodies.item(0)
            ov = 0.0
            for tool in bodies:
                t = tbm.copy(tool); tbm.booleanOperation(t, tbm.copy(tgt), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                ov += t.volume * 1000 if t else 0.0
            if ov < 1.0:
                out.append('%s: tools do not reach the part (overlap %.2f mm3) - skipped' % (k, ov)); continue
            comp = tgt_occ.component
            v0 = comp.bRepBodies.item(0).volume * 1000
            tools = adsk.core.ObjectCollection.create()
            for tool in bodies:
                tools.add(tool)
            ci = comp.features.combineFeatures.createInput(tgt, tools)
            ci.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
            ci.isKeepToolBodies = False
            cf = comp.features.combineFeatures.add(ci)
            cf.name = 'Stage 14 branding %s: deboss, %d remaining pieces (%s)' % (k, len(bodies), NAMES[k].split('(')[1].split(')')[0])
            out.append('%s: %d pieces, overlap %.1f mm3, %s volume %.1f -> %.1f mm3 (bodies %d)' % (k, len(bodies), ov, comp.name[:30], v0, comp.bRepBodies.item(0).volume * 1000, comp.bRepBodies.count))
            to.isLightBulbOn = False
        out.append('timeline %d' % des.timeline.count)
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return '\n'.join(out)
