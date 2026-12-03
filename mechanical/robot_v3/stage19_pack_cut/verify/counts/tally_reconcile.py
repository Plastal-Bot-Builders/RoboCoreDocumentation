"""Replicate run_19b_place.py's unfiltered whole-design tally (substring keys over root.allOccurrences) on pc_hw_dump.json.
If the dump (startswith-filtered) had missed any occurrence whose name carries one of these size keys, the numbers would
fall short of the Fusion-side 'after' tally logged in run_19b_place_log.txt."""
import ast, json
from collections import Counter
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
dump = json.load(open(PC + 'pc_hw_dump.json'))
KEYS = ('M3x8', 'M3x40', 'M2x4', 'M2x8', 'M2x10', 'ISO 4032 M3', 'Washer', 'MR85ZZ', 'Dowel', 'M3x10', 'M2x6', 'M3x14', 'nyloc', '683ZZ', 'MG90S kit')
c = Counter()
for e in dump:
    for k in KEYS:
        if k in e['component']:
            c[k] += 1
log = open(PC + 'run_19b_place_log.txt').read().splitlines()
after = ast.literal_eval([l for l in log if l.startswith('after:')][0][len('after: '):])
before = ast.literal_eval([l for l in log if l.startswith('before:')][0][len('before: '):])
print('%-12s %7s %7s %7s' % ('key', 'before', 'after', 'dump'))
for k in KEYS:
    print('%-12s %7s %7s %7s %s' % (k, before.get(k, 0), after.get(k, 0), c.get(k, 0), '' if after.get(k, 0) == c.get(k, 0) else '<-- differs'))
