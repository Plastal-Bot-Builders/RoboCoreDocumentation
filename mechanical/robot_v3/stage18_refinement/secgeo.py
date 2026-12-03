"""Section loops -> shapely regions (even-odd), plotting helpers."""
import json
from shapely.geometry import Polygon, MultiPolygon
from shapely.validation import make_valid
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
_D = None
def data():
    global _D
    if _D is None:
        _D = json.load(open(S + 'sections.json'))
    return _D
def region(key):
    g = Polygon()
    for L in data().get(key, []):
        if len(L) < 3:
            continue
        p = make_valid(Polygon(L))
        g = g.symmetric_difference(p)
    return g
def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    return [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)] + [q for p in getattr(g, 'geoms', []) if isinstance(p, MultiPolygon) for q in p.geoms]
def plot(ax, g, fc='#9db7e0', ec='#1f3e7a', lw=0.6, alpha=1.0):
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    for p in polys(g):
        verts, codes = [], []
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            verts += c; codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), facecolor=fc, edgecolor=ec, lw=lw, alpha=alpha))
