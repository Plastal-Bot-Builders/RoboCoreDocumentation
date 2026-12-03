"""Stage 18f follow-up 2: hole centres in the bought boards (controller PCB at -8, line sensor at +4.29) next to the screw
axes, so screws, pilots and bosses can be centred on the real holes; plus the pilot centres in the exported frame/bridge.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I diag_f2.py
"""
import cadquery as cq

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
src = open(S + 's18_check_f.py', encoding='utf-8').read().split("OTHER = dict(parts)")[0]
exec(compile(src, 'check_f_head', 'exec'))


def holes(shape, x, y, rmin, rmax, label, zlim=None):
    found = {}
    for f in shape.Faces():
        if f.geomType() != 'CYLINDER':
            continue
        bb = f.BoundingBox()
        if zlim and not (zlim[0] - 0.5 <= bb.zmin and bb.zmax <= zlim[1] + 0.5):
            continue
        ad = f._geomAdaptor()
        cyl = ad.Cylinder()
        ax = cyl.Axis()
        d = ax.Direction()
        if abs(abs(d.Z()) - 1.0) > 1e-3:
            continue
        r = cyl.Radius()
        loc = ax.Location()
        if not (rmin <= r <= rmax) or abs(loc.X() - x) > 1.5 or abs(loc.Y() - y) > 1.5:
            continue
        key = (round(loc.X(), 3), round(loc.Y(), 3), round(r, 3))
        found[key] = (round(bb.zmin, 2), round(bb.zmax, 2))
    for (cx, cy, r), z in sorted(found.items()):
        print('  %-30s hole centre x %.3f y %.3f dia %.3f z %.2f..%.2f (screw axis at %.2f %.2f: offset %.3f)' % (
            label, cx, cy, 2 * r, z[0], z[1], x, y, ((cx - x) ** 2 + (cy - y) ** 2) ** 0.5), flush=True)
    if not found:
        print('  %-30s no vertical hole of r %.2f..%.2f within 1.5 mm of (%.2f, %.2f)' % (label, rmin, rmax, x, y), flush=True)


pcb = parts['PCB (-8)']
for x, y, lab in ((30.6, 26.2, 'PCB front R'), (-30.5, 26.6, 'PCB front L'), (30.9, -26.9, 'PCB rear R'), (-30.9, -26.8, 'PCB rear L')):
    holes(pcb, x, y, 0.7, 1.8, lab, zlim=(43.5, 46.5))
    holes(fr if 'front' in lab else br, x, y, 0.6, 1.0, lab + ' pilot (frame/bridge)')
ls = parts['line sensor (+4.29)']
for x, lab in ((25.5, 'line sensor R'), (-25.5, 'line sensor L')):
    holes(ls, x, 40.1, 1.0, 2.0, lab)
    holes(fr, x, 40.1, 1.0, 1.4, lab + ' pilot (frame)')
b = ls.BoundingBox()
print('line sensor solids %d bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (len(ls.Solids()), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)
big = max(ls.Solids(), key=lambda s: s.Volume())
bb = big.BoundingBox()
print('line sensor board (largest solid) z %.2f..%.2f, x %.2f..%.2f y %.2f..%.2f' % (bb.zmin, bb.zmax, bb.xmin, bb.xmax, bb.ymin, bb.ymax), flush=True)
print('done', flush=True)
