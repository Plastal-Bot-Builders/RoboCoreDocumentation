"""F6 side check 2: material of frame18 (s18) vs tray (bc) in the thread ring r 0.85..1.0 around the front lift tab screw axis
(y 44.7, z 77.0), x 14.7..21.2, by small probe boxes and by a fresh ring solid (robust against a boolean failure on the screw model)."""
import json, math
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


for robot, suf, dx, dz, fkey in (('s18', '_s18', 676.8, 4.5, 'frame18'), ('bc', '', 225.6, 0.0, 'tray')):
    T = json.load(open(D + 'pc_after_transforms%s.json' % suf))
    v = cq.importers.importStep(D + 'step_after%s/%s_native.step' % (suf, fkey)).vals()
    F = cq.Shape.cast(BRepBuilderAPI_Transform((v[0] if len(v) == 1 else cq.Compound.makeCompound(v)).wrapped, trsf_from(T[fkey]['world'], dx, dz), True).Shape())
    for yc in (44.7, 72.5):
        zone = F.intersect(cq.Solid.makeBox(12.0, 8.0, 8.0, cq.Vector(11.0, yc - 4.0, 73.0)))
        print('%s %s zone around y %.1f: %d solids, vol %.3f, bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
            robot, fkey, yc, len(zone.Solids()), zone.Volume(), *[getattr(zone.BoundingBox(), k) for k in ('xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax')]), flush=True)
        ring = cq.Solid.makeCylinder(1.0, 8.0, cq.Vector(12.0, yc, 77.0), cq.Vector(1, 0, 0)).cut(cq.Solid.makeCylinder(0.85, 8.0, cq.Vector(12.0, yc, 77.0), cq.Vector(1, 0, 0)))
        try:
            vr = zone.intersect(ring).Volume()
        except Exception as ex:
            vr = float('nan')
        full = cq.Solid.makeCylinder(1.0, 8.0, cq.Vector(12.0, yc, 77.0), cq.Vector(1, 0, 0))
        try:
            vf = zone.intersect(full).Volume()
        except Exception:
            vf = float('nan')
        print('   fresh ring r0.85..1.0 x 12..20: %.3f mm3 (= %.2f mm of full ring), fresh r1.0 cylinder: %.3f mm3' % (vr, vr / (math.pi * (1 - 0.85 ** 2)), vf), flush=True)
        hits = []
        for x in (15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0):
            for ang in (0, 90, 180, 270):
                yy = yc + 0.93 * math.cos(math.radians(ang)); zz = 77.0 + 0.93 * math.sin(math.radians(ang))
                p = cq.Solid.makeBox(0.04, 0.04, 0.04, cq.Vector(x - 0.02, yy - 0.02, zz - 0.02))
                try:
                    vv = zone.intersect(p).Volume()
                except Exception:
                    vv = -1
                hits.append('1' if vv > 1e-7 else '0')
        print('   probes at r 0.93 (x 15..21 x 4 angles): %s' % ''.join(hits), flush=True)
print('done')
