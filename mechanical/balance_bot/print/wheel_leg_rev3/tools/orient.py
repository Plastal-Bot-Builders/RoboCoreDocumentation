"""Clean every print source and measure the six flat orientations.
For each orientation: height, footprint, bed contact area, and the unsupported overhang area (downward faces steeper
than 45 deg from vertical that are not on the bed), the same rule a slicer uses for "support needed".
Run: uv run --no-project --python 3.12 --with trimesh --with numpy --with scipy --with networkx --with pymeshfix python orient.py"""
import os
import sys
import numpy as np
import trimesh
sys.path.insert(0, os.path.dirname(__file__))
from parts import BB, PARTS

# 'x+' = the part's +x axis points UP on the bed (so its -x face lies on the bed), etc.
DIRS = {'x+': (1, 0, 0), 'x-': (-1, 0, 0), 'y+': (0, 1, 0), 'y-': (0, -1, 0), 'z+': (0, 0, 1), 'z-': (0, 0, -1)}


def clean(m):
    """drop zero-volume slivers; repair a cracked mesh (the low-refinement tail export) with pymeshfix."""
    parts = [b for b in m.split(only_watertight=False) if abs(b.volume) > 1.0]
    m = trimesh.util.concatenate(parts) if len(parts) > 1 else parts[0]
    if not m.is_watertight:
        import pymeshfix
        v0 = m.volume
        mf = pymeshfix.MeshFix(m.vertices, m.faces)
        mf.repair(joincomp=True, remove_smallest_components=False)
        m = trimesh.Trimesh(mf.points, mf.faces)
        print('   repaired: watertight %s, volume %.1f -> %.1f mm3' % (m.is_watertight, v0, m.volume))
    trimesh.repair.fix_normals(m)
    return m


def up_matrix(up):
    """rotation taking the part axis `up` to world +z (proper rotation)."""
    return trimesh.geometry.align_vectors(np.array(up, float), np.array([0, 0, 1.0]))


def metrics(m, up):
    r = m.copy()
    r.apply_transform(up_matrix(up))
    r.apply_translation(-r.bounds[0])
    n = r.face_normals
    a = r.area_faces
    zc = r.triangles_center[:, 2]
    bed = (n[:, 2] < -0.99) & (zc < 0.05)
    over = (n[:, 2] < -np.cos(np.radians(45))) & ~bed
    # ignore overhang faces within 0.6 mm above the bed (elephant-foot zone, prints on the first layers)
    over &= zc > 0.6
    return dict(h=r.extents[2], fp=r.extents[:2], bed=a[bed].sum(), over=a[over].sum(), r=r)


if __name__ == '__main__':
    for key, label, src, chk, qty, mat in PARTS:
        print('%s  %s' % (key, label))
        m = clean(trimesh.load(BB + src, force='mesh'))
        for d, up in DIRS.items():
            k = metrics(m, up)
            print('   up %s  h %6.1f  footprint %5.1f x %5.1f  bed %7.1f mm2  overhang %7.1f mm2' % (d, k['h'], k['fp'][0], k['fp'][1], k['bed'], k['over']))
        sys.stdout.flush()
