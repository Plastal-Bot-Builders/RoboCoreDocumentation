"""v7: dense passes (fine steps) for the groups that set the minima, so that the sampled minimum can be certified between
samples with the Lipschitz bound of a translation: on an interval of length h with end distances d0, d1 the true
distance is >= (d0 + d1 - h) / 2.
usage: v7_dense.py <case>
passes: descent at dx -2.7, dz 12 -> 0 step 0.02 (case+tabs and spline solids);
        landing at dx -2.7, dz 0.6 -> 0 step 0.01 (bottom label + case);
        slide at dz 0 and 0.5, dx -2.7 -> 0 step 0.01 (case+tabs and bottom label)."""
import sys, time, json
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *

case = sys.argv[1]
S = read_brep(W2 + 'servo_%s.brep' % case)
sols = subshapes(S, TopAbs_SOLID)
grp = {g: compound([s for i, s in enumerate(sols) if GROUP_OF[i] == g]) for g in GROUPS}
C = subshapes(read_brep(W2 + 'crop_%s.brep' % case), TopAbs_SOLID)[0]


def frange(a, b, step):
    n = max(1, int(round(abs(b - a) / step)))
    return [round(a + (b - a) * i / n, 5) for i in range(n + 1)]


passes = [('descent dx-2.7', ['case', 'spline'], [(-2.7, z) for z in frange(12.0, 0.0, 0.02)], 'dz'),
          ('landing dx-2.7', ['label_bot', 'case'], [(-2.7, z) for z in frange(0.6, 0.0, 0.01)], 'dz'),
          ('slide dz0', ['case', 'label_bot'], [(x, 0.0) for x in frange(-2.7, 0.0, 0.01)], 'dx'),
          ('slide dz0.5', ['case', 'label_bot'], [(x, 0.5) for x in frange(-2.7, 0.0, 0.01)], 'dx')]
out = {}
for name, gl, P, var in passes:
    T0 = time.time()
    res = {g: [] for g in gl}
    for dx, dz in P:
        Cm = C.Moved(TopLoc_Location(translation(-dx, 0, -dz)))
        for g in gl:
            res[g].append(dist(grp[g], Cm)[0])
    print('== %s %s: %d poses (%.0f s)' % (case, name, len(P), time.time() - T0), flush=True)
    for g in gl:
        d = res[g]
        i = min(range(len(d)), key=lambda k: d[k])
        lb = min((d[k] + d[k + 1] - abs((P[k + 1][0] - P[k][0]) + (P[k + 1][1] - P[k][1]))) / 2 for k in range(len(d) - 1))
        # where is the group within 0.001 of its minimum / under 0.3 mm
        near = [P[k] for k in range(len(d)) if d[k] < d[i] + 1e-3]
        u03 = [P[k] for k in range(len(d)) if d[k] < 0.3]
        v = 1 if var == 'dz' else 0
        print('  %-9s min %.5f at dx %+.3f dz %.3f; min within 1e-3 over %s %.3f..%.3f (%d samples); samples < 0.3 mm: %s; '
              'Lipschitz lower bound between samples %.5f' % (
                  g, d[i], P[i][0], P[i][1], var, min(p[v] for p in near), max(p[v] for p in near), len(near),
                  ('%s %.3f..%.3f (%d)' % (var, min(p[v] for p in u03), max(p[v] for p in u03), len(u03))) if u03 else 'none', lb),
              flush=True)
    out[name] = {'poses': P, 'd': res}
json.dump(out, open(W2 + 'v7_dense_%s.json' % case, 'w'))
print('done', flush=True)
