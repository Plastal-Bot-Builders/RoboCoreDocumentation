"""v11b: condense the v11 near-pair tables: per pose, the minimum per (servo group or case face, frame face)."""
import re, sys
W2 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/'
for case in sys.argv[1:]:
    pose, rows = None, {}
    out = []

    def flush():
        if pose is None:
            return
        out.append(pose)
        for (a, b), v in sorted(rows.items(), key=lambda kv: kv[1]):
            out.append('   %.4f  %-52s | %s' % (v, a, b))

    for line in open(W2 + 'v11_pairs_%s_out.txt' % case):
        if line.startswith('== '):
            flush()
            pose, rows = line.rstrip(), {}
            continue
        m = re.match(r'\s+(\d+\.\d+)\s+(\S+) (.*?)\s+\| (.*)$', line.rstrip())
        if not m:
            continue
        v, g, sface, fface = float(m.group(1)), m.group(2), m.group(3).strip(), m.group(4).strip()
        a = g if g != 'case' else 'case ' + sface
        k = (a, fface)
        rows[k] = min(rows.get(k, 9), v)
    flush()
    open(W2 + 'v11b_condensed_%s.txt' % case, 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))
