"""Stage 20 Fusion steps (exec'd by small MCP runners; every step logs to logs/p20_<step>.log and never raises).
  holder       - two append-only sketch + JOIN extrudes (p20_features.json) in the SHARED component
                 'Stage 11 Battery cradle (tray copy, PETG)' -> ball-caster robot, Stage 18 iteration and the frozen
                 Stage 17 all get the holder. Expects timeline 3713 and an unmodified doc (stops otherwise).
  board_import - imports the placeholder board STEP into the Stage 11 parent (ball-caster + Stage 17) and adds an instance
                 of the same component to the Stage 18 iteration component. No transforms here (Fusion loses transforms
                 set in the same call as an import).
  board_place  - places the board in every context from the cradle proxy of that context (board pose relative to the
                 cradle from p20_features.json), captures the positions.
  verify       - read-only: board + cradle boxes in robot coordinates for all three robots, cradle body count/volume.
  save         - saves with a label.
Robot coordinates = world - offset (ball-caster -225.6/0/0, Stage 17 -451.2/0/0, Stage 18 -676.8/0/-4.5)."""
import json
import time
import traceback
import adsk.core
import adsk.fusion

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage20_protection_board/'
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
BOARD_STEP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/Protection_board_1S_DW01_4x8205A_PLACEHOLDER.step'
BOARD_NAME = 'Protection board 1S DW01 + 4x8205A (PLACEHOLDER 40x8, not measured; Stage 20, in the cradle rear holder)'
CRADLE = 'Stage 11 Battery cradle (tray copy, PETG)'
S11 = 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1'
S15 = 'RoboCore V3 lift robot - V-wheel version (Stage 15):1'
S18 = 'RoboCore V3 – Stage 18 iteration (V-wheel version):1'
CTX = {  # robot: (path of the parent occurrence that holds the cradle + board, robot -> world offset mm)
    'bc': ([S11], (-225.6, 0.0, 0.0)),
    's17': ([S15, 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy):2'], (-451.2, 0.0, 0.0)),
    's18': ([S18], (-676.8, 0.0, -4.5)),
}
EXPECT_TL = 3713
F = json.load(open(D + 'p20_features.json', encoding='utf-8'))
L = {}
exec(open(LIB, encoding='utf-8').read(), L)


class Log:
    def __init__(self, step):
        self.fn = D + 'logs/p20_%s.log' % step
        open(self.fn, 'w', encoding='utf-8').write('')
        self.t0 = time.time()

    def __call__(self, s):
        with open(self.fn, 'a', encoding='utf-8') as f:
            f.write('[%5.0f s] %s\n' % (time.time() - self.t0, s))

    def text(self):
        return open(self.fn, encoding='utf-8').read()


DOC_NAME = 'RoboCore V3 Robot'


def v3_doc():
    """the V3 document by name (it need not be the active one: other work may have another document in front)."""
    app = adsk.core.Application.get()
    for i in range(app.documents.count):
        d = app.documents.item(i)
        if d.name == DOC_NAME or d.name.startswith(DOC_NAME + ' '):
            return d
    raise RuntimeError('document %s is not open' % DOC_NAME)


def ctx():
    app = adsk.core.Application.get()
    doc = v3_doc()
    des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    return app, des, des.rootComponent


def parent_occ(root, robot):
    path = CTX[robot][0]
    o = root.occurrences.itemByName(path[0])
    for name in path[1:]:
        o = next(c for c in o.childOccurrences if c.name == name)
    return o


def cname(o):
    try:
        return o.component.name
    except Exception:          # broken external reference (e.g. the RoboCore_V2 PCB xref)
        return ''


def child(occ, comp_name):
    return next((c for c in occ.childOccurrences if cname(c) == comp_name), None)


def robot_box(occ, off):
    bb = None
    for b in occ.bRepBodies:
        if bb is None:
            bb = b.boundingBox
        else:
            bb.combine(b.boundingBox)
    for c in occ.childOccurrences:
        for b in c.bRepBodies:
            if bb is None:
                bb = b.boundingBox
            else:
                bb.combine(b.boundingBox)
    if bb is None:
        return 'no bodies'
    return '[%.2f..%.2f, %.2f..%.2f, %.2f..%.2f]' % (bb.minPoint.x * 10 - off[0], bb.maxPoint.x * 10 - off[0], bb.minPoint.y * 10 - off[1],
                                                    bb.maxPoint.y * 10 - off[1], bb.minPoint.z * 10 - off[2], bb.maxPoint.z * 10 - off[2])


def step_holder():
    log = Log('holder')
    try:
        app, des, root = ctx()
        tl = des.timeline
        log('timeline %d modified %s' % (tl.count, v3_doc().isModified))
        if tl.count != EXPECT_TL or v3_doc().isModified:
            log('STOP: the design changed since the Stage 20 survey (expected timeline %d, unmodified); re-inspect first' % EXPECT_TL)
            return log.text()
        cr = child(parent_occ(root, 'bc'), CRADLE)
        comp = cr.component
        if any(f.name.startswith('Stage 20') for f in comp.features.extrudeFeatures):
            log('STOP: Stage 20 features already in the cradle')
            return log.text()
        body = L['main_body'](comp)
        v0 = body.volume * 1000
        log('cradle body "%s" %.1f mm3, bodies %d' % (body.name, v0, comp.bRepBodies.count))
        mp = L['Map'](cr, CTX['bc'][1])
        for f in F['features']:
            k, s = mp.native_axis(f['plane'])
            sk = comp.sketches.add(L['cplane'](comp, k))
            sk.name = f['name'].replace('Stage 20 holder', 'Stage 20 sketch')[:120]
            L['draw'](sk, mp, f['plane'], f['loops'], f['a'], k)
            profs = adsk.core.ObjectCollection.create()
            area = 0.0
            for i in range(sk.profiles.count):
                profs.add(sk.profiles.item(i))
                area += sk.profiles.item(i).areaProperties().area * 100
            want = sum(L['loop_area'](lp) for lp in f['loops'])
            log('%s: %d profiles, %.2f mm2 (expected %.2f)' % (sk.name[:60], sk.profiles.count, area, want))
            if sk.profiles.count != len(f['loops']) or abs(area - want) > 0.05 * want:
                log('STOP: profile mismatch; sketch left in place, nothing extruded')
                return log.text()
            na = mp.native(L['robot_pt'](f['plane'], 0, 0, f['a']))
            nb = mp.native(L['robot_pt'](f['plane'], 0, 0, f['b']))
            ca, cb = (na.x, na.y, na.z)[k], (nb.x, nb.y, nb.z)[k]
            sg = L['sketch_normal_axis_sign'](sk, k)
            lo, hi = sorted((sg * ca, sg * cb))
            inp = comp.features.extrudeFeatures.createInput(profs, L['JOIN'])
            inp.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByReal(lo))
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(hi - lo)),
                                 adsk.fusion.ExtentDirections.PositiveExtentDirection)
            inp.participantBodies = [L['main_body'](comp)]
            e = comp.features.extrudeFeatures.add(inp)
            e.name = f['name'][:120]
            b = L['main_body'](comp)
            log('  -> %s: cradle %.1f mm3, bodies %d, timeline %d' % (e.name[:50], b.volume * 1000, comp.bRepBodies.count, tl.count))
        b = L['main_body'](comp)
        log('cradle %.1f -> %.1f mm3 (+%.1f), bodies %d' % (v0, b.volume * 1000, b.volume * 1000 - v0, comp.bRepBodies.count))
        for r in CTX:
            o = child(parent_occ(root, r), CRADLE)
            log('%s cradle box %s' % (r, robot_box(o, CTX[r][1])))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_board_import():
    log = Log('board_import')
    try:
        app, des, root = ctx()
        log('timeline %d' % des.timeline.count)
        s11c = root.occurrences.itemByName(S11).component
        s18c = root.occurrences.itemByName(S18).component
        have = next((o for o in s11c.occurrences if cname(o) == BOARD_NAME), None)
        if have is None:
            before = set(o.name for o in s11c.occurrences)
            opts = app.importManager.createSTEPImportOptions(BOARD_STEP)
            try:
                app.importManager.importToTarget(opts, s11c)
            except RuntimeError as ex:
                log('importToTarget raised (known, harmless if the occurrence exists): %s' % str(ex)[:80])
            new = [o for o in s11c.occurrences if o.name not in before]
            log('new occurrences in Stage 11: %s' % [o.name for o in new])
            if len(new) != 1:
                log('STOP: expected exactly one new occurrence')
                return log.text()
            new[0].component.name = BOARD_NAME
            have = new[0]
        comp = have.component
        log('board component: %s, bodies %d, children %d' % (comp.name, comp.bRepBodies.count, comp.occurrences.count))
        if next((o for o in s18c.occurrences if cname(o) == BOARD_NAME), None) is None:
            s18c.occurrences.addExistingComponent(comp, adsk.core.Matrix3D.create())
            log('instance added to the Stage 18 iteration')
        log('timeline %d' % des.timeline.count)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def board_world_matrix(cradle_proxy, ref_cradle_proxy, ref_off):
    """board world pose in the context of cradle_proxy: board pose relative to the cradle is taken from the reference
    (ball-caster) context, where the robot pose of p20_features.json maps to world by ref_off."""
    b = F['board']
    o = adsk.core.Point3D.create((b['origin'][0] + ref_off[0]) / 10.0, (b['origin'][1] + ref_off[1]) / 10.0, (b['origin'][2] + ref_off[2]) / 10.0)
    ax = [adsk.core.Vector3D.create(*map(float, b[k])) for k in ('x_axis', 'y_axis', 'z_axis')]
    inv = ref_cradle_proxy.transform2.copy()
    inv.invert()
    o.transformBy(inv)
    for v in ax:
        v.transformBy(inv)
    m = cradle_proxy.transform2
    o.transformBy(m)
    for v in ax:
        v.transformBy(m)
    M = adsk.core.Matrix3D.create()
    M.setWithCoordinateSystem(o, ax[0], ax[1], ax[2])
    return M


