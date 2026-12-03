"""Stage 21 Fusion builder (PREPARED 2026-11-24, NOT RUN: Fusion's MCP connection was stuck that day).
Builds the planned cable harness of c21_harness.json in "RoboCore V3 Robot", inside the Stage 18 iteration, as a new
component "Stage 21 Cables (V2.0 harness, planned routes)": one 3D fitted spline + one pipe body per cable, coloured
like the plan, named "C1 Motor 1 ...". Append-only: nothing existing is touched.

Steps (each logs to logs/c21_<step>.log and never raises; run one per MCP call, check the log, then the next):
  check   read-only: document state, the Stage 18 iteration, and the real positions of the parts the routes start at
          (motor encoder headers, the two MG90S, the HC-SR04, the cradle) so the waypoints can be corrected first
  build   creates the component, the splines and the pipes (one feature per cable)
  save    saves with a label
Runner (MCP): def run(_context):
                  g = {}; exec(open('<this file>', encoding='utf-8').read(), g); print(g['step_check']())
Lessons applied (Stages 19-20): address the document by name, never activeProduct; create occurrences at their final
transform (identity here), never move + capture (snapshots.add() fails in this design); never import (it goes to the
active document)."""
import json
import os
import time
import traceback
import adsk.core
import adsk.fusion

H = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage21_cables/'
DOC = 'RoboCore V3 Robot'
S18 = 'RoboCore V3 – Stage 18 iteration (V-wheel version):1'
OFF = (-676.8, 0.0, -4.5)          # Stage 18 robot (body) coordinates -> world, mm
COMP = 'Stage 21 Cables (V2.0 harness, planned routes)'


class Log:
    def __init__(self, step):
        os.makedirs(H + 'logs', exist_ok=True)
        self.fn = H + 'logs/c21_%s.log' % step
        open(self.fn, 'w', encoding='utf-8').write('')
        self.t0 = time.time()

    def __call__(self, s):
        with open(self.fn, 'a', encoding='utf-8') as f:
            f.write('[%5.0f s] %s\n' % (time.time() - self.t0, s))

    def text(self):
        return open(self.fn, encoding='utf-8').read()


def doc():
    app = adsk.core.Application.get()
    for i in range(app.documents.count):
        d = app.documents.item(i)
        if d.name == DOC or d.name.startswith(DOC + ' '):
            return d
    raise RuntimeError('document %s is not open' % DOC)


def design():
    return adsk.fusion.Design.cast(doc().products.itemByProductType('DesignProductType'))


def cname(o):
    try:
        return o.component.name
    except Exception:
        return ''


def walk(occs, acc, depth=0):
    for i in range(occs.count):
        try:
            o = occs.item(i)
            acc.append(o)
            if depth < 4:
                walk(o.childOccurrences, acc, depth + 1)
        except Exception:
            pass
    return acc


def robot_box(o):
    bb = None
    for b in o.bRepBodies:
        if bb is None:
            bb = b.boundingBox
        else:
            bb.combine(b.boundingBox)
    if bb is None:
        return None
    return [round(bb.minPoint.x * 10 - OFF[0], 1), round(bb.maxPoint.x * 10 - OFF[0], 1), round(bb.minPoint.y * 10 - OFF[1], 1),
            round(bb.maxPoint.y * 10 - OFF[1], 1), round(bb.minPoint.z * 10 - OFF[2], 1), round(bb.maxPoint.z * 10 - OFF[2], 1)]


def step_check():
    log = Log('check')
    try:
        des = design()
        log('document %s: modified %s, timeline %d, active document %s' % (doc().name, doc().isModified, des.timeline.count,
                                                                         adsk.core.Application.get().activeDocument.name))
        root = des.rootComponent
        it = root.occurrences.itemByName(S18)
        if it is None:
            log('STOP: Stage 18 iteration not found')
            return log.text()
        if any(cname(o) == COMP for o in it.component.occurrences):
            log('NOTE: %s already exists' % COMP)
        for o in walk(it.childOccurrences, []):
            n = cname(o)
            if any(k in n for k in ('DG01D', 'Red motor', 'MG90S', 'HCSR04', 'HC-SR04', 'Battery cradle', 'RoboCore_V2', 'Protection board')):
                log('%-70s %s' % (o.fullPathName[-70:], robot_box(o)))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def _appearance(des, name, rgb):
    a = des.appearances.itemByName(name)
    if a:
        return a
    lib = adsk.core.Application.get().materialLibraries.itemByName('Fusion Appearance Library')
    base = None
    for cand in ('Plastic - Matte (Black)', 'Plastic - Glossy (Black)', 'Paint - Enamel Glossy (Black)'):
        try:
            base = lib.appearances.itemByName(cand)
        except Exception:
            base = None
        if base:
            break
    if base is None:
        return None
    a = des.appearances.addByCopy(base, name)
    for i in range(a.appearanceProperties.count):
        cp = adsk.core.ColorProperty.cast(a.appearanceProperties.item(i))
        if cp and cp.id in ('opaque_albedo', 'generic_diffuse'):
            cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
    return a


