"""Step 0: the M3x10 screw model, and the upper-bridge faces around the four M3x10 axes (19d and 19e).
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I s0_survey.py"""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/bridge/')
from common import *
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Cone, GeomAbs_Torus, GeomAbs_BSplineSurface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln
import time

T0 = time.time()
# ---- screw model
s = cq.importers.importStep(HWD + 'Screw_ISO7380_M3x10_button.step').val()
b = s.BoundingBox()
print('screw: solids %d vol %.3f bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (len(cq.Shape.cast(s.wrapped).Solids()), s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
for z in (0.5, 0.05, -0.02, -0.1, -1, -3, -5, -8, -9.5, -9.7, -9.9, -9.98):
    sec = BRepAlgoAPI_Section(s.wrapped, gp_Pln(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1)), False)
    sec.Build()
    sh = cq.Shape.cast(sec.Shape())
    bb = sh.BoundingBox() if sh.Edges() else None
    print('  z %6.2f: section radius %s' % (z, ('%.4f' % (0.5 * (bb.xmax - bb.xmin))) if bb else 'empty'))
print('screw faces:')
for f in s.Faces():
    a = BRepAdaptor_Surface(f.wrapped)
    tname = {GeomAbs_Cylinder: 'cyl', GeomAbs_Plane: 'plane', GeomAbs_Cone: 'cone', GeomAbs_Torus: 'torus'}.get(a.GetType(), str(a.GetType()))
    fb = f.BoundingBox()
    extra = ''
    if a.GetType() == GeomAbs_Cylinder:
        extra = ' r %.4f' % a.Cylinder().Radius()
    print('   %-6s z %.3f..%.3f  rmax %.3f%s area %.3f' % (tname, fb.zmin, fb.zmax, max(abs(fb.xmin), abs(fb.xmax)), extra, f.Area()))


def surface_info(f):
    a = BRepAdaptor_Surface(f.wrapped)
    ty = a.GetType()
    if ty == GeomAbs_Cylinder:
        c = a.Cylinder()
        ax = c.Axis()
        l, d = ax.Location(), ax.Direction()
        return 'cyl r %.4f axis P(%.4f, %.4f, %.4f) D(%.4f, %.4f, %.4f)' % (c.Radius(), l.X(), l.Y(), l.Z(), d.X(), d.Y(), d.Z())
    if ty == GeomAbs_Plane:
        p = a.Plane()
        l, d = p.Location(), p.Axis().Direction()
        return 'plane P(%.4f, %.4f, %.4f) N(%.4f, %.4f, %.4f)' % (l.X(), l.Y(), l.Z(), d.X(), d.Y(), d.Z())
    if ty == GeomAbs_Cone:
        c = a.Cone()
        return 'cone r0 %.4f half-angle %.3f deg' % (c.RefRadius(), math.degrees(c.SemiAngle()))
    if ty == GeomAbs_Torus:
        return 'torus R %.3f r %.3f' % (a.Torus().MajorRadius(), a.Torus().MinorRadius())
    return 'type %s' % ty


for st in ('19d', '19e'):
    t1 = time.time()
    br, tj = load_part(st, 'upper_bridge')
    bb = br.BoundingBox()
    print('=' * 10, st, 'upper bridge vol %.3f (json %.3f) solids %d faces %d bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  [load %.1f s]' % (
        br.Volume(), tj['volume_mm3'], len(br.Solids()), len(br.Faces()), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, time.time() - t1), flush=True)
    for h in screws(st):
        S, u, e1, e2 = axis_of(h)
        x0, x1, y0, y1, z0, z1 = screw_box(S, u, rad=5.0, t0=-1.0, t1=12.0)
        print('  --- %s: seat (%.3f, %.3f, %.3f) shank dir (%+.3f, %+.3f, %+.3f); faces with bbox in x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f:' % (
            h['label'], S[0], S[1], S[2], u[0], u[1], u[2], x0, x1, y0, y1, z0, z1))
        for f in br.Faces():
            fb = f.BoundingBox()
            if fb.xmax < x0 or fb.xmin > x1 or fb.ymax < y0 or fb.ymin > y1 or fb.zmax < z0 or fb.zmin > z1:
                continue
            print('     area %8.3f bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f  %s' % (f.Area(), fb.xmin, fb.xmax, fb.ymin, fb.ymax, fb.zmin, fb.zmax, surface_info(f)))
print('done %.1f s' % (time.time() - T0))
