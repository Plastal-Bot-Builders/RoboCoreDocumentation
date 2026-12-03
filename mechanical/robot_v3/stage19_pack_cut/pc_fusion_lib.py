"""Pack-cutting stage Fusion builder (exec'd by small MCP runner scripts; every step returns a log string, never raises).

Features are written in ROBOT coordinates (xr, y, z mm, frame z) like Stage 18 (plane YZ/XZ/XY, loops, extent a..b) and
land in any target component through its CURRENT world transform (proxy transform2): robot -> world (robot offset per
robot) -> component native (inverse transform). The extrusion axis must map to a native axis (all targets here are
axis-aligned, the lift arms only rotate about x and their features run along x).
Targets: tray (ball-caster tray copy, rotated 180 deg about y), the shared lift parts (arm_L, arm_R, head, jaw_L,
jaw_R: changing them changes all three robots), caster bridge copy (ball-caster), frame18 (Stage 18 iteration), frame17.
"""
import json
import math
import traceback
import adsk.core
import adsk.fusion

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
BC = (-225.6, 0.0, 0.0)          # ball-caster lift robot: world = robot + BC
TARGETS = {   # key: (fullPathName prefix of the proxy occurrence, robot -> world offset mm)
    'tray': ('Ultrasonic housing(Mirror):1', BC),
    'arm_L': ('Stage 10 Lift + gripper (tray copy):1+Stage 10 Lift arm L', BC),
    'arm_R': ('Stage 10 Lift + gripper (tray copy):1+Stage 10 Lift arm R', BC),
    'head': ('Stage 10 Lift + gripper (tray copy):1+Stage 10 Gripper head', BC),
    'jaw_L': ('Stage 10 Lift + gripper (tray copy):1+Stage 10 Jaw L', BC),
    'jaw_R': ('Stage 10 Lift + gripper (tray copy):1+Stage 10 Jaw R', BC),
    'caster_bridge': ('Stage 12 Running gear + sensors (tray copy):1+Stage 12 Front caster bridge', BC),
    'upper_bridge': ('Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1+Stage 11 Upper bridge', BC),
    'frame18': ('RoboCore V3 – Stage 18 iteration (V-wheel version):1+Stage 18 Frame', (-676.8, 0.0, -4.5)),
    'frame17': ('RoboCore V3 lift robot - V-wheel version (Stage 15):1+Stage 17 Frame', (-451.2, 0.0, 0.0)),
}
AXIS = {'YZ': (1, 0, 0), 'XZ': (0, 1, 0), 'XY': (0, 0, 1)}


def ctx():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    return app, des, des.rootComponent


def proxy(root, key):
    pref = TARGETS[key][0]
    for o in root.allOccurrences:
        if o.fullPathName.startswith(pref):
            return o
    return None


def robot_pt(plane, u, v, w):
    if plane == 'YZ':
        return (w, u, v)
    if plane == 'XZ':
        return (u, w, v)
    return (u, v, w)


class Map:
    """robot mm -> native component cm, for one target proxy."""
    def __init__(self, occ, off):
        self.m = occ.transform2.copy()
        self.inv = self.m.copy()
        self.inv.invert()
        self.off = off

    def native(self, p):
        q = adsk.core.Point3D.create((p[0] + self.off[0]) / 10.0, (p[1] + self.off[1]) / 10.0, (p[2] + self.off[2]) / 10.0)
        q.transformBy(self.inv)
        return q

    def native_axis(self, plane):
        a = AXIS[plane]
        v = adsk.core.Vector3D.create(*a)
        v.transformBy(self.inv)
        comps = (v.x, v.y, v.z)
        k = max(range(3), key=lambda i: abs(comps[i]))
        if abs(abs(comps[k]) - 1.0) > 1e-6:
            raise ValueError('feature axis %s is not axis-aligned in the target (%.3f %.3f %.3f)' % (plane, v.x, v.y, v.z))
        return k, (1.0 if comps[k] > 0 else -1.0)


def cplane(comp, k):
    return (comp.yZConstructionPlane, comp.xZConstructionPlane, comp.xYConstructionPlane)[k]


