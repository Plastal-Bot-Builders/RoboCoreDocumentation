"""Stage 18 Fusion builder (exec'd by small MCP runner scripts). Nothing raises: every step returns a log string.

Coordinates: features are in robot frame coordinates (xr, y, z mm). The Stage 18 frame, bridge and deck components all
use the iteration's component space, where x_comp = xr - 225.6 and y, z are unchanged (Fusion internal unit = cm).
Each feature = sketch (on the component's origin plane) + extrude NEW BODY between two offsets; a group of tool bodies
is then merged into the target with ONE combine feature (the target frame has ~6,200 faces, so booleans are batched).
"""
import json
import math
import traceback
import adsk.core
import adsk.fusion

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
XC = -225.6
NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
INTERSECT = adsk.fusion.FeatureOperations.IntersectFeatureOperation


def ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    it = next(o for o in root.occurrences if o.name.startswith('RoboCore V3 – Stage 18 iteration'))
    return app, des, root, it


def comp_of(it, key):
    pref = {'frame': 'Stage 18 Frame', 'bridge': 'Stage 18 Upper bridge', 'deck': 'Stage 18 Rear deck'}[key]
    for o in it.component.occurrences:
        if o.component.name.startswith(pref):
            return o.component
    return None


def P(plane, u, v):
    """sketch-plane point (u, v) -> component model point (cm)."""
    if plane == 'YZ':
        return adsk.core.Point3D.create(0.0, u / 10.0, v / 10.0)
    if plane == 'XZ':
        return adsk.core.Point3D.create((u + XC) / 10.0, 0.0, v / 10.0)
    return adsk.core.Point3D.create((u + XC) / 10.0, v / 10.0, 0.0)


def axis_offset(plane, w):
    """model coordinate along the plane normal axis for robot value w (cm, along the + axis)."""
    if plane == 'YZ':
        return (w + XC) / 10.0
    return w / 10.0


def plane_of(comp, plane):
    return {'YZ': comp.yZConstructionPlane, 'XZ': comp.xZConstructionPlane, 'XY': comp.xYConstructionPlane}[plane]


def normal_sign(sk, plane):
    m = sk.transform
    n = adsk.core.Vector3D.create(m.getCell(0, 2), m.getCell(1, 2), m.getCell(2, 2))
    ax = {'YZ': (1, 0, 0), 'XZ': (0, 1, 0), 'XY': (0, 0, 1)}[plane]
    d = n.x * ax[0] + n.y * ax[1] + n.z * ax[2]
    return 1.0 if d > 0 else -1.0


def draw(sk, plane, loops):
    sk.isComputeDeferred = True
    for lp in loops:
        if 'c' in lp:
            c = sk.modelToSketchSpace(P(plane, lp['c'][0], lp['c'][1]))
            sk.sketchCurves.sketchCircles.addByCenterRadius(c, lp['r'] / 10.0)
        else:
            pts = [sk.modelToSketchSpace(P(plane, u, v)) for u, v in lp['pts']]
            lines = sk.sketchCurves.sketchLines
            first = None
            prev = None
            for p in pts:
                if prev is None:
                    prev = p
                    continue
                l = lines.addByTwoPoints(prev if first is None else first_end, p)
                if first is None:
                    first = l
                first_end = l.endSketchPoint
                prev = p
            lines.addByTwoPoints(first_end, first.startSketchPoint)
    sk.isComputeDeferred = False


def loop_area(lp):
    if 'c' in lp:
        return math.pi * lp['r'] ** 2
    pts = lp['pts']
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2.0


def pick_profiles(sk, groups):
    """groups: list of loop-lists drawn into this sketch; returns the profile best matching each (outer - holes)."""
    profs = [(p, p.areaProperties().area * 100.0) for p in sk.profiles]   # cm2 -> mm2
    out = []
    used = set()
    for loops in groups:
        want = loop_area(loops[0]) - sum(loop_area(h) for h in loops[1:])
        best = None
        for i, (p, a) in enumerate(profs):
            if i in used:
                continue
            if best is None or abs(a - want) < abs(profs[best][1] - want):
                best = i
        used.add(best)
        out.append((profs[best][0], profs[best][1], want))
    return out


def extrude(comp, prof, sign, plane, a, b, op, participants=None, name=None):
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(prof, op)
    s0 = sign * axis_offset(plane, a)
    s1 = sign * axis_offset(plane, b)
    lo = min(s0, s1)
    d = abs(s1 - s0)
    inp.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByReal(lo))
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(d)),
                         adsk.fusion.ExtentDirections.PositiveExtentDirection)
    if participants:
        inp.participantBodies = participants
    f = ext.add(inp)
    if name:
        f.name = name[:120]
    return f