def step_build():
    log = Log('build')
    try:
        des = design()
        tl = des.timeline
        log('timeline %d, modified %s' % (tl.count, doc().isModified))
        root = des.rootComponent
        it = root.occurrences.itemByName(S18)
        s18c = it.component
        Pi = it.transform2.copy()
        Pi.invert()
        co = next((o for o in s18c.occurrences if cname(o) == COMP), None)
        if co is None:
            co = s18c.occurrences.addNewComponent(adsk.core.Matrix3D.create())   # identity: no shift quirk, nothing to capture
            co.component.name = COMP
        else:
            log('resuming in the existing %s' % COMP)
        comp = co.component
        J = json.load(open(H + 'c21_harness.json', encoding='utf-8'))
        for c in J['cables']:
            if any(comp.bRepBodies.item(i).name.startswith(c['id'] + ' ') for i in range(comp.bRepBodies.count)):
                log('%s already built, skipped' % c['id'])
                continue
            old = comp.sketches.itemByName('%s route' % c['id'])
            if old:
                log('%s: leftover sketch deleted: %s' % (c['id'], old.deleteMe()))
            sk = comp.sketches.add(comp.xYConstructionPlane)
            sk.name = '%s route' % c['id']
            pts = adsk.core.ObjectCollection.create()
            for x, y, z in c.get('path', c['route']):
                p = adsk.core.Point3D.create((x + OFF[0]) / 10.0, (y + OFF[1]) / 10.0, (z + OFF[2]) / 10.0)
                p.transformBy(Pi)                                  # world -> Stage 18 iteration component space
                pts.add(p)
            spl = sk.sketchCurves.sketchFittedSplines.add(pts)
            path = comp.features.createPath(spl, False)
            inp = comp.features.pipeFeatures.createInput(path, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
            inp.sectionSize = adsk.core.ValueInput.createByReal(c['dia'] / 10.0)
            pf = comp.features.pipeFeatures.add(inp)
            pf.name = ('%s %s' % (c['id'], c['name']))[:120]
            for i in range(pf.bodies.count):
                b = pf.bodies.item(i)
                b.name = ('%s %s' % (c['id'], c['name']))[:100]
                a = _appearance(des, 'Stage 21 cable %s' % c['id'], c['colour'])
                if a:
                    b.appearance = a
            log('%s built: %d path points, d %.1f mm' % (c['id'], len(c.get('path', c['route'])), c['dia']))
        log('timeline %d' % tl.count)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


BASE_TL = 3725      # timeline length before the first Stage 21 build (2026-11-25)


def step_rollback():
    """deletes everything after BASE_TL, from the end, only if every item is a Stage 21 item (C<n> sketches / pipes and
    the Stage 21 component). Used after the first build (C1, C2 from the older routes, C3 pipe failed)."""
    log = Log('rollback')
    try:
        des = design()
        tl = des.timeline
        log('timeline %d marker %d, modified %s' % (tl.count, tl.markerPosition, doc().isModified))
        names = [tl.item(i).name for i in range(BASE_TL, tl.count)]
        log('items: %s' % names)
        ok = all(n.startswith(('C1 ', 'C2 ', 'C3 ', 'C4 ', 'C5 ', 'C6 ', 'C7 ', 'C8 ', 'C9 ')) or 'Stage 21' in n or n.endswith(' route') for n in names)
        if not ok:
            log('STOP: an item after %d is not a Stage 21 item' % BASE_TL)
            return log.text()
        for i in range(tl.count - 1, BASE_TL - 1, -1):
            it = tl.item(i)
            n = it.name
            e = it.entity
            r = e.deleteMe() if e else 'no entity'
            log('delete %d %s: %s; timeline %d' % (i, n[:60], r, tl.count))
        root = des.rootComponent
        it = root.occurrences.itemByName(S18)
        left = [o.name for o in it.component.occurrences if cname(o) == COMP]
        log('timeline %d; Stage 21 component occurrences left: %s' % (tl.count, left))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_save(label='Stage 21: cable harness for the V2.0 board, planned routes (Stage 18 iteration)'):
    log = Log('save')
    try:
        log('save "%s": %s' % (label, doc().save(label)))
    except Exception as ex:
        log('save error %s' % ex)
    return log.text()
