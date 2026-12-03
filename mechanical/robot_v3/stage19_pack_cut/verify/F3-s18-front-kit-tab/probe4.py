"""F3-s18-front-kit-tab: what makes BRepAlgoAPI_Common return an empty result on the s18 front post crop?
Tolerances, validity, other tools in the same crop, and repaired copies. Robot coordinates (mm)."""
import json
import math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform, BRepBuilderAPI_Copy
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRep import BRep_Tool
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_VERTEX, TopAbs_SOLID, TopAbs_SHELL
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.ShapeFix import ShapeFix_Shape
from OCP.BOPAlgo import BOPAlgo_ArgumentAnalyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_OUT, TopAbs_ON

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


def vol_common(a, b):
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    op.Build()
    return cq.Shape.cast(op.Shape()).Volume()


def tol_report(s, title, near=None):
    out = []
    for typ, nm, getter in ((TopAbs_VERTEX, 'vertex', lambda x: BRep_Tool.Tolerance_s(TopoDS.Vertex_s(x))),
                            (TopAbs_EDGE, 'edge', lambda x: BRep_Tool.Tolerance_s(TopoDS.Edge_s(x))),
                            (TopAbs_FACE, 'face', lambda x: BRep_Tool.Tolerance_s(TopoDS.Face_s(x)))):
        e = TopExp_Explorer(s.wrapped, typ)
        mx, n, big = 0.0, 0, []
        while e.More():
            t = getter(e.Current())
            n += 1
            if t > mx:
                mx = t
            if t > 1e-4:
                bb = cq.Shape.cast(e.Current()).BoundingBox()
                big.append((t, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
            e.Next()
        out.append('%s n %d max tol %.2e, > 1e-4: %d' % (nm, n, mx, len(big)))
        for b in sorted(big, reverse=True)[:6]:
            out.append('      tol %.4f at x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % b)
    print('  %s tolerances: %s' % (title, '\n    '.join(out)))


def count(s, typ):
    e = TopExp_Explorer(s.wrapped, typ)
    n = 0
    while e.More():
        n += 1
        e.Next()
    return n


s = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
b = s.BoundingBox()
shank = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
tol_report(shank, 'tab screw shank (native)')

for rob, crop_name, HJ, dx, dz in (('s18', 'frame18_after', HS, 676.8, 4.5), ('bc', 'tray_after', HA, 225.6, 0.0)):
    cr = load(V + 'crop_%s_front.step' % crop_name)
    print('\n=== %s front crop: valid %s, solids %d, shells %d, faces %d, vol %.3f' % (
        rob, BRepCheck_Analyzer(cr.wrapped).IsValid(), count(cr, TopAbs_SOLID), count(cr, TopAbs_SHELL), count(cr, TopAbs_FACE), cr.Volume()))
    tol_report(cr, '%s front crop' % rob)
    # BOP argument analysis with the shank as tool
    h = [h for h in HJ['hw'] if 'kit tab' in h['label'] and '44.7' in h['label']][0]
    sh = apply(shank, trsf_from(h['world'], dx, dz))
    aa = BOPAlgo_ArgumentAnalyzer()
    aa.SetShape1(cr.wrapped)
    aa.SetShape2(sh.wrapped)
    aa.ArgumentTypeMode() if False else None
    try:
        aa.SelfInterMode = True
    except Exception:
        pass
    aa.Perform()
    print('  BOPAlgo_ArgumentAnalyzer(crop, shank): has faulty %s' % aa.HasFaulty())
    tests = {
        'box inside the post (x 15..18, y 41..43, z 79..82)': cq.Solid.makeBox(3, 2, 3, cq.Vector(15, 41, 79)),
        'cyl r1.0 at (y 42.0, z 81) x 12..19 (away from the pilot)': cq.Solid.makeCylinder(1.0, 7.0, cq.Vector(12, 42.0, 81.0), cq.Vector(1, 0, 0)),
        'cyl r1.0 at the pilot, x 16..19 only (inside the post)': cq.Solid.makeCylinder(1.0, 3.0, cq.Vector(16, 44.7, 77.0), cq.Vector(1, 0, 0)),
        'cyl r1.0 at the pilot, x 12..16 (through the face x 14.75)': cq.Solid.makeCylinder(1.0, 4.0, cq.Vector(12, 44.7, 77.0), cq.Vector(1, 0, 0)),
        'cyl r1.0 at the pilot, x 14.95..19': cq.Solid.makeCylinder(1.0, 4.05, cq.Vector(14.95, 44.7, 77.0), cq.Vector(1, 0, 0)),
        'cyl r0.95 at the pilot, x 12..19': cq.Solid.makeCylinder(0.95, 7.0, cq.Vector(12, 44.7, 77.0), cq.Vector(1, 0, 0)),
        'cyl r1.2 at the pilot, x 12..19': cq.Solid.makeCylinder(1.2, 7.0, cq.Vector(12, 44.7, 77.0), cq.Vector(1, 0, 0)),
        'shank as placed': sh,
    }
    for nm, tool in tests.items():
        try:
            v = vol_common(cr, tool)
        except Exception as ex:
            v = float('nan')
        # reference volume by Monte-Carlo-free grid classification of the tool's bbox
        print('  common(crop, %-58s) = %.4f mm3' % (nm, v))
    sf = ShapeFix_Shape(cr.wrapped)
    sf.Perform()
    fixed = cq.Shape.cast(sf.Shape())
    print('  after ShapeFix_Shape: valid %s, vol %.3f, common(shank) %.4f' % (BRepCheck_Analyzer(fixed.wrapped).IsValid(), fixed.Volume(), vol_common(fixed, sh)))
    cp = cq.Shape.cast(BRepBuilderAPI_Copy(cr.wrapped).Shape())
    print('  BRepBuilderAPI_Copy: common(shank) %.4f' % vol_common(cp, sh))
    # the other way round (shank as object, crop as tool)
    print('  common(shank, crop) (argument order swapped) %.4f' % vol_common(sh, cr))
