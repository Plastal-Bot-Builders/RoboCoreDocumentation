"""F2 verify, step 4: thread engagement of the y -25.1 screws once the skin is open (ring r 1.25..1.5 vs the pad),
what a re-drill d2.5 on the screw axis (xr +-34.1 -> +-27.5) would leave, and whether the tray has anything in the strip
y -24.0..-23.0, |x| 28..34, z 41..48 (room for an optional pad widening).
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I v4_extra.py"""
import json
import math
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
DX = 225.6
TA = json.load(open(PC + 'pc_after_transforms.json'))


def trsf(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
    return t


def load(path, m):
    v = cq.importers.importStep(path).vals()
    s = v[0] if len(v) == 1 else cq.Compound.makeCompound(v)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, trsf(m), True).Shape())


br = load(PC + 'step_after/upper_bridge_native.step', TA['upper_bridge']['world'])
RING = math.pi * (1.5 ** 2 - 1.25 ** 2)
for sg in (-1, 1):
    side = 'L' if sg < 0 else 'R'
    for y in (-33.0, -25.1):
        # pad zone t 3.8..9.8 = |x| 34.0..28.0 ; shank r1.5 minus a centred r1.25 core = the thread ring
        x0 = sg * 34.0
        ring = cq.Solid.makeCylinder(1.5, 6.0, cq.Vector(x0, y, 44.5), cq.Vector(-sg, 0, 0)).cut(
            cq.Solid.makeCylinder(1.25, 6.0, cq.Vector(x0, y, 44.5), cq.Vector(-sg, 0, 0)))
        v = br.intersect(ring).Volume()
        print('%s y %.1f: thread ring r1.25..1.5 over the 6.0 mm pad (|x| 34.0..28.0) in material %.3f of %.3f mm3 = %.0f %%' % (
            side, y, v, RING * 6.0, 100 * v / (RING * 6.0)))
    # re-drill on the screw axis: d2.5 at (y -25.1, z 44.5), |x| 34.1 -> 27.5 ; then the core check as pc_check.py
    drill = cq.Solid.makeCylinder(1.25, 6.6, cq.Vector(sg * 34.1, -25.1, 44.5), cq.Vector(-sg, 0, 0))
    br2 = br.cut(drill)
    core = cq.Solid.makeCylinder(1.2, 9.8, cq.Vector(sg * (37.8 - 0.1), -25.1, 44.5), cq.Vector(-sg, 0, 0))
    ring = cq.Solid.makeCylinder(1.5, 10.0, cq.Vector(sg * 37.8, -25.1, 44.5), cq.Vector(-sg, 0, 0))
    vk = br2.intersect(ring).Volume()
    print('%s after a d2.5 re-drill on (y -25.1, z 44.5) |x| 34.1 -> 27.5: removed %.3f mm3; core r1.2 x bridge %.4f mm3; '
          'shank x bridge %.2f mm3 = %.1f mm by the pc_check formula' % (side, br.Volume() - br2.Volume(), br2.intersect(core).Volume(), vk, vk / RING))
tr = load(PC + 'step_after/tray_native.step', TA['tray']['world'])
for sg in (-1, 1):
    x0, x1 = sorted((sg * 28.0, sg * 34.0))
    strip = cq.Solid.makeBox(x1 - x0, 1.0, 7.0, cq.Vector(x0, -24.0, 41.0))
    print('tray material in the strip |x| 28..34, y -24..-23, z 41..48 (%s): %.4f mm3' % ('L' if sg < 0 else 'R', tr.intersect(strip).Volume()))
print('done')
