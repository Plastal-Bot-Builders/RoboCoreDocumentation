"""Pairs of hardware occurrences in bc / s18 whose origins are within 3 mm (leftover old + new screw in one hole?)."""
import json, math
r = json.load(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/pc_hw_dump.json'))
C = {'bc': -225.6, 's18': -676.8}
for robot, cx in C.items():
    rr = [e for e in r if abs(e['world'][3] * 10 - cx) < 112]
    print(robot, len(rr))
    for i in range(len(rr)):
        for j in range(i + 1, len(rr)):
            a, b = rr[i], rr[j]
            pa = [a['world'][k] * 10 for k in (3, 7, 11)]
            pb = [b['world'][k] * 10 for k in (3, 7, 11)]
            d = math.dist(pa, pb)
            if d < 3.0:
                print('  %.2f mm  %s  |  %s' % (d, a['component'][:55], b['component'][:55]))
