"""w3: servo way-in sweep for one case (bc_19e | bc_19d | s18_19e | s18_19d).
Servo = all 16 solids of servo_lift at its final place (robot mm), moved by (dx, 0, dz).
  descent at dx -2.7: dz 30 -> 15 step 0.25, 15 -> 1 step 0.1, 1 -> 0 step 0.02
  slide at dz 0 and dz 0.5: dx -2.7 -> 0 step 0.05
Distance = BRepExtrema_DistShapeShape(servo, frame crop solid); per servo group too. Cross-check: same distance against the
frame's face subset (no boolean) every 5th pose and whenever d < 0.1. For d < 0.1: solution supports + normals.
For d < 1e-4: Common volume (BRepAlgoAPI) of each group with the crop."""
import sys, time, json
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin/')
from wlib import *
case = sys.argv[1]
servo = read_brep(W + 'servo_robot_%s.brep' % case)
sols = subshapes(servo, TopAbs_SOLID)
assert len(sols) == 16
crop = read_brep(W + 'frame_crop_%s.brep' % case)
csol = subshapes(crop, TopAbs_SOLID)[0]
faces = read_brep(W + 'frame_faces_%s.brep' % case)
groups = {g: compound([sols[i] for i in idx]) for g, idx in SERVO_GROUPS.items()}

def frange(a, b, step):
    n = int(round(abs(b - a) / step))
    return [round(a + (b - a) * i / n, 4) for i in range(n + 1)]

poses = []
for dz in frange(30.0, 15.0, 0.25)[:-1] + frange(15.0, 1.0, 0.1)[:-1] + frange(1.0, 0.0, 0.02):
    poses.append(('descent', -2.7, dz))
for dzs in (0.0, 0.5):
    for dx in frange(-2.7, 0.0, 0.05):
        poses.append(('slide_dz%.1f' % dzs, dx, dzs))
print('case %s: %d poses' % (case, len(poses)), flush=True)
res = []
T0 = time.time()
for i, (path, dx, dz) in enumerate(poses):
    S = moved(servo, dx, 0, dz)
    d, D = dist(S, csol)
    rec = {'path': path, 'dx': dx, 'dz': dz, 'd': d, 'groups': {}}
    for g, c in groups.items():
        rec['groups'][g] = dist(moved(c, dx, 0, dz), csol)[0]
    if i % 5 == 0 or d < 0.1:
        rec['d_faces'] = dist(S, faces)[0]
    if d < 0.1:
        n, sol = describe_solutions(D)
        rec['nsol'] = n
        rec['sol'] = sol
        # per-group solutions for the groups under 0.1
        rec['gsol'] = {}
        for g, c in groups.items():
            if rec['groups'][g] < 0.1:
                dg, Dg = dist(moved(c, dx, 0, dz), csol)
                rec['gsol'][g] = describe_solutions(Dg, 6)
    if d < 1e-4:
        rec['common'] = {g: common_vol(moved(c, dx, 0, dz), csol) for g, c in groups.items() if rec['groups'][g] < 1e-4}
    res.append(rec)
    gmin = min(rec['groups'], key=lambda g: rec['groups'][g])
    print('%-12s dx %+6.3f dz %7.3f  d %.4f  nearest %-12s %s%s%s  [%.0f s]' % (
        path, dx, dz, d, gmin, ' '.join('%s=%.3f' % (g[:6], v) for g, v in rec['groups'].items()),
        (' faces=%.4f' % rec['d_faces']) if 'd_faces' in rec else '',
        (' COMMON %s' % {g: round(v, 4) for g, v in rec['common'].items()}) if 'common' in rec else '', time.time() - T0), flush=True)
json.dump(res, open(W + 'w3_sweep_%s.json' % case, 'w'), indent=1)
print('done %.0f s' % (time.time() - T0), flush=True)
