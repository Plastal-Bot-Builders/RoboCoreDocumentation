"""F6 before-state: the Stage 10 M2x6 tab screws (removed in Stage 19) against the same servo models.
Lift positions from run_19b_inspect_log (xr 12.00, y 44.50 / 72.50, z 77.00, axis -x).
Gripper positions: on the before head pilots (x 10.0000, y 133.2653 / 161.2653, measured), seat z from the Stage 12 mass dump
centroid (pose 0: c z 95.2, head + 30.044 at the +27.08 pose) -- reported with that uncertainty, plus the kit seat z 126.70 for comparison."""
import json, math
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
T = json.load(open(D + 'pc_after_transforms.json'))


def trsf_from(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + 225.6, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def frame(p, axis):
    """screw native +Z -> axis, origin -> p (robot mm)."""
    t = gp_Trsf()
    ax = axis
    if ax == (-1, 0, 0):     # native x -> +z, native y -> +y, native z -> -x (as the kit tab screws: world [0,0,-1; 0,1,0; 1,0,0])
        t.SetValues(0, 0, -1, p[0], 0, 1, 0, p[1], 1, 0, 0, p[2])
    else:                    # (0, 0, 1)
        t.SetValues(1, 0, 0, p[0], 0, 1, 0, p[1], 0, 0, 1, p[2])
    return t


m26 = cq.importers.importStep(HWD + 'Screw_ISO7045_M2x6_pan.step').val()
b = m26.BoundingBox()
pr = GProp_GProps(); BRepGProp.VolumeProperties_s(m26.wrapped, pr); cz = pr.CentreOfMass().Z()
print('ISO 7045 M2x6 model: bbox r %.3f z %.3f..%.3f, vol %.2f, centroid z %.3f' % ((b.xmax - b.xmin) / 2, b.zmin, b.zmax, m26.Volume(), cz))
for z in (0.5, 0.05, -0.05, -1, -3, -5.5):
    sl = m26.intersect(cq.Solid.makeBox(20, 20, 0.02, cq.Vector(-10, -10, z - 0.01)))
    try:
        print('   z %+.2f eq r %.3f' % (z, math.sqrt(sl.Volume() / 0.02 / math.pi)))
    except Exception:
        print('   z %+.2f empty' % z)
head = m26.intersect(cq.Solid.makeBox(20, 20, b.zmax + 1, cq.Vector(-10, -10, 0)))
shank = m26.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
for skey, pts, axis in (('servo_lift', [(12.0, 44.5, 77.0), (12.0, 72.5, 77.0)], (-1, 0, 0)),
                        ('servo_grip', [(10.0, 133.2653, 126.70), (10.0, 161.2653, 126.70),
                                        (10.0, 133.2653, 95.2 - cz + 30.044), (10.0, 161.2653, 95.2 - cz + 30.044)], (0, 0, 1))):
    vals = cq.importers.importStep(D + 'step_after/%s_native.step' % skey).vals()
    S = apply(vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals), trsf_from(T[skey]['world']))
    for p in pts:
        t = frame(p, axis)
        vh = S.intersect(apply(head, t)).Volume()
        vs = S.intersect(apply(shank, t)).Volume()
        print('  before M2x6 @(%.4f, %.4f, %.4f) axis %s vs %s: head %.3f mm3, shank %.3f mm3' % (*p, axis, skey, vh, vs))
