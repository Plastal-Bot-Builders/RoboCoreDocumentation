"""Stage 17 map: floor section (z 12.5) and above-floor footprint (z 14.8 and 16) of the V-wheel version's frame as shapely
polygons, saved to s17_map.json and plotted to s17_map.png (robot coordinates, mm).
Usage: uv run --offline --no-project --python 3.12 --with cadquery --with shapely --with matplotlib python -I s17_map.py [frame.step]
"""
import json
import sys
import cadquery as cq
from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union

S = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s16/'


def ring(w, step=0.4):
    n = max(12, int(w.Length() / step))
    return [(p.x, p.y) for p in (w.positionAt(i / n, mode='length') for i in range(n))]


def section(shape, z):
    plane = cq.Face.makePlane(400, 400, basePnt=(0, 0, z), dir=(0, 0, 1))
    polys = []
    for f in shape.intersect(plane).Faces():
        polys.append(Polygon(ring(f.outerWire()), [ring(w) for w in f.innerWires()]).buffer(0))
    return unary_union(polys)


if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else S + 'frame16_rel.step'
    frame = cq.importers.importStep(src).val()
    F = section(frame, 12.5)
    K = unary_union([section(frame, 14.8), section(frame, 16.0)])     # anything rising above the floor top (14.55)
    json.dump({'F': mapping(F), 'K': mapping(K)}, open('s17_map.json', 'w'))
    print('floor area %.0f mm2, above-floor footprint %.0f mm2' % (F.area, K.area))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from shapely.plotting import plot_polygon
    fig, ax = plt.subplots(figsize=(9, 11))
    plot_polygon(F, ax=ax, add_points=False, facecolor='#9ab', edgecolor='#234', linewidth=0.5)
    plot_polygon(K, ax=ax, add_points=False, facecolor='#c55', edgecolor='#622', linewidth=0.4, alpha=0.8)
    ax.set_aspect('equal'); ax.grid(True, lw=0.3); ax.set_xticks(range(-80, 81, 10)); ax.set_yticks(range(-100, 101, 10))
    ax.set_title('floor z 12.5 (blue) and parts rising above the floor z 16 (red)')
    fig.savefig('s17_map.png', dpi=110, bbox_inches='tight')
