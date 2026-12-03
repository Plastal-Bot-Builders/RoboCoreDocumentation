"""F3-s18-front-kit-tab: confirm the trigger. On a local copy of the s18 front post crop, fill the 0.15 mm old-pilot
remnant (r0.85 at y 44.5, x 14.75..14.9) and re-drill the d1.7 pilot at (y 44.7, z 77) over that length; then redo the
shank common. Also the bc crop for reference. Robot coordinates (mm). Inputs untouched (crops are this folder's files)."""
import json
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
V = PC + 'verify/F3-s18-front-kit-tab/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
HS = json.load(open(PC + 'pc_hw_s18.json'))
HA = json.load(open(PC + 'pc_hw.json'))


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def vol_common(a, b):
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    op.Build()
    return cq.Shape.cast(op.Shape()).Volume()


s = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
b = s.BoundingBox()
shank = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
for rob, crop_name, HJ, dx, dz in (('s18', 'frame18_after', HS, 676.8, 4.5), ('bc', 'tray_after', HA, 225.6, 0.0)):
    cr = cq.importers.importStep(V + 'crop_%s_front.step' % crop_name).val()
    h = [h for h in HJ['hw'] if 'kit tab' in h['label'] and '44.7' in h['label']][0]
    sh = apply(shank, trsf_from(h['world'], dx, dz))
    fill = cq.Solid.makeCylinder(1.0, 0.25, cq.Vector(14.75, 44.5, 77.0), cq.Vector(1, 0, 0))
    redrill = cq.Solid.makeCylinder(0.85, 0.6, cq.Vector(14.6, 44.7, 77.0), cq.Vector(1, 0, 0))
    fixed = cr.fuse(fill).clean().cut(redrill).clean()
    print('%s: crop %.3f -> remnant filled + re-drilled %.3f mm3 (delta %.4f); common(shank) before %.4f, after %.4f mm3' % (
        rob, cr.Volume(), fixed.Volume(), fixed.Volume() - cr.Volume(), vol_common(cr, sh), vol_common(fixed, sh)))
