"""Stage 16 (Fred, 2026-11-02): V-wheel version with the four V-wheels INSIDE the frame, like the reference robot
(wheels framed by the chassis, no separate brackets or rear beam).

Works on the V-wheel version's own copy of the tray-copy frame (exported from Fusion, robot coordinates in mm:
xr = world x + 451.2). Each corner gets a fender: the wheel runs in a well cut through the floor, between an inner rib
(holds a captive M5 nut, slot from below) and the outer wall, with an arched hood over it. The M5x20 button screw goes
in from outside, head on the outer wall. The base stays one flat face at z 10.5 (nothing printed hangs below it).
  Front: axle y 71.5, z 12.0 (wheel touching). The front outer walls move out to x +-55.5 (frame was +-52).
  Rear:  axle y -75.5, z 12.5 (0.5 mm backstop). Wheel behind the motors (1.3 mm from the motor end boss); the chamfered corners become square pods
         reaching y -90.8 (frame was -84; the Stage 15 beam reached -92). Hoods stop at y -65 to clear the motor ends (-63.9).
Underside branding D would be cut by the rear wells (Fred chose to move it): its deboss is filled and re-cut in two rows
(same size: lockup 10.5 mm, text 4.6 mm), centred. The unused rear-caster notch and the two rear-beam screw holes are
filled.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -I s16_frame.py
"""
import json
import math
import sys
import cadquery as cq

sys.path.insert(0, '.')
from s16_load import S, load, tr

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage16_wheel_wells/'
B14 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage14_branding/'
XC = -225.6
BASE = 10.5
W = 10.23                                        # V-wheel width
R_IN, R_OUT = 13.0, 15.5                         # hood inner / outer radius about the axle

# per corner (right side; left is mirrored): rib x, wheel x, wall x, axle y/z, y clip of the fender block
FRONT = dict(rib=(34.0, 40.8), wheel=(41.8, 41.8 + W), wall=(53.03, 55.53), ya=71.5, za=12.0, yclip=(None, 86.0))
REAR = dict(rib=(40.47, 47.27), wheel=(48.27, 48.27 + W), wall=(59.5, 62.05), ya=-75.5, za=12.5, yclip=(-90.8, -65.0))
NUT_AF, NUT_T = 8.1, 4.9                         # pocket for an ISO 4032 M5 (8.0 AF x 4.7)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()


def xprism(x0, x1, pts):
    """Extrude a closed (y, z) polygon along x from x0 to x1."""
    return cq.Workplane('YZ').workplane(offset=x0).polyline(pts).close().extrude(x1 - x0).val()


def xcyl(x0, x1, y, z, r):
    return cq.Workplane('YZ').workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0).val()


def arch(x0, x1, ya, za, r, zlo=0.0):
    """Circle r about the axle plus the band below it down to zlo, extruded along x."""
    return xcyl(x0, x1, ya, za, r).fuse(box(x0, x1, ya - r, ya + r, zlo, za))


def mirror_x(s):
    return s.mirror('YZ')


def corner(c):
    """Right-hand corner c -> (fender block to add, cuts, collars, axle hole)."""
    rx0, rx1 = c['rib']; wx0, wx1 = c['wheel']; ox0, ox1 = c['wall']; ya, za = c['ya'], c['za']
    y0, y1 = c['yclip']
    clip = box(rx0 - 1, ox1 + 1, ya - 40 if y0 is None else y0, ya + 40 if y1 is None else y1, BASE, 60)
    block = arch(rx0, ox1, ya, za, R_OUT, BASE).intersect(clip)
    # 1 mm collars press the bearings' inner races; the part below the base is trimmed off
    coll = xcyl(rx1, wx0, ya, za, 3.75).fuse(xcyl(wx1, ox0, ya, za, 3.75)).intersect(box(rx1 - 1, ox0 + 1, ya - 9, ya + 9, BASE, 40))
    well = arch(rx1, ox0, ya, za, R_IN, 0.0)
    # captive nut pocket in the rib: hex with flats facing +-y (corners up/down) + slot from below
    px0 = rx0 + 1.0; px1 = px0 + NUT_T
    rr = NUT_AF / math.sqrt(3.0)
    hexpts = [(ya, za + rr), (ya - NUT_AF / 2, za + rr / 2), (ya - NUT_AF / 2, za - rr / 2), (ya, za - rr),
              (ya + NUT_AF / 2, za - rr / 2), (ya + NUT_AF / 2, za + rr / 2)]
    pocket = xprism(px0, px1, hexpts).fuse(box(px0, px1, ya - NUT_AF / 2, ya + NUT_AF / 2, 0.0, za))
    hole = xcyl(px1 - 0.2, ox1 + 0.5, ya, za, 2.65)
    return block, well.fuse(pocket).fuse(hole), coll, hole


