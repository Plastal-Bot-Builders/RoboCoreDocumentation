"""Stage 20 offline geometry: loads the exported native STEP files and places them in ROBOT coordinates
(robot = world - offset, world = matrix * native) using p20_transforms.json. Shared by the survey and the clip design.
Run with: uv run --no-project --python 3.12 --with cadquery python p20_geom.py"""
import json
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage20_protection_board/'
TR = json.load(open(D + 'p20_transforms.json', encoding='utf-8'))
_cache = {}


def robot_shape(key):
    """the component of TR[key] in robot coordinates (mm)."""
    if key in _cache:
        return _cache[key]
    t = TR[key]
    fn = t['step'] if t['step'].endswith('.step') else TR['cradle_bc']['step']
    shp = cq.importers.importStep(fn).val()
    m = t['matrix']
    off = t['offset']
    tr = gp_Trsf()
    tr.SetValues(m[0], m[1], m[2], m[3] * 10 - off[0],
                 m[4], m[5], m[6], m[7] * 10 - off[1],
                 m[8], m[9], m[10], m[11] * 10 - off[2])
    out = cq.Shape.cast(BRepBuilderAPI_Transform(shp.wrapped, tr, True).Shape())
    _cache[key] = out
    return out


def bb(s):
    b = s.BoundingBox()
    return '[%.2f..%.2f, %.2f..%.2f, %.2f..%.2f]' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def solid_at(shape, x, y, z):
    return shape.isInside(cq.Vector(x, y, z), 1e-4)


if __name__ == '__main__':
    for k in (sys.argv[1:] or ['cradle_bc']):
        s = robot_shape(k)
        print(k, bb(s), 'vol %.0f mm3' % s.Volume())
    c = robot_shape('cradle_bc')
    # rear end plate profile: for x in a few columns and z levels, find solid y spans from -66 to -45
    for x in (-25, -20, -15, -10, -5, 0, 5, 10, 15, 20, 25):
        row = []
        for z in (11.5, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 32.5):
            ys = [y / 10.0 for y in range(-660, -440, 2) if solid_at(c, x, y / 10.0, z)]
            # spans
            spans = []
            for y in ys:
                if spans and abs(y - spans[-1][1] - 0.2) < 1e-6:
                    spans[-1][1] = y
                else:
                    spans.append([y, y])
            row.append('z%.0f:' % z + ','.join('%.1f/%.1f' % (a, b) for a, b in spans[:3]))
        print('x %+3.0f  ' % x + '  '.join(row))
        sys.stdout.flush()
