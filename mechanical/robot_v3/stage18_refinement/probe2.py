import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement')
from secgeo import region, data
from shapely.geometry import box, Polygon
# loops in x=36 near the motor pad (holes)
for L in data()['frame x 36.00']:
    xs = [p[0] for p in L]; ys = [p[1] for p in L]
    if -30 < min(xs) and max(xs) < -10:
        print('x36 loop y %.2f..%.2f z %.2f..%.2f n %d' % (min(xs), max(xs), min(ys), max(ys), len(L)), [tuple(p) for p in L][:8])
for L in data()['frame x 37.40']:
    xs = [p[0] for p in L]; ys = [p[1] for p in L]
    if -30 < min(xs) and max(xs) < -10:
        print('x37.4 loop y %.2f..%.2f z %.2f..%.2f n %d' % (min(xs), max(xs), min(ys), max(ys), len(L)))
# line sensor opening and recess at z 12.5 and z 11 (recess) : holes inside box x+-32, y 27..55
for key in ('frame z 12.50',):
    g = region(key).intersection(box(-32, 26, 32, 56))
    hole = box(-32, 26, 32, 56).difference(region(key))
    hole = hole.intersection(box(-31, 27, 31, 55))
    hs = [hole] if hole.geom_type == 'Polygon' else list(hole.geoms)
    for h in hs:
        if h.area > 20:
            print(key, 'opening area %.1f bounds %s' % (h.area, [round(v, 2) for v in h.bounds]))
            print('   ', [(round(x, 2), round(y, 2)) for x, y in h.simplify(0.02).exterior.coords])
# deck notch / plug region: frame at z 40 (rear part)
for key in ('frame z 40.00', 'frame z 44.00'):
    g = region(key).intersection(box(-40, -92, 40, -40))
    print(key, 'rear part bounds', [round(v, 2) for v in g.bounds] if not g.is_empty else None, 'area', round(g.area, 1))
