"""q13: lift servo (MG90S, bc after; servo unchanged by 19e) vs the two front faces next to the 19e strip, as slabs
(old post face y 70.31 for x 14.8..18.7, 19e extension face y 70.5 for x 18.7..21.2, and the 19d extension face y 69.6
outside the d13 relief), seated and on the way in (2.7 mm toward -x, raised dz). BRepExtrema distances."""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *
t0 = time.time()
servo = part('after', 'bc', 'servo_lift')
print('servo vol %.1f %s [%.0f s]' % (servo.Volume(), bbs(servo.BoundingBox()), time.time() - t0), flush=True)
slabs = {'old post face y>=70.31 (x 14.8..18.7)': box(14.8, 18.7, 70.31, 71.5, 68.0, 86.0),
         '19e extension face y>=70.5 (x 18.7..21.2)': box(18.7, 21.2, 70.5, 71.5, 68.35, 85.5),
         '19d extension face y>=69.6 above relief (x 18.7..21.2, z 80.3..85.5)': box(18.7, 21.2, 69.6, 71.5, 80.3, 85.5),
         '19d extension face y>=69.6 below relief (x 18.7..21.2, z 68.35..73.7)': box(18.7, 21.2, 69.6, 71.5, 68.35, 73.7)}
for dx, dz in ((0.0, 0.0), (-2.7, 0.0), (-2.7, 2.0), (-2.7, 5.0), (-2.7, 10.0)):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, 0, dz))
    s = apply(servo, t)
    for nm, b in slabs.items():
        d, p, q = dist(s, b)
        print('  servo dx %+.1f dz %4.1f vs %-70s: %.4f mm at servo (%.2f %.2f %.2f)  [%.0f s]' % (dx, dz, nm, d, p[0], p[1], p[2], time.time() - t0), flush=True)
