"""Line sensor (Stage 18 position, +4.29): solids above the PCB top (z 16.30) and the frame material at the posts."""
import cadquery as cq
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
src = open(S + 's18_precheck.py', encoding='utf-8').read().split("# ---------------------------------------------------------------- parts in Stage 18 positions")[0]
exec(compile(src, 'pre', 'exec'))
ls = load('linesensor', tr('linesensor')).translate(cq.Vector(0, 0, 4.29))
for i, so in enumerate(ls.Solids()):
    b = so.BoundingBox()
    if b.zmax > 16.35:
        print('solid %2d x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f vol %.1f' % (i, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, so.Volume()))
fr = cq.importers.importStep(S + 'step/frame18g2_native.step').val().translate(cq.Vector(225.6, 0, 0))
for x0, x1 in ((20.0, 31.0), (-31.0, -20.0)):
    z = fr.intersect(cq.Solid.makeBox(x1 - x0, 32, 4.0, cq.Vector(x0, 26.0, 14.4)))
    for so in z.Solids():
        b = so.BoundingBox()
        print('frame piece x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f vol %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, so.Volume()))
