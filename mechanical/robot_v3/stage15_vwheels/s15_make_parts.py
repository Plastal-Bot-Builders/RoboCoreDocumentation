"""Stage 15 (Fred, 2026-11-01): V-wheel version of the lift robot - 4 POM V-slot wheels (3D-printer type, OD 24,
2 x 625ZZ, M5 axle) at the corners instead of the 2 ball casters. Frame and all other parts are shared.

Printed parts are built in the robot's native coordinates (x = XC + xr, y, z in mm; XC = -225.6) so they import at
identity into the version component. Hardware is built in its own frame (axis +Z; screws: head z 0..k, shank -Z;
nut/washer/wheel z 0..t).
Front brackets L/R: base in the old caster-bridge channel (x 38..49, y 63..83, z 14.5..20.5) with the same 2 M3
insert pockets (44, 67/79); riser; arm over the side wall (z 25..29) and over the wheel; outer plate x 67.5..73.5 with
an M5 boss (y 73, z 12.0 = wheel touching) and a captive M5 nut pocket in the outer face; 1 mm collar for the inner race.
Rear beam: one part across the back on the old saddle's 2 M3 holes (17, -78.5), risers, beam z 25.5..29.5 over the rim,
outer plates x 73.5..79.5 with bosses at (y -80, z 12.5 = 0.5 mm backstop), captive nut pockets, collars.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -I s15_make_parts.py <out_dir>
"""
import math
import os
import sys
import cadquery as cq

OUT = sys.argv[1]
XC = -225.6


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((XC + x0, y0, z0))


def xcyl(x0, x1, y, z, r):
    return cq.Workplane('YZ').workplane(offset=XC + x0).center(y, z).circle(r).extrude(x1 - x0)


def xhex(x0, x1, y, z, s):
    r = s / math.sqrt(3.0)
    return cq.Workplane('YZ').workplane(offset=XC + x0).center(y, z).polygon(6, 2 * r).extrude(x1 - x0)


def zcyl(xr, y, z0, z1, r):
    return cq.Workplane('XY').workplane(offset=z0).center(XC + xr, y).circle(r).extrude(z1 - z0)


def front_bracket(sg):
    """sg = +1 right, -1 left (built right, then mirrored)."""
    p = box(38, 49, 63, 83, 14.5, 20.5)                       # base in the channel (like the old bridge end)
    p = p.union(box(44, 49, 65, 81, 20.5, 29.0))             # riser inside the side wall
    p = p.union(box(44, 73.5, 65, 81, 25.0, 29.0))           # arm over the wall and the wheel
    p = p.union(box(67.5, 73.5, 65, 81, 12.0, 29.0))         # outer plate
    p = p.union(xcyl(67.5, 73.5, 73, 12.0, 6.0))             # axle boss
    p = p.union(xcyl(66.5, 67.5, 73, 12.0, 3.75))            # collar on the bearing inner race
    p = p.cut(xcyl(66.0, 74.0, 73, 12.0, 2.65))              # M5 clearance d5.3
    p = p.cut(xhex(68.7, 74.0, 73, 12.0, 8.1))               # captive M5 nut pocket (outer face)
    for y in (67, 79):
        p = p.cut(zcyl(44, y, 14.4, 19.6, 2.0))              # M3 heat-set insert pockets d4.0 x 5.1
    p = p.edges('|Z').fillet(0.8) if False else p
    if sg < 0:
        p = p.mirror('YZ', basePointVector=(XC, 0, 0))
    return p


def rear_beam():
    p = None
    for sg in (1, -1):
        q = box(13.5, 24, -80, -70, 14.5, 19.5)               # base on the floor beside the old saddle notch
        q = q.union(box(13.5, 24, -80, -72, 19.5, 29.5))     # riser
        q = q.union(box(73.5, 79.5, -88, -72, 12.5, 29.5))   # outer plate
        q = q.union(xcyl(73.5, 79.5, -80, 12.5, 6.0))        # axle boss
        q = q.union(xcyl(72.5, 73.5, -80, 12.5, 3.75))       # collar
        q = q.cut(xcyl(72.0, 80.0, -80, 12.5, 2.65))         # M5 clearance
        q = q.cut(xhex(74.7, 80.0, -80, 12.5, 8.1))          # captive nut pocket
        q = q.cut(zcyl(17, -78.5, 14.4, 21.0, 1.25))         # M3 thread-forming pilot d2.5 (old saddle screw, from below)
        if sg < 0:
            q = q.mirror('YZ', basePointVector=(XC, 0, 0))
        p = q if p is None else p.union(q)
    p = p.union(box(-79.5, 79.5, -88, -72, 25.5, 29.5))      # beam across the back, over the rim
    return p


