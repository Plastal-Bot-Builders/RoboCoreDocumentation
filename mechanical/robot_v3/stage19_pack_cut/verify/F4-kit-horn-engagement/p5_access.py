"""Side check: is the line of a screwdriver (r 2.6 = the d5.2 counterbore) to the kit horn screw clear outboard of arm R
(x 32 .. 140) at the current lift pose? bc tray and s18 frame18, plus the other parts. Robot coordinates mm."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
Y0, Z0 = 64.0, 77.0


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


for robot, suf, dx, dz in (('bc', '', 225.6, 0.0), ('s18', '_s18', 676.8, 4.5)):
    T = json.load(open(D + 'pc_after_transforms%s.json' % suf))
    lane = cq.Solid.makeCylinder(2.6, 108, cq.Vector(32.05, Y0, Z0), cq.Vector(1, 0, 0))
    wide = cq.Solid.makeBox(110, 10, 10, cq.Vector(31, Y0 - 5, Z0 - 5))
    for k in T:
        try:
            v = cq.importers.importStep(D + 'step_after%s/%s_native.step' % (suf, k)).vals()
        except Exception as ex:
            continue
        if not v:
            continue
        m = T[k]['world']
        t = gp_Trsf()
        t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
        try:
            s = apply(v[0] if len(v) == 1 else cq.Compound.makeCompound(v), t)
            bb = s.BoundingBox()
        except Exception:
            continue
        if bb.xmax < 32 or bb.ymax < Y0 - 5 or bb.ymin > Y0 + 5 or bb.zmax < Z0 - 5 or bb.zmin > Z0 + 5:
            continue
        hb = None
        try:
            near = s.intersect(wide)
            nv = near.Volume()
        except Exception as ex:
            print('   %s near-box intersect failed: %s' % (k, str(ex)[:80]))
            nv = 0.0
            near = None
        if near is not None and nv > 1e-4:
            nb = near.BoundingBox()
            print('   %s %s material in the box x 31..141 y 59..69 z 72..82: %.2f mm3 at x %.2f..%.2f' % (robot, k, nv, nb.xmin, nb.xmax))
            try:
                hit = near.intersect(lane)
                vv = hit.Volume()
                hb = hit.BoundingBox() if vv > 1e-4 else None
            except Exception as ex:
                print('   lane intersect failed: %s' % str(ex)[:80])
                vv = float('nan')
        else:
            vv = 0.0
        print('%s %-14s in the driver lane x 32..140 r 2.6: %.3f mm3%s' % (robot, k, vv, (' at x %.2f..%.2f' % (hb.xmin, hb.xmax)) if hb else ''), flush=True)
print('done')
