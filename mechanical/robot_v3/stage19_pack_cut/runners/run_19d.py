import adsk.core, adsk.fusion, traceback, math
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19d_log.txt'
LIB = PC + 'pc_fusion_lib.py'
OFF = {'bc': (225.6, 0.0), 's17': (451.2, 0.0), 's18': (676.8, 4.5)}
# (component prefix, current bc robot position, new bc robot position, reference part)
MOVES = [('Screw ISO 7380 M3x10 button (STEP; Stage 11', (-10.0, 141.77, 84.84), (-10.0, 141.765, 83.794), 'Stage 10 Gripper head'),
         ('Screw ISO 7380 M3x10 button (STEP; Stage 11', (10.0, 141.77, 84.84), (10.0, 141.765, 83.794), 'Stage 10 Gripper head'),
         ('Screw MG90S kit tab', (10.0, 133.3, 126.7), (10.004, 133.211, 126.725), 'Stage 10 Gripper head'),
         ('Screw MG90S kit tab', (10.0, 161.1, 126.7), (10.004, 161.211, 126.725), 'Stage 10 Gripper head'),
         ('Screw MG90S kit tab', (12.0, 44.7, 77.0), (11.969, 44.554, 76.996), 'MG90S:3'),
         ('Screw MG90S kit tab', (12.0, 72.5, 77.0), (11.969, 72.554, 76.996), 'MG90S:3')]
EXPECT = {('Stage 10 Gripper head', 'bc'): (-29.0, 29.0, 116.8, 164.8, 83.0, 124.0), ('Stage 10 Gripper head', 's18'): (-29.0, 29.0, 116.8, 164.8, 83.0, 124.0),
          ('Stage 10 Gripper head', 's17'): (-29.0, 29.0, 113.0, 161.0, 16.5, 57.5), ('Stage 10 Lift arm L', 'bc'): (-32.0, -28.0, 56.6, 130.2, 69.6, 114.4),
          ('Stage 10 Lift arm L', 's18'): (-32.0, -28.0, 56.6, 130.2, 69.6, 114.4), ('Stage 10 Lift arm L', 's17'): (-32.0, -28.0, 56.4, 126.6, 32.9, 84.6),
          ('Stage 10 Jaw R', 'bc'): (-1.3, 21.2, 130.5, 187.8, 83.0, 111.1), ('Stage 10 Jaw R', 's18'): (-1.2, 21.2, 130.5, 187.8, 83.0, 111.1),
          ('Stage 10 Jaw R', 's17'): (-1.2, 21.2, 126.7, 184.0, 16.5, 44.6)}

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def ctx_of(path):
    return 's18' if 'Stage 18' in path else ('s17' if 'Stage 15' in path else 'bc')

def cells(m):
    return [[m.getCell(r, c) for c in range(4)] for r in range(4)]

def mat_from(a):
    m = adsk.core.Matrix3D.create()
    m.setWithArray([a[r][c] for r in range(4) for c in range(4)])
    return m

def rinv(a):
    R = [[a[c][r] for c in range(3)] for r in range(3)]
    t = [-sum(R[r][k] * a[k][3] for k in range(3)) for r in range(3)]
    return [R[0] + [t[0]], R[1] + [t[1]], R[2] + [t[2]], [0, 0, 0, 1]]

def mul(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]

