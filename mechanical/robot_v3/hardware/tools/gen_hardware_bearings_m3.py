"""Small-bore bearings for the lift/gripper pivots (2026-11-01), same conventions as gen_hardware.py:
axis along +Z, bearing faces at z = 0 and z = W.
Usage: uv run --no-project --python 3.12 --with cadquery python gen_hardware_bearings_m3.py <out_dir>"""
import sys, os
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)


def bearing_mr(ID, OD, W, shield=True):
    ri_o = ID / 2 + (OD - ID) / 4 * 0.6                  # inner ring outer radius
    ro_i = OD / 2 - (OD - ID) / 4 * 0.6                  # outer ring inner radius
    inner = cq.Workplane('XY').circle(ri_o).circle(ID / 2).extrude(W).edges('%CIRCLE').chamfer(0.1)
    outer = cq.Workplane('XY').circle(OD / 2).circle(ro_i).extrude(W).edges('%CIRCLE').chamfer(0.1)
    b = inner.union(outer)
    if shield:
        t = 0.2; inset = 0.2
        for z0 in (inset, W - inset - t):
            b = b.union(cq.Workplane('XY').workplane(offset=z0).circle(ro_i + 0.02).circle(ri_o - 0.02).extrude(t))
    return b


parts = {
    'Bearing_MR63ZZ_3x6x2.5': bearing_mr(3.0, 6.0, 2.5),
    'Bearing_683ZZ_3x7x3': bearing_mr(3.0, 7.0, 3.0),
}
for name, shape in parts.items():
    path = os.path.join(OUT, name + '.step')
    cq.exporters.export(shape, path, 'STEP')
    bb = shape.val().BoundingBox()
    print('%-28s x %.2f..%.2f z %.2f..%.2f  vol %.1f mm3' % (name, bb.xmin, bb.xmax, bb.zmin, bb.zmax, shape.val().Volume()))