def build_tools(comp, feats, tag):
    """One sketch per feature pair sharing plane/loops; returns list of (feature name, body)."""
    out = []
    log = []
    done = set()
    for i, f in enumerate(feats):
        if i in done:
            continue
        # pair the L/R twin: same plane, YZ twins share loops (different extent), XZ/XY twins share extent (different loops)
        twin = None
        for j in range(i + 1, len(feats)):
            g = feats[j]
            if j in done or g['plane'] != f['plane'] or g['name'][:-2] != f['name'][:-2]:
                continue
            twin = j
            break
        sk = comp.sketches.add(plane_of(comp, f['plane']))
        sk.name = ('S18 %s: %s' % (tag, f['name'][:-2] if twin is not None else f['name']))[:120]
        sign = normal_sign(sk, f['plane'])
        if f['plane'] == 'YZ' or twin is None:
            draw(sk, f['plane'], f['loops'])
            (prof, a, want), = pick_profiles(sk, [f['loops']])
            items = [(f, prof)]
            if twin is not None:
                items.append((feats[twin], prof))
        else:
            draw(sk, f['plane'], f['loops'])
            draw(sk, f['plane'], feats[twin]['loops'])
            res = pick_profiles(sk, [f['loops'], feats[twin]['loops']])
            items = [(f, res[0][0]), (feats[twin], res[1][0])]
        for ff, prof in items:
            e = extrude(comp, prof, sign, ff['plane'], ff['a'], ff['b'], NEW, name='S18 %s: %s' % (tag, ff['name']))
            for k in range(e.bodies.count):
                bd = e.bodies.item(k)
                bd.name = ('S18 tool %s' % ff['name'])[:100]
                out.append((ff['name'], bd))
            log.append('%s -> %d body, vol %.1f mm3' % (ff['name'], e.bodies.count, sum(e.bodies.item(k).volume for k in range(e.bodies.count)) * 1000))
        done.add(i)
        if twin is not None:
            done.add(twin)
    return out, log


def main_body(comp):
    best = None
    for b in comp.bRepBodies:
        if not b.name.startswith('S18 tool') and (best is None or b.volume > best.volume):
            best = b
    return best


def combine(comp, target, tools, op, name):
    coll = adsk.core.ObjectCollection.create()
    for t in tools:
        coll.add(t)
    ci = comp.features.combineFeatures.createInput(target, coll)
    ci.operation = op
    ci.isKeepToolBodies = False
    cf = comp.features.combineFeatures.add(ci)
    cf.name = name[:120]
    return cf


def feats(group_prefix, comp_key):
    F = json.load(open(S + 's18_features.json', encoding='utf-8'))
    return [f for f in F if f['comp'] == comp_key and (f['group'] == group_prefix or f['group'].startswith(group_prefix))]


