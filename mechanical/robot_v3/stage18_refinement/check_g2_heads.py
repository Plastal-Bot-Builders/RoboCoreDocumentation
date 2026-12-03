"""18g after cut9: deck screw heads vs the frame (distance, overlap) and deck seat vs relief floor heights.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I check_g2_heads.py"""
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
fr = cq.importers.importStep(S + 'step/frame18g_native.step').val().translate(cq.Vector(225.6, 0, 0))
print('frame18g volume %.1f mm3, solids %d' % (fr.Volume(), len(fr.Solids())), flush=True)
s = cq.importers.importStep(HW + 'Screw_ISO7380_M3x10_button.step').val()
head = s.intersect(cq.Solid.makeBox(20, 20, 3, cq.Vector(-10, -10, 0)))
for x in (31.75, -31.75):
    for y in (-47.6, -69.1):
        h = head.translate(cq.Vector(x, y, 40.2))
        zone = fr.intersect(cq.Solid.makeBox(12, 12, 10, cq.Vector(x - 6, y - 6, 36)))
        d = BRepExtrema_DistShapeShape(zone.wrapped, h.wrapped); d.Perform()
        try:
            v = zone.intersect(h).Volume()
        except Exception:
            v = float('nan')
        print('deck screw head x %+.2f y %.1f: distance to frame %.2f mm, overlap %.3f mm3' % (x, y, d.Value(), v), flush=True)
print('done', flush=True)
