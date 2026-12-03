"""Stage 19e regression, part 2: load the three changed parts (tray / bc, frame18 / s18, upper_bridge / bc) in the 19d
and 19e states, move them to robot coordinates, save BREP copies (for the later steps) and print whole-part properties.
Output: r2_targets_out.txt, brep/<robot>_<key>_<state>.brep, r2_targets.json"""
import json
import os
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/regress/')
from common import *  # noqa
import cadquery as cq

L = Log('r2_targets_out.txt')
os.makedirs(OUT + 'brep', exist_ok=True)
res = {}
only = sys.argv[1:]
for robot, key in TARGETS:
    if only and key not in only:
        continue
    for state in ('19d', '19e'):
        t0 = time.time()
        s = load_robot_part(state, robot, key)
        t1 = time.time()
        cq.Shape.cast(s).exportBrep(OUT + 'brep/%s_%s_%s.brep' % (robot, key, state))
        p = props(s)
        res['%s/%s/%s' % (robot, key, state)] = p
        L('%-4s %-13s %s  vol %.4f mm3  area %.4f mm2  solids %d shells %d faces %d edges %d vertices %d  bbox %s  (load %.1fs, props %.1fs)' % (
            robot, key, state, p['volume'], p['area'], p['solids'], p['shells'], p['faces'], p['edges'], p['vertices'],
            fmt_bb(p['bbox']), t1 - t0, time.time() - t1))
    a, e = res['%s/%s/19d' % (robot, key)], res['%s/%s/19e' % (robot, key)]
    L('     %-13s 19e-19d: vol %+.4f mm3, area %+.4f mm2, faces %+d, bbox change %s' % (
        key, e['volume'] - a['volume'], e['area'] - a['area'], e['faces'] - a['faces'],
        [round(x - y, 6) for x, y in zip(e['bbox'], a['bbox'])]))
json.dump(res, open(OUT + 'r2_targets.json', 'w'), indent=1)
L('done', L.t())
