"""Stage 16 probe: load the exported tray-copy body, move it to robot coordinates (mm, xr = world x + 451.2) and print
ASCII sections of the corners. Usage: uv run --offline --no-project --python 3.12 --with cadquery python -I s16_probe.py"""
import json, sys
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN, TopAbs_ON

S = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s16/'
info = json.load(open(S + 'version_info.json'))
m = info['tray_world']                      # 4x4 row-major, cm
shape = cq.importers.importStep(S + 'tray_native.step').val()
# the STEP export is already in mm
T = cq.Matrix([[m[0], m[1], m[2], m[3] * 10 + 451.2], [m[4], m[5], m[6], m[7] * 10], [m[8], m[9], m[10], m[11] * 10]])
shape = shape.transformGeometry(T) if abs(m[0] - 1) > 1e-6 or abs(m[5] - 1) > 1e-6 else shape.translate(cq.Vector(m[3] * 10 + 451.2, m[7] * 10, m[11] * 10))
bb = shape.BoundingBox()
print('frame bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f vol %.1f' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, shape.Volume()))
cq.exporters.export(cq.Workplane().add(shape), S + 'frame_rel.step')
clf = BRepClass3d_SolidClassifier(shape.wrapped)


def inside(x, y, z):
    clf.Perform(gp_Pnt(x, y, z), 1e-4)
    return clf.State() in (TopAbs_IN, TopAbs_ON)


def zslice(z, xs, ys):
    print('z = %.1f   x %s..%s step %s' % (z, xs[0], xs[-1], xs[1] - xs[0]))
    for y in ys:
        print('  y %6.1f ' % y + ''.join('#' if inside(x, y, z) else '.' for x in xs))


def yslice(y, xs, zs):
    print('y = %.1f   x %s..%s' % (y, xs[0], xs[-1]))
    for z in zs:
        print('  z %5.1f ' % z + ''.join('#' if inside(x, y, z) else '.' for x in xs))


def rng(a, b, s):
    n = int(round((b - a) / s))
    return [a + i * s for i in range(n + 1)]


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'front'
    if what == 'front':
        xs = rng(28, 56, 1)
        for z in (11, 13, 15, 18, 22, 25, 28):
            zslice(z, xs, rng(88, 54, -1))
        for y in (62, 72, 82):
            yslice(y, xs, rng(34, 9, -1))
    if what == 'rear':
        xs = rng(28, 64, 1)
        for z in (11, 13, 15, 18, 22, 25, 28):
            zslice(z, xs, rng(-54, -86, -1))
        for y in (-66, -74, -80):
            yslice(y, xs, rng(34, 9, -1))
