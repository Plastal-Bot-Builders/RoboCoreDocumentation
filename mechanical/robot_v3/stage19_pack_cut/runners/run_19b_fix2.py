import adsk.core, adsk.fusion, traceback
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_fix2_log.txt'
M26 = 'Screw ISO 7045 M2x6 pan (STEP; Stage 10: horn screws, servo tabs)'

def run(_context: str):
    log = []
    try:
        g = {}
        exec(open(LIB, encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        W, UP = g['_world'], g['UP']
        lift = root.occurrences.itemByName(g['LIFT'])
        lc = lift.component
        # (a) what holds :4 / :5 (any component's rigid groups and joints)
        keys = (M26 + ':4', M26 + ':5')
        for comp in des.allComponents:
            for rg in comp.rigidGroups:
                try:
                    hit = [o.fullPathName for o in rg.occurrences if any(o.fullPathName.endswith(k) for k in keys)]
                except Exception:
                    hit = []
                if hit:
                    log.append('rigid group in %s: %s -> %d members, holds %s' % (comp.name[:40], rg.name, rg.occurrences.count, [h[-40:] for h in hit]))
                    log.append('   members: %s' % [o.name[:30] for o in rg.occurrences])
            for coll, nm in ((comp.joints, 'joint'), (comp.asBuiltJoints, 'asbuilt')):
                for j in coll:
                    try:
                        ps = [o.fullPathName for o in (j.occurrenceOne, j.occurrenceTwo) if o]
                    except Exception:
                        ps = []
                    if any(p.endswith(k) for p in ps for k in keys):
                        log.append('%s in %s: %s %s' % (nm, comp.name[:40], j.name, [p[-50:] for p in ps]))
        # (b) remove my rigid group that ties jaw R to :4 / :5
        for rg in list(lc.rigidGroups):
            if rg.name.startswith('RG Stage 19 jaw R horn screws'):
                log.append('delete rigid group %s: %s' % (rg.name, rg.deleteMe()))
        # (c) delete :5 then :4
        for k in (M26 + ':5', M26 + ':4'):
            o = lc.occurrences.itemByName(k)
            n0 = lc.occurrences.count
            if o:
                log.append('delete %s: %s (children %d -> %d)' % (k[-2:], o.deleteMe(), n0, lc.occurrences.count))
        # (d) two new instances at the jaw R horn holes
        comp26 = g['_find_comp'](des, M26)
        I = adsk.core.Matrix3D.create()
        new = [lc.occurrences.addExistingComponent(comp26, I) for _ in range(2)]
        names = [o.name for o in new]
        kids = {c.name: c for c in lift.childOccurrences}
        for n, (x, y, z) in zip(names, ((15.66, 148.76, 112.64), (18.18, 151.87, 112.64))):
            kids[n].transform2 = g['wm'](UP, x, y, z)
            log.append('set %s: %s' % (n[-3:], W(kids[n])))
        if des.snapshots.hasPendingSnapshot:
            s = des.snapshots.add()
            log.append('snapshot %s' % (s.timelineObject.name if s and s.timelineObject else s))
        kids = {c.name: c for c in lift.childOccurrences}
        ok = True
        for n, (x, y, z) in zip(names, ((15.66, 148.76, 112.64), (18.18, 151.87, 112.64))):
            t = kids[n].transform2.translation
            d = ((t.x * 10 + 225.6 - x) ** 2 + (t.y * 10 - y) ** 2 + (t.z * 10 - z) ** 2) ** 0.5
            ok = ok and d < 0.01
            log.append('after %s: %s (%.3f off)' % (n[-3:], W(kids[n]), d))
        if ok:
            jawR = [o for o in lc.occurrences if o.component.name.startswith('Stage 10 Jaw R')]
            c = adsk.core.ObjectCollection.create()
            for o in jawR + [lc.occurrences.itemByName(n) for n in names]:
                c.add(o)
            r = lc.rigidGroups.add(c, False)
            r.name = 'RG Stage 19 jaw R horn screws (2 mm self-tappers, M2x6 model)'
            log.append('rigid group %s: %d' % (r.name, r.occurrences.count))
            kids = {c.name: c for c in lift.childOccurrences}
            for n in names:
                log.append('final %s: %s' % (n[-3:], W(kids[n])))
        jr = next(c for c in lift.childOccurrences if c.component.name.startswith('Stage 10 Jaw R'))
        log.append('jaw R pose: %s' % W(jr))
        log.append('rigid groups now: %s' % [rg.name[:40] for rg in lc.rigidGroups])
        log.append('pending %s; timeline %d; unhealthy %s' % (des.snapshots.hasPendingSnapshot, des.timeline.count,
                   [(i, des.timeline.item(i).name[:40]) for i in range(des.timeline.count - 12, des.timeline.count) if des.timeline.item(i).healthState not in (0, 5)]))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
