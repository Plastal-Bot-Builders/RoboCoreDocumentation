"""F3-s18-front-kit-tab: (a) boolean-free engagement of the s18 / bc front tab screw (grid classification of
shank AND frame), (b) split boolean (shank cut at x 14.95) for s18, (c) the pre-change post (frame18g / tray_before):
pilot circles and post faces. Robot coordinates (mm)."""
import json
import math
import time
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Pln, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Section
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_SOLID, TopAbs_EDGE, TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Cylinder, GeomAbs_Plane

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
V = PC + 'verify/F3-s18-front-kit-tab/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
HS = json.load(open(PC + 'pc_hw_s18.json'))
HA = json.load(open(PC + 'pc_hw.json'))


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load(p):
    v = cq.importers.importStep(p).vals()
    return v[0] if len(v) == 1 else cq.Compound.makeCompound(v)


def solids(s):
    out = []
    e = TopExp_Explorer(s.wrapped, TopAbs_SOLID)
    while e.More():
        out.append(TopoDS.Solid_s(e.Current()))
        e.Next()
    return out


def vol_common(a, b):
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    op.Build()
    return cq.Shape.cast(op.Shape()).Volume()


s = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
b = s.BoundingBox()
shank = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
RING = math.pi * (1.0 ** 2 - 0.85 ** 2)

print('--- (a) grid classification, step 0.04 mm, x 14.50..20.02 (no booleans)')
for rob, crop_name, HJ, dx, dz in (('s18', 'frame18_after', HS, 676.8, 4.5), ('bc', 'tray_after', HA, 225.6, 0.0)):
    cr = load(V + 'crop_%s_front.step' % crop_name)
    cs = solids(cr)[0]
    h = [h for h in HJ['hw'] if 'kit tab' in h['label'] and '44.7' in h['label']][0]
    sh = apply(shank, trsf_from(h['world'], dx, dz))
    ss = solids(sh)[0]
    t0 = time.time()
    st = 0.04
    n_both = 0
    first_x = None
    nx = int(round((20.02 - 14.5) / st))
    for i in range(nx):
        x = 14.5 + (i + 0.5) * st
        for j in range(50):
            y = 43.7 + (j + 0.5) * st
            for k in range(50):
                z = 76.0 + (k + 0.5) * st
                if (y - 44.7) ** 2 + (z - 77.0) ** 2 > 1.0001:
                    continue
                p = gp_Pnt(x, y, z)
                if BRepClass3d_SolidClassifier(ss, p, 1e-7).State() != TopAbs_IN:
                    continue
                if BRepClass3d_SolidClassifier(cs, p, 1e-7).State() == TopAbs_IN:
                    n_both += 1
                    if first_x is None:
                        first_x = x
    v = n_both * st ** 3
    print('  %s front: shank AND frame = %.3f mm3 (= %.2f mm of r0.85..1.0 ring), first engaged x %.2f  [%.0f s]' % (
        rob, v, v / RING, first_x if first_x else float('nan'), time.time() - t0), flush=True)
    # (b) split boolean: shank beyond the old-pilot crescent (x >= 14.95) and the short piece in front of it
    far = sh.intersect(cq.Solid.makeBox(10, 4, 4, cq.Vector(14.95, 42.7, 75.0)))
    near = sh.intersect(cq.Solid.makeBox(2.95, 4, 4, cq.Vector(12.0, 42.7, 75.0)))
    print('  %s split boolean: common(frame, shank x>=14.95) %.4f + common(frame, shank x<14.95) %.4f mm3' % (
        rob, vol_common(cr, far), vol_common(cr, near)), flush=True)

print('\n--- (c) pre-change front post (frame18g = Stage 18 frame 18g, tray_before = ball-caster tray copy)')
for nm in ('frame18g_before', 'tray_before', 'frame18_after'):
    cr = load(V + 'crop_%s_front.step' % nm)
    e = TopExp_Explorer(cr.wrapped, TopAbs_FACE)
    rows = []
    while e.More():
        f = TopoDS.Face_s(e.Current())
        a = BRepAdaptor_Surface(f)
        bb = cq.Face(f).BoundingBox()
        if bb.xmax >= 12 and bb.xmin <= 22 and bb.ymax >= 40 and bb.ymin <= 48 and bb.zmax >= 68 and bb.zmin <= 86:
            if a.GetType() == GeomAbs_Cylinder:
                cy = a.Cylinder()
                p = cy.Location()
                rows.append('cyl r %.3f axis-x at (y %.3f z %.3f) x %.3f..%.3f' % (cy.Radius(), p.Y(), p.Z(), bb.xmin, bb.xmax))
            elif a.GetType() == GeomAbs_Plane:
                n = a.Plane().Axis().Direction()
                ax = 'x' if abs(n.X()) > 0.99 else ('y' if abs(n.Y()) > 0.99 else ('z' if abs(n.Z()) > 0.99 else 'oblique'))
                rows.append('plane %s-normal x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (ax, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
            else:
                rows.append('other surface %s x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (a.GetType(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
        e.Next()
    print('  %s (crop vol %.2f): %d faces in x 12..22 / y 40..48 / z 68..86' % (nm, cr.Volume(), len(rows)))
    for r in sorted(rows):
        print('     ' + r)
