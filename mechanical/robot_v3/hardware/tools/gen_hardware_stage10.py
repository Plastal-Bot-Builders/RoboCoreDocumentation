"""Stage 10 (lift + gripper) additions to the RoboCore hardware library, same conventions as gen_hardware.py:
axis along +Z, seating / entry face at z = 0 (screw heads z 0..k, shank z 0..-L; nuts z 0..h).
Usage: uv run --no-project --python 3.12 --with cadquery python gen_hardware_stage10.py <out_dir>"""
import sys, os, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)


def button_head_iso7380(d, L, dk, k, s_hex, t_hex, tip_ch=0.3):
    r = dk / 2; rim = 0.35; h = k - rim
    R = (r * r + h * h) / (2 * h)
    xm = 0.55 * r; zm = rim + (math.sqrt(R * R - xm * xm) - (R - h))
    prof = (cq.Workplane('XZ').moveTo(0, 0).lineTo(r, 0).lineTo(r, rim).threePointArc((xm, zm), (0, k)).close())
    head = prof.revolve(360, (0, 0, 0), (0, 1, 0))
    hexs = cq.Workplane('XY').workplane(offset=k - t_hex).polygon(6, s_hex / math.cos(math.radians(30))).extrude(t_hex + 0.1)
    head = head.cut(hexs)
    shank = cq.Workplane('XY').circle(d / 2).extrude(-L).faces('<Z').chamfer(tip_ch)
    return head.union(shank)


def socket_head_iso4762(d, L, dk, k, s_hex, t_hex, tip_ch=0.3):
    head = cq.Workplane('XY').circle(dk / 2).extrude(k).faces('>Z').edges().chamfer(0.3)
    hexs = cq.Workplane('XY').workplane(offset=k - t_hex).polygon(6, s_hex / math.cos(math.radians(30))).extrude(t_hex + 0.1)
    head = head.cut(hexs)
    shank = cq.Workplane('XY').circle(d / 2).extrude(-L).faces('<Z').chamfer(tip_ch)
    return head.union(shank)


def nyloc_iso10511(s_af, m_hex, h, collar_d, hole):
    hexb = cq.Workplane('XY').polygon(6, s_af / math.cos(math.radians(30))).extrude(m_hex).edges('|Z').chamfer(0.25)
    hexb = hexb.intersect(cq.Workplane('XY').circle(s_af / 2 * 1.08).extrude(m_hex).faces('<Z').chamfer(0.35))
    collar = cq.Workplane('XY').workplane(offset=m_hex).circle(collar_d / 2).extrude(h - m_hex).faces('>Z').edges().fillet(0.3)
    body = hexb.union(collar)
    return body.cut(cq.Workplane('XY').workplane(offset=-0.1).circle(hole / 2).extrude(h + 0.2))



def washer_din9021(d1, d2, t):
    return cq.Workplane('XY').circle(d2 / 2).circle(d1 / 2).extrude(t).edges('%CIRCLE').chamfer(0.1)


parts = {
    'Screw_ISO7380_M3x14_button': button_head_iso7380(3.0, 14.0, 5.7, 1.65, 2.0, 1.04),
    'Screw_ISO7380_M3x18_button': button_head_iso7380(3.0, 18.0, 5.7, 1.65, 2.0, 1.04),
    'Screw_ISO7380_M3x40_button': button_head_iso7380(3.0, 40.0, 5.7, 1.65, 2.0, 1.04),
    'Nut_ISO10511_M3_nyloc': nyloc_iso10511(5.5, 3.0, 4.0, 5.0, 2.5),
    'Washer_DIN9021_M2': washer_din9021(2.2, 6.0, 0.8),
}
for name, shape in parts.items():
    path = os.path.join(OUT, name + '.step')
    cq.exporters.export(shape, path, 'STEP')
    bb = shape.val().BoundingBox()
    print('%-32s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  vol %.1f mm3' % (name, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, shape.val().Volume()))
