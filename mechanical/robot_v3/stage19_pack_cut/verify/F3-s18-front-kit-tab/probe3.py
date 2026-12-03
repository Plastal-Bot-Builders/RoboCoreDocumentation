"""F3-s18-front-kit-tab: why does the shank common with frame18 come out 0 at the s18 front tab?
Uses the crops written by probe1 (robot coordinates). Exact sections of the post (circles = pilot holes), boolean
diagnostics (errors / warnings, fuzzy, perturbed shank, plain cylinder) and the same for the bc tray crop."""
import json
import math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Pln, gp_Dir, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Section
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopTools import TopTools_ListOfShape
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line, GeomAbs_Cylinder, GeomAbs_Plane
from OCP.Message import Message_Gravity

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
V = PC + 'verify/F3-s18-front-kit-tab/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
HA = json.load(open(PC + 'pc_hw.json'))
HS = json.load(open(PC + 'pc_hw_s18.json'))


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load(p):
    v = cq.importers.importStep(p).vals()
    return v[0] if len(v) == 1 else cq.Compound.makeCompound(v)


def count(s, typ):
    e = TopExp_Explorer(s, typ)
    n = 0
    while e.More():
        n += 1
        e.Next()
    return n


def sec_report(s, origin, normal, title, filt=None):
    sec = BRepAlgoAPI_Section(s.wrapped, gp_Pln(gp_Pnt(*origin), gp_Dir(*normal)))
    sec.Build()
    e = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    lines, circs = [], []
    while e.More():
        ed = TopoDS.Edge_s(e.Current())
        c = BRepAdaptor_Curve(ed)
        if c.GetType() == GeomAbs_Circle:
            ci = c.Circle()
            p = ci.Location()
            a0, a1 = c.FirstParameter(), c.LastParameter()
            circs.append((p.X(), p.Y(), p.Z(), ci.Radius(), math.degrees(a1 - a0)))
        else:
            p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
            lines.append(((p0.X(), p0.Y(), p0.Z()), (p1.X(), p1.Y(), p1.Z())))
        e.Next()
    print('  %s: %d line edges, %d circle arcs' % (title, len(lines), len(circs)))
    seen = set()
    for c in circs:
        k = tuple(round(v, 3) for v in c)
        if k in seen:
            continue
        seen.add(k)
        if filt is None or filt(c):
            print('     arc centre (%.3f, %.3f, %.3f) r %.4f (d %.3f) sweep %.1f deg' % (c[0], c[1], c[2], c[3], 2 * c[3], c[4]))
    return lines, circs


