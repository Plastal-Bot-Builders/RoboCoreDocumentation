"""Stage 16 offline checks of the new frame (frame16_rel.step, robot coordinates): wheel hardware placed in the wells,
overlaps with the frame and the neighbouring parts exported from the V-wheel version, base flatness, sections.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -I s16_check.py
"""
import json
import sys
import cadquery as cq

sys.path.insert(0, '.')
from s16_load import S, load, tr, classifier

R15 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage15_vwheels/'
CFG = json.load(open('s16_frame.json'))


def placed(shape, origin, zdir_sign):
    """Hardware is built along +Z (s15_make_parts); map +Z to +x (zdir_sign 1) or -x, origin in robot mm.
    The rotation also turns the nut's local X corners to +-z, matching the pocket (corners up/down)."""
    return shape.rotate((0, 0, 0), (0, 1, 0), 90 * zdir_sign).translate(origin)


def hardware():
    g = {}
    src = open(R15 + 's15_make_parts.py').read().split("export('front_bracket_R'")[0]
    src = src.replace("OUT = sys.argv[1]", "OUT = '/tmp'")
    exec(compile(src, 's15_defs', 'exec'), g)
    wheel = g['vwheel']().toCompound()
    screw = g['m5_button'](20.0).val()
    nut = g['m5_nut']().val()
    out = []
    for key in ('FRONT', 'REAR'):
        c = CFG[key]
        for sx, side in ((1, 'R'), (-1, 'L')):
            ya, za = c['ya'], c['za']
            wx = c['wheel'][0] if sx > 0 else -c['wheel'][0]
            hx = c['wall'][1] if sx > 0 else -c['wall'][1]
            nx = c['rib'][0] + 1.1 if sx > 0 else -(c['rib'][0] + 1.1)
            out.append(('wheel %s %s' % (key, side), placed(wheel, (wx, ya, za), sx)))
            out.append(('screw %s %s' % (key, side), placed(screw, (hx, ya, za), sx)))
            out.append(('nut %s %s' % (key, side), placed(nut, (nx, ya, za), sx)))
    return out


def ov(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:
        return -1.0


def main(frame=None):
    """frame: an in-memory solid (a CadQuery STEP re-import of these frames misbehaves in booleans)."""
    if frame is None:
        frame = cq.importers.importStep(S + 'frame16_rel.step').val()
    print('frame solids %d, bbox z min %.3f' % (len(frame.Solids()), frame.BoundingBox().zmin))
    bottom = [f for f in frame.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z - 10.5) < 1e-3 and f.normalAt().z < -0.99]
    print('faces on the bed plane z 10.5: %d, area %.0f mm2' % (len(bottom), sum(f.Area() for f in bottom)))
    lower = [f for f in frame.Faces() if f.BoundingBox().zmin < 10.5 - 1e-3]
    print('faces reaching below the bed: %d' % len(lower))
    hw = hardware()
    others = {'motor R': load('motor_R', tr('motor_R'))}
    others['motor L (mirror)'] = others['motor R'].mirror('YZ')
    for k in ('sonar', 'linesensor', 'stage11'):
        others[k] = load(k, tr(k))
    # only the four corners changed: compare clipped pieces (the full frame has ~5,800 faces)
    zones = {}
    for sx, sd in ((1, 'R'), (-1, 'L')):
        zones['front ' + sd] = cq.Solid.makeBox(32, 40, 34, cq.Vector(30 if sx > 0 else -62, 52, 0))
        zones['rear ' + sd] = cq.Solid.makeBox(32, 36, 34, cq.Vector(36 if sx > 0 else -68, -92, 0))
    fz = {k: frame.intersect(z) for k, z in zones.items()}
    oz = {(k, n): o.intersect(z) for k, z in zones.items() for n, o in others.items()}
    print('--- hardware vs frame (collars/nut faces should only touch) and vs neighbours')
    for name, s in hw:
        bb = s.BoundingBox()
        zk = ('front ' if 'FRONT' in name else 'rear ') + name[-1]
        line = '%-14s x %6.2f..%6.2f y %6.2f..%6.2f z %5.2f..%5.2f | frame overlap %.3f mm3, gap %.2f' % (
            name, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, ov(s, fz[zk]), s.distance(fz[zk]))
        hits = ['%s %.2f' % (n, v) for (k, n), o in oz.items() if k == zk for v in [ov(s, o)] if v > 1e-3]
        print(line + (' | ' + '; '.join(hits) if hits else ''), flush=True)
    print('--- frame corners vs neighbours (overlap mm3 / min gap mm)')
    for (k, n), o in oz.items():
        if o.Volume() < 1e-6:
            continue
        print('%-8s %-18s overlap %.3f gap %.2f' % (k, n, ov(fz[k], o), fz[k].distance(o)), flush=True)
    ins = classifier(frame)
    xs = [-64 + i for i in range(129)]
    print('--- underside z 10.7 (letters and wells show as dots), x -64..64')
    for y in [-52 - i for i in range(38)]:
        print('  y %5.1f ' % y + ''.join('#' if ins(x, y, 10.7) else '.' for x in xs))
    for key, y in (('FRONT', CFG['FRONT']['ya']), ('REAR', CFG['REAR']['ya'])):
        print('--- section at the %s axle y %.1f (x 28..66, z 6..30)' % (key, y))
        for z in [30 - i * 0.5 for i in range(49)]:
            print('  z %5.1f ' % z + ''.join('#' if ins(28 + i * 0.5, y, z) else '.' for i in range(77)))


if __name__ == '__main__':
    main()
