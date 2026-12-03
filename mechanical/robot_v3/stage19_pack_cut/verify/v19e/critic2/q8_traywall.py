"""q8: the tray side walls where the front upper-bridge M3x10 (y -25.1, z 44.5) pass (critic-1's rearR/rearL crops of
the bc tray, 19e; identical volume in 19d): YZ sections at several |x| -> clearance hole centre / radius, and the
tray's inner face x vs the bridge end face (|x| 34.0)."""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *
for side, nm in ((1, 'rearR'), (-1, 'rearL')):
    for state in ('before', 'after'):
        c = read_brep(CRIT1 + 'k1_bc_tray_%s_%s.brep' % (state, nm))
        print('%s %s: vol %.3f %s' % (nm, state, c.Volume(), bbs(c.BoundingBox())), flush=True)
    c = read_brep(CRIT1 + 'k1_bc_tray_after_%s.brep' % nm)
    for ax in (28.6, 34.1, 34.3, 35.0, 36.0, 37.0, 37.7):
        x = side * ax
        es = section_edges(c, (x, 0, 0), (1, 0, 0))
        es = [e for e in es if any(-28.5 <= p[1] <= -21.5 and 40.5 <= p[2] <= 48.5 for p in (e[1], e[2]))]
        print('  x %+.2f: %d edges' % (x, len(es)), flush=True)
        for kind, p0, p1, ex in sorted(es, key=lambda e: (e[0], e[1][1], e[1][2])):
            if kind == 'CIRC':
                print('     CIRC r %.4f c (%.3f, %.3f, %.3f) arc %.1f' % (ex[0], ex[1][0], ex[1][1], ex[1][2], ex[2]))
            else:
                print('     %s (%.3f, %.3f, %.3f) -> (%.3f, %.3f, %.3f)' % ((kind,) + p0 + p1))
    es = section_edges(c, (0, 0, 44.5), (0, 0, 1))
    es = [e for e in es if any(-28.0 <= p[1] <= -22.0 and 26.0 <= abs(p[0]) <= 40.0 for p in (e[1], e[2]))]
    print('  z 44.5 (XY): %d edges' % len(es))
    for kind, p0, p1, ex in sorted(es, key=lambda e: (e[0], e[1][0], e[1][1])):
        print('     %s (%.3f, %.3f) -> (%.3f, %.3f)' % (kind, p0[0], p0[1], p1[0], p1[1]))
