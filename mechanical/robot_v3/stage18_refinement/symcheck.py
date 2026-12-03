import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement')
from secgeo import region
from shapely.affinity import scale
for a in ('36.00', '37.40', '43.87', '54.28', '60.78'):
    r = region('frame x ' + a); l = region('frame x -' + a)
    d = r.symmetric_difference(l)
    print('x=+-%s area R %.1f L %.1f symdiff %.2f' % (a, r.area, l.area, d.area), 'bounds diff', [round(v, 2) for v in d.bounds] if not d.is_empty else None)
# exact vertices of the pod profiles (right side), simplified
from shapely.geometry import box
def show(key, yr, title):
    g = region(key).intersection(box(yr[0], 0, yr[1], 100))
    g = g.simplify(0.01)
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    print('==', title, key, 'y', yr, 'parts', len(polys))
    for p in polys:
        if p.area < 0.5: continue
        print('  ext', [(round(x, 2), round(y, 2)) for x, y in p.exterior.coords])
        for h in p.interiors:
            print('  hole', [(round(x, 2), round(y, 2)) for x, y in h.coords])
show('frame x 37.40', (55.0, 87.0), 'front rib')
show('frame x 54.28', (55.0, 87.0), 'front wall')
show('frame x 47.00' if False else 'frame x 50.00', (55.0, 87.0), 'front well ends (x50)')
show('frame x 43.87', (-92.0, -60.0), 'rear rib')
show('frame x 60.78', (-92.0, -50.0), 'rear wall')
show('frame x 50.00', (-92.0, -60.0), 'rear well end (x50)')
show('frame x 36.00', (-92.0, -40.0), 'side frame rear')
show('frame x 39.10', (-30.0, -10.0), 'motor pad')