def sketch_normal_axis_sign(sk, k):
    t = sk.transform
    n = (t.getCell(0, 2), t.getCell(1, 2), t.getCell(2, 2))
    return 1.0 if n[k] > 0 else -1.0


def on_plane(mp, plane, u, v, w, k):
    """native point of robot (u, v, w) projected onto the construction plane (native coordinate k = 0), so the profile
    lies in the sketch plane and the extrude offsets are measured from it."""
    q = mp.native(robot_pt(plane, u, v, w))
    if k == 0:
        q.x = 0.0
    elif k == 1:
        q.y = 0.0
    else:
        q.z = 0.0
    return q


def draw(sk, mp, plane, loops, w, k):
    sk.isComputeDeferred = True
    for lp in loops:
        if 'c' in lp:
            c = sk.modelToSketchSpace(on_plane(mp, plane, lp['c'][0], lp['c'][1], w, k))
            sk.sketchCurves.sketchCircles.addByCenterRadius(c, lp['r'] / 10.0)
        else:
            pts = [sk.modelToSketchSpace(on_plane(mp, plane, u, v, w, k)) for u, v in lp['pts']]
            lines = sk.sketchCurves.sketchLines
            first = prev_end = None
            for i in range(1, len(pts)):
                l = lines.addByTwoPoints(pts[0] if first is None else prev_end, pts[i])
                if first is None:
                    first = l
                prev_end = l.endSketchPoint
            lines.addByTwoPoints(prev_end, first.startSketchPoint)
    sk.isComputeDeferred = False


def loop_area(lp):
    if 'c' in lp:
        return math.pi * lp['r'] ** 2
    p = lp['pts']
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2.0


def pick(sk, loops):
    want = loop_area(loops[0]) - sum(loop_area(h) for h in loops[1:])
    best = min(((p, p.areaProperties().area * 100.0) for p in sk.profiles), key=lambda t: abs(t[1] - want))
    return best


def main_body(comp):
    best = None
    for b in comp.bRepBodies:
        if not b.name.startswith('PC tool') and (best is None or b.volume > best.volume):
            best = b
    return best


def feats(group, key):
    F = json.load(open(D + 'pc_features.json', encoding='utf-8'))
    return [f for f in F if f['target'] == key and f['group'] == group]


def step_tools(group, key):
    """one sketch + new-body extrude per feature (no twin pairing: features differ per side here)."""
    log = []
    try:
        app, des, root = ctx()
        occ = proxy(root, key)
        comp = occ.component
        mp = Map(occ, TARGETS[key][1])
        for f in feats(group, key):
            k, s = mp.native_axis(f['plane'])
            sk = comp.sketches.add(cplane(comp, k))
            sk.name = ('PC %s: %s' % (group, f['name']))[:120]
            draw(sk, mp, f['plane'], f['loops'], f['a'], k)
            prof, area = pick(sk, f['loops'])
            na = mp.native(robot_pt(f['plane'], 0, 0, f['a']))
            nb = mp.native(robot_pt(f['plane'], 0, 0, f['b']))
            ca, cb = (na.x, na.y, na.z)[k], (nb.x, nb.y, nb.z)[k]
            sg = sketch_normal_axis_sign(sk, k)
            lo, hi = sorted((sg * ca, sg * cb))
            inp = comp.features.extrudeFeatures.createInput(prof, NEW)
            inp.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByReal(lo))
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(hi - lo)),
                                 adsk.fusion.ExtentDirections.PositiveExtentDirection)
            e = comp.features.extrudeFeatures.add(inp)
            e.name = ('PC %s: %s' % (group, f['name']))[:120]
            vol = 0.0
            for i in range(e.bodies.count):
                e.bodies.item(i).name = ('PC tool %s' % f['name'])[:100]
                vol += e.bodies.item(i).volume * 1000
            log.append('%s -> %d body, %.1f mm3 (profile %.1f mm2)' % (f['name'], e.bodies.count, vol, area))
        log.append('%s/%s: bodies now %d; timeline %d' % (key, group, comp.bRepBodies.count, des.timeline.count))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_combine(key, op_name, name, flt=None):
    log = []
    try:
        app, des, root = ctx()
        comp = proxy(root, key).component
        tgt = main_body(comp)
        v0 = tgt.volume * 1000
        tools = [b for b in comp.bRepBodies if b.name.startswith('PC tool') and (flt is None or flt(b.name))]
        coll = adsk.core.ObjectCollection.create()
        for t in tools:
            coll.add(t)
        ci = comp.features.combineFeatures.createInput(tgt, coll)
        ci.operation = {'join': JOIN, 'cut': CUT}[op_name]
        ci.isKeepToolBodies = False
        cf = comp.features.combineFeatures.add(ci)
        cf.name = name[:120]
        tgt = main_body(comp)
        log.append('%s: %d tools, %s %.1f -> %.1f mm3, bodies %d' % (name, len(tools), comp.name[:30], v0, tgt.volume * 1000, comp.bRepBodies.count))
        log.append('timeline %d' % des.timeline.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_save(desc):
    try:
        return 'save %s' % adsk.core.Application.get().activeDocument.save(desc)
    except Exception as ex:
        return 'save error %s' % ex


# ---------------------------------------------------------------- hardware (fasteners) in robot coordinates
LIFT = 'Stage 10 Lift + gripper (tray copy):1'
UP = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]          # native +z (head side) -> world +z
DOWN = [[1, 0, 0], [0, -1, 0], [0, 0, -1]]      # head side -> world -z
TO_PX = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]      # head side -> world +x
TO_MX = [[0, 0, -1], [0, 1, 0], [1, 0, 0]]      # head side -> world -x
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'


