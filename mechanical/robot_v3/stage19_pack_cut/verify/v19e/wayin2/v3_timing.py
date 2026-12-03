"""v3: timing + first look: per-group servo-to-frame distances at a few poses (crop solid vs face subset vs full frame)."""
import sys, time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *

case = sys.argv[1] if len(sys.argv) > 1 else 'bc_19e'
full = '--full' in sys.argv
S = read_brep(W2 + 'servo_%s.brep' % case)
sols = subshapes(S, TopAbs_SOLID)
grp = {g: compound([s for i, s in enumerate(sols) if GROUP_OF[i] == g]) for g in GROUPS}
C = subshapes(read_brep(W2 + 'crop_%s.brep' % case), TopAbs_SOLID)[0]
Fs = read_brep(W2 + 'faces_%s.brep' % case)
F = read_brep(W2 + 'frame_full_%s.brep' % case) if full else None
cidx = FaceIndex(C)
for dx, dz in ((-2.7, 25.0), (-2.7, 12.0), (-2.7, 5.0), (-2.7, 0.0), (0.0, 0.0), (-1.35, 0.5)):
    out = []
    for g in GROUPS:
        t0 = time.time()
        d, D = dist(moved(grp[g], dx, 0, dz), C)
        n, sl = solutions(D, 1)
        k2 = sl[0]['kind2'] if sl else '-'
        fid = cidx.ident(sl[0]['sub2'], k2)[1] if sl else '-'
        out.append('%s %.4f (%s %s, %.2fs)' % (g, d, k2, fid, time.time() - t0))
    t0 = time.time(); da, _ = dist(moved(S, dx, 0, dz), C); ta = time.time() - t0
    t0 = time.time(); dfc, _ = dist(moved(S, dx, 0, dz), Fs); tf = time.time() - t0
    s = 'dx %+5.2f dz %5.2f | all->crop %.4f (%.2fs) all->faces %.4f (%.2fs) | %s' % (dx, dz, da, ta, dfc, tf, ' | '.join(out))
    if F is not None:
        t0 = time.time(); dfu, _ = dist(moved(S, dx, 0, dz), F); s += ' | all->full %.4f (%.0fs)' % (dfu, time.time() - t0)
    print(s, flush=True)
