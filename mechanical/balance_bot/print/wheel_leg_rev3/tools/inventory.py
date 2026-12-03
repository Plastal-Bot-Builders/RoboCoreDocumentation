"""Check every print source: watertight, volume, size, and that the high-res file matches the final-state URDF export
(volume within 2 %, same box). Run: uv run --no-project --python 3.12 --with trimesh --with numpy python inventory.py"""
import os
import sys
import numpy as np
import trimesh
sys.path.insert(0, os.path.dirname(__file__))
from parts import BB, PARTS


def load(p):
    m = trimesh.load(BB + p, force='mesh')
    return m


for key, label, src, chk, qty, mat in PARTS:
    m = load(src)
    c = load(chk)
    bodies = m.split(only_watertight=False)
    print('%-7s %-30s tris %6d  watertight %-5s  bodies %d  vol %8.0f mm3  box %s' % (
        key, label, len(m.faces), m.is_watertight, len(bodies), m.volume, np.round(m.extents, 2)))
    print('        check: vol %8.0f (%+.2f %%)  box min %s / %s  max %s / %s' % (
        c.volume, 100 * (m.volume - c.volume) / c.volume, np.round(m.bounds[0], 2), np.round(c.bounds[0], 2),
        np.round(m.bounds[1], 2), np.round(c.bounds[1], 2)))
