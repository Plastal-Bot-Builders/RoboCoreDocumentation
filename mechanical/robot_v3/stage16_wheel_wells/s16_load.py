"""Load parts exported from the V-wheel version into robot coordinates (mm; xr = world x + 451.2)."""
import json
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt, gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.TopAbs import TopAbs_IN, TopAbs_ON

S = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s16/'


def load(key, m):
    shape = cq.importers.importStep(S + key + '_native.step').val()      # STEP export is in mm
    r = _orthonormal([m[0:3], m[4:7], m[8:11]])                          # the export rounds to 6 decimals
    t = gp_Trsf()                                                       # rigid: keeps tori exact (no GTrsf)
    t.SetValues(*(r[0] + [m[3] * 10 + 451.2]), *(r[1] + [m[7] * 10]), *(r[2] + [m[11] * 10]))
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def _orthonormal(rows):
    cols = [[rows[i][j] for i in range(3)] for j in range(3)]
    out = []
    for c in cols:
        for o in out:
            d = sum(a * b for a, b in zip(c, o))
            c = [a - d * b for a, b in zip(c, o)]
        n = sum(a * a for a in c) ** 0.5
        out.append([a / n for a in c])
    return [[out[j][i] for j in range(3)] for i in range(3)]


def classifier(shape):
    clf = BRepClass3d_SolidClassifier(shape.wrapped)

    def inside(x, y, z):
        clf.Perform(gp_Pnt(x, y, z), 1e-4)
        return clf.State() in (TopAbs_IN, TopAbs_ON)
    return inside


def tr(key):
    if key == 'tray':
        return json.load(open(S + 'version_info.json'))['tray_world']
    return json.load(open(S + 'more_transforms.json'))[key]