def bearing(ID, OD, W):
    ri_o = ID / 2 + (OD - ID) / 4 * 0.6
    ro_i = OD / 2 - (OD - ID) / 4 * 0.6
    inner = cq.Workplane('XY').circle(ri_o).circle(ID / 2).extrude(W)
    outer = cq.Workplane('XY').circle(OD / 2).circle(ro_i).extrude(W)
    b = inner.union(outer)
    for z0 in (0.2, W - 0.4):
        b = b.union(cq.Workplane('XY').workplane(offset=z0).circle(ro_i + 0.02).circle(ri_o - 0.02).extrude(0.2))
    return b


def vwheel():
    """POM V-slot wheel OD 24 x 10.23 with two 625ZZ and the 0.23 spacer; faces at z 0 and 10.23."""
    W = 10.23
    prof = [(8.0, 0.0), (10.0, 0.0), (12.0, 4.4), (12.0, W - 4.4), (10.0, W), (8.0, W)]
    body = cq.Workplane('XZ').polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    lip = cq.Workplane('XY').workplane(offset=5.0).circle(8.0).circle(7.0).extrude(0.23)
    body = body.union(lip)
    b1 = bearing(5.0, 16.0, 5.0)
    b2 = bearing(5.0, 16.0, 5.0).translate((0, 0, 5.23))
    sp = cq.Workplane('XY').workplane(offset=5.0).circle(4.0).circle(2.5).extrude(0.23)
    return cq.Assembly().add(body, name='POM V-wheel').add(b1, name='625ZZ a').add(b2, name='625ZZ b').add(sp, name='spacer 0.23')


def m5_button(L):
    dk, k, s = 9.5, 2.75, 3.0
    head = cq.Workplane('XY').circle(dk / 2).extrude(k).faces('>Z').edges().fillet(1.2)
    head = head.cut(cq.Workplane('XY').workplane(offset=k - 1.9).polygon(6, s / math.cos(math.pi / 6)).extrude(2.0))
    shank = cq.Workplane('XY').circle(2.5).extrude(-L).faces('<Z').chamfer(0.4)
    return head.union(shank)


def m5_washer():
    return cq.Workplane('XY').circle(5.0).circle(2.65).extrude(1.0)


def m5_nut():
    s, m = 8.0, 4.7
    return cq.Workplane('XY').polygon(6, s / math.cos(math.pi / 6)).extrude(m).faces('>Z or <Z').chamfer(0.3).cut(cq.Workplane('XY').circle(2.5).extrude(m))


def export(name, shape):
    path = os.path.join(OUT, name + '.step')
    if isinstance(shape, cq.Assembly):
        shape.save(path, 'STEP')
        print('%-28s assembly saved' % name)
        return
    cq.exporters.export(shape, path, 'STEP')
    bb = shape.val().BoundingBox()
    print('%-28s x %.2f..%.2f (xr %.2f..%.2f) y %.2f..%.2f z %.2f..%.2f vol %.1f mm3' % (
        name, bb.xmin, bb.xmax, bb.xmin - XC, bb.xmax - XC, bb.ymin, bb.ymax, bb.zmin, bb.zmax, shape.val().Volume()))


export('front_bracket_R', front_bracket(1))
export('front_bracket_L', front_bracket(-1))
export('rear_beam', rear_beam())
export('vwheel_24_625zz', vwheel())
export('screw_ISO7380_M5x20', m5_button(20.0))
export('washer_DIN125_M5', m5_washer())
export('nut_ISO4032_M5', m5_nut())