def step_board_place():
    log = Log('board_place')
    try:
        app, des, root = ctx()
        ref = child(parent_occ(root, 'bc'), CRADLE)
        for r in CTX:
            p = parent_occ(root, r)
            cr = child(p, CRADLE)
            bd = child(p, BOARD_NAME)
            if bd is None:
                log('%s: board occurrence not found' % r)
                continue
            M = board_world_matrix(cr, ref, CTX['bc'][1])
            bd.transform2 = M
            log('%s: set %s' % (r, bd.fullPathName))
        des.snapshots.add()
        log('positions captured; timeline %d' % des.timeline.count)
        for r in CTX:
            p = parent_occ(root, r)
            bd = child(p, BOARD_NAME)
            log('%s board box %s' % (r, robot_box(bd, CTX[r][1]) if bd else 'missing'))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_verify():
    log = Log('verify')
    try:
        app, des, root = ctx()
        log('timeline %d modified %s' % (des.timeline.count, v3_doc().isModified))
        for r in CTX:
            p = parent_occ(root, r)
            cr = child(p, CRADLE)
            bd = child(p, BOARD_NAME)
            log('%s cradle %s | board %s | visible %s' % (r, robot_box(cr, CTX[r][1]), robot_box(bd, CTX[r][1]) if bd else 'missing',
                                                        bd.isVisible if bd else '-'))
        comp = child(parent_occ(root, 'bc'), CRADLE).component
        b = L['main_body'](comp)
        log('cradle body %.1f mm3, bodies %d' % (b.volume * 1000, comp.bRepBodies.count))
        for i in range(max(0, des.timeline.count - 12), des.timeline.count):
            it = des.timeline.item(i)
            h = it.healthState
            log('  tl %d %s %s' % (i, it.name[:90], '' if h == adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState else 'HEALTH %s %s' % (h, it.errorOrWarningMessage)))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_save(label):
    log = Log('save')
    try:
        ok = v3_doc().save(label)
        log('save "%s": %s' % (label, ok))
    except Exception as ex:
        log('save error %s' % ex)
    return log.text()


