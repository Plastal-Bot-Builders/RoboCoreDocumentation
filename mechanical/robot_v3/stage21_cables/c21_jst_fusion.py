"""Stage 21b Fusion steps: the JST motor leads wire by wire (c21_jst.json) in the Stage 18 iteration of "RoboCore V3 Robot".
  prune   deletes the Stage 21 tubes this replaces: C1 and C2 (single tubes) and C5 (re-routed to make room for C2's
          ribbon), with their route sketches - only those named items inside the Stage 21 component
  c5      rebuilds C5 on its new route (c21_fusion_build.step_build fed a copy of c21_harness.json without C1/C2)
  jst     new component "Stage 21b JST motor leads (PH 2.0 to SH 1.0, reversed)": per lead a natural-nylon PHR-6 plug
          body, a SHR-06V-S plug body and six d 0.8 wires coloured by function
  verify  read-only body list + timeline health;  save  labelled save
Each step logs to logs/c21_b_<step>.log and never raises. Document addressed by name; no imports; nothing moved.
Runner (MCP): def run(_context):
                  g = {}; exec(open('<this file>', encoding='utf-8').read(), g); print(g['step_prune']())"""
import json
import traceback
import adsk.core
import adsk.fusion

H = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage21_cables/'
G = {}
exec(open(H + 'c21_fusion_build.py', encoding='utf-8').read(), G)
COMP_B = 'Stage 21b JST motor leads (PH 2.0 to SH 1.0, reversed)'
OFF = G['OFF']


def Log(step):
    return G['Log']('b_' + step)


def ctx():
    des = G['design']()
    it = des.rootComponent.occurrences.itemByName(G['S18'])
    Pi = it.transform2.copy()
    Pi.invert()
    return des, it, Pi


def native(p, Pi):
    q = adsk.core.Point3D.create((p[0] + OFF[0]) / 10.0, (p[1] + OFF[1]) / 10.0, (p[2] + OFF[2]) / 10.0)
    q.transformBy(Pi)
    return q


def step_prune():
    log = Log('prune')
    try:
        des, it, Pi = ctx()
        co = next(o for o in it.component.occurrences if G['cname'](o) == G['COMP'])
        comp = co.component
        log('timeline %d, modified %s' % (des.timeline.count, G['doc']().isModified))
        for cid in ('C1', 'C2', 'C5'):
            for i in range(comp.features.pipeFeatures.count - 1, -1, -1):
                f = comp.features.pipeFeatures.item(i)
                if f.name.startswith(cid + ' '):
                    n = f.name
                    log('delete pipe %s: %s' % (n[:50], f.deleteMe()))
            sk = comp.sketches.itemByName('%s route' % cid)
            if sk:
                log('delete sketch %s route: %s' % (cid, sk.deleteMe()))
        log('bodies left: %s' % [comp.bRepBodies.item(i).name[:20] for i in range(comp.bRepBodies.count)])
        log('timeline %d' % des.timeline.count)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_c5():
    J = json.load(open(H + 'c21_harness.json', encoding='utf-8'))
    keep = [c for c in J['cables'] if c['id'] not in ('C1', 'C2')]
    open(H + 'work/c21_harness_noC1C2.json', 'w', encoding='utf-8').write(json.dumps(dict(J, cables=keep)))
    src = open(H + 'c21_fusion_build.py', encoding='utf-8').read().replace("H + 'c21_harness.json'", "H + 'work/c21_harness_noC1C2.json'")
    g = {}
    exec(src, g)
    return g['step_build']()


