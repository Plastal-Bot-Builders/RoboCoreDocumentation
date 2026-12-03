import adsk.core, adsk.fusion, traceback
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_inspect_log.txt'

def run(_context: str):
    log = []
    try:
        g = {}
        exec(open(LIB, encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        log.append('modified %s; pending snapshot %s' % (app.activeDocument.isModified, des.snapshots.hasPendingSnapshot))
        log.append(g['step_hw_inventory']())
        lift = root.occurrences.itemByName(g['LIFT'])
        lc = lift.component
        log.append('--- rigid groups in the lift component')
        for rg in lc.rigidGroups:
            log.append('  %s: %s' % (rg.name, [o.name[:34] for o in rg.occurrences]))
        log.append('--- joints / as-built joints touching hardware in the lift component')
        for coll, nm in ((lc.joints, 'joint'), (lc.asBuiltJoints, 'asbuilt')):
            for j in coll:
                try:
                    o1, o2 = j.occurrenceOne, j.occurrenceTwo
                    n1 = o1.name if o1 else '-'
                    n2 = o2.name if o2 else '-'
                except Exception:
                    n1 = n2 = '?'
                if any(k in (n1 + n2) for k in ('Screw', 'Nut', 'Bearing')):
                    log.append('  %s %s: %s | %s' % (nm, j.name, n1[:40], n2[:40]))
        for par in ('Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1', 'Stage 12 Running gear + sensors (tray copy):1'):
            p = root.occurrences.itemByName(par)
            log.append('--- %s' % par[:40])
            for c in p.childOccurrences:
                n = c.component.name
                if n.startswith(('Screw ISO 7045 M2x6', 'Screw ISO 7380 M3x10 button (STEP; thread')):
                    log.append('  %-60s %s' % (c.name[:60], g['_world'](c)))
        tl = des.timeline
        log.append('--- timeline tail (count %d, marker %d)' % (tl.count, tl.markerPosition))
        for i in range(tl.count - 14, tl.count):
            it = tl.item(i)
            log.append('  %d %s %s' % (i, it.name[:70], it.healthState))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
