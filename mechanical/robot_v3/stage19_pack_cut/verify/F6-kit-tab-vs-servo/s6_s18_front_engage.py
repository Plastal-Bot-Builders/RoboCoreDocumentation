"""F6 side check: does the s18 front lift kit tab screw (12.0, 44.7, 77.0) engage frame18? (pc_check reported 'into servo_lift'.)
Also: the MG90S tab outline around each hole (section at mid-tab) to explain the asymmetric before-state lunes."""
import json, math
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t, copy=True):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, copy).Shape())


screw = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
bb = screw.BoundingBox()
shank_n = screw.intersect(cq.Solid.makeBox(20, 20, -bb.zmin + 1, cq.Vector(-10, -10, bb.zmin - 1)))
for robot, suf, dx, dz, fkey in (('s18', '_s18', 676.8, 4.5, 'frame18'), ('bc', '', 225.6, 0.0, 'tray')):
    T = json.load(open(D + 'pc_after_transforms%s.json' % suf))
    H = json.load(open(D + 'pc_hw%s.json' % suf))
    v = cq.importers.importStep(D + 'step_after%s/%s_native.step' % (suf, fkey)).vals()
    F = apply(v[0] if len(v) == 1 else cq.Compound.makeCompound(v), trsf_from(T[fkey]['world'], dx, dz), False)
    for h in H['hw']:
        if 'kit tab' not in h['label'] or h['world'][11] * 10 + dz > 100:
            continue
        sk = apply(shank_n, trsf_from(h['world'], dx, dz))
        b = sk.BoundingBox()
        zone = F.intersect(cq.Solid.makeBox(b.xlen + 2, b.ylen + 2, b.zlen + 2, cq.Vector(b.xmin - 1, b.ymin - 1, b.zmin - 1)))
        vz = zone.intersect(sk).Volume()
        d = BRepExtrema_DistShapeShape(zone.wrapped, sk.wrapped); d.Perform()
        # same call as pc_check.inter(): full part, box(bb(shank), 1.0)
        try:
            vfull = F.intersect(cq.Solid.makeBox(b.xlen + 2, b.ylen + 2, b.zlen + 2, cq.Vector(b.xmin - 1, b.ymin - 1, b.zmin - 1))).intersect(sk).Volume()
        except Exception as ex:
            vfull = 'EXC %s' % ex
        print('%s %-50s shank x %s: %.3f mm3 (zone), min dist %.4f, pc_check-style %s; shank x %.2f..%.2f' % (robot, h['label'], fkey, vz, d.Value(), vfull, b.xmin, b.xmax), flush=True)
# tab outline: section of the lift servo model at mid-tab xr 13.3, around each hole
T = json.load(open(D + 'pc_after_transforms.json'))
v = cq.importers.importStep(D + 'step_after/servo_lift_native.step').vals()
S = apply(v[0] if len(v) == 1 else cq.Compound.makeCompound(v), trsf_from(T['servo_lift']['world'], 225.6, 0.0))
for yc in (44.5541, 72.5541):
    sl = S.intersect(cq.Solid.makeBox(0.02, 7.0, 14.0, cq.Vector(13.31, yc - 3.5, 70.0)))
    print('tab section at xr 13.32 around y %.4f: area %.3f mm2' % (yc, sl.Volume() / 0.02))
    # material probe: is there tab material on each side of the hole (y -/+ 1.1 .. tab end), at z 77
    for dy in (-2.1, -1.6, -1.2, -1.05, 1.05, 1.2, 1.6, 2.1, 3.0):
        p = cq.Solid.makeBox(0.1, 0.04, 0.04, cq.Vector(13.27, yc + dy - 0.02, 76.976))
        try:
            vv = S.intersect(p).Volume()
        except Exception:
            vv = 0.0
        print('   y %+.2f from the hole centre (z 77.0): %s' % (dy, 'material' if vv > 1e-6 else 'void'))
    for dz_ in (-1.05, -1.2, 1.05, 1.2, 3.0, 5.0, -3.0, -5.0):
        p = cq.Solid.makeBox(0.1, 0.04, 0.04, cq.Vector(13.27, yc - 0.02, 76.9959 + dz_ - 0.02))
        try:
            vv = S.intersect(p).Volume()
        except Exception:
            vv = 0.0
        print('   z %+.2f from the hole centre: %s' % (dz_, 'material' if vv > 1e-6 else 'void'))
print('done')