def step_jst():
    log = Log('jst')
    try:
        des, it, Pi = ctx()
        s18c = it.component
        tl = des.timeline
        log('timeline %d, modified %s' % (tl.count, G['doc']().isModified))
        co = next((o for o in s18c.occurrences if G['cname'](o) == COMP_B), None)
        if co is None:
            co = s18c.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            co.component.name = COMP_B
        else:
            log('resuming in the existing component')
        comp = co.component
        J = json.load(open(H + 'c21_jst.json', encoding='utf-8'))
        names = lambda: [comp.bRepBodies.item(i).name for i in range(comp.bRepBodies.count)]
        if not any(n.startswith('JST') for n in names()):
            tbm = adsk.fusion.TemporaryBRepManager.get()
            boxes = []
            for ld in J['leads']:
                for pl in ld['plugs']:
                    lo, hi = pl['lo'], pl['hi']
                    c = native([(lo[i] + hi[i]) / 2 for i in range(3)], Pi)
                    ax = adsk.core.Vector3D.create(1, 0, 0)
                    ay = adsk.core.Vector3D.create(0, 1, 0)
                    ax.transformBy(Pi)
                    ay.transformBy(Pi)
                    obb = adsk.core.OrientedBoundingBox3D.create(c, ax, ay, (hi[0] - lo[0]) / 10.0, (hi[1] - lo[1]) / 10.0, (hi[2] - lo[2]) / 10.0)
                    boxes.append((pl['name'], tbm.createBox(obb)))
            bf = comp.features.baseFeatures.add()
            bf.startEdit()
            try:
                for n, b in boxes:
                    comp.bRepBodies.add(b, bf).name = n
            finally:
                bf.finishEdit()
            bf.name = 'Stage 21b JST plug housings (PHR-6, SHR-06V-S)'
            a = G['_appearance'](des, 'Stage 21b JST housing (natural nylon)', (235, 232, 222))
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                if b.name.startswith('JST') and a:
                    b.appearance = a
            log('plug housings: %d' % len(boxes))
        for ld in J['leads']:
            for w in ld['wires']:
                name = '%s wire %d %s (board pin %d, motor pin %d)' % (ld['id'], w['board_pin'], w['func'], w['board_pin'], w['motor_pin'])
                key = '%s wire %d ' % (ld['id'], w['board_pin'])
                if any(n.startswith(key) for n in names()):
                    log('%s already built' % key)
                    continue
                skn = '%s wire %d path' % (ld['id'], w['board_pin'])
                old = comp.sketches.itemByName(skn)
                if old:
                    old.deleteMe()
                sk = comp.sketches.add(comp.xYConstructionPlane)
                sk.name = skn
                pts = adsk.core.ObjectCollection.create()
                for p in w['path']:
                    pts.add(native(p, Pi))
                spl = sk.sketchCurves.sketchFittedSplines.add(pts)
                inp = comp.features.pipeFeatures.createInput(comp.features.createPath(spl, False),
                                                             adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
                inp.sectionSize = adsk.core.ValueInput.createByReal(J['wire_d'] / 10.0)
                pf = comp.features.pipeFeatures.add(inp)
                pf.name = name[:120]
                a = G['_appearance'](des, 'Stage 21b wire %s' % w['func'], w['colour'])
                for i in range(pf.bodies.count):
                    pf.bodies.item(i).name = name[:100]
                    if a:
                        pf.bodies.item(i).appearance = a
                log('%s: %d points' % (name, len(w['path'])))
        log('timeline %d' % tl.count)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_reset_wires():
    """deletes the wire pipes and wire path sketches of the Stage 21b component (plug housings stay), so all wires
    can be rebuilt from the evenly spaced points of c21_jst.json."""
    log = Log('reset')
    try:
        des, it, Pi = ctx()
        co = next(o for o in it.component.occurrences if G['cname'](o) == COMP_B)
        comp = co.component
        for i in range(comp.features.pipeFeatures.count - 1, -1, -1):
            f = comp.features.pipeFeatures.item(i)
            if ' wire ' in f.name:
                n = f.name
                log('delete pipe %s: %s' % (n[:50], f.deleteMe()))
        for i in range(comp.sketches.count - 1, -1, -1):
            sk = comp.sketches.item(i)
            if ' wire ' in sk.name and sk.name.endswith(' path'):
                n = sk.name
                log('delete sketch %s: %s' % (n, sk.deleteMe()))
        log('bodies left: %s; timeline %d' % ([comp.bRepBodies.item(i).name[:30] for i in range(comp.bRepBodies.count)], des.timeline.count))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


COMP_C = 'Stage 21c servo and sensor leads wire by wire (DuPont)'


def step_prune_c6_c9():
    """deletes the single tubes C6-C9 (and their route sketches) that Stage 21c replaces."""
    log = Log('prune_c6_c9')
    try:
        des, it, Pi = ctx()
        comp = next(o for o in it.component.occurrences if G['cname'](o) == G['COMP']).component
        for cid in ('C6', 'C7', 'C8', 'C9'):
            for i in range(comp.features.pipeFeatures.count - 1, -1, -1):
                f = comp.features.pipeFeatures.item(i)
                if f.name.startswith(cid + ' '):
                    n = f.name
                    log('delete pipe %s: %s' % (n[:50], f.deleteMe()))
            sk = comp.sketches.itemByName('%s route' % cid)
            if sk:
                log('delete sketch %s route: %s' % (cid, sk.deleteMe()))
        log('bodies left: %s; timeline %d' % ([comp.bRepBodies.item(i).name[:20] for i in range(comp.bRepBodies.count)], des.timeline.count))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_wires():
    """Stage 21c: servo and sensor leads from c21_wires.json (DuPont housings incl. oriented ones, wires per lead d)."""
    log = Log('wires')
    try:
        des, it, Pi = ctx()
        s18c = it.component
        tl = des.timeline
        log('timeline %d, modified %s' % (tl.count, G['doc']().isModified))
        co = next((o for o in s18c.occurrences if G['cname'](o) == COMP_C), None)
        if co is None:
            co = s18c.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            co.component.name = COMP_C
        else:
            log('resuming in the existing component')
        comp = co.component
        J = json.load(open(H + 'c21_wires.json', encoding='utf-8'))
        names = lambda: [comp.bRepBodies.item(i).name for i in range(comp.bRepBodies.count)]
        if not any(n.startswith('DuPont') for n in names()):
            tbm = adsk.fusion.TemporaryBRepManager.get()
            boxes = []
            for ld in J['leads']:
                for pl in ld['plugs']:
                    if 'lo' in pl:
                        lo, hi = pl['lo'], pl['hi']
                        cen, A, sz = [(lo[i] + hi[i]) / 2 for i in range(3)], [[1, 0, 0], [0, 1, 0]], [hi[i] - lo[i] for i in range(3)]
                    else:
                        cen, A, sz = pl['centre'], pl['axes'][:2], pl['size']
                    ax = adsk.core.Vector3D.create(*A[0])
                    ay = adsk.core.Vector3D.create(*A[1])
                    ax.transformBy(Pi)
                    ay.transformBy(Pi)
                    obb = adsk.core.OrientedBoundingBox3D.create(native(cen, Pi), ax, ay, sz[0] / 10.0, sz[1] / 10.0, sz[2] / 10.0)
                    boxes.append(('%s %s' % (pl['name'], ld['id']) if 'inline' in pl['name'] else pl['name'], tbm.createBox(obb)))
            bf = comp.features.baseFeatures.add()
            bf.startEdit()
            try:
                for n, b in boxes:
                    comp.bRepBodies.add(b, bf).name = n
            finally:
                bf.finishEdit()
            bf.name = 'Stage 21c DuPont housings'
            a = G['_appearance'](des, 'Stage 21c DuPont housing (black)', (35, 35, 35))
            for i in range(comp.bRepBodies.count):
                b = comp.bRepBodies.item(i)
                if b.name.startswith('DuPont') and a:
                    b.appearance = a
            log('housings: %d' % len(boxes))
        for ld in J['leads']:
            for w in ld['wires']:
                key = '%s wire %d ' % (ld['id'], w['device_pin'])
                name = '%s%s (board pin %d %s)' % (key, w['func'], w['board_pin'], w['board_func'])
                if any(n.startswith(key) for n in names()):
                    log('%s already built' % key)
                    continue
                skn = '%s wire %d path' % (ld['id'], w['device_pin'])
                old = comp.sketches.itemByName(skn)
                if old:
                    old.deleteMe()
                sk = comp.sketches.add(comp.xYConstructionPlane)
                sk.name = skn
                pts = adsk.core.ObjectCollection.create()
                for p in w['path']:
                    pts.add(native(p, Pi))
                spl = sk.sketchCurves.sketchFittedSplines.add(pts)
                inp = comp.features.pipeFeatures.createInput(comp.features.createPath(spl, False),
                                                             adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
                inp.sectionSize = adsk.core.ValueInput.createByReal(ld['wire_d'] / 10.0)
                pf = comp.features.pipeFeatures.add(inp)
                pf.name = name[:120]
                a = G['_appearance'](des, 'Stage 21c wire rgb %d %d %d' % tuple(w['colour']), w['colour'])
                for i in range(pf.bodies.count):
                    pf.bodies.item(i).name = name[:100]
                    if a:
                        pf.bodies.item(i).appearance = a
                log('%s: %d points' % (name, len(w['path'])))
        log('timeline %d' % tl.count)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_redo_servo_leads():
    """Fred 25 Nov: servo leads must leave the MG90S wire stubs. Deletes the C6 / C7 wire pipes + path sketches of
    Stage 21c and replaces the C7 inline plug body inside the housings base feature (new orientation); step_wires then
    rebuilds C6 / C7 from c21_wires.json (C8, C9 and the other housings are kept)."""
    log = Log('redo_servo')
    try:
        des, it, Pi = ctx()
        comp = next(o for o in it.component.occurrences if G['cname'](o) == COMP_C).component
        for i in range(comp.features.pipeFeatures.count - 1, -1, -1):
            f = comp.features.pipeFeatures.item(i)
            if f.name.startswith(('C6 wire ', 'C7 wire ')):
                n = f.name
                log('delete pipe %s: %s' % (n[:40], f.deleteMe()))
        for i in range(comp.sketches.count - 1, -1, -1):
            sk = comp.sketches.item(i)
            if sk.name.startswith(('C6 wire ', 'C7 wire ')):
                n = sk.name
                log('delete sketch %s: %s' % (n, sk.deleteMe()))
        J = json.load(open(H + 'c21_wires.json', encoding='utf-8'))
        pl = next(p for ld in J['leads'] if ld['id'] == 'C7' for p in ld['plugs'] if 'inline' in p['name'])
        ax = adsk.core.Vector3D.create(*pl['axes'][0])
        ay = adsk.core.Vector3D.create(*pl['axes'][1])
        ax.transformBy(Pi)
        ay.transformBy(Pi)
        box = adsk.fusion.TemporaryBRepManager.get().createBox(adsk.core.OrientedBoundingBox3D.create(
            native(pl['centre'], Pi), ax, ay, pl['size'][0] / 10.0, pl['size'][1] / 10.0, pl['size'][2] / 10.0))
        bf = comp.features.baseFeatures.itemByName('Stage 21c DuPont housings')
        bf.startEdit()
        try:
            for i in range(bf.bodies.count - 1, -1, -1):
                b = bf.bodies.item(i)
                if b.name.startswith('DuPont inline'):
                    log('old inline plug deleted: %s' % b.deleteMe())
            nb = comp.bRepBodies.add(box, bf)
            nb.name = pl['name'] + ' C7'
        finally:
            bf.finishEdit()
        a = G['_appearance'](des, 'Stage 21c DuPont housing (black)', (35, 35, 35))
        for i in range(comp.bRepBodies.count):
            b = comp.bRepBodies.item(i)
            if b.name.startswith('DuPont inline') and a:
                b.appearance = a
        log('bodies %d, timeline %d' % (comp.bRepBodies.count, des.timeline.count))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_verify():
    log = Log('verify')
    try:
        des, it, Pi = ctx()
        for cname in (G['COMP'], COMP_B, COMP_C):
            co = next((o for o in it.childOccurrences if G['cname'](o) == cname), None)
            if co is None:
                log('%s: missing' % cname)
                continue
            log('%s: %d bodies' % (cname, co.bRepBodies.count))
            for b in co.bRepBodies:
                bb = b.boundingBox
                log('  %-58s %7.1f mm3  x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (
                    b.name[:58], b.volume * 1000, bb.minPoint.x * 10 - OFF[0], bb.maxPoint.x * 10 - OFF[0], bb.minPoint.y * 10 - OFF[1],
                    bb.maxPoint.y * 10 - OFF[1], bb.minPoint.z * 10 - OFF[2], bb.maxPoint.z * 10 - OFF[2]))
        tl = des.timeline
        bad = []
        for i in range(G['BASE_TL'], tl.count):
            try:
                if tl.item(i).healthState not in (0, 5):
                    bad.append((i, tl.item(i).name[:50], tl.item(i).healthState))
            except Exception:
                pass
        log('timeline %d, unhealthy Stage 21 items: %s, modified %s' % (tl.count, bad, G['doc']().isModified))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_save(label='Stage 21b: JST motor leads wire by wire (PH 2.0 to SH 1.0, reversed), C5 re-routed'):
    return G['step_save'](label)
