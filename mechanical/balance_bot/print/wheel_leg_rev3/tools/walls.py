"""Wall-thickness check: points sampled evenly on each part's surface, a ray cast inward along -normal, distance to the
next surface = local wall. Spots under LIMIT mm are clustered and listed (part coordinates = body/robot mm).
Run: uv run --no-project --python 3.12 --with trimesh --with numpy --with scipy --with networkx --with rtree --with pymeshfix python walls.py"""
import os
import sys
import numpy as np
import trimesh
sys.path.insert(0, os.path.dirname(__file__))
from parts import BB, PARTS
from orient import clean

LIMIT = 1.2          # 3 perimeters of a 0.4 mm nozzle
HERE = os.path.dirname(os.path.abspath(__file__))


def source(key, src):
    if key == 'tail':
        return trimesh.load(os.path.join(HERE, 'work', '_tail_fixed_body_coords.stl'), force='mesh')
    return clean(trimesh.load(BB + src, force='mesh'))


def thickness(m, n=6000):
    pts, fi = trimesh.sample.sample_surface_even(m, n, seed=2)
    nrm = m.face_normals[fi]
    o = pts - nrm * 1e-3
    loc, ri, _ = m.ray.intersects_location(o, -nrm, multiple_hits=False)
    d = np.full(len(pts), np.inf)
    d[ri] = np.linalg.norm(loc - o[ri], axis=1)
    return pts, d


if __name__ == '__main__':
    for key, label, src, chk, qty, mat in PARTS:
        m = source(key, src)
        pts, d = thickness(m)
        thin = d < LIMIT
        print('%-7s %-30s samples %d, median wall %.1f mm, under %.1f mm: %d (%.1f %%)' % (
            key, label, len(d), np.median(d[np.isfinite(d)]), LIMIT, thin.sum(), 100.0 * thin.mean()))
        if thin.any():
            P, D = pts[thin], d[thin]
            left = np.ones(len(P), bool)
            while left.any():
                i = np.flatnonzero(left)[np.argmin(D[left])]
                near = left & (np.linalg.norm(P - P[i], axis=1) < 4.0)
                c = P[near].mean(0)
                print('     cluster at (%6.1f %6.1f %6.1f): %3d points, thinnest %.2f mm' % (c[0], c[1], c[2], near.sum(), D[near].min()))
                left &= ~near
        sys.stdout.flush()
