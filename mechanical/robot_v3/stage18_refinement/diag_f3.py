"""Stage 18f follow-up 3: where does the motor hit the frame when it slides out along +x (12-30 mm of travel)?
Per motor solid and per travel step: overlap volume and its bounding box, plus the frame's cut4 region for reference.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I diag_f3.py
"""
import cadquery as cq

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
src = open(S + 's18_check_f.py', encoding='utf-8').read().split("OTHER = dict(parts)")[0]
exec(compile(src, 'check_f_head', 'exec'))


def bbs(b):
    return 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


mot = parts['motor R']
sols = mot.Solids()
print('motor R: %d solids, bbox %s' % (len(sols), bbs(mot.BoundingBox())), flush=True)
zone = fr.intersect(cq.Solid.makeBox(60, 100, 50, cq.Vector(28, -75, 5)))       # frame near the right motor path
for dx in (8.0, 12.0, 16.0, 20.0, 25.0, 30.0):
    tot = 0.0
    for i, so in enumerate(sols):
        s = so.translate(cq.Vector(dx, 0, 0))
        v = inter(zone, s)
        if v != v or v > 0.01:
            tot += v if v == v else 0
            try:
                r = zone.intersect(box(s.BoundingBox(), 1.0)).intersect(s)
                at = bbs(r.BoundingBox())
            except Exception:
                at = 'boolean failed'
            print('  dx %4.1f solid %2d (bbox at rest %s) overlaps %.2f at %s' % (dx, i, bbs(so.BoundingBox()), v, at), flush=True)
    print('dx %4.1f total %.2f' % (dx, tot), flush=True)
print('done', flush=True)
