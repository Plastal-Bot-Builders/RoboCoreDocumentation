"""F3-s18-front-kit-tab: the real kit-tab shank, as placed, rotated about its own axis (axisymmetric: same solid,
different seam), against the FULL frame18 with pc_check's own inter() method, and against the bc tray."""
import json
import math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
TA = json.load(open(PC + 'pc_after_transforms.json'))
TS = json.load(open(PC + 'pc_after_transforms_s18.json'))
HS = json.load(open(PC + 'pc_hw_s18.json'))
HA = json.load(open(PC + 'pc_hw.json'))


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def box(b, m):
    return cq.Solid.makeBox(b.xlen + 2 * m, b.ylen + 2 * m, b.zlen + 2 * m, cq.Vector(b.xmin - m, b.ymin - m, b.zmin - m))


def inter(a, b):          # pc_check.inter
    bb = b.BoundingBox()
    return a.intersect(box(bb, 1.0)).intersect(b).Volume()


s = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
bb = s.BoundingBox()
shank = s.intersect(cq.Solid.makeBox(20, 20, -bb.zmin + 1, cq.Vector(-10, -10, bb.zmin - 1)))
RING = math.pi * (1 - 0.85 ** 2)
frames = {'s18': apply(cq.importers.importStep(PC + 'step_after_s18/frame18_native.step').val(), trsf_from(TS['frame18']['world'], 676.8, 4.5)),
          'bc': apply(cq.importers.importStep(PC + 'step_after/tray_native.step').val(), trsf_from(TA['tray']['world'], 225.6, 0.0))}
for rob, HJ, dx, dz in (('s18', HS, 676.8, 4.5), ('bc', HA, 225.6, 0.0)):
    for yh in (44.7, 72.5):
        h = [h for h in HJ['hw'] if 'kit tab' in h['label'] and ('%.1f' % yh) in h['label'] and '77.0' in h['label']][0]
        sh = apply(shank, trsf_from(h['world'], dx, dz))
        row = []
        for deg in (0, 15, 45, 90, 180):
            t = gp_Trsf()
            t.SetRotation(gp_Ax1(gp_Pnt(0, yh, 77.0), gp_Dir(1, 0, 0)), math.radians(deg))
            v = inter(frames[rob], apply(sh, t))
            row.append('%3d deg %.3f (%.1f mm)' % (deg, v, v / RING))
        print('%s tab y %.1f, full frame, pc_check inter(): %s' % (rob, yh, ' | '.join(row)), flush=True)
