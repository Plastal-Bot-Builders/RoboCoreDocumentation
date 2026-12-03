"""k1: crop the frames (before / after 19e) to boxes around the 19e cuts, robot coordinates; save BREPs here.
OpenCascade's Common with a box silently returns an empty result for some boxes on these frames (seen here with
x 8.03..30.07, y 56.03..82.07, z 58.03..92.07), so every crop is validated: N random points in the box are classified
against the whole solid and against the crop (BRepClass3d_SolidClassifier); a crop is kept only with 0 mismatches,
otherwise the box is nudged and retried."""
import random
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic/')
from k0_lib import *

BOXES = {
    'post': (10.13, 24.07, 60.03, 80.07, 62.03, 88.07),
    'servo': (-10.13, 24.07, 38.03, 79.07, 62.03, 88.07),
    'rearR': (22.03, 42.07, -40.07, -16.03, 34.03, 58.07),
    'rearL': (-42.07, -22.03, -40.07, -16.03, 34.03, 58.07),
}
JOBS = [('bc', 'tray', ['post', 'servo', 'rearR', 'rearL']), ('s18', 'frame18', ['post', 'servo']), ('bc', 'upper_bridge', [])]
NVAL = int(os.environ.get('NVAL', '1200'))
t0 = time.time()
rng = random.Random(19)
for robot, key, crops in JOBS:
    for state in ('before', 'after'):
        d, tj, _ = state_paths(state, robot)
        T = json.load(open(tj))
        t = trsf_from(T[key]['world'], robot)
        nat = load_native(d + '%s_native.step' % key)
        whole = apply(nat, t)
        print('%s %s %s: solids %d, volume %.3f (json %.3f) %s  [%.0f s]' % (robot, key, state, len(nat.Solids()), nat.Volume(),
              T[key]['volume_mm3'], bbs(whole.BoundingBox()), time.time() - t0), flush=True)
        save_brep(whole, OUT + 'k1_%s_%s_%s_whole.brep' % (robot, key, state)) if key == 'upper_bridge' else None
        W = Inside(whole)
        for name in crops:
            b0 = BOXES[name]
            ok = False
            for attempt in range(6):
                e = 0.37 * attempt
                b = (b0[0] - e, b0[1] + e * 0.7, b0[2] - e * 0.9, b0[3] + e * 0.6, b0[4] - e * 0.8, b0[5] + e * 0.5)
                c = BRepAlgoAPI_Common(nat.wrapped, native_box(t, b))
                c.Build()
                s = apply(cq.Shape.cast(c.Shape()), t)
                v = s.Volume()
                if v < 1.0:
                    print('   crop %-6s box %s: EMPTY (vol %.3f) - retry' % (name, b, v), flush=True)
                    continue
                C = Inside(s)
                mism, nin = 0, 0
                for i in range(NVAL):
                    p = (rng.uniform(b[0] + 0.01, b[1] - 0.01), rng.uniform(b[2] + 0.01, b[3] - 0.01), rng.uniform(b[4] + 0.01, b[5] - 0.01))
                    a1, a2 = W.state(p), C.state(p)
                    nin += a1 == 'IN'
                    if (a1 == 'IN') != (a2 == 'IN') and 'ON' not in (a1, a2):
                        mism += 1
                print('   crop %-6s box %s: vol %.3f solids %d %s; validation %d pts, %d inside, %d mismatches (box fraction inside %.4f -> %.1f mm3)  [%.0f s]' % (
                    name, tuple(round(x, 3) for x in b), v, len(s.Solids()), bbs(s.BoundingBox()), NVAL, nin, mism, nin / NVAL,
                    nin / NVAL * (b[1] - b[0]) * (b[3] - b[2]) * (b[5] - b[4]), time.time() - t0), flush=True)
                if mism == 0:
                    save_brep(s, OUT + 'k1_%s_%s_%s_%s.brep' % (robot, key, state, name))
                    json.dump({'box': b}, open(OUT + 'k1_%s_%s_%s_%s.json' % (robot, key, state, name), 'w'))
                    ok = True
                    break
            if not ok:
                print('   crop %-6s FAILED' % name, flush=True)
print('done %.0f s' % (time.time() - t0), flush=True)
