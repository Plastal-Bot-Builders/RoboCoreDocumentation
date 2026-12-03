"""F2 verify, step 3: exact pilot geometry in the upper bridge (sections), the before/after difference of the bridge,
and the split of the 'core BLOCKED' volume into skin (mouth) and offset sliver.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I v3_sections.py"""
import json
import math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Dir, gp_Pln
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Circle, GeomAbs_Line

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
DX = 225.6
TA = json.load(open(PC + 'pc_after_transforms.json'))
TB = json.load(open(PC + 'pc_transforms.json'))


def trsf(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
    return t


def load(path, m):
    v = cq.importers.importStep(path).vals()
    s = v[0] if len(v) == 1 else cq.Compound.makeCompound(v)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, trsf(m), True).Shape())


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def edges_of_section(shape, pln, keep):
    sec = BRepAlgoAPI_Section(shape.wrapped, pln, True)
    sec.Build()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    out = []
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current()))
        a, b = c.FirstParameter(), c.LastParameter()
        p0, p1 = c.Value(a), c.Value(b)
        if c.GetType() == GeomAbs_Circle:
            ci = c.Circle()
            lc = ci.Location()
            d = 'CIRCLE r %.4f centre (%.3f, %.3f, %.3f) arc %.1f deg  from (%.3f, %.3f, %.3f) to (%.3f, %.3f, %.3f)' % (
                ci.Radius(), lc.X(), lc.Y(), lc.Z(), math.degrees(b - a), p0.X(), p0.Y(), p0.Z(), p1.X(), p1.Y(), p1.Z())
        elif c.GetType() == GeomAbs_Line:
            d = 'LINE (%.3f, %.3f, %.3f) -> (%.3f, %.3f, %.3f)' % (p0.X(), p0.Y(), p0.Z(), p1.X(), p1.Y(), p1.Z())
        else:
            d = 'TYPE%d (%.3f, %.3f, %.3f) -> (%.3f, %.3f, %.3f)' % (c.GetType(), p0.X(), p0.Y(), p0.Z(), p1.X(), p1.Y(), p1.Z())
        if keep(p0, p1):
            out.append(d)
        ex.Next()
    return sorted(out)


B = {'AFTER': load(PC + 'step_after/upper_bridge_native.step', TA['upper_bridge']['world']),
     'BEFORE': load(PC + 'step/upper_bridge_bc_native.step', TB['upper_bridge_bc']['world'])}
for st, br in B.items():
    print('=' * 16, st, 'upper bridge vol %.3f' % br.Volume(), flush=True)
    for sg in (-1, 1):
        zone = br.intersect(box(min(sg * 26.0, sg * 36.0), max(sg * 26.0, sg * 36.0), -38.0, -22.0, 38.0, 50.0))
        side = 'L' if sg < 0 else 'R'
        for x in (sg * 33.75, sg * 33.0, sg * 31.0, sg * 28.5):
            def keep(p0, p1):
                return -28.5 < max(p0.Y(), p1.Y()) and min(p0.Y(), p1.Y()) < -21.5 and 40.0 < min(p0.Z(), p1.Z()) + 0.0 < 49.0 or \
                    (-28.5 < p0.Y() < -21.5 and 41.0 < p0.Z() < 48.5)
            print('  %s plane x %+.2f (YZ), edges near the y -25 pilot:' % (side, x))
            for e in edges_of_section(zone, gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0)), keep):
                print('     ' + e)
            def keep33(p0, p1):
                return -36.5 < p0.Y() < -29.5 and 41.0 < p0.Z() < 48.0
            print('  %s plane x %+.2f (YZ), edges near the y -33 pilot:' % (side, x))
            for e in edges_of_section(zone, gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0)), keep33):
                print('     ' + e)
        print('  %s plane z 44.50 (XY) edges (pilot walls along x):' % side)
        for e in edges_of_section(zone, gp_Pln(gp_Pnt(0, 0, 44.5), gp_Dir(0, 0, 1)), lambda p0, p1: True):
            print('     ' + e)
    # core split for the y -25.1 screws (core r 1.2, t 0.1..9.9 as pc_check.py)
    for sg in (-1, 1):
        S = (sg * 37.8, -25.1, 44.5)
        u = (-sg, 0, 0)
        for t0, t1, nm in ((0.1, 4.3, 'mouth t 0.1..4.3'), (4.3, 9.9, 'pilot t 4.3..9.9')):
            c = cq.Solid.makeCylinder(1.2, t1 - t0, cq.Vector(S[0] + t0 * u[0], S[1], S[2]), cq.Vector(*u))
            v = br.intersect(c).Volume()
            print('  core r1.2 x bridge, %s screw y -25.1, %s: %.3f mm3 (= %.3f mm of full core section)' % (
                'L' if sg < 0 else 'R', nm, v, v / (math.pi * 1.44)))
        # same with the core centred on the pilot (y -25.0) instead of the screw axis
        c = cq.Solid.makeCylinder(1.2, 5.6, cq.Vector(S[0] + 4.3 * u[0], -25.0, S[2]), cq.Vector(*u))
        print('  core r1.2 centred on y -25.0, t 4.3..9.9: %.4f mm3' % br.intersect(c).Volume())
d1 = B['BEFORE'].cut(B['AFTER'])
d2 = B['AFTER'].cut(B['BEFORE'])
print('=' * 16, 'bridge BEFORE minus AFTER: vol %.3f' % d1.Volume())
for so in d1.Solids():
    b = so.BoundingBox()
    print('   removed piece vol %.3f bbox xr %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (so.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
print('bridge AFTER minus BEFORE: vol %.4f (%d solids)' % (d2.Volume(), len(d2.Solids())))
print('done')
