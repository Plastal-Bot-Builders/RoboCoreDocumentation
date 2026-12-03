import adsk.core, adsk.fusion, traceback, math
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_replace_log.txt'
LIFT = 'Stage 10 Lift + gripper (tray copy):1'
S11 = 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1'
S12 = 'Stage 12 Running gear + sensors (tray copy):1'
SPEC = {LIFT: [('brg', 'Bearing 683ZZ', -29.0, 64.0, 77.0), ('m314', 'Screw ISO 7380 M3x14', -32.0, 64.0, 77.0), ('nyl', 'Nut ISO 10511', -23.5, 64.0, 77.0),
               ('stubLlo', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', -10.0, 141.77, 84.84), ('stubR', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', 10.0, 141.77, 84.84),
               ('stubLup', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', -10.0, 141.8, 117.5), ('horn', 'Screw MG90S kit horn', 27.4, 64.0, 77.0),
               ('tabLf', 'Screw MG90S kit tab', 12.0, 44.7, 77.0), ('tabLr', 'Screw MG90S kit tab', 12.0, 72.5, 77.0), ('tabGf', 'Screw MG90S kit tab', 10.0, 133.3, 126.7),
               ('tabGr', 'Screw MG90S kit tab', 10.0, 161.1, 126.7), ('hs1', 'Screw 2 mm self-tapper', 15.66, 148.76, 112.64), ('hs2', 'Screw 2 mm self-tapper', 18.18, 151.87, 112.64)],
        S11: [('pcb1', 'Screw ISO 7045 M2x6', 30.85, -26.95, 53.5), ('pcb2', 'Screw ISO 7045 M2x6', -30.95, -26.8, 53.5)],
        S12: [('ls1', 'Screw ISO 7380 M3x10', 25.8, 40.1, 10.5), ('ls2', 'Screw ISO 7380 M3x10', -25.8, 40.1, 10.5), ('cb1', 'Screw ISO 7380 M3x10', 44.0, 67.0, 10.5),
              ('cb2', 'Screw ISO 7380 M3x10', 44.0, 79.0, 10.5), ('cb3', 'Screw ISO 7380 M3x10', -44.0, 67.0, 10.5), ('cb4', 'Screw ISO 7380 M3x10', -44.0, 79.0, 10.5)]}
GROUPS = [('RG Stage 19 head hardware (3 x M3x10 jaw stubs, gripper servo kit tab screws)', 'Stage 10 Gripper head', ['stubLlo', 'stubR', 'stubLup', 'tabGf', 'tabGr']),
          ('RG Stage 19 P1 left 683ZZ (arm L)', 'Stage 10 Lift arm L', ['brg']),
          ('RG Stage 19 arm R kit horn screw', 'Stage 10 Lift arm R', ['horn']),
          ('RG Stage 19 jaw R horn screws (salvaged 2 mm self-tappers)', 'Stage 10 Jaw R', ['hs1', 'hs2'])]

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def cells(m):
    return [[m.getCell(r, c) for c in range(4)] for r in range(4)]

def mat_from(a):
    m = adsk.core.Matrix3D.create()
    m.setWithArray([a[r][c] for r in range(4) for c in range(4)])
    return m

def rigid_inv(a):
    R = [[a[c][r] for c in range(3)] for r in range(3)]
    t = [-sum(R[r][k] * a[k][3] for k in range(3)) for r in range(3)]
    return [R[0] + [t[0]], R[1] + [t[1]], R[2] + [t[2]], [0, 0, 0, 1]]

def mul(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]

def wpos(o):
    t = o.transform2.translation
    return (t.x * 10 + 225.6, t.y * 10, t.z * 10)

def run(_context: str):
    open(OUT, 'w').write('')
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tl = des.timeline
    try:
        old, new = {}, {}
        for pname, items in SPEC.items():
            P = root.occurrences.itemByName(pname)
            kids = list(P.childOccurrences)
            for key, pref, x, y, z in items:
                c = min((k for k in kids if k.component.name.startswith(pref)), key=lambda k: math.dist(wpos(k), (x, y, z)))
                d = math.dist(wpos(c), (x, y, z))
                if d > 0.02:
                    w('%s not found (%.3f): stop' % (key, d))
                    return
                old[key] = (P, c)
        w('found all %d' % len(old))
        # 1. new instances created at their final place (component-space transform), checked before anything is deleted
        for key, (P, c) in old.items():
            nat = mul(rigid_inv(cells(P.transform2)), cells(c.transform2))
            o = P.component.occurrences.addExistingComponent(c.component, mat_from(nat))
            px = o.createForAssemblyContext(P)
            err = max(abs(a - b) for ra, rb in zip(cells(px.transform2), cells(c.transform2)) for a, b in zip(ra, rb))
            new[key] = (P, o, err)
        bad = [(k, e) for k, (P, o, e) in new.items() if e > 1e-4]
        w('new instances %d, max matrix error %.2e, pending snapshot %s, bad %s' % (len(new), max(e for P, o, e in new.values()), des.snapshots.hasPendingSnapshot, bad))
        if bad:
            for k, (P, o, e) in new.items():
                o.deleteMe()
            w('mismatch: new instances deleted, stop')
            return
        # 2. my Stage 19 rigid groups (old members), the old instances, then the three position captures
        lc = root.occurrences.itemByName(LIFT).component
        for rg in list(lc.rigidGroups):
            if rg.name.startswith('RG Stage 19'):
                w('delete group %s: %s' % (rg.name[:40], rg.deleteMe()))
        olds = sorted(old.items(), key=lambda kv: -(kv[1][1].nativeObject.timelineObject.index if kv[1][1].nativeObject and kv[1][1].nativeObject.timelineObject else 0))
        for key, (P, c) in olds:
            nat = c.nativeObject
            ok = nat.deleteMe() if nat else c.deleteMe()
            w('  delete old %s: %s' % (key, ok))
        for i in range(tl.count - 1, tl.count - 40, -1):
            it = tl.item(i)
            if it.name in ('Position48', 'Position49', 'Position51'):
                w('delete %d %s (health %d): %s' % (i, it.name, it.healthState, it.entity.deleteMe()))
        # 3. rigid groups again, with the new instances
        for name, part, keys in GROUPS:
            pt = next(o for o in lc.occurrences if o.component.name.startswith(part))
            coll = adsk.core.ObjectCollection.create()
            coll.add(pt)
            for k in keys:
                coll.add(new[k][1])
            r = lc.rigidGroups.add(coll, False)
            r.name = name
            w('group %s: %d' % (name[:40], r.occurrences.count))
        # 4. verify
        for pname, items in SPEC.items():
            P = root.occurrences.itemByName(pname)
            kids = list(P.childOccurrences)
            for key, pref, x, y, z in items:
                d = min(math.dist(wpos(k), (x, y, z)) for k in kids if k.component.name.startswith(pref))
                n = sum(1 for k in kids if k.component.name.startswith(pref) and math.dist(wpos(k), (x, y, z)) < 0.05)
                w('  %-8s %.3f (instances there: %d)' % (key, d, n))
        tail = [(i, tl.item(i).name[:50], tl.item(i).healthState) for i in range(tl.count - 45, tl.count) if tl.item(i).healthState in (1, 2)]
        w('timeline %d marker %d pending %s; tail warnings %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot, tail))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
