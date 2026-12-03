import adsk.core, adsk.fusion
LIB = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_fusion_lib.py'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_place_log.txt'

def run(_context: str):
    g = {}
    exec(open(LIB, encoding='utf-8').read(), g)
    app, des, root = g['ctx']()
    def counts():
        from collections import Counter
        c = Counter()
        for o in root.allOccurrences:
            n = o.component.name
            for k in ('M3x8', 'M3x40', 'M2x4', 'M2x8', 'M2x10', 'ISO 4032 M3', 'Washer', 'MR85ZZ', 'Dowel', 'M3x10', 'M2x6', 'M3x14', 'nyloc', '683ZZ', 'MG90S kit'):
                if k in n:
                    c[k] += 1
        return dict(c)
    log = ['before: %s' % counts()]
    log.append(g['step_hw_lift_place_and_remove']())
    log.append(g['step_hw_bc_place_and_remove']())
    log.append('after: %s' % counts())
    tl = des.timeline
    log.append('timeline %d unhealthy %s' % (tl.count, [(i, tl.item(i).name[:40], tl.item(i).healthState) for i in range(3400, tl.count) if tl.item(i).healthState not in (0, 5)]))
    s = '\n'.join(log)
    open(OUT, 'w').write(s)
    print(s)
