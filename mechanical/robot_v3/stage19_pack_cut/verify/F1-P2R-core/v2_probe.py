"""F1-P2R-core step 2: right P2 pivot screw vs printed material, on the clipped frames (robot mm).
Usage: v2_probe.py <variant> [<variant> ...]"""
import json
import math
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_ON
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/F1-P2R-core/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
Y0, Z0 = 64.9, 59.0


def T(rows, tr):
    t = gp_Trsf()
    t.SetValues(rows[0][0], rows[0][1], rows[0][2], tr[0], rows[1][0], rows[1][1], rows[1][2], tr[1], rows[2][0], rows[2][1], rows[2][2], tr[2])
    return t


def apply(s, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped if hasattr(a, 'wrapped') else a, b.wrapped if hasattr(b, 'wrapped') else b)
    d.Perform()
    return d.Value()


def vol(a, b):
    try:
        r = a.intersect(b)
        return r.Volume(), r
    except Exception:
        return float('nan'), None


scr = cq.importers.importStep(HWD + 'Screw_ISO7380_M3x14_button.step').val()
nut = cq.importers.importStep(HWD + 'Nut_ISO10511_M3_nyloc.step').val()
brg = cq.importers.importStep(HWD + 'Bearing_683ZZ_3x7x3.step').val()
TS = T([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], (32.0, Y0, Z0))          # native +z -> +x, seat at x 32
TN = T([[0, 0, -1], [0, 1, 0], [1, 0, 0]], (23.5, Y0, Z0))          # nut native +z -> -x, seat at x 23.5
TB = T([[0, 0, 1], [0.4552128744313572, 0.8903826362592694, 0], [-0.8903826362592698, 0.4552128744313572, 0]], (29.0, Y0, Z0))
screw = apply(scr, TS)
shank = apply(scr.intersect(cq.Solid.makeBox(20, 20, 15, cq.Vector(-10, -10, -14.5))), TS)
head = apply(scr.intersect(cq.Solid.makeBox(20, 20, 3, cq.Vector(-10, -10, 0))), TS)
nutS = apply(nut, TN)
brgS = apply(brg, TB)
core = cq.Solid.makeCylinder(1.2, 13.8, cq.Vector(18.1, Y0, Z0), cq.Vector(1, 0, 0))
# check against the hw JSON placement (bc)
HW = json.load(open(PC + 'pc_hw.json'))['hw']
h = next(h for h in HW if h['label'].startswith('7380 M3x14 button @(32.0,64.9,59.0)'))
m = h['world']
tj = gp_Trsf(); tj.SetValues(m[0], m[1], m[2], m[3] * 10 + 225.6, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
sj = apply(scr, tj)
bj, bs = sj.BoundingBox(), screw.BoundingBox()
print('screw placement check (json vs mine): x %.3f..%.3f / %.3f..%.3f  y %.3f..%.3f / %.3f..%.3f  z %.3f..%.3f / %.3f..%.3f' % (
    bj.xmin, bj.xmax, bs.xmin, bs.xmax, bj.ymin, bj.ymax, bs.ymin, bs.ymax, bj.zmin, bj.zmax, bs.zmin, bs.zmax))
print('shank bbox x %.2f..%.2f; nut bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f; bearing x %.2f..%.2f' % (
    shank.BoundingBox().xmin, shank.BoundingBox().xmax, nutS.BoundingBox().xmin, nutS.BoundingBox().xmax,
    nutS.BoundingBox().ymin, nutS.BoundingBox().ymax, nutS.BoundingBox().zmin, nutS.BoundingBox().zmax,
    brgS.BoundingBox().xmin, brgS.BoundingBox().xmax))


def faces_report(r):
    out = []
    for f in r.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        ty = a.GetType()
        b = f.BoundingBox()
        bb = 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
        if ty == GeomAbs_Plane:
            pl = a.Plane(); n = pl.Axis().Direction(); p = pl.Location()
            out.append('plane n(%.3f,%.3f,%.3f) %s area %.3f' % (n.X(), n.Y(), n.Z(), bb, f.Area()))
        elif ty == GeomAbs_Cylinder:
            c = a.Cylinder(); ax = c.Axis(); p = ax.Location(); d = ax.Direction()
            # distance of the cylinder axis from the screw axis (axis along x)
            if abs(d.X()) > 0.99:
                off = math.hypot(p.Y() - Y0, p.Z() - Z0)
                out.append('cyl r %.3f axis x, centre (y %.3f z %.3f) off %.3f %s area %.3f' % (c.Radius(), p.Y(), p.Z(), off, bb, f.Area()))
            else:
                out.append('cyl r %.3f axis (%.3f,%.3f,%.3f) %s area %.3f' % (c.Radius(), d.X(), d.Y(), d.Z(), bb, f.Area()))
        else:
            out.append('type %d %s area %.3f' % (ty, bb, f.Area()))
    return out


for v in sys.argv[1:]:
    print('=' * 20, v, flush=True)
    clip = cq.Shape.importBrep(OUT + 'clip_%s.brep' % v)
    for nm, part in (('shank', shank), ('core r1.2', core), ('head', head), ('nyloc', nutS), ('683ZZ', brgS)):
        vv, r = vol(clip, part)
        if r is not None and vv > 1e-4:
            b = r.BoundingBox()
            print('  %-10s x material: %.3f mm3  bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (nm, vv, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)
            if nm == 'shank':
                for line in faces_report(r):
                    print('      face: ' + line)
        else:
            print('  %-10s x material: %.4f mm3' % (nm, vv), flush=True)
    for nm, part in (('nyloc', nutS), ('683ZZ', brgS), ('head', head)):
        print('  %-10s distance to material %.3f' % (nm, dist(clip, part)))
    # radial clearance profile along the axis
    print('  radial clearance from the P2 axis (y 64.9, z 59) to material, slab x..x+0.1:')
    prev = None
    x = 15.0
    rows = []
    while x < 33.0 - 1e-6:
        slab = cq.Solid.makeBox(0.1, 30, 30, cq.Vector(x, Y0 - 15, Z0 - 15))
        try:
            s = clip.intersect(slab)
            has = s.Volume() > 1e-6
        except Exception:
            has = False
        if has:
            e = BRepBuilderAPI_MakeEdge(gp_Pnt(x - 0.01, Y0, Z0), gp_Pnt(x + 0.11, Y0, Z0)).Edge()
            d = dist(s, e)
        else:
            d = 99.0
        cl = BRepClass3d_SolidClassifier(clip.wrapped, gp_Pnt(x + 0.05, Y0, Z0), 1e-6)
        st = cl.State()
        rows.append((x, d, st))
        x = round(x + 0.1, 4)
    # compress runs
    i = 0
    while i < len(rows):
        j = i
        while j + 1 < len(rows) and abs(rows[j + 1][1] - rows[i][1]) < 0.005 and rows[j + 1][2] == rows[i][2]:
            j += 1
        d = rows[i][1]
        print('    x %6.2f..%6.2f  r_clear %s  axis %s' % (rows[i][0], rows[j][0] + 0.1, ('%.3f' % d) if d < 98 else 'no material within 15', 'IN material' if rows[i][2] == TopAbs_IN else ('ON' if rows[i][2] == TopAbs_ON else 'free')))
        i = j + 1
