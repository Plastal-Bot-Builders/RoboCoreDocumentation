"""q2: plane sections of the frames (critic-1's validated 'servo' crops, robot coordinates) around the 19e strip and the
rear lift-servo tab pilot (y 72.554, z 76.996), 19d vs 19e, both robots. Prints every section edge inside a window.
usage: q2_sections.py robot"""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *

robot = sys.argv[1]
key = FRAME[robot]
t0 = time.time()
PLANES = [('x', v) for v in (14.9, 16.0, 17.5, 18.65, 18.75, 18.9, 19.5, 20.5, 21.15, 21.25, 21.5)] + \
         [('z', v) for v in (69.5, 72.0, 74.0, 76.996, 80.0, 84.0)] + [('y', v) for v in (69.4, 70.0, 70.45, 70.55, 71.0)]
WIN = dict(x=(12.0, 24.0), y=(66.0, 77.5), z=(64.0, 87.0))


def inwin(p):
    return all(WIN[a][0] - 1e-6 <= p[i] <= WIN[a][1] + 1e-6 for i, a in enumerate('xyz'))


def f(p):
    return '(%.3f, %.3f, %.3f)' % p


for state in ('before', 'after'):
    crop = read_brep(CRIT1 + 'k1_%s_%s_%s_servo.brep' % (robot, key, state))
    print('=' * 20, robot, key, state, 'crop vol %.3f' % crop.Volume(), flush=True)
    for ax, v in PLANES:
        o = {'x': (v, 0, 0), 'y': (0, v, 0), 'z': (0, 0, v)}[ax]
        n = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax]
        es = section_edges(crop, o, n)
        es = [e for e in es if inwin(e[1]) or inwin(e[2])]
        print('  plane %s = %.3f: %d edges in window' % (ax, v, len(es)), flush=True)
        for kind, p0, p1, extra in sorted(es, key=lambda e: (e[0], e[1])):
            if kind == 'CIRC':
                r, c, arc = extra
                print('     CIRC r %.4f c %s arc %.1f  %s -> %s' % (r, f(c), arc, f(p0), f(p1)))
            else:
                print('     %s %s -> %s' % (kind, f(p0), f(p1)))
print('done %.0f s' % (time.time() - t0), flush=True)
