"""Stage 17 plan (Fred, 2026-11-02: "some sort of skeletal structure, just like the reference image"): turn the solid
floor beside the battery bay into a triangulated truss on each side, like the side frames.

Reads s17_map.json (floor F at z 12.5, parts above the floor K). Per side, the truss region is the floor inside a 5 mm
outer rail, clear of K by 2.5 mm, of screw holes by 3 mm, and of the reserved bands (battery-cradle end tabs and side
strips, front cross band, rear branding plate). Inside it a Warren zig-zag of 3.5 mm struts leaves triangular windows
(corners rounded r 1.5, windows smaller than a 5 mm circle dropped). The old octagon windows fall inside the region and
are bridged by the struts. Writes s17_windows.json (windows to cut, struts to add) and s17_plan.png.
Usage: uv run --offline --no-project --python 3.12 --with shapely --with matplotlib python -I s17_skeleton.py
"""
import json
from shapely.geometry import LineString, Polygon, box, mapping, shape
from shapely.ops import unary_union

RAIL, K_GAP, HOLE_GAP, STRUT, R_CORNER, MIN_R = 5.0, 2.5, 3.0, 3.5, 1.5, 2.5
Y0, Y1, PITCH = -58.5, 51.0, 13.6875             # zig-zag stations: 8 half-pitches between Y0 and Y1
X_IN, X_OUT = 38.5, 56.5                         # zig-zag apexes on the band edges (inner rail / outer rail)
RESERVED = [box(-30.0, 16.0, 30.0, 30.0),        # front band: cradle front tabs + 2 screws
            box(29.0, -52.5, 34.5, 17.0), box(-34.5, -52.5, -29.0, 17.0),   # strips the cradle walls sit against
            box(-34.5, -86.0, 34.5, -51.0),      # rear band: cradle rear tabs, 2 screws, branding plate
            box(-53.0, 52.0, 53.0, 62.0),        # front cross band
            box(33.0, 55.0, 57.0, 88.0), box(-57.0, 55.0, -33.0, 88.0),      # front wheel wells + margin
            box(38.0, -93.0, 64.0, -60.0), box(-64.0, -93.0, -38.0, -60.0)]  # rear wheel pods + margin


def polys(g):
    return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']


def plan():
    m = json.load(open('s17_map.json'))
    F, K = shape(m['F']), shape(m['K'])
    outer = unary_union([Polygon(p.exterior) for p in polys(F)])
    holes = unary_union([Polygon(r) for p in polys(F) for r in p.interiors if Polygon(r).area < 60])
    keep = unary_union([K.buffer(K_GAP), holes.buffer(HOLE_GAP)] + RESERVED)
    windows, struts = [], []
    for s in (1, -1):
        side = box(min(s * 34.5, s * 66), Y0 - 3, max(s * 34.5, s * 66), Y1 + 3)    # starts at the cradle strip
        region = outer.buffer(-RAIL).intersection(side).difference(keep)
        pts = []
        n = int(round((Y1 - Y0) / PITCH))
        for i in range(n + 1):
            pts.append((s * (X_IN if i % 2 == 0 else X_OUT), Y0 + i * PITCH))
        zig = LineString(pts).buffer(STRUT / 2, cap_style=2, join_style=2, mitre_limit=3.0)
        w = region.difference(zig)
        for p in polys(w):
            q = p.buffer(-R_CORNER, quad_segs=3).buffer(R_CORNER, quad_segs=3)    # few points: cheap booleans
            for r in polys(q):
                if not r.buffer(-MIN_R).is_empty:
                    windows.append(r.simplify(0.2))
        struts += polys(zig.intersection(outer.buffer(-RAIL).intersection(side).difference(keep)).buffer(0))
    W = unary_union(windows)
    # struts are only added where the floor is missing today (old octagon windows), overlapping the floor by 0.4 mm
    # so the union never meets an existing edge exactly
    missing = outer.difference(F)
    add = unary_union(struts).intersection(missing.buffer(0.4, quad_segs=3))
    add = unary_union([p.simplify(0.1) for p in polys(add.buffer(0)) if p.area > 0.5])
    json.dump({'windows': [mapping(p) for p in polys(W)], 'add': [mapping(p) for p in polys(add)]}, open('s17_windows.json', 'w'))
    removed = W.intersection(F).area
    print('windows %d (%.0f mm2 of floor removed), strut patches added %.0f mm2; floor %.0f -> %.0f mm2' % (
        len(polys(W)), removed, add.area, F.area, F.area - removed + add.area))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from shapely.plotting import plot_polygon
    newF = F.difference(W).union(add)
    fig, ax = plt.subplots(figsize=(9, 11))
    plot_polygon(newF, ax=ax, add_points=False, facecolor='#9ab', edgecolor='#234', linewidth=0.5)
    plot_polygon(K, ax=ax, add_points=False, facecolor='#c55', edgecolor='#622', linewidth=0.4, alpha=0.8)
    if not add.is_empty:
        plot_polygon(add, ax=ax, add_points=False, facecolor='#5a5', edgecolor='#252', linewidth=0.4)
    ax.set_aspect('equal'); ax.grid(True, lw=0.3); ax.set_xticks(range(-80, 81, 10)); ax.set_yticks(range(-100, 101, 10))
    ax.set_title('Stage 17 floor: blue = floor kept, green = struts added over old windows, red = parts above the floor')
    fig.savefig('s17_plan.png', dpi=110, bbox_inches='tight')


if __name__ == '__main__':
    plan()
