import json
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RIM = 3.0
data = json.load(open('upright_faces.json'))
out = {}
fig, axs = plt.subplots(1, 2, figsize=(14, 7))
for ax, side in zip(axs, ('L', 'R')):
    loops = data[side]['loops']
    outer = [l['pts'] for l in loops if l['outer']][0]
    holes = [l['pts'] for l in loops if not l['outer']]
    face = Polygon(outer, holes).buffer(0)
    panel = face.buffer(-RIM, join_style=2, mitre_limit=4.0)
    polys = [panel] if isinstance(panel, Polygon) else list(panel.geoms)
    polys = [orient(p.simplify(0.01), 1.0) for p in polys if p.area > 6.0]
    out[side] = [{'ext': list(p.exterior.coords)[:-1], 'ints': [list(i.coords)[:-1] for i in p.interiors], 'area': p.area}
                 for p in polys]
    print(side, 'face %.1f mm2 (Fusion %.1f), panels %d, areas %s, recess %.1f mm2' % (
        face.area, data[side]['area_mm2'], len(polys), [round(p.area, 1) for p in polys], sum(p.area for p in polys)))
    for p in [face]:
        xs, ys = p.exterior.xy; ax.fill(xs, ys, color='#e8c070')
        for i in p.interiors:
            xs, ys = i.xy; ax.fill(xs, ys, color='white')
    for p in polys:
        xs, ys = p.exterior.xy; ax.fill(xs, ys, color='#b08030')
        for i in p.interiors:
            xs, ys = i.xy; ax.fill(xs, ys, color='#e8c070')
    ax.set_aspect('equal'); ax.set_title('%s upright outer face: 3 mm rim (light), 1 mm recess (dark)' % side)
    ax.set_xlabel('y (mm, forward)'); ax.set_ylabel('z (mm)')
    if side == 'L':
        ax.invert_xaxis()
plt.tight_layout(); plt.savefig('upright_recess_plan.png', dpi=110)
json.dump(out, open('upright_panels.json', 'w'))
