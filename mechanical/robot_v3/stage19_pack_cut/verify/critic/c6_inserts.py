"""critic c6: heat-set insert seating (pc_check only lists overlap and nearest distance): the printed hole each M3 4x5 insert
(model OD 4.0 knurl, L 5) sits in - cylinder radii and z/x range of the faces around the insert axis, before vs after
(caster bridge front inserts; tray motor-wall inserts for reference). Robot mm."""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import cadquery as cq
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Cone
from common import load_part, crop, common


def holes(shape, c, axis, rmax=3.0):
    out = set()
    e = TopExp_Explorer(shape.wrapped, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face_s(e.Current())
        a = BRepAdaptor_Surface(f)
        if a.GetType() in (GeomAbs_Cylinder, GeomAbs_Cone):
            if a.GetType() == GeomAbs_Cylinder:
                cy = a.Cylinder()
                r = cy.Radius()
                loc = cy.Location()
                d = cy.Axis().Direction()
            else:
                co = a.Cone()
                r = co.RefRadius()
                loc = co.Location()
                d = co.Axis().Direction()
            fb = cq.Face(f).BoundingBox()
            if axis == 'z' and abs(d.Z()) > 0.99 and abs(loc.X() - c[0]) < 0.3 and abs(loc.Y() - c[1]) < 0.3 and r < rmax:
                out.add(('cyl' if a.GetType() == GeomAbs_Cylinder else 'cone', round(r, 3), round(fb.zmin, 2), round(fb.zmax, 2)))
            if axis == 'x' and abs(d.X()) > 0.99 and abs(loc.Y() - c[0]) < 0.3 and abs(loc.Z() - c[1]) < 0.3 and r < rmax:
                out.add(('cyl' if a.GetType() == GeomAbs_Cylinder else 'cone', round(r, 3), round(fb.xmin, 2), round(fb.xmax, 2)))
        e.Next()
    return sorted(out, key=lambda t: (t[2], t[1]))


if __name__ == "__main__":
  for st in ("bc_before", "bc_after"):
    cb = load_part(st, 'caster_bridge')
    print('=== %s caster bridge' % st)
    for x, y in ((44.0, 67.0), (44.0, 79.0), (-44.0, 67.0), (-44.0, 79.0)):
        box = cq.Solid.makeBox(8, 8, 18, cq.Vector(x - 4, y - 4, 4.0))
        print('  insert (%+.0f, %.0f): hole faces (type, r, z0, z1) %s' % (x, y, holes(common(cb, box), (x, y), 'z')))
    print('=== %s tray motor-wall inserts (axis x)' % st)
    tr = crop(st, 'tray', 'motorwall', (-50.0, 50.0, -26.0, -14.0, 12.0, 44.0))
    for x in (40.4, -40.4):
        for z in (19.1, 36.9):
            box = cq.Solid.makeBox(12, 8, 8, cq.Vector(x - 6, -24.0, z - 4))
            print('  insert (%+.1f, -20.0, %.1f): hole faces (type, r, x0, x1) %s' % (x, z, holes(common(tr, box), (-20.0, z), 'x')))
print('done')
