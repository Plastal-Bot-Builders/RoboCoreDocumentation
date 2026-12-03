"""F1-P2R-core step 4: every face of the clipped frame inside a small box around the right P2 screw tip / gusset
(x 14..20, y 58..72, z 52..66), with surface type and parameters; also cylinders of r 3.5 anywhere in both clips.
Usage: v4_faces.py <variant>"""
import math
import sys
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_REVERSED

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/F1-P2R-core/'
Y0, Z0 = 64.9, 59.0
v = sys.argv[1]


def desc(f):
    a = BRepAdaptor_Surface(f.wrapped)
    ty = a.GetType()
    b = f.BoundingBox()
    rev = f.wrapped.Orientation() == TopAbs_REVERSED
    bb = 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
    if ty == GeomAbs_Plane:
        pl = a.Plane(); n = pl.Axis().Direction(); p = pl.Location()
        s = -1 if rev else 1
        nx, ny, nz = s * n.X(), s * n.Y(), s * n.Z()
        c = nx * p.X() + ny * p.Y() + nz * p.Z()
        return 'PLANE out-normal(%.3f,%.3f,%.3f) n.p=%.3f %s A=%.3f' % (nx, ny, nz, c, bb, f.Area())
    if ty == GeomAbs_Cylinder:
        c = a.Cylinder(); ax = c.Axis(); p = ax.Location(); d = ax.Direction()
        extra = ''
        if abs(d.X()) > 0.99:
            extra = ' axis-x centre (y %.3f z %.3f) off-P2 %.3f' % (p.Y(), p.Z(), math.hypot(p.Y() - Y0, p.Z() - Z0))
        return 'CYL r %.3f dir(%.2f,%.2f,%.2f)%s %s A=%.3f %s' % (c.Radius(), d.X(), d.Y(), d.Z(), extra, bb, f.Area(), 'hole' if rev else 'boss')
    return 'type %d %s A=%.3f' % (ty, bb, f.Area())


clip = cq.Shape.importBrep(OUT + 'clip_%s.brep' % v)
box = cq.Solid.makeBox(6, 14, 14, cq.Vector(14, 58, 52))
loc = clip.intersect(box)
print('local vol %.3f' % loc.Volume())
for f in loc.Faces():
    b = f.BoundingBox()
    # skip the faces created by the clipping box itself
    if (abs(b.xmin - b.xmax) < 1e-6 and (abs(b.xmin - 14) < 1e-6 or abs(b.xmin - 20) < 1e-6)) or \
       (abs(b.ymin - b.ymax) < 1e-6 and (abs(b.ymin - 58) < 1e-6 or abs(b.ymin - 72) < 1e-6)) or \
       (abs(b.zmin - b.zmax) < 1e-6 and (abs(b.zmin - 52) < 1e-6 or abs(b.zmin - 66) < 1e-6)):
        continue
    print('  ' + desc(f))
print('--- r 3.5 (+-0.05) cylinders, axis x, in the right and left clips')
for nm in ('clip_%s' % v, 'clipL_%s' % v):
    c = cq.Shape.importBrep(OUT + nm + '.brep')
    for f in c.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() == GeomAbs_Cylinder and abs(a.Cylinder().Radius() - 3.5) < 0.05:
            print('  %s: %s' % (nm, desc(f)))