def wm(rows, xr, y, z, off=BC):
    m = adsk.core.Matrix3D.create()
    m.setWithArray([rows[0][0], rows[0][1], rows[0][2], (xr + off[0]) / 10.0, rows[1][0], rows[1][1], rows[1][2], (y + off[1]) / 10.0,
                    rows[2][0], rows[2][1], rows[2][2], (z + off[2]) / 10.0, 0, 0, 0, 1])
    return m


def _world(o, off=BC):
    m = o.transform2
    t = m.translation
    zc = (m.getCell(0, 2), m.getCell(1, 2), m.getCell(2, 2))
    return 'xr %.2f y %.2f z %.2f | z-axis (%.0f %.0f %.0f)' % (t.x * 10 - off[0], t.y * 10 - off[1], t.z * 10 - off[2], zc[0], zc[1], zc[2])


def step_hw_inventory():
    """read-only: every hardware child of the lift (ball-caster instance) with world pose and timeline index."""
    log = []
    try:
        app, des, root = ctx()
        lift = root.occurrences.itemByName(LIFT)
        for c in lift.childOccurrences:
            n = c.component.name
            if any(k in n for k in ('Screw', 'Nut', 'Washer', 'Bearing', 'Dowel')):
                try:
                    ti = c.nativeObject.timelineObject.index if c.nativeObject.timelineObject else -1
                except Exception:
                    ti = -2
                log.append('%-75s tl %5d | %s' % (c.name[:75], ti, _world(c)))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


KIT_TAB = 'Screw MG90S kit tab PWA2.0x8 self-tapping (comes with the servo; Pack cut: servo tabs)'
KIT_HORN = 'Screw MG90S kit horn PM2.5x4 pan (comes with the servo; Pack cut: lift arm R onto the spline)'
M310_SRC = 'Screw ISO 7380 M3x10 button (STEP; Stage 11: upper bridge to side frames)'
BRG = 'Bearing 683ZZ 3x7x3 (STEP; Stage 13 pivots)'
M314 = 'Screw ISO 7380 M3x14 button (STEP; Stage 10: lift pivots'
NYLOC = 'Nut ISO 10511 M3 nyloc (STEP; Stage 10 pivots)'


