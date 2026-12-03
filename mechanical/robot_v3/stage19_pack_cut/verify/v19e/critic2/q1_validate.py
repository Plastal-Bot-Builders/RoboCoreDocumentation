"""q1: focused validation of critic-1's k1 crops (robot coordinates) around the 19e strip and the rear tab pilot.
Random points in (a) the post neighbourhood x 14..22.5, y 67..77, z 66..86.5 and (b) the strip grown by 0.3 mm
x 18.4..21.6, y 69.2..70.8, z 67.9..85.9 are classified against the whole frame (from the STEP export) and against the
crop (BRepClass3d_SolidClassifier). Also checks the whole-part volume delta 19d -> 19e.
usage: q1_validate.py robot state crop N"""
import random
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *

robot, state, cropname, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
key = FRAME[robot]
t0 = time.time()
whole = part(state, robot, key)
print('%s %s %s: whole vol %.3f %s  [%.0f s]' % (robot, state, key, whole.Volume(), bbs(whole.BoundingBox()), time.time() - t0), flush=True)
crop = read_brep(CRIT1 + 'k1_%s_%s_%s_%s.brep' % (robot, key, state, cropname))
print('crop %s: vol %.3f solids %d %s' % (cropname, crop.Volume(), len(crop.Solids()), bbs(crop.BoundingBox())), flush=True)
W, C = Inside(whole), Inside(crop)
rng = random.Random(1234)
regions = [('post', (14.0, 22.5, 67.0, 77.0, 66.0, 86.5)), ('strip+0.3', (18.4, 21.6, 69.2, 70.8, 67.9, 85.9))]
for name, b in regions:
    mism, nin, non = 0, 0, 0
    bad = []
    t1 = time.time()
    for i in range(N):
        p = (rng.uniform(b[0], b[1]), rng.uniform(b[2], b[3]), rng.uniform(b[4], b[5]))
        a1, a2 = W.state(p), C.state(p)
        nin += a1 == 'IN'
        non += 'ON' in (a1, a2)
        if (a1 == 'IN') != (a2 == 'IN') and 'ON' not in (a1, a2):
            mism += 1
            bad.append((p, a1, a2))
    print('  region %-10s %s: %d pts, whole IN %d, ON %d, mismatches %d  [%.0f s]' % (name, b, N, nin, non, mism, time.time() - t1), flush=True)
    for p, a1, a2 in bad[:10]:
        print('     mismatch at (%.3f %.3f %.3f): whole %s crop %s' % (p + (a1, a2)), flush=True)
print('done %.0f s' % (time.time() - t0), flush=True)