# ---------------------------------------------------------------- redo without a position capture (2026-11-17)
# snapshots.add() fails in this design ("Position55 / Compute Failed // VCS_JOINT_FAILURE", an existing joint problem), so
# moved occurrences would stay pending and the next timeline feature (or Fred's "Revert") would drop them. The board now
# sits in a container component whose occurrences are CREATED at the right transform (no move, nothing to capture).
CONTAINER = 'Stage 20 Protection board in the cradle rear holder (container; board = PLACEHOLDER)'


def native_board_matrix(parent_comp, ref_cradle_proxy):
    cr = next(o for o in parent_comp.occurrences if cname(o) == CRADLE)
    return board_world_matrix(cr, ref_cradle_proxy, CTX['bc'][1])


def step_board_redo_a():
    log = Log('board_redo_a')
    try:
        app, des, root = ctx()
        tl = des.timeline
        log('timeline %d modified %s' % (tl.count, v3_doc().isModified))
        s11c = root.occurrences.itemByName(S11).component
        s18c = root.occurrences.itemByName(S18).component
        for comp in (s18c, s11c):        # later copy first (CopyPaste chains cascade forward)
            for o in [o for o in comp.occurrences if cname(o) == BOARD_NAME]:
                n = o.name
                o.deleteMe()
                log('deleted %s from %s; timeline %d' % (n, comp.name[:40], tl.count))
        if next((o for o in s11c.occurrences if cname(o) == CONTAINER), None):
            log('STOP: container already exists')
            return log.text()
        ref = child(root.occurrences.itemByName(S11), CRADLE)
        M = native_board_matrix(s11c, ref)
        t = M.translation
        log('native board matrix in Stage 11: origin (%.2f %.2f %.2f) mm' % (t.x * 10, t.y * 10, t.z * 10))
        co = s11c.occurrences.addNewComponent(M)
        co.component.name = CONTAINER
        log('container created; timeline %d' % tl.count)
        cc = co.component
        before = set(o.name for o in cc.occurrences)
        opts = app.importManager.createSTEPImportOptions(BOARD_STEP)
        try:
            app.importManager.importToTarget(opts, cc)
        except RuntimeError as ex:
            log('importToTarget raised (known): %s' % str(ex)[:60])
        new = [o for o in cc.occurrences if o.name not in before]
        log('imported into the container: %s' % [o.name for o in new])
        if len(new) == 1:
            new[0].component.name = BOARD_NAME
        log('timeline %d' % tl.count)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_board_redo_b():
    log = Log('board_redo_b')
    try:
        app, des, root = ctx()
        s11c = root.occurrences.itemByName(S11).component
        s18c = root.occurrences.itemByName(S18).component
        cc = next(o for o in s11c.occurrences if cname(o) == CONTAINER).component
        if next((o for o in s18c.occurrences if cname(o) == CONTAINER), None):
            log('STOP: container instance already in the Stage 18 iteration')
            return log.text()
        ref = child(root.occurrences.itemByName(S11), CRADLE)
        M = native_board_matrix(s18c, ref)
        t = M.translation
        log('native board matrix in the Stage 18 iteration: origin (%.2f %.2f %.2f) mm' % (t.x * 10, t.y * 10, t.z * 10))
        s18c.occurrences.addExistingComponent(cc, M)
        log('instance added; timeline %d' % des.timeline.count)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_verify2():
    log = Log('verify2')
    try:
        app, des, root = ctx()
        log('timeline %d modified %s' % (des.timeline.count, v3_doc().isModified))
        for r in CTX:
            p = parent_occ(root, r)
            co = child(p, CONTAINER)
            old = child(p, BOARD_NAME)
            if co is None:
                log('%s: container missing (old board instance %s)' % (r, 'present' if old else 'gone'))
                continue
            bd = child(co, BOARD_NAME)
            log('%s board %s | visible %s | old instance %s' % (r, robot_box(bd, CTX[r][1]) if bd else 'missing', bd.isVisible if bd else '-',
                                                             'present' if old else 'gone'))
        for i in range(max(0, des.timeline.count - 8), des.timeline.count):
            it = des.timeline.item(i)
            log('  tl %d %s health %s' % (i, it.name[:90], it.healthState))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


