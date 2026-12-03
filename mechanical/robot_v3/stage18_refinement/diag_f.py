"""Stage 18f follow-up: locate the overlaps s18_check_f.py reported (deck screw heads, line sensor screw vs PCB hole and frame,
the line sensor PCB vs frame) and resolve the failed booleans (nan) by exact distance.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I diag_f.py
"""
import math
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
src = open(S + 's18_check_f.py', encoding='utf-8').read().split("OTHER = dict(parts)")[0]
exec(compile(src, 'check_f_head', 'exec'))     # parts, fr/br/dk, HWC, FAST, place, inter, dist, box


def bbs(s):
    b = s.BoundingBox()
    return 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def where(a, b, label):
    try:
        r = a.intersect(box(b.BoundingBox(), 1.0)).intersect(b)
        print('  %-44s %.3f mm3 at %s' % (label, r.Volume(), bbs(r) if r.Volume() > 1e-6 else '-'), flush=True)
        return r
    except Exception as ex:
        print('  %-44s boolean failed (%s); distance %.4f' % (label, ex, dist(a, b)), flush=True)


F = {f[0]: f for f in FAST}


def parts_of(lab):
    _, n, o, d, tgt, rM, rp = F[lab]
    s, head, shank, L = HWC[n]
    return place(head, o, d), place(shank, o, d)


print('--- deck screw heads vs frame', flush=True)
for lab in ('M3x10 deck R y-47.6', 'M3x10 deck R y-69.1', 'M3x10 deck L y-47.6'):
    H, K = parts_of(lab)
    where(fr, H, lab + ' head')
    print('     head bbox', bbs(H), flush=True)

print('--- line sensor screw vs the sensor PCB and the frame', flush=True)
ls = parts['line sensor (+4.29)']
H, K = parts_of('M3x10 line sensor R')
for i, so in enumerate(ls.Solids()):
    if dist(so, K) < 1e-3:
        r = where(so, K, 'shank x line sensor solid %d (bbox %s)' % (i, bbs(so)))
        # holes of that solid near the screw axis
        for f in so.Faces():
            if f.geomType() == 'CYLINDER':
                c = f.Center()
                bb = f.BoundingBox()
                if abs(bb.xmin + bb.xmax - 2 * 25.5) < 6 and abs(bb.ymin + bb.ymax - 2 * 40.1) < 6:
                    print('     cyl face centre x %.3f y %.3f, dia x %.3f y %.3f, z %.2f..%.2f' % (
                        (bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, bb.xlen, bb.ylen, bb.zmin, bb.zmax), flush=True)
where(fr, H, 'line sensor screw R head x frame')
print('     head bbox', bbs(H), flush=True)

print('--- line sensor PCB vs frame (18d overlap 3.46 mm3)', flush=True)
for i, so in enumerate(ls.Solids()):
    v = inter(fr, so)
    if v != v or v > 0.001:
        where(fr, so, 'line sensor solid %d (bbox %s)' % (i, bbs(so)))

print('--- booleans that failed in the check: exact distance instead (> 0 = no contact)', flush=True)
for lab, other in (('M3x25 motor R z23.6', 'frame18'), ('M3x25 motor R z41.4', 'frame18'), ('M3x25 motor R z41.4', 'PCB (-8)'),
                   ('M3x10 bridge R z44.5', 'motor R'), ('M3x10 bridge R z38.5', 'motor R'), ('M3x10 deck R y-47.6', 'motor R')):
    H, K = parts_of(lab)
    P = {'frame18': fr, 'PCB (-8)': parts['PCB (-8)'], 'motor R': parts['motor R']}[other]
    print('  %-24s head-%s %.3f  shank-%s %.3f' % (lab, other, dist(P, H), other, dist(P, K)), flush=True)
print('--- motor screws vs motor model (gearbox face / hole)', flush=True)
H, K = parts_of('M3x25 motor R z23.6')
where(parts['motor R'], H, 'M3x25 motor R z23.6 head x motor')
where(parts['motor R'], K, 'M3x25 motor R z23.6 shank x motor')
print('done', flush=True)
