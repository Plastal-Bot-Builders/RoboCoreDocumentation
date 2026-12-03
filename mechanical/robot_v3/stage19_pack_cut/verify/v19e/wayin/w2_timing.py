"""w2: timing + sanity of the distance calls (bc_19e) at a few poses: crop solid vs face subset vs full solid."""
import sys, time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin/')
from wlib import *
case = sys.argv[1] if len(sys.argv) > 1 else 'bc_19e'
servo = read_brep(W + 'servo_robot_bc_19e.brep')
sols = subshapes(servo, TopAbs_SOLID)
crop = read_brep(W + 'frame_crop_%s.brep' % case)
faces = read_brep(W + 'frame_faces_%s.brep' % case)
full = None
if '--full' in sys.argv:
    full = read_brep(W + 'frame_full_%s.brep' % case)
groups = {g: compound([sols[i] for i in idx]) for g, idx in SERVO_GROUPS.items()}
for (dx, dz) in [(0, 0), (-2.7, 0), (-2.7, 5), (-2.7, 10), (-1.35, 0)]:
    S = moved(servo, dx, 0, dz)
    t0 = time.time(); dc, _ = dist(S, crop); t1 = time.time()
    df, _ = dist(S, faces); t2 = time.time()
    per = {}
    for g, c in groups.items():
        tg = time.time(); per[g] = (dist(moved(c, dx, 0, dz), crop)[0], time.time() - tg)
    s = '  dx %+5.2f dz %5.2f: crop %.4f (%.2f s) faces %.4f (%.2f s) | ' % (dx, dz, dc, t1 - t0, df, t2 - t1) + ' '.join('%s %.4f (%.2fs)' % (g, v[0], v[1]) for g, v in per.items())
    if full is not None:
        t3 = time.time(); dfu, _ = dist(S, full); s += ' | full %.4f (%.1f s)' % (dfu, time.time() - t3)
    print(s, flush=True)
