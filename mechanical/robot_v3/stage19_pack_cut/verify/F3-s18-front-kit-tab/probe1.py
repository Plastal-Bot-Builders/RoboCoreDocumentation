"""F3-s18-front-kit-tab: crop frame18 (after), tray (after), tray_copy (before), frame18g (before) around the lift servo
front tab post (robot x 8..26, y 36..52, z 64..90) and the rear post for reference; print grid slices and sections.
All output in robot coordinates (mm). Read-only on the inputs; writes crops as STEP into this folder."""
import json
import math
import os
import sys
import time
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Pln, gp_Dir, gp_Ax3
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Section
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_SOLID, TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
S18 = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s18/step/'
OUT = PC + 'verify/F3-s18-front-kit-tab/'
TA = json.load(open(PC + 'pc_after_transforms.json'))
TS = json.load(open(PC + 'pc_after_transforms_s18.json'))
TB = json.load(open(PC + 'pc_transforms.json'))


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def trsf_shift(dx, dy, dz):
    t = gp_Trsf()
    t.SetValues(1, 0, 0, dx, 0, 1, 0, dy, 0, 0, 1, dz)
    return t


VARIANTS = {
    'frame18_after': (PC + 'step_after_s18/frame18_native.step', trsf_from(TS['frame18']['world'], 676.8, 4.5)),
    'tray_after': (PC + 'step_after/tray_native.step', trsf_from(TA['tray']['world'], 225.6, 0.0)),
    'tray_before': (PC + 'step/tray_copy_native.step', trsf_from(TB['tray_copy']['world'], 225.6, 0.0)),
    'frame18g_before': (S18 + 'frame18g_native.step', trsf_shift(225.6, 0, 0)),
    'frame18g2_before': (S18 + 'frame18g2_native.step', trsf_shift(225.6, 0, 0)),
}
BOXES = {'front': (8.0, 26.0, 36.0, 52.0, 64.0, 90.0), 'rear': (8.0, 26.0, 66.0, 80.0, 64.0, 90.0)}


def load(path):
    vals = cq.importers.importStep(path).vals()
    return vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)


def native_box(t, b):
    inv = t.Inverted()
    pts = []
    for x in (b[0], b[1]):
        for y in (b[2], b[3]):
            for z in (b[4], b[5]):
                p = gp_Pnt(x, y, z).Transformed(inv)
                pts.append((p.X(), p.Y(), p.Z()))
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return BRepPrimAPI_MakeBox(gp_Pnt(*lo), gp_Pnt(*hi)).Shape()


def crop(shape, t, b):
    c = BRepAlgoAPI_Common(shape.wrapped, native_box(t, b))
    c.Build()
    r = c.Shape()
    return cq.Shape.cast(BRepBuilderAPI_Transform(r, t, True).Shape())


def solids(s):
    out = []
    e = TopExp_Explorer(s.wrapped, TopAbs_SOLID)
    while e.More():
        out.append(TopoDS.Solid_s(e.Current()))
        e.Next()
    return out


def inside(sols, x, y, z):
    for so in sols:
        c = BRepClass3d_SolidClassifier(so, gp_Pnt(x, y, z), 1e-6)
        st = c.State()
        if st == TopAbs_IN or st == TopAbs_ON:
            return True
    return False


def frange(a, b, s):
    n = int(round((b - a) / s))
    return [a + i * s for i in range(n + 1)]


def grid(sols, plane, fixed, ur, vr, su, sv, title):
    """plane 'XZ' (y fixed: u=x, v=z), 'XY' (z fixed: u=x, v=y), 'YZ' (x fixed: u=y, v=z); rows top = v max."""
    print('  %s  [%s plane at %.2f; u %s step %.2f, v %s step %.2f]' % (title, plane, fixed, ur, su, vr, sv))
    us = frange(ur[0], ur[1], su)
    hdr = ''.join(('|' if abs(u - round(u)) < 1e-6 and int(round(u)) % 2 == 0 else ' ') for u in us)
    print('         ' + hdr)
    for v in reversed(frange(vr[0], vr[1], sv)):
        row = []
        for u in us:
            if plane == 'XZ':
                p = (u, fixed, v)
            elif plane == 'XY':
                p = (u, v, fixed)
            else:
                p = (fixed, u, v)
            row.append('#' if inside(sols, *p) else '.')
        print('  %6.2f %s' % (v, ''.join(row)))
    print('         u from %.2f (left) to %.2f (right); "|" ticks at even integers' % (ur[0], ur[1]))


def section_edges(s, plane, fixed):
    if plane == 'XY':
        pl = gp_Pln(gp_Pnt(0, 0, fixed), gp_Dir(0, 0, 1))
    elif plane == 'XZ':
        pl = gp_Pln(gp_Pnt(0, fixed, 0), gp_Dir(0, 1, 0))
    else:
        pl = gp_Pln(gp_Pnt(fixed, 0, 0), gp_Dir(1, 0, 0))
    sec = BRepAlgoAPI_Section(s.wrapped, pl)
    sec.Build()
    e = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    out = []
    while e.More():
        ed = TopoDS.Edge_s(e.Current())
        c = BRepAdaptor_Curve(ed)
        p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        pm = c.Value(0.5 * (c.FirstParameter() + c.LastParameter()))
        out.append((c.GetType(), (p0.X(), p0.Y(), p0.Z()), (pm.X(), pm.Y(), pm.Z()), (p1.X(), p1.Y(), p1.Z())))
        e.Next()
    return out


def main():
    which = sys.argv[1:] or list(VARIANTS)
    for name in which:
        path, t = VARIANTS[name]
        if not os.path.exists(path):
            print('%s: missing %s' % (name, path))
            continue
        t0 = time.time()
        shp = load(path)
        print('=== %s  (%s) loaded in %.1f s' % (name, os.path.basename(path), time.time() - t0), flush=True)
        for bn, b in BOXES.items():
            cr = crop(shp, t, b)
            cq.exporters.export(cq.Workplane().add(cr), OUT + 'crop_%s_%s.step' % (name, bn))
            bb = cr.BoundingBox()
            print(' -- %s box %s: vol %.2f mm3, bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, solids %d' % (
                bn, b, cr.Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, len(solids(cr))), flush=True)
            sols = solids(cr)
            yh = 44.7 if bn == 'front' else 72.5
            grid(sols, 'XZ', yh, (10.0, 24.0), (66.0, 88.0), 0.25, 0.5, '%s %s: XZ at tab-hole y' % (name, bn))
            grid(sols, 'XY', 77.0, (10.0, 24.0), (b[2], b[3]), 0.25, 0.25, '%s %s: XY at z 77' % (name, bn))
        print(flush=True)


main()
