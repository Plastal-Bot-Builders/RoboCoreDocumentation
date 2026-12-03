import adsk.core, adsk.fusion, traceback
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_fix_log.txt'

def run(_context: str):
    log = []
    try:
        g = {}
        exec(open(LIB, encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        W, UP = g['_world'], g['UP']
        lift = root.occurrences.itemByName(g['LIFT'])
        kids = {c.name: c for c in lift.childOccurrences}
        tgt = {'Screw ISO 7045 M2x6 pan (STEP; Stage 10: horn screws, servo tabs):4': (15.66, 148.76, 112.64),
               'Screw ISO 7045 M2x6 pan (STEP; Stage 10: horn screws, servo tabs):5': (18.18, 151.87, 112.64)}
        for n, (x, y, z) in tgt.items():
            o = kids[n]
            log.append('before %s: %s' % (n[-2:], W(o)))
            o.transform2 = g['wm'](UP, x, y, z)
            log.append('set    %s: %s | pending %s' % (n[-2:], W(o), des.snapshots.hasPendingSnapshot))
        if des.snapshots.hasPendingSnapshot:
            s = des.snapshots.add()
            log.append('snapshot added: %s' % (s.timelineObject.name if s and s.timelineObject else s))
        kids = {c.name: c for c in lift.childOccurrences}
        for n in tgt:
            log.append('after  %s: %s' % (n[-2:], W(kids[n])))
        # rigid groups (lift component), so the new hardware follows its part when the lift / jaws move
        lc = lift.component
        nat = {o.name: o for o in lc.occurrences}
        def pick(pred):
            return [o for o in lc.occurrences if pred(o)]
        def wpos(o):
            t = kids[o.name].transform2.translation
            return (t.x * 10 + 225.6, t.y * 10, t.z * 10)
        head = pick(lambda o: o.component.name.startswith('Stage 10 Gripper head'))
        armL = pick(lambda o: o.component.name.startswith('Stage 10 Lift arm L'))
        armR = pick(lambda o: o.component.name.startswith('Stage 10 Lift arm R'))
        jawR = pick(lambda o: o.component.name.startswith('Stage 10 Jaw R'))
        stubs = pick(lambda o: o.component.name.startswith('Screw ISO 7380 M3x10 button (STEP; Stage 11'))
        gtabs = pick(lambda o: o.component.name.startswith('Screw MG90S kit tab') and wpos(o)[1] > 100)
        horn = pick(lambda o: o.component.name.startswith('Screw MG90S kit horn'))
        brg = [o for o in pick(lambda o: o.component.name.startswith('Bearing 683ZZ')) if abs(wpos(o)[1] - 64.0) < 0.1 and abs(wpos(o)[2] - 77.0) < 0.1]
        hs = [nat[n] for n in tgt]
        log.append('found head %d armL %d armR %d jawR %d stubs %d gtabs %d horn %d P1 bearing %d horn screws %d' % (
            len(head), len(armL), len(armR), len(jawR), len(stubs), len(gtabs), len(horn), len(brg), len(hs)))
        def rg(name, occs):
            c = adsk.core.ObjectCollection.create()
            for o in occs:
                c.add(o)
            r = lc.rigidGroups.add(c, False)
            r.name = name
            log.append('rigid group %s: %d occurrences' % (name, r.occurrences.count))
        if len(head) == 1 and len(stubs) == 3 and len(gtabs) == 2:
            rg('RG Stage 19 head hardware (3 x M3x10 jaw stubs, gripper servo kit tab screws)', head + stubs + gtabs)
        if len(jawR) == 1 and len(hs) == 2:
            rg('RG Stage 19 jaw R horn screws (2 mm self-tappers, M2x6 model)', jawR + hs)
        if len(armL) == 1 and len(brg) == 1:
            rg('RG Stage 19 P1 left 683ZZ (arm L)', armL + brg)
        if len(armR) == 1 and len(horn) == 1:
            rg('RG Stage 19 arm R kit horn screw', armR + horn)
        kids = {c.name: c for c in lift.childOccurrences}
        for n in tgt:
            log.append('final  %s: %s' % (n[-2:], W(kids[n])))
        log.append('pending %s; timeline %d; unhealthy %s' % (des.snapshots.hasPendingSnapshot, des.timeline.count,
                   [(i, des.timeline.item(i).name[:40]) for i in range(des.timeline.count - 12, des.timeline.count) if des.timeline.item(i).healthState not in (0, 5)]))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