def bbox(o, k):
    dx, dz = OFF[k]
    xs, ys, zs = [], [], []
    for b in o.bRepBodies:
        bb = b.boundingBox
        xs += [bb.minPoint.x * 10 + dx, bb.maxPoint.x * 10 + dx]; ys += [bb.minPoint.y * 10, bb.maxPoint.y * 10]; zs += [bb.minPoint.z * 10 + dz, bb.maxPoint.z * 10 + dz]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        g = {}
        exec(open(LIB, encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        lifts = {ctx_of(o.fullPathName): o for o in root.allOccurrences if o.component.name == 'Stage 10 Lift + gripper (tray copy)'}
        lc = lifts['bc'].component
        def nat_at(pref, pos):
            best = None
            for o in lc.occurrences:
                if o.component.name.startswith(pref):
                    t = o.createForAssemblyContext(lifts['bc']).transform2.translation
                    d = math.dist((t.x * 10 + 225.6, t.y * 10, t.z * 10), pos)
                    if best is None or d < best[0]:
                        best = (d, o)
            return best
        plan = []
        for pref, cur, new, refn in MOVES:
            d, n = nat_at(pref, cur)
            if d > 0.02:
                w('%s at %s not found (%.3f): stop' % (pref[:20], cur, d)); return
            ref = next(o for o in lc.occurrences if o.name.startswith(refn) or o.component.name.startswith(refn))
            plan.append((n, ref, new))
        # 1. the head-hardware rigid group off while its screws move
        for rg in list(lc.rigidGroups):
            if rg.name.startswith('RG Stage 19 head hardware'):
                w('delete group %s: %s' % (rg.name[:40], rg.deleteMe()))
        # 2. new positions in every robot, relative to the reference part
        sets = 0
        rels = []
        for n, ref, new in plan:
            cur_bc = cells(n.createForAssemblyContext(lifts['bc']).transform2)
            new_bc = [row[:] for row in cur_bc]
            new_bc[0][3], new_bc[1][3], new_bc[2][3] = (new[0] - 225.6) / 10.0, new[1] / 10.0, new[2] / 10.0
            rel = mul(rinv(cells(ref.createForAssemblyContext(lifts['bc']).transform2)), new_bc)
            rels.append((n, ref, rel))
            for k, L in lifts.items():
                tgt = mul(cells(ref.createForAssemblyContext(L).transform2), rel)
                n.createForAssemblyContext(L).transform2 = mat_from(tgt)
                sets += 1
        w('set %d positions; pending %s' % (sets, des.snapshots.hasPendingSnapshot))
        if des.snapshots.hasPendingSnapshot:
            s = des.snapshots.add()
            w('snapshot %s health %d' % (s.timelineObject.name, s.timelineObject.healthState))
        worst = 0.0
        for n, ref, rel in rels:
            for k, L in lifts.items():
                now = mul(rinv(cells(ref.createForAssemblyContext(L).transform2)), cells(n.createForAssemblyContext(L).transform2))
                worst = max(worst, max(abs(now[r][c] - rel[r][c]) * (10 if c == 3 else 1) for r in range(3) for c in range(4)))
        moved = []
        for (pref, k), exp in EXPECT.items():
            got = bbox(next(x for x in lc.occurrences if x.component.name.startswith(pref)).createForAssemblyContext(lifts[k]), k)
            if max(abs(a - b) for a, b in zip(got, exp)) > 0.06:
                moved.append((pref, k, tuple(round(v, 2) for v in got)))
        w('moved hardware: relative error %.4f; parts moved: %s' % (worst, moved))
        if worst > 0.01 or moved:
            w('STOP before features'); return
        # 3. features: head, tray copy, Stage 18 frame
        for key, label in (('head', 'Stage 19d head: lower stub counterbores 0.75 deep (3.0 mm thread), gripper tab pilots on the 28.0 servo pitch'),
                           ('tray', 'Stage 19d tray copy: lift servo tab pilots on the 28.0 servo pitch'),
                           ('frame18', 'Stage 19d Stage 18 frame: lift servo tab pilots on the 28.0 servo pitch')):
            w(g['step_tools']('join_d', key))
            w(g['step_combine'](key, 'join', label + ' (plugs / floors)'))
            w(g['step_tools']('cut_d', key))
            w(g['step_combine'](key, 'cut', label + ' (pilots)'))
        # 4. group again, check nothing moved
        head = next(o for o in lc.occurrences if o.component.name.startswith('Stage 10 Gripper head'))
        mem = [nat_at('Screw ISO 7380 M3x10 button (STEP; Stage 11', p)[1] for p in ((-10.0, 141.765, 83.794), (10.0, 141.765, 83.794), (-10.0, 141.8, 117.5))]
        mem += [nat_at('Screw MG90S kit tab', p)[1] for p in ((10.004, 133.211, 126.725), (10.004, 161.211, 126.725))]
        coll = adsk.core.ObjectCollection.create()
        for o in [head] + mem:
            coll.add(o)
        r = lc.rigidGroups.add(coll, False)
        r.name = 'RG Stage 19 head hardware (3 x M3x10 jaw stubs, gripper servo kit tab screws)'
        w('group again: %d members' % r.occurrences.count)
        moved = []
        for (pref, k), exp in EXPECT.items():
            got = bbox(next(x for x in lc.occurrences if x.component.name.startswith(pref)).createForAssemblyContext(lifts[k]), k)
            if max(abs(a - b) for a, b in zip(got, exp)) > 0.06:
                moved.append((pref, k, tuple(round(v, 2) for v in got)))
        worst = 0.0
        for n, ref, rel in rels:
            for k, L in lifts.items():
                now = mul(rinv(cells(ref.createForAssemblyContext(L).transform2)), cells(n.createForAssemblyContext(L).transform2))
                worst = max(worst, max(abs(now[r][c] - rel[r][c]) * (10 if c == 3 else 1) for r in range(3) for c in range(4)))
        tl = des.timeline
        w('after grouping: relative error %.4f; parts moved %s; timeline %d marker %d pending %s; tail %s' % (worst, moved, tl.count, tl.markerPosition,
          des.snapshots.hasPendingSnapshot, [(i, tl.item(i).name[:34], tl.item(i).healthState) for i in range(tl.count - 14, tl.count) if tl.item(i).healthState in (1, 2)]))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
