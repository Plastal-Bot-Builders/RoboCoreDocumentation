"""Pack-cutting stage additions to the RoboCore hardware library, same conventions as gen_hardware.py: axis along +Z,
seating face at z = 0 (heads z 0..k, shank z 0..-L). These are the screws that come in every MG90S bag (2 tab
self-tappers + 1 horn screw, no spares), so the robot needs no bought M2 screws at the servos.
Usage: uv run --no-project --python 3.12 --with cadquery python gen_hardware_pack_cut.py <out_dir>"""
import sys, os
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)


def pan_head(d, L, dk, k, slot_w, slot_d, tip_ch=0.2):
    """JIS B1111 pan head (cross recess shown as a slot cross), machine thread."""
    head = cq.Workplane('XY').circle(dk / 2).extrude(k).faces('>Z').edges().fillet(min(0.5, k * 0.35))
    for ang in (0, 90):
        cut = cq.Workplane('XY').workplane(offset=k - slot_d).rect(dk * 0.6, slot_w).extrude(slot_d + 0.1).rotate((0, 0, 0), (0, 0, 1), ang)
        head = head.cut(cut)
    shank = cq.Workplane('XY').circle(d / 2).extrude(-L).faces('<Z').chamfer(tip_ch)
    return head.union(shank)


def pan_washer_selftap(d, L, dk, k, washer_d, washer_t, slot_w, slot_d, point=1.0):
    """Pan washer head (PWA) self-tapping screw: washer flange + pan, pointed tip."""
    washer = cq.Workplane('XY').circle(washer_d / 2).extrude(washer_t)
    pan = cq.Workplane('XY').workplane(offset=washer_t).circle(dk / 2).extrude(k - washer_t).faces('>Z').edges().fillet(0.35)
    head = washer.union(pan)
    for ang in (0, 90):
        cut = cq.Workplane('XY').workplane(offset=k - slot_d).rect(dk * 0.6, slot_w).extrude(slot_d + 0.1).rotate((0, 0, 0), (0, 0, 1), ang)
        head = head.cut(cut)
    body = cq.Workplane('XY').circle(d / 2).extrude(-(L - point))
    tip = cq.Workplane('XY').workplane(offset=-(L - point)).circle(d / 2).workplane(offset=-point).circle(0.35).loft()
    return head.union(body).union(tip)


parts = {
    'Screw_MG90S_kit_horn_PM2.5x4_pan': pan_head(2.5, 4.0, 4.5, 1.8, 0.6, 0.9),
    'Screw_MG90S_kit_tab_PWA2.0x8_selftap': pan_washer_selftap(2.0, 8.0, 3.8, 1.4, 4.5, 0.35, 0.5, 0.7),
}
for name, shape in parts.items():
    path = os.path.join(OUT, name + '.step')
    cq.exporters.export(shape, path, 'STEP')
    bb = shape.val().BoundingBox()
    print('%-40s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  vol %.1f mm3' % (name, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, shape.val().Volume()))