def step_tools(group, comp_key='frame', tag=None):
    log = []
    try:
        app, des, root, it = ctx()
        comp = comp_of(it, comp_key)
        fl = feats(group, comp_key)
        tools, l = build_tools(comp, fl, tag or group)
        log += l
        log.append('tools %d; bodies in comp now %d; timeline %d' % (len(tools), comp.bRepBodies.count, des.timeline.count))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_wedges():
    log = []
    try:
        app, des, root, it = ctx()
        comp = comp_of(it, 'frame')
        F = json.load(open(S + 's18_features.json', encoding='utf-8'))
        A = [f for f in F if f['group'] == 'wedgeA']
        B = [f for f in F if f['group'] == 'wedgeB']
        for fa in A:
            side = fa['name'][-1]
            fb = next(f for f in B if f['name'][-1] == side)
            ska = comp.sketches.add(plane_of(comp, 'YZ'))
            ska.name = 'S18 wedge %s profile A (PCB front corner)' % side
            draw(ska, 'YZ', fa['loops'])
            (pa, _, _), = pick_profiles(ska, [fa['loops']])
            ea = extrude(comp, pa, normal_sign(ska, 'YZ'), 'YZ', fa['a'], fa['b'], NEW, name='S18 wedge %s A' % side)
            body = ea.bodies.item(0)
            body.name = 'S18 tool wedge %s' % side
            skb = comp.sketches.add(plane_of(comp, 'XZ'))
            skb.name = 'S18 wedge %s profile B (PCB front corner)' % side
            draw(skb, 'XZ', fb['loops'])
            (pb, _, _), = pick_profiles(skb, [fb['loops']])
            eb = extrude(comp, pb, normal_sign(skb, 'XZ'), 'XZ', fb['a'], fb['b'], INTERSECT, participants=[body], name='S18 wedge %s B (intersect)' % side)
            bb = [b for b in comp.bRepBodies if b.name.startswith('S18 tool wedge %s' % side)]
            log.append('wedge %s: bodies %d vol %.1f mm3' % (side, len(bb), sum(b.volume for b in bb) * 1000))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_combine(comp_key, op_name, prefix_filter, name):
    log = []
    try:
        app, des, root, it = ctx()
        comp = comp_of(it, comp_key)
        tgt = main_body(comp)
        v0 = tgt.volume * 1000
        tools = [b for b in comp.bRepBodies if b.name.startswith('S18 tool') and prefix_filter(b.name)]
        op = {'join': JOIN, 'cut': CUT}[op_name]
        cf = combine(comp, tgt, tools, op, name)
        tgt = main_body(comp)
        log.append('%s: %d tools, %s volume %.1f -> %.1f mm3, bodies now %d (%s)' % (name, len(tools), comp.name[:30], v0, tgt.volume * 1000, comp.bRepBodies.count,
                                                                                  ', '.join(b.name[:40] for b in comp.bRepBodies)))
        log.append('timeline %d' % des.timeline.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_save(desc):
    try:
        app = adsk.core.Application.get()
        return 'save %s' % app.activeDocument.save(desc)
    except Exception as ex:
        return 'save error %s' % ex


def step_bridge():
    """Bridge rework in four ordered phases (small body, so tools + combine per phase in one call)."""
    log = []
    try:
        app, des, root, it = ctx()
        comp = comp_of(it, 'bridge')
        for grp, op, label in (('bridge_join', 'join', 'fill the old lockup on the rear face'),
                               ('bridge_cut1', 'cut', 'pads above the bar where the lowered PCB sits'),
                               ('bridge_join2', 'join', 'rear PCB tabs (top z 44)'),
                               ('bridge_cut2', 'cut', 'handle opening down to z 41, PCB pilots, lower screw pilots')):
            fl = [f for f in json.load(open(S + 's18_features.json', encoding='utf-8')) if f['comp'] == 'bridge' and f['group'] == grp]
            tools, l = build_tools(comp, fl, grp)
            log += l
            tgt = main_body(comp)
            v0 = tgt.volume * 1000
            combine(comp, tgt, [b for n, b in tools], {'join': JOIN, 'cut': CUT}[op], 'Stage 18 bridge: ' + label)
            tgt = main_body(comp)
            log.append('%s: %d tools, volume %.1f -> %.1f mm3, bodies %d' % (grp, len(tools), v0, tgt.volume * 1000, comp.bRepBodies.count))
        log.append('timeline %d' % des.timeline.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_deck():
    log = []
    try:
        app, des, root, it = ctx()
        comp = comp_of(it, 'deck')
        if comp is None:
            occ = it.component.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            comp = occ.component
            comp.name = 'Stage 18 Rear deck (PETG) - Technic/M4 grid, bolted on the rear box ledges'
        F = json.load(open(S + 's18_features.json', encoding='utf-8'))
        body_f = [f for f in F if f['comp'] == 'deck' and f['group'] == 'deck_body']
        tools, l = build_tools(comp, body_f, 'deck')
        log += l
        deck = tools[0][1]
        deck.name = 'Stage 18 rear deck'
        cut_f = [f for f in F if f['comp'] == 'deck' and f['group'] == 'deck_cut']
        tools2, l2 = build_tools(comp, cut_f, 'deck counterbores')
        log += l2
        combine(comp, deck, [b for n, b in tools2], CUT, 'Stage 18 deck: M3 button head counterbores')
        deck = main_body(comp)
        deck.name = 'Stage 18 rear deck'
        try:
            br = comp_of(it, 'bridge').bRepBodies.item(0)
            if br.appearance:
                deck.appearance = br.appearance
            if br.material:
                deck.material = br.material
        except Exception as ex:
            log.append('appearance: %s' % ex)
        bb = deck.boundingBox
        log.append('deck volume %.1f mm3, faces %d, bbox xr %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
            deck.volume * 1000, deck.faces.count, bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC, bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
        log.append('timeline %d' % des.timeline.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def _W(rows, xr, y, zf):
    m = adsk.core.Matrix3D.create()
    m.setWithArray([rows[0][0], rows[0][1], rows[0][2], (xr - 676.8) / 10.0, rows[1][0], rows[1][1], rows[1][2], y / 10.0,
                    rows[2][0], rows[2][1], rows[2][2], (zf - 4.5) / 10.0, 0, 0, 0, 1])
    return m


def step_fasteners_add():
    """Pack rule (Fred buys whole packs only): add 6 x M3x10 (deck 4, line sensor 2) and 2 x M2x6 (PCB rear corners)
    inside the Stage 18 iteration. Positions are set in a SECOND call (step_fasteners_place) because addExistingComponent
    inside the shifted iteration garbles transforms."""
    log = []
    try:
        app, des, root, it = ctx()
        itc = it.component
        m310 = next(o.component for o in itc.occurrences if o.component.name.startswith('Screw ISO 7380 M3x10 button (STEP; thread-forming'))
        m26 = next(o.component for o in itc.occurrences if o.component.name.startswith('Screw ISO 7045 M2x6 pan'))
        for k in range(6):
            o = itc.occurrences.addExistingComponent(m310, adsk.core.Matrix3D.create())
            o.component  # touch
        for k in range(2):
            itc.occurrences.addExistingComponent(m26, adsk.core.Matrix3D.create())
        log.append('added 6 M3x10 + 2 M2x6; children %d; timeline %d' % (itc.occurrences.count, des.timeline.count))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_fasteners_place_and_remove():
    """Place the 8 newest pack-rule fasteners, then delete the M3x8 (4), M2x10 (2) and M2x4 (2) of the iteration only."""
    log = []
    try:
        app, des, root, it = ctx()
        itc = it.component
        occs = [itc.occurrences.item(i) for i in range(itc.occurrences.count)]
        m310 = [o for o in occs if o.component.name.startswith('Screw ISO 7380 M3x10 button (STEP; thread-forming')]
        m26 = [o for o in occs if o.component.name.startswith('Screw ISO 7045 M2x6 pan')]
        new310, new26 = m310[-6:], m26[-2:]
        up = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        down = [[1, 0, 0], [0, -1, 0], [0, 0, -1]]
        tgt = [_W(up, 31.75, -47.6, 40.2), _W(up, 31.75, -69.1, 40.2), _W(up, -31.75, -47.6, 40.2), _W(up, -31.75, -69.1, 40.2),
               _W(down, 25.5, 40.1, 14.79), _W(down, -25.5, 40.1, 14.79)]
        for o, m in zip(new310, tgt):
            o.createForAssemblyContext(it).transform2 = m
        for o, m in zip(new26, [_W(up, 30.9, -26.9, 45.5), _W(up, -30.9, -26.8, 45.5)]):
            o.createForAssemblyContext(it).transform2 = m
        des.snapshots.add()
        gone = []
        for pref in ('Screw ISO 7380 M3x8 button', 'Screw ISO 7045 M2x10 pan', 'Screw ISO 7045 M2x4 pan'):
            for o in [o for o in [itc.occurrences.item(i) for i in range(itc.occurrences.count)] if o.component.name.startswith(pref)]:
                gone.append(o.name)
                o.deleteMe()
        log.append('placed %d M3x10 + %d M2x6; removed %s' % (len(new310), len(new26), gone))
        # guard: the other robots must keep their own instances
        cnt = {}
        for o in root.allOccurrences:
            for pref in ('Screw ISO 7380 M3x8 button', 'Screw ISO 7045 M2x10 pan', 'Screw ISO 7045 M2x4 pan'):
                if o.component.name.startswith(pref):
                    cnt[pref] = cnt.get(pref, 0) + 1
        log.append('remaining instances elsewhere: %s; timeline %d' % (cnt, des.timeline.count))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_move_fasteners(moves):
    """18g: re-centre fasteners on their holes. moves = [(component prefix, (xr, y, zf) now, (xr, y, zf) new, 'up'|'down')];
    the iteration child nearest to 'now' (within 0.3 mm) is moved by its proxy transform2, then one snapshot."""
    log = []
    try:
        app, des, root, it = ctx()
        up = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        down = [[1, 0, 0], [0, -1, 0], [0, 0, -1]]
        for pref, now, new, orient in moves:
            best = None
            for o in it.childOccurrences:
                if not o.component.name.startswith(pref):
                    continue
                t = o.transform2.translation
                d = math.sqrt((t.x * 10 + 676.8 - now[0]) ** 2 + (t.y * 10 - now[1]) ** 2 + (t.z * 10 + 4.5 - now[2]) ** 2)
                if best is None or d < best[0]:
                    best = (d, o)
            if best is None or best[0] > 0.3:
                log.append('NOT FOUND %s at %s (nearest %s)' % (pref[:30], now, None if best is None else round(best[0], 3)))
                continue
            o = best[1]
            o.transform2 = _W(up if orient == 'up' else down, *new)
            t = o.transform2.translation
            log.append('%s -> xr %.2f y %.2f zf %.2f' % (o.name[:60], t.x * 10 + 676.8, t.y * 10, t.z * 10 + 4.5))
        des.snapshots.add()
        log.append('timeline %d' % des.timeline.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)
