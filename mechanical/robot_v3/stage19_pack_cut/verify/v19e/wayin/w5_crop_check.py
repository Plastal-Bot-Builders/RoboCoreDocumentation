"""w5: is the box crop of the frame faithful? Random points in the servo's swept region classified against the full
frame solid and against the crop (BRepClass3d_SolidClassifier); count disagreements. Also the crop-vs-full distance
at three poses (BRepExtrema)."""
import sys, time, random
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin/')
from wlib import *
case = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
full = subshapes(read_brep(W + 'frame_full_%s.brep' % case), TopAbs_SOLID)[0]
crop = subshapes(read_brep(W + 'frame_crop_%s.brep' % case), TopAbs_SOLID)[0]
random.seed(7)
t0 = time.time()
agree = dis = nin = 0
bad = []
for i in range(N):
    p = (random.uniform(-9.6, 26.7), random.uniform(41.9, 75.2), random.uniform(70.0, 86.0))
    a = classify(full, p, 1e-6)
    b = classify(crop, p, 1e-6)
    nin += (a == 'IN')
    if a == b:
        agree += 1
    else:
        dis += 1
        bad.append((p, a, b))
print('%s: %d points in x -9.6..26.7 y 41.9..75.2 z 70..86: agree %d, disagree %d, IN frame %d  (%.0f s)' % (case, N, agree, dis, nin, time.time() - t0), flush=True)
for p, a, b in bad[:20]:
    print('   disagree at (%.3f %.3f %.3f): full %s crop %s' % (p + (a, b)), flush=True)
servo = read_brep(W + 'servo_robot_%s.brep' % case)
for dx, dz in ((0, 0), (-2.7, 5.0), (-2.7, 0)):
    S = moved(servo, dx, 0, dz)
    t1 = time.time(); df = dist(S, full)[0]; t2 = time.time(); dc = dist(S, crop)[0]
    print('  pose dx %+.2f dz %.2f: distance to full frame %.4f (%.0f s), to crop %.4f' % (dx, dz, df, t2 - t1, dc), flush=True)
