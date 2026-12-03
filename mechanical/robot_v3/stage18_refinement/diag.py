import sys
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
src = open(S + 's18_precheck.py', encoding='utf-8').read().split("# ---------------------------------------------------------------- join tools must not touch parts")[0]
exec(compile(src, 'precheck_head', 'exec'))
import cadquery as cq
fr = cq.importers.importStep(S + 'step/frame18_native.step').val().translate(cq.Vector(225.6, 0, 0))
br = cq.importers.importStep(S + 'step/bridge18_native.step').val().translate(cq.Vector(225.6, 0, 0))
ls = load('linesensor', tr('linesensor')).translate(cq.Vector(0, 0, 4.29))
for i, so in enumerate(ls.Solids()):
    b = so.BoundingBox()
    clipb = cq.Solid.makeBox(b.xlen + 2, b.ylen + 2, b.zlen + 2, cq.Vector(b.xmin - 1, b.ymin - 1, b.zmin - 1))
    r = None
    try:
        r = fr.intersect(clipb).intersect(so)
        v = r.Volume()
    except Exception as ex:
        v = -1
    if v == -1:
        print('line sensor solid %d bbox %s: boolean failed' % (i, [round(t, 2) for t in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]))
        continue
    if abs(v) > 0.001:
        rb = r.BoundingBox()
        print('line sensor solid %d (bbox %s) overlaps frame %.3f at x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (i, [round(t, 2) for t in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], v, rb.xmin, rb.xmax, rb.ymin, rb.ymax, rb.zmin, rb.zmax))
s11 = load('stage11', tr('stage11')).Solids()
for i in (5, 10, 11, 12):
    so = s11[i].translate(cq.Vector(0, 0, -8.0))
    b = so.BoundingBox()
    for nm, P in (('frame', fr), ('bridge', br)):
        clipb = cq.Solid.makeBox(b.xlen + 2, b.ylen + 2, b.zlen + 2, cq.Vector(b.xmin - 1, b.ymin - 1, b.zmin - 1))
        try:
            v = P.intersect(clipb).intersect(so).Volume()
        except Exception:
            v = -1
        print('PCB screw solid %d bbox %s vs %s overlap %.3f' % (i, [round(t, 2) for t in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], nm, v))
print('done')
