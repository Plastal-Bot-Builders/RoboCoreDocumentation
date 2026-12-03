import adsk.core, adsk.fusion, traceback, math
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_regroup_log.txt'
OFF = {'bc': (225.6, 0.0), 's17': (451.2, 0.0), 's18': (676.8, 4.5)}
EXPECT = {('Stage 10 Gripper head', 'bc'): (-29.0, 29.0, 116.8, 164.8, 83.0, 124.0), ('Stage 10 Gripper head', 's18'): (-29.0, 29.0, 116.8, 164.8, 83.0, 124.0),
          ('Stage 10 Gripper head', 's17'): (-29.0, 29.0, 113.0, 161.0, 16.5, 57.5), ('Stage 10 Lift arm L', 'bc'): (-32.0, -28.0, 56.6, 130.2, 69.6, 114.4),
          ('Stage 10 Lift arm L', 's18'): (-32.0, -28.0, 56.6, 130.2, 69.6, 114.4), ('Stage 10 Lift arm L', 's17'): (-32.0, -28.0, 56.4, 126.6, 32.9, 84.6),
          ('Stage 10 Jaw R', 'bc'): (-1.3, 21.2, 130.5, 187.8, 83.0, 111.1), ('Stage 10 Jaw R', 's18'): (-1.2, 21.2, 130.5, 187.8, 83.0, 111.1),
          ('Stage 10 Jaw R', 's17'): (-1.2, 21.2, 126.7, 184.0, 16.5, 44.6)}
GROUPS = [('RG Stage 19 head hardware (3 x M3x10 jaw stubs, gripper servo kit tab screws)', 'Stage 10 Gripper head',
           [('Screw ISO 7380 M3x10 button (STEP; Stage 11', (-10.0, 141.77, 84.84)), ('Screw ISO 7380 M3x10 button (STEP; Stage 11', (10.0, 141.77, 84.84)),
            ('Screw ISO 7380 M3x10 button (STEP; Stage 11', (-10.0, 141.8, 117.5)), ('Screw MG90S kit tab', (10.0, 133.3, 126.7)), ('Screw MG90S kit tab', (10.0, 161.1, 126.7))]),
          ('RG Stage 19 P1 left 683ZZ (arm L)', 'Stage 10 Lift arm L', [('Bearing 683ZZ', (-29.0, 64.0, 77.0))]),
          ('RG Stage 19 arm R kit horn screw', 'Stage 10 Lift arm R', [('Screw MG90S kit horn', (27.4, 64.0, 77.0))]),
          ('RG Stage 19 jaw R horn screws (salvaged 2 mm self-tappers)', 'Stage 10 Jaw R', [('Screw 2 mm self-tapper', (15.66, 148.76, 112.64)), ('Screw 2 mm self-tapper', (18.18, 151.87, 112.64))])]

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def ctx_of(path):
    return 's18' if 'Stage 18' in path else ('s17' if 'Stage 15' in path else 'bc')

def cells(m):
    return [[m.getCell(r, c) for c in range(4)] for r in range(4)]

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
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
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
        made, rels = [], []
        for name, part, items in GROUPS:
            pt = next(o for o in lc.occurrences if o.component.name.startswith(part))
            mem = []
            for pref, pos in items:
                d, o = nat_at(pref, pos)
                if d > 0.02:
                    w('%s %s not found (%.3f): stop' % (name[:30], pref, d)); return
                mem.append(o)
                rels.append((pref[:20], pos, pt, o, {k: mul(rinv(cells(pt.createForAssemblyContext(L).transform2)), cells(o.createForAssemblyContext(L).transform2)) for k, L in lifts.items()}))
            coll = adsk.core.ObjectCollection.create()
            coll.add(pt)
            for o in mem:
                coll.add(o)
            r = lc.rigidGroups.add(coll, False)
            r.name = name
            made.append(r)
            w('group %s: %d members' % (name[:50], r.occurrences.count))
        worst = 0.0
        for pref, pos, pt, o, before in rels:
            for k, L in lifts.items():
                now = mul(rinv(cells(pt.createForAssemblyContext(L).transform2)), cells(o.createForAssemblyContext(L).transform2))
                e = max(abs(now[r][c] - before[k][r][c]) * (10 if c == 3 else 1) for r in range(3) for c in range(4))
                worst = max(worst, e)
        moved = []
        for (pref, k), exp in EXPECT.items():
            o = next(x for x in lc.occurrences if x.component.name.startswith(pref)).createForAssemblyContext(lifts[k])
            got = bbox(o, k)
            d = max(abs(a - b) for a, b in zip(got, exp))
            if d > 0.06:
                moved.append((pref, k, tuple(round(v, 2) for v in got)))
        w('relative error after grouping %.4f; parts moved: %s' % (worst, moved))
        if worst > 0.01 or moved:
            for r in reversed(made):
                w('  undo group %s: %s' % (r.name[:40], r.deleteMe()))
        tl = des.timeline
        w('timeline %d marker %d pending %s; tail %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot,
          [(i, tl.item(i).name[:40], tl.item(i).healthState) for i in range(tl.count - 6, tl.count)]))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
