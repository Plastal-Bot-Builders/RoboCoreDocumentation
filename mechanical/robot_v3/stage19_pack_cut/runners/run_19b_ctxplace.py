import adsk.core, adsk.fusion, traceback, math
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_ctxplace_log.txt'
LIFT_C = 'Stage 10 Lift + gripper (tray copy)'
S11_C = 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy)'
OFF = {'bc': (225.6, 0.0), 's17': (451.2, 0.0), 's18': (676.8, 4.5)}
# item (component prefix, bc robot position) -> reference part (name prefix in the same component)
LIFT_ITEMS = [('brg', 'Bearing 683ZZ', (-29.0, 64.0, 77.0), 'Stage 10 Lift arm L'), ('m314', 'Screw ISO 7380 M3x14', (-32.0, 64.0, 77.0), 'MG90S:3'),
              ('nyl', 'Nut ISO 10511', (-23.5, 64.0, 77.0), 'MG90S:3'), ('stubLlo', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', (-10.0, 141.77, 84.84), 'Stage 10 Gripper head'),
              ('stubR', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', (10.0, 141.77, 84.84), 'Stage 10 Gripper head'),
              ('stubLup', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', (-10.0, 141.8, 117.5), 'Stage 10 Gripper head'),
              ('horn', 'Screw MG90S kit horn', (27.4, 64.0, 77.0), 'Stage 10 Lift arm R'), ('tabLf', 'Screw MG90S kit tab', (12.0, 44.7, 77.0), 'MG90S:3'),
              ('tabLr', 'Screw MG90S kit tab', (12.0, 72.5, 77.0), 'MG90S:3'), ('tabGf', 'Screw MG90S kit tab', (10.0, 133.3, 126.7), 'Stage 10 Gripper head'),
              ('tabGr', 'Screw MG90S kit tab', (10.0, 161.1, 126.7), 'Stage 10 Gripper head')]
HS = [('hs1', (15.66, 148.76, 112.64)), ('hs2', (18.18, 151.87, 112.64))]
S11_ITEMS = [('pcb1', (30.85, -26.95, 53.5)), ('pcb2', (-30.95, -26.8, 53.5))]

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

def rpos(m, k):
    dx, dz = OFF[k]
    return (m[0][3] * 10 + dx, m[1][3] * 10, m[2][3] * 10 + dz)

def maxdiff(a, b):
    return max(abs(a[r][c] - b[r][c]) * (10 if c == 3 else 1) for r in range(3) for c in range(4))

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        lifts = {ctx_of(o.fullPathName): o for o in root.allOccurrences if o.component.name == LIFT_C}
        s11s = {ctx_of(o.fullPathName): o for o in root.allOccurrences if o.component.name.startswith(S11_C)}
        lc, c11 = lifts['bc'].component, s11s['bc'].component
        def nat_at(comp, P, pref, pos):
            best = None
            for o in comp.occurrences:
                if o.component.name.startswith(pref):
                    d = math.dist(rpos(cells(o.createForAssemblyContext(P).transform2), 'bc'), pos)
                    if best is None or d < best[0]:
                        best = (d, o)
            return best
        def nat_named(comp, pref):
            return next(o for o in comp.occurrences if o.name.startswith(pref) or o.component.name.startswith(pref))
        plan = []   # (key, native item, native ref, parent occurrences by ctx, bc world matrix of item or None)
        for key, pref, pos, ref in LIFT_ITEMS:
            d, n = nat_at(lc, lifts['bc'], pref, pos)
            if d > 0.02:
                w('%s not at its bc place (%.3f): stop' % (key, d)); return
            plan.append((key, n, nat_named(lc, ref), lifts, None))
        hsn = sorted([o for o in lc.occurrences if o.component.name.startswith('Screw 2 mm self-tapper')], key=lambda o: o.name)
        jaw = nat_named(lc, 'Stage 10 Jaw R')
        for (key, pos), n in zip(HS, hsn):
            bcw = [[1, 0, 0, (pos[0] - 225.6) / 10.0], [0, 1, 0, pos[1] / 10.0], [0, 0, 1, pos[2] / 10.0], [0, 0, 0, 1]]
            plan.append((key, n, jaw, lifts, bcw))
        ref11 = next(o for o in c11.occurrences if o.component.name.startswith('Screw ISO 7045 M2x6') and math.dist(rpos(cells(o.createForAssemblyContext(s11s['bc']).transform2), 'bc'), (-30.5, 26.6, 53.5)) < 0.05)
        for key, pos in S11_ITEMS:
            d, n = nat_at(c11, s11s['bc'], 'Screw ISO 7045 M2x6', pos)
            if d > 0.02:
                w('%s not at its bc place (%.3f): stop' % (key, d)); return
            plan.append((key, n, ref11, s11s, None))
        w('plan %d items' % len(plan))
        # targets: item_ctx = ref_ctx * ref_bc^-1 * item_bc
        sets = []
        for key, n, ref, Ps, bcw in plan:
            item_bc = bcw if bcw else cells(n.createForAssemblyContext(Ps['bc']).transform2)
            ref_bc = cells(ref.createForAssemblyContext(Ps['bc']).transform2)
            rel = mul(rinv(ref_bc), item_bc)
            for k, P in Ps.items():
                if k == 'bc' and not bcw:
                    continue
                tgt = mul(cells(ref.createForAssemblyContext(P).transform2), rel)
                sets.append((key, k, n, P, tgt))
        for key, k, n, P, tgt in sets:
            n.createForAssemblyContext(P).transform2 = mat_from(tgt)
        w('set %d context positions; pending %s' % (len(sets), des.snapshots.hasPendingSnapshot))
        if des.snapshots.hasPendingSnapshot:
            s = des.snapshots.add()
            w('snapshot %s' % (s.timelineObject.name if s and s.timelineObject else s))
        # verify: every item keeps the same placement relative to its reference in every context
        worst = 0.0
        for key, n, ref, Ps, bcw in plan:
            item_bc = bcw if bcw else None
            rel_bc = mul(rinv(cells(ref.createForAssemblyContext(Ps['bc']).transform2)), cells(n.createForAssemblyContext(Ps['bc']).transform2))
            line = '%-8s' % key
            for k, P in Ps.items():
                rel = mul(rinv(cells(ref.createForAssemblyContext(P).transform2)), cells(n.createForAssemblyContext(P).transform2))
                e = maxdiff(rel, rel_bc)
                worst = max(worst, e)
                line += ' | %s %s rel-err %.3f' % (k, tuple(round(v, 2) for v in rpos(cells(n.createForAssemblyContext(P).transform2), k)), e)
            w(line)
        w('worst relative error %.4f (mm / rotation cell)' % worst)
        tl = des.timeline
        for i in range(tl.count - 6, tl.count):
            it = tl.item(i)
            w('  %d %s health %d %s' % (i, it.name[:50], it.healthState, (it.errorOrWarningMessage or '')[:60]))
        w('pending %s' % des.snapshots.hasPendingSnapshot)
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