# ---------------------------------------------------------------- second redo (2026-11-17): context-correct native matrices
# The cradle's NATIVE transform in the Stage 11 component is identity; it sits at x -225.6 only through per-context
# positions. New occurrences have no per-context positions, so their native transform must already be the context pose:
# native = inv(parent occurrence world) x board world (board world from that robot's cradle proxy).
SAVED_TL = 3717      # timeline length of the saved version "Stage 20a"


def step_cleanup():
    log = Log('cleanup')
    try:
        app, des, root = ctx()
        tl = des.timeline
        log('timeline %d marker %d pending %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot))
        for i in range(tl.count - 1, SAVED_TL - 1, -1):
            it = tl.item(i)
            n = it.name
            if not (n.startswith('Group') or 'Protection board' in n or n.startswith('CopyPaste') or 'Stage 20 Protection' in n):
                log('STOP at %d: unexpected item %s' % (i, n[:80]))
                return log.text()
            g = adsk.fusion.TimelineGroup.cast(it)
            if g:
                r = g.deleteMe(True)
            else:
                e = it.entity
                r = e.deleteMe() if e else 'no entity'
            log('delete %d %s: %s; timeline %d' % (i, n[:70], r, tl.count))
        log('timeline %d marker %d pending %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot))
        s11c = root.occurrences.itemByName(S11).component
        s18c = root.occurrences.itemByName(S18).component
        left = [o.name for c in (s11c, s18c) for o in c.occurrences if cname(o) in (BOARD_NAME, CONTAINER)]
        log('board/container occurrences left: %s' % left)
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def context_native_matrix(robot, root):
    """board native transform inside the parent component of `robot`'s context."""
    ref = child(root.occurrences.itemByName(S11), CRADLE)
    p = parent_occ(root, robot)
    cr = child(p, CRADLE)
    W = board_world_matrix(cr, ref, CTX['bc'][1])      # world pose in this robot
    inv = p.transform2.copy()
    inv.invert()
    o, x, y, z = W.getAsCoordinateSystem()
    o.transformBy(inv)
    for v in (x, y, z):
        v.transformBy(inv)
    M = adsk.core.Matrix3D.create()
    M.setWithCoordinateSystem(o, x, y, z)
    return M


def step_board_redo_a2():
    log = Log('board_redo_a2')
    try:
        app, des, root = ctx()
        tl = des.timeline
        log('timeline %d pending %s' % (tl.count, des.snapshots.hasPendingSnapshot))
        if tl.count != SAVED_TL:
            log('STOP: run step_cleanup first (timeline must be %d)' % SAVED_TL)
            return log.text()
        s11c = root.occurrences.itemByName(S11).component
        M = context_native_matrix('bc', root)
        t = M.translation
        log('container native matrix in Stage 11: origin (%.2f %.2f %.2f) mm' % (t.x * 10, t.y * 10, t.z * 10))
        co = s11c.occurrences.addNewComponent(M)
        co.component.name = CONTAINER
        cc = co.component
        before = set(o.name for o in cc.occurrences)
        opts = app.importManager.createSTEPImportOptions(BOARD_STEP)
        try:
            app.importManager.importToTarget(opts, cc)
        except RuntimeError as ex:
            log('importToTarget raised (known): %s' % str(ex)[:60])
        new = [o for o in cc.occurrences if o.name not in before]
        log('imported into the container: %s' % [o.name for o in new])
        if len(new) == 1:
            new[0].component.name = BOARD_NAME
        log('timeline %d pending %s' % (tl.count, des.snapshots.hasPendingSnapshot))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_board_redo_b2():
    log = Log('board_redo_b2')
    try:
        app, des, root = ctx()
        s11c = root.occurrences.itemByName(S11).component
        s18c = root.occurrences.itemByName(S18).component
        cc = next(o for o in s11c.occurrences if cname(o) == CONTAINER).component
        if next((o for o in s18c.occurrences if cname(o) == CONTAINER), None):
            log('STOP: container instance already in the Stage 18 iteration')
            return log.text()
        M = context_native_matrix('s18', root)
        t = M.translation
        log('container native matrix in the Stage 18 iteration: origin (%.2f %.2f %.2f) mm' % (t.x * 10, t.y * 10, t.z * 10))
        s18c.occurrences.addExistingComponent(cc, M)
        log('instance added; timeline %d pending %s' % (des.timeline.count, des.snapshots.hasPendingSnapshot))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


# ---------------------------------------------------------------- board bodies without a STEP import (2026-11-17)
# Fusion's importToTarget ignores the target document and imports into the ACTIVE one (it put the board into the
# Obward arm document while that was in front; removed again). The placeholder board is only boxes, so its bodies are
# built here from the generator's box list in a base feature of a child component of the container (works in a
# background document).
BOXES = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/Protection_board_1S_DW01_4x8205A_PLACEHOLDER_boxes.json'
COLOURS = {'pcb': (26, 115, 51), 'components': (20, 20, 20), 'nickel_tabs_B-_B+': (190, 190, 184), 'solder_pads_P-_P+': (216, 216, 216)}


def _appearance(des, name, rgb, log):
    try:
        a = des.appearances.itemByName(name)
        if a:
            return a
        lib = adsk.core.Application.get().materialLibraries.itemByName('Fusion Appearance Library')
        base = None
        for cand in ('Plastic - Matte (Black)', 'Paint - Enamel Glossy (Black)', 'Plastic - Glossy (Black)'):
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
            p = a.appearanceProperties.item(i)
            cp = adsk.core.ColorProperty.cast(p)
            if cp and cp.id in ('opaque_albedo', 'generic_diffuse'):
                cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
        return a
    except Exception as ex:
        log('appearance %s skipped: %s' % (name, str(ex)[:60]))
        return None


def step_board_bodies():
    log = Log('board_bodies')
    try:
        app, des, root = ctx()
        tl = des.timeline
        log('timeline %d pending %s (active document: %s)' % (tl.count, des.snapshots.hasPendingSnapshot, app.activeDocument.name))
        s11c = root.occurrences.itemByName(S11).component
        co = next((o for o in s11c.occurrences if cname(o) == CONTAINER), None)
        if co is None:
            log('STOP: container missing')
            return log.text()
        cc = co.component
        if next((o for o in cc.occurrences if cname(o) == BOARD_NAME), None) or cc.bRepBodies.count:
            log('STOP: the container already holds the board')
            return log.text()
        boxes = json.load(open(BOXES, encoding='utf-8'))['boxes']
        tbm = adsk.fusion.TemporaryBRepManager.get()
        X = adsk.core.Vector3D.create(1, 0, 0)
        Y = adsk.core.Vector3D.create(0, 1, 0)
        temp = {}
        for grp, lst in boxes.items():
            body = None
            for cx, cy, z0, lx, ly, lz in lst:
                obb = adsk.core.OrientedBoundingBox3D.create(adsk.core.Point3D.create(cx / 10.0, cy / 10.0, (z0 + lz / 2.0) / 10.0), X, Y,
                                                            lx / 10.0, ly / 10.0, lz / 10.0)
                b = tbm.createBox(obb)
                if body is None:
                    body = b
                else:
                    tbm.booleanOperation(body, b, adsk.fusion.BooleanTypes.UnionBooleanType)
            temp[grp] = body
            log('%s: %d boxes -> %.2f mm3' % (grp, len(lst), body.volume * 1000))
        bo = cc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        bo.component.name = BOARD_NAME
        bcomp = bo.component
        bf = bcomp.features.baseFeatures.add()
        bf.name = 'Stage 20 placeholder board bodies (from Protection_board_..._boxes.json)'
        bf.startEdit()
        try:
            for grp, body in temp.items():
                nb = bcomp.bRepBodies.add(body, bf)
                nb.name = grp
        finally:
            bf.finishEdit()
        for i in range(bcomp.bRepBodies.count):
            b = bcomp.bRepBodies.item(i)
            a = _appearance(des, 'Stage 20 board ' + b.name, COLOURS.get(b.name, (128, 128, 128)), log)
            if a:
                b.appearance = a
        log('board component: %d bodies; timeline %d pending %s' % (bcomp.bRepBodies.count, tl.count, des.snapshots.hasPendingSnapshot))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()


def step_fix_s18():
    """addExistingComponent inside the SHIFTED Stage 18 iteration stored M_passed . P instead of P . M (observed: board
    0/-4.5/+4.5 off = the parent shift applied along the board's rotated axes). Re-add with M' = P . M . P^-1 so that
    M' . P = P . M. Deletes only the last timeline item, and only if it is that instance."""
    log = Log('fix_s18')
    try:
        app, des, root = ctx()
        tl = des.timeline
        last = tl.item(tl.count - 1)
        log('timeline %d, last item %s' % (tl.count, last.name[:80]))
        s18o = root.occurrences.itemByName(S18)
        s18c = s18o.component
        inst = next((o for o in s18c.occurrences if cname(o) == CONTAINER), None)
        if inst is None or not last.name.startswith('CopyPaste Stage 20 Protection board'):
            log('STOP: the last item is not the Stage 18 container instance')
            return log.text()
        log('delete: %s; timeline %d' % (last.entity.deleteMe(), tl.count))
        M = context_native_matrix('s18', root)            # wanted native transform
        P = s18o.transform2.copy()
        Pi = P.copy()
        Pi.invert()
        o, x, y, z = M.getAsCoordinateSystem()
        q = adsk.core.Point3D.create(0, 0, 0)
        for T in (Pi, M, P):
            q.transformBy(T)
        ax = []
        for v0 in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            v = adsk.core.Vector3D.create(*map(float, v0))
            for T in (Pi, M, P):
                v.transformBy(T)
            ax.append(v)
        Mc = adsk.core.Matrix3D.create()
        Mc.setWithCoordinateSystem(q, ax[0], ax[1], ax[2])
        log('wanted native origin (%.2f %.2f %.2f), compensated (%.2f %.2f %.2f) mm' % (o.x * 10, o.y * 10, o.z * 10, q.x * 10, q.y * 10, q.z * 10))
        cc = next(o2 for o2 in root.occurrences.itemByName(S11).component.occurrences if cname(o2) == CONTAINER).component
        s18c.occurrences.addExistingComponent(cc, Mc)
        log('re-added; timeline %d pending %s' % (tl.count, des.snapshots.hasPendingSnapshot))
        log('done')
    except Exception:
        log('FAILED\n' + traceback.format_exc())
    return log.text()