def faces_report(s, title, box):
    """cylindrical and planar faces of the crop near the tab hole."""
    e = TopExp_Explorer(s.wrapped, TopAbs_FACE)
    cyl, pl = [], []
    while e.More():
        f = TopoDS.Face_s(e.Current())
        a = BRepAdaptor_Surface(f)
        bb = cq.Face(f).BoundingBox()
        if bb.xmax < box[0] or bb.xmin > box[1] or bb.ymax < box[2] or bb.ymin > box[3] or bb.zmax < box[4] or bb.zmin > box[5]:
            e.Next()
            continue
        if a.GetType() == GeomAbs_Cylinder:
            cy = a.Cylinder()
            p, d = cy.Location(), cy.Axis().Direction()
            cyl.append('cyl axis (%.0f %.0f %.0f) through (y %.4f z %.4f) r %.4f, bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (
                d.X(), d.Y(), d.Z(), p.Y() + (0 if abs(d.X()) > 0.5 else 0), p.Z(), cy.Radius(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
        elif a.GetType() == GeomAbs_Plane:
            n = a.Plane().Axis().Direction()
            pl.append('plane n (%.2f %.2f %.2f) bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (n.X(), n.Y(), n.Z(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
        e.Next()
    print('  %s faces near the tab hole: %d cylinders, %d planes' % (title, len(cyl), len(pl)))
    for c in cyl:
        print('     ' + c)
    for p in pl:
        print('     ' + p)


def common(a, b, fuzzy=None):
    op = BRepAlgoAPI_Common()
    la, lb = TopTools_ListOfShape(), TopTools_ListOfShape()
    la.Append(a.wrapped)
    lb.Append(b.wrapped)
    op.SetArguments(la)
    op.SetTools(lb)
    if fuzzy:
        op.SetFuzzyValue(fuzzy)
    op.Build()
    r = cq.Shape.cast(op.Shape()) if op.IsDone() else None
    msgs = ['done %s' % op.IsDone()]
    try:
        msgs.append('section edges %d' % op.SectionEdges().Size())
    except Exception as ex:
        msgs.append('sec? %s' % ex)
    vol = r.Volume() if r is not None else float('nan')
    nsol = count(r.wrapped, TopAbs_SOLID) if r is not None else -1
    return vol, nsol, ' '.join(msgs)


s = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
b = s.BoundingBox()
shank = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))

for rob, crop_name, HJ, dx, dz, yh in (('s18', 'frame18_after', HS, 676.8, 4.5, 44.7), ('bc', 'tray_after', HA, 225.6, 0.0, 44.7),
                                        ('s18', 'frame18_after', HS, 676.8, 4.5, 72.5), ('bc', 'tray_after', HA, 225.6, 0.0, 72.5)):
    side = 'front' if yh < 60 else 'rear'
    cr = load(V + 'crop_%s_%s.step' % (crop_name, side))
    h = [h for h in HJ['hw'] if 'kit tab' in h['label'] and ('%.1f' % yh) in h['label'] and '77.0' in h['label']][0]
    sh = apply(shank, trsf_from(h['world'], dx, dz))
    print('\n=== %s %s (%s)  crop vol %.3f' % (rob, side, crop_name, cr.Volume()))
    for x in (14.80, 15.0, 17.0, 18.9, 20.0, 21.0):
        sec_report(cr, (x, 0, 0), (1, 0, 0), 'YZ section x %.2f' % x, filt=lambda c: abs(c[1] - yh) < 3 and abs(c[2] - 77) < 3)
    sec_report(cr, (0, 0, 77.0), (0, 0, 1), 'XY section z 77.00 (line edges listed)')
    lines, _ = sec_report(cr, (0, 0, 77.0), (0, 0, 1), 'XY z 77', filt=lambda c: False)
    for (p0, p1) in lines:
        if 13 < max(p0[0], p1[0]) and min(p0[0], p1[0]) < 23 and abs(0.5 * (p0[1] + p1[1]) - yh) < 4:
            print('     line (%.3f, %.3f) -> (%.3f, %.3f)' % (p0[0], p0[1], p1[0], p1[1]))
    faces_report(cr, '%s %s' % (rob, side), (12.0, 22.0, yh - 2.0, yh + 2.0, 75.0, 79.0))
    print('  common(crop, shank as placed): vol %.4f solids %d (%s)' % common(cr, sh))
    print('  common(crop, shank) fuzzy 1e-4: vol %.4f solids %d (%s)' % common(cr, sh, 1e-4))
    for dyv in (1e-4, 1e-3, 1e-2):
        t = gp_Trsf()
        t.SetTranslation(gp_Vec(0, dyv, 0))
        print('  common(crop, shank moved +%.0e in y): vol %.4f solids %d (%s)' % ((dyv,) + common(cr, apply(sh, t))))
    cyl = cq.Solid.makeCylinder(1.0, 7.0, cq.Vector(12.0, yh, 77.0), cq.Vector(1, 0, 0))
    print('  common(crop, plain cylinder r1.0 x 12..19 at (y %.1f, z 77)): vol %.4f solids %d (%s)' % ((yh,) + common(cr, cyl)))
    ring = cq.Solid.makeCylinder(1.0, 7.0, cq.Vector(12.0, yh, 77.0), cq.Vector(1, 0, 0)).cut(cq.Solid.makeCylinder(0.85, 7.0, cq.Vector(12.0, yh, 77.0), cq.Vector(1, 0, 0)))
    print('  analytic: ring r0.85..1.0 area %.4f mm2' % (math.pi * (1 - 0.85 ** 2)))