def d_tool():
    """Branding D re-laid out in two rows; tool frame X = reading direction, Y = up, Z = outward (as in Stage 14)."""
    src = open(B14 + 's14_make_tools.py').read()
    defs = src.split("TOP = 1.0")[0].replace("OUT = sys.argv[1]", "OUT = '/tmp'")
    g = {}
    exec(compile(defs, 's14_make_tools_defs', 'exec'), g)
    lock, wl = g['mark']('lockup', 10.5, 0.0, 0.0, -0.4, 1.0)
    t1, b1 = g['text_solid']('Designed and built in Zambia', 4.6, 0.0, -8.25, -0.4, 1.0, halign='center')
    t2, b2 = g['text_solid']('Plastal-Bot Builders · 2026', 4.6, 0.0, -13.65, -0.4, 1.0, halign='center')
    tool = lock.union(t1).union(t2).val()
    print('D tool: lockup %.1f wide; lines %.1f / %.1f wide' % (wl, b1.xlen, b2.xlen))
    # tool frame -> robot: origin (0, -66.25, 10.5), X -> -x, Y -> +y, Z -> -z (rotation 180 deg about y)
    return tool.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, -66.25, BASE))


def build_frame():
    """Stage 16 frame in memory (no export), for later stages."""
    return build(export=False)


def build(export=True):
    frame = load('tray', tr('tray'))
    v0 = frame.Volume()
    # 1. fills: old D deboss, rear-caster notch (floor + rim), rear-beam screw holes
    fills = [box(-58.0, 54.0, -72.0, -61.0, BASE, BASE + 0.45),
             box(-13.05, 13.05, -84.05, -73.45, BASE, 14.55),
             box(-13.05, 13.05, -84.05, -81.5, BASE, 24.55)]
    for sx in (1, -1):
        fills.append(cq.Workplane('XY').workplane(offset=BASE).center(sx * 17.0, -78.5).circle(2.3).extrude(4.05).val())
    for f in fills:
        frame = frame.fuse(f)
    v1 = frame.Volume()
    # 2. fenders at the four corners
    for c in (FRONT, REAR):
        block, cut, coll, hole = corner(c)
        for sx in (1, -1):
            if sx > 0:
                frame = frame.fuse(block).cut(cut).fuse(coll.cut(hole))
            else:
                frame = frame.fuse(mirror_x(block)).cut(mirror_x(cut)).fuse(mirror_x(coll).cut(mirror_x(hole)))
    frame = frame.clean()
    v2 = frame.Volume()
    # 3. branding D in two rows
    frame = frame.cut(d_tool())
    v3 = frame.Volume()
    bb = frame.BoundingBox()
    print('volumes mm3: start %.0f, after fills %.0f (+%.0f), after fenders %.0f (%+.0f), after D %.0f (-%.1f)' % (
        v0, v1, v1 - v0, v2, v2 - v1, v3, v2 - v3))
    print('new frame bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, solids %d' % (
        bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, len(frame.Solids())))
    if not export:
        return frame
    cq.exporters.export(cq.Workplane().add(frame), S + 'frame16_rel.step')
    cq.exporters.export(cq.Workplane().add(frame.translate((XC, 0, 0))), OUT + 'frame16_native.step')
    json.dump({'FRONT': FRONT, 'REAR': REAR, 'volume_mm3': v3}, open(OUT + 's16_frame.json', 'w'), indent=1)
    return frame


if __name__ == '__main__':
    build()
