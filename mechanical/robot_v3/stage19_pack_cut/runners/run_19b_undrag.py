import adsk.core, adsk.fusion, traceback, math
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_undrag_log.txt'
OFF = {'bc': (225.6, 0.0), 's17': (451.2, 0.0), 's18': (676.8, 4.5)}

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def ctx_of(path):
    return 's18' if 'Stage 18' in path else ('s17' if 'Stage 15' in path else 'bc')

def bbox_robot(o, k):
    dx, dz = OFF[k]
    xs, ys, zs = [], [], []
    bodies = list(o.bRepBodies) or [b for c in o.childOccurrences for b in c.bRepBodies]
    for b in bodies:
        bb = b.boundingBox
        xs += [bb.minPoint.x * 10 + dx, bb.maxPoint.x * 10 + dx]
        ys += [bb.minPoint.y * 10, bb.maxPoint.y * 10]
        zs += [bb.minPoint.z * 10 + dz, bb.maxPoint.z * 10 + dz]
    return 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)) if xs else 'no bodies'

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        tl = des.timeline
        lifts = [o for o in root.allOccurrences if o.component.name == 'Stage 10 Lift + gripper (tray copy)']
        lc = lifts[0].component
        for rg in sorted([g for g in lc.rigidGroups if g.name.startswith('RG Stage 19')], key=lambda g: -g.timelineObject.index):
            w('delete group %d %s: %s' % (rg.timelineObject.index, rg.name[:50], rg.deleteMe()))
        for i in range(tl.count - 1, tl.count - 30, -1):
            it = tl.item(i)
            if it.name == 'Position51':
                w('delete %d Position51: %s' % (i, it.entity.deleteMe()))
                break
        for pref in ('Stage 10 Gripper head', 'Stage 10 Jaw R', 'Stage 10 Lift arm L', 'Stage 10 Lift link L', 'MG90S:4', 'Bearing 683ZZ 3x7x3 (STEP; Stage 13 pivots):1'):
            nat = next(o for o in lc.occurrences if o.name.startswith(pref) or o.component.name.startswith(pref))
            for L in lifts:
                k = ctx_of(L.fullPathName)
                w('%-30s %-3s %s' % (nat.name[:30], k, bbox_robot(nat.createForAssemblyContext(L), k)))
        for i in range(tl.count - 10, tl.count):
            it = tl.item(i)
            w('  %d %s health %d %s' % (i, it.name[:50], it.healthState, (it.errorOrWarningMessage or '')[:60]))
        w('timeline %d marker %d pending %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
