"""Overhang regions for the chosen print orientations: connected downward faces steeper than 45 deg from vertical
(not on the bed). For each region: area, height above the bed, size, and whether it is a short bridge/ceiling
(narrow side <= 4 mm: prints without support) or a real support case."""
import os, sys
import numpy as np, trimesh, networkx as nx
sys.path.insert(0, os.path.dirname(__file__))
from parts import PARTS
from walls import source
from orient import up_matrix

CHOSEN = {'body': 'z+', 'tail': 'x+', 'deck': 'z+', 'tray': 'z+', 'crank': 'x+', 'rocker': 'x+', 'leg_r': 'x+', 'leg_l': 'x-',
          'wheel': 'x-', 'tyre': 'x+'}
DIRS = {'x+': (1, 0, 0), 'x-': (-1, 0, 0), 'y+': (0, 1, 0), 'y-': (0, -1, 0), 'z+': (0, 0, 1), 'z-': (0, 0, -1)}


def oriented(key, src):
    m = source(key, src)
    m.apply_transform(up_matrix(DIRS[CHOSEN[key]]))
    m.apply_translation(-m.bounds[0])
    return m


def regions(m):
    n = m.face_normals; zc = m.triangles_center[:, 2]
    bed = (n[:, 2] < -0.99) & (zc < 0.05)
    over = np.flatnonzero((n[:, 2] < -np.cos(np.radians(45))) & ~bed & (zc > 0.6))
    s = set(over.tolist())
    g = nx.Graph(); g.add_nodes_from(over)
    g.add_edges_from([tuple(e) for e in m.face_adjacency if e[0] in s and e[1] in s])
    out = []
    for comp in nx.connected_components(g):
        f = np.array(sorted(comp))
        v = m.vertices[m.faces[f]].reshape(-1, 3)
        ext = v.max(0) - v.min(0)
        out.append(dict(area=m.area_faces[f].sum(), z=(v[:, 2].min(), v[:, 2].max()), size=ext[:2], c=v.mean(0), faces=f))
    return sorted(out, key=lambda r: -r['area'])


if __name__ == '__main__':
    for key, label, src, chk, qty, mat in PARTS:
        m = oriented(key, src)
        R = regions(m)
        big = [r for r in R if r['area'] > 5]
        print('%-7s up %s  height %.1f  regions %d (> 5 mm2: %d), total %.0f mm2' % (key, CHOSEN[key], m.extents[2], len(R), len(big), sum(r['area'] for r in R)))
        for r in big[:12]:
            narrow = min(r['size'])
            print('     %7.1f mm2  z %5.1f..%5.1f  size %5.1f x %5.1f  at (%.0f, %.0f)  %s' % (
                r['area'], r['z'][0], r['z'][1], r['size'][0], r['size'][1], r['c'][0], r['c'][1],
                'short bridge/ceiling' if narrow <= 4.0 else 'CHECK'))