def _import(app, parent, fname, name):
    occs = parent.occurrences
    have = next((o for o in occs if o.component.name == name), None)
    if have:
        return have.component, False
    before = set(o.name for o in occs)
    opts = app.importManager.createSTEPImportOptions(HW + fname)
    try:
        app.importManager.importToTarget(opts, parent)
    except RuntimeError as e:
        if 'results' not in str(e):
            raise
    new = [o for o in occs if o.name not in before][0]
    new.component.name = name
    return new.component, True


def _find_comp(des, prefix):
    for c in des.allComponents:
        if c.name.startswith(prefix):
            return c
    return None


def step_hw_lift_add():
    """call 1 of 2: kit screws imported into the shared lift component + new instances (placed in call 2)."""
    log = []
    try:
        app, des, root = ctx()
        lift = root.occurrences.itemByName(LIFT)
        lc = lift.component
        I = adsk.core.Matrix3D.create()
        tab, new_tab = _import(app, lc, 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step', KIT_TAB)
        horn, new_horn = _import(app, lc, 'Screw_MG90S_kit_horn_PM2.5x4_pan.step', KIT_HORN)
        for k in range(3 if new_tab else 4):
            lc.occurrences.addExistingComponent(tab, I)
        if not new_horn:
            lc.occurrences.addExistingComponent(horn, I)
        brg = _find_comp(des, BRG)
        m314 = _find_comp(des, M314)
        nyl = _find_comp(des, NYLOC)
        m310 = _find_comp(des, M310_SRC)
        for c, n in ((brg, 1), (m314, 1), (nyl, 1), (m310, 3)):
            for k in range(n):
                lc.occurrences.addExistingComponent(c, I)
        log.append('added: kit tab x4 (%s), kit horn x1 (%s), 683ZZ, M3x14, nyloc, 3 x M3x10; lift children %d; timeline %d' % (
            'imported' if new_tab else 'existing', 'imported' if new_horn else 'existing', lc.occurrences.count, des.timeline.count))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


OLD_LIFT = ('Bearing MR85ZZ 5x8x2.5', 'Dowel ISO 2338', 'Screw ISO 7380 M3x40 button', 'Nut ISO 4032 M3', 'Screw ISO 7380 M3x8 button',
            'Screw ISO 7045 M2x10 pan', 'Washer DIN 9021', 'Screw ISO 7045 M2x4 pan')


def _tl(o):
    try:
        t = o.nativeObject.timelineObject if o.nativeObject else o.timelineObject
        return t.index if t else -1
    except Exception:
        return -1


def _nearest(cands, xr, y, z, off=BC):
    best = None
    for o in cands:
        t = o.transform2.translation
        d = math.sqrt((t.x * 10 - off[0] - xr) ** 2 + (t.y * 10 - off[1] - y) ** 2 + (t.z * 10 - off[2] - z) ** 2)
        if best is None or d < best[0]:
            best = (d, o)
    return best


def step_hw_lift_place_and_remove(dry=False):
    """call 2 of 2. Moves the newest instances of each new component onto their places (world poses of the ball-caster
    instance, robot coordinates), re-purposes the two oldest M2x6 'servo tab' instances as the jaw R horn screws, and deletes
    the parts outside the pack (MR85ZZ, dowel, M3x40 + nut, M3x8 stub, M2x10 + washer, M2x4 horn centre screw) and the other
    four M2x6 servo-tab instances -- newest first, so a CopyPaste chain never cascades onto a part we keep.
    AS RUN (3 Nov): the two oldest M2x6 (:4/:5) were the LIFT servo tab screws, held to the chassis by the root rigid
    group 'RG Stage 10 chassis (tray copy, lift servo, left bearing, tab + P2 screws)', so their move to the horn holes
    reverted on the position capture, while :6/:7 (already in the horn holes) were deleted. Fixed by runners/
    run_19b_fix2.py (delete :4/:5) and run_19b_fix3.py (fresh M2x6 model 'Screw 2 mm self-tapper, salvaged ...' x2 at
    the horn holes + rigid group with jaw R). Lesson: check root-level rigid groups before moving old occurrences."""
    log = []
    try:
        app, des, root = ctx()
        lift = root.occurrences.itemByName(LIFT)
        kids = list(lift.childOccurrences)
        by = lambda pref: sorted([c for c in kids if c.component.name.startswith(pref)], key=_tl)
        # P2 left pivot hardware = templates for P1 left (same x layout: bearing x -32..-29, head on it, nyloc inside)
        brgs, m314s, nyls = by(BRG), by(M314), by(NYLOC)
        d, p2b = _nearest(brgs[:-1], -30.5, 64.9, 59.0)
        log.append('P2 left bearing template %s (%.2f mm off): %s' % (p2b.name, d, _world(p2b)))
        d, p2s = _nearest(m314s[:-1], -32.0, 64.9, 59.0)
        log.append('P2 left screw template %s (%.2f): %s' % (p2s.name, d, _world(p2s)))
        d, p2n = _nearest(nyls[:-1], -23.5, 64.9, 59.0)
        log.append('P2 left nyloc template %s (%.2f): %s' % (p2n.name, d, _world(p2n)))

        def moved(tpl, y, z, x=None):
            m = tpl.transform2.copy()
            t = m.translation
            m.translation = adsk.core.Vector3D.create(t.x if x is None else (x + BC[0]) / 10.0, (y + BC[1]) / 10.0, (z + BC[2]) / 10.0)
            return m
        stub_old = by('Screw ISO 7380 M3x8 button')
        place = [  # (instance, world matrix, label)
            (brgs[-1], moved(p2b, 64.0, 77.0), '683ZZ P1 left (arm L pocket)'),
            (m314s[-1], moved(p2s, 64.0, 77.0), 'M3x14 P1 left'),
            (nyls[-1], moved(p2n, 64.0, 77.0, x=-23.5 if _world(p2n).find('(1 0 0)') >= 0 else None), 'nyloc P1 left'),
        ]
        m310 = by(M310_SRC)[-3:]
        if stub_old:
            low = stub_old[0].transform2.copy()
            log.append('old jaw R stub: %s' % _world(stub_old[0]))
        else:
            low = wm(DOWN, 10.0, 141.8, 84.84)
        lowL = low.copy()
        tt = lowL.translation
        lowL.translation = adsk.core.Vector3D.create((-10.0 + BC[0]) / 10.0, tt.y, tt.z)
        place += [(m310[0], lowL, 'M3x10 jaw L lower stub'), (m310[1], low, 'M3x10 jaw R stub'),
                  (m310[2], wm(UP, -10.0, 141.8, 117.5), 'M3x10 jaw L upper stub (from the top)')]
        horn = by(KIT_HORN)
        place.append((horn[-1], wm(TO_PX, 27.4, 64.0, 77.0), 'kit M2.5x4 arm R onto the spline'))
        tabs = by(KIT_TAB)[-4:]
        place += [(tabs[0], wm(TO_MX, 12.0, 44.7, 77.0), 'kit tab lift servo front'), (tabs[1], wm(TO_MX, 12.0, 72.5, 77.0), 'kit tab lift servo rear'),
                  (tabs[2], wm(UP, 10.0, 133.3, 126.7), 'kit tab gripper servo front'), (tabs[3], wm(UP, 10.0, 161.1, 126.7), 'kit tab gripper servo rear')]
        m26 = by('Screw ISO 7045 M2x6 pan')
        keep, drop26 = m26[:2], m26[2:]
        place += [(keep[0], wm(UP, 15.66, 148.76, 112.6), 'M2x6 jaw R horn screw 1 (salvaged 2 mm self-tapper)'),
                  (keep[1], wm(UP, 18.18, 151.87, 112.6), 'M2x6 jaw R horn screw 2 (salvaged 2 mm self-tapper)')]
        for o, m, lab in place:
            log.append('%-50s <- %s' % (lab, o.name[:60]))
            if not dry:
                o.transform2 = m
        drop = [c for c in kids if any(c.component.name.startswith(p) for p in OLD_LIFT)] + drop26
        drop = sorted(drop, key=_tl, reverse=True)
        log.append('delete (newest first): %s' % [(c.name[:40], _tl(c)) for c in drop])
        if not dry:
            des.snapshots.add()
            before = len(list(lift.childOccurrences))
            for c in drop:
                n0 = len(list(lift.childOccurrences))
                c.nativeObject.deleteMe() if c.nativeObject else c.deleteMe()
                n1 = len(list(lift.childOccurrences))
                if n0 - n1 != 1:
                    log.append('  !! deleting %s removed %d occurrences' % (c.name[:40], n0 - n1))
            log.append('lift children %d -> %d; timeline %d' % (before, len(list(lift.childOccurrences)), des.timeline.count))
            for o, m, lab in place:
                log.append('  %-50s %s' % (lab, _world(o)))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


BC_SWAPS = [   # (parent root occurrence, old prefix, new component prefix, [(xr, y, z, rows)])
    ('Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1', 'Screw ISO 7045 M2x4 pan', 'Screw ISO 7045 M2x6 pan (STEP; servo tabs into the plate inserts)',
     [(30.85, -26.95, 53.5, UP), (-30.95, -26.8, 53.5, UP)]),
    ('Stage 12 Running gear + sensors (tray copy):1', 'Screw ISO 7045 M2x8 pan', 'Screw ISO 7380 M3x10 button (STEP; thread-forming',
     [(25.8, 40.1, 10.5, DOWN), (-25.8, 40.1, 10.5, DOWN)]),
    ('Stage 12 Running gear + sensors (tray copy):1', 'Screw ISO 7380 M3x8 button', 'Screw ISO 7380 M3x10 button (STEP; thread-forming',
     [(44.0, 67.0, 10.5, DOWN), (44.0, 79.0, 10.5, DOWN), (-44.0, 67.0, 10.5, DOWN), (-44.0, 79.0, 10.5, DOWN)]),
]


def step_hw_bc_add():
    """call 1 of 2 (ball-caster Stage 11 / Stage 12 parents, shared with the Stage 17 V-wheel version): new instances."""
    log = []
    try:
        app, des, root = ctx()
        I = adsk.core.Matrix3D.create()
        for parent, old, newc, places in BC_SWAPS:
            p = root.occurrences.itemByName(parent)
            comp = _find_comp(des, newc)
            for _ in places:
                p.component.occurrences.addExistingComponent(comp, I)
            log.append('%s: +%d x %s' % (parent[:20], len(places), comp.name[:40]))
        log.append('timeline %d' % des.timeline.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_hw_bc_place_and_remove(dry=False):
    log = []
    try:
        app, des, root = ctx()
        done = {}
        for parent, old, newc, places in BC_SWAPS:
            p = root.occurrences.itemByName(parent)
            kids = list(p.childOccurrences)
            news = sorted([c for c in kids if c.component.name.startswith(newc)], key=_tl)
            k0 = done.get((parent, newc), 0)
            use = news[len(news) - sum(len(s[3]) for s in BC_SWAPS if s[0] == parent and s[2] == newc) + k0:][:len(places)]
            done[(parent, newc)] = k0 + len(places)
            for o, (x, y, z, rows) in zip(use, places):
                log.append('%-40s -> (%.2f, %.2f, %.2f)' % (o.name[:40], x, y, z))
                if not dry:
                    o.transform2 = wm(rows, x, y, z)
            olds = sorted([c for c in kids if c.component.name.startswith(old)], key=_tl, reverse=True)
            log.append('  delete %s' % [c.name[:40] for c in olds])
            if not dry:
                for c in olds:
                    (c.nativeObject or c).deleteMe()
        if not dry:
            des.snapshots.add()
        log.append('timeline %d' % des.timeline.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)


def step_delete_timeline(names):
    """delete my own timeline items by exact name, last first (only items created by this session's scripts)."""
    log = []
    try:
        app, des, root = ctx()
        tl = des.timeline
        items = [(i, tl.item(i)) for i in range(tl.count) if tl.item(i).name in names]
        for i, it in sorted(items, key=lambda t: -t[0]):
            e = it.entity
            log.append('delete %d %s: %s' % (i, it.name[:70], e.deleteMe() if e else 'no entity'))
        log.append('timeline %d' % tl.count)
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    return '\n'.join(log)
