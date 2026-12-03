"""critic c8: head after 19d - lower jaw-stub counterbores (axis z at (+-10, 141.8)) and what that means for the stub heads
(ISO 7380 M3 head height 1.515 in the library model) and for ground clearance at lift -50. Robot mm."""
import sys, math
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import cadquery as cq
from common import load_part, common, TH0
from c6_inserts import holes
head = load_part('bc_after', 'head')
b = head.BoundingBox()
print('head bbox z %.2f..%.2f, vol %.1f' % (b.zmin, b.zmax, head.Volume()))
for x in (-10.0, 10.0):
    box = cq.Solid.makeBox(10, 10, 8, cq.Vector(x - 5, 141.8 - 5, 82.0))
    print('  stub (%+.0f, 141.8): bottom-plate faces (type, r, z0, z1) %s' % (x, holes(common(head, box), (x, 141.8), 'z')))
dz = 66.0 * (math.sin(math.radians(-50)) - math.sin(math.radians(TH0)))
print('lift -50: head translates dz %.2f -> plate bottom z %.2f' % (dz, 83.04 + dz))
