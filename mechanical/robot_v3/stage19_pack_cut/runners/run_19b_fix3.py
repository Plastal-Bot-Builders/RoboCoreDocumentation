import adsk.core, adsk.fusion, traceback
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_fix3_log.txt'
NAME = 'Screw 2 mm self-tapper, salvaged (ISO 7045 M2x6 pan model; Pack cut: gripper horn to jaw R)'
POS = ((15.66, 148.76, 112.64), (18.18, 151.87, 112.64))

def run(_context: str):
    log = []
    try:
        g = {}
        exec(open(LIB, encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        W, UP = g['_world'], g['UP']
        lift = root.occurrences.itemByName(g['LIFT'])
        lc = lift.component
        log.append('M2x6 horn/servo-tab component still in design: %s' % [c.name[:60] for c in des.allComponents if c.name.startswith('Screw ISO 7045 M2x6 pan (STEP; Stage 10')])
        comp, imported = g['_import'](app, lc, 'Screw_ISO7045_M2x6_pan.step', NAME)
        have = [o for o in lc.occurrences if o.component.name == NAME]
        if len(have) < 2:
            lc.occurrences.addExistingComponent(comp, adsk.core.Matrix3D.create())
        have = [o.name for o in lc.occurrences if o.component.name == NAME]
        log.append('imported %s; instances %s' % (imported, have))
        kids = {c.name: c for c in lift.childOccurrences}
        for n, (x, y, z) in zip(have, POS):
            kids[n].transform2 = g['wm'](UP, x, y, z)
        if des.snapshots.hasPendingSnapshot:
            s = des.snapshots.add()
            log.append('snapshot %s' % (s.timelineObject.name if s and s.timelineObject else s))
        kids = {c.name: c for c in lift.childOccurrences}
        ok = True
        for n, (x, y, z) in zip(have, POS):
            t = kids[n].transform2.translation
            d = ((t.x * 10 + 225.6 - x) ** 2 + (t.y * 10 - y) ** 2 + (t.z * 10 - z) ** 2) ** 0.5
            ok = ok and d < 0.01
            log.append('after %s: %s (%.3f off)' % (n[-3:], W(kids[n]), d))
        if ok:
            jawR = [o for o in lc.occurrences if o.component.name.startswith('Stage 10 Jaw R')]
            c = adsk.core.ObjectCollection.create()
            for o in jawR + [lc.occurrences.itemByName(n) for n in have]:
                c.add(o)
            r = lc.rigidGroups.add(c, False)
            r.name = 'RG Stage 19 jaw R horn screws (salvaged 2 mm self-tappers)'
            log.append('rigid group %s: %d' % (r.name, r.occurrences.count))
            kids = {c.name: c for c in lift.childOccurrences}
            for n in have:
                log.append('final %s: %s' % (n[-3:], W(kids[n])))
        jr = next(c for c in lift.childOccurrences if c.component.name.startswith('Stage 10 Jaw R'))
        log.append('jaw R pose: %s' % W(jr))
        log.append('lift rigid groups: %s' % [(rg.name[:44], rg.occurrences.count) for rg in lc.rigidGroups])
        log.append('pending %s; timeline %d; unhealthy %s' % (des.snapshots.hasPendingSnapshot, des.timeline.count,
                   [(i, des.timeline.item(i).name[:40]) for i in range(des.timeline.count - 15, des.timeline.count) if des.timeline.item(i).healthState not in (0, 5)]))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
