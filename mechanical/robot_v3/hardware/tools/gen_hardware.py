"""RoboCore hardware library: ISO / catalogue-dimension STEP models generated with CadQuery.
Each part is built with its axis along +Z and its seating / entry face at z = 0:
  screws: head z 0..k, shank z 0..-L;  inserts: body z 0..-L (entry face at 0);  bearings and dowel: z 0..width.
Units mm. Output: one STEP per part in the folder given as argv[1]."""
import sys, os, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)


def pan_head_iso7045(d, L, dk, k, recess_w, recess_l, recess_t, tip_ch=0.2):
    head = cq.Workplane('XY').circle(dk / 2).extrude(k).edges('>Z').fillet(k * 0.45)   # pan head, domed top edge
    slot = cq.Workplane('XY').workplane(offset=k - recess_t).rect(recess_l, recess_w).extrude(recess_t + 0.1)
    slot2 = cq.Workplane('XY').workplane(offset=k - recess_t).rect(recess_w, recess_l).extrude(recess_t + 0.1)
    head = head.cut(slot).cut(slot2)                                                    # cross recess (type H)
    shank = cq.Workplane('XY').circle(d / 2).extrude(-L).faces('<Z').chamfer(tip_ch)
    return head.union(shank)


def button_head_iso7380(d, L, dk, k, s_hex, t_hex, tip_ch=0.3):
    r = dk / 2; rim = 0.35; h = k - rim
    R = (r * r + h * h) / (2 * h)                       # dome radius through the rim edge and the apex
    xm = 0.55 * r; zm = rim + (math.sqrt(R * R - xm * xm) - (R - h))
    prof = (cq.Workplane('XZ').moveTo(0, 0).lineTo(r, 0).lineTo(r, rim).threePointArc((xm, zm), (0, k)).close())
    head = prof.revolve(360, (0, 0, 0), (0, 1, 0))
    hexs = cq.Workplane('XY').workplane(offset=k - t_hex).polygon(6, s_hex / math.cos(math.radians(30))).extrude(t_hex + 0.1)
    head = head.cut(hexs)
    shank = cq.Workplane('XY').circle(d / 2).extrude(-L).faces('<Z').chamfer(tip_ch)
    return head.union(shank)


def dowel_iso2338(d, L, ch=0.6):
    body = cq.Workplane('XY').circle(d / 2).extrude(L)
    body = body.faces('>Z').chamfer(ch)                  # chamfered end
    body = body.faces('<Z').fillet(ch)                   # rounded end (type A)
    return body


def bearing_mr(ID, OD, W, shield=True):
    ri_o = ID / 2 + (OD - ID) / 4 * 0.6                  # inner ring outer radius
    ro_i = OD / 2 - (OD - ID) / 4 * 0.6                  # outer ring inner radius
    inner = cq.Workplane('XY').circle(ri_o).circle(ID / 2).extrude(W).edges('%CIRCLE').chamfer(0.12)
    outer = cq.Workplane('XY').circle(OD / 2).circle(ro_i).extrude(W).edges('%CIRCLE').chamfer(0.12)
    b = inner.union(outer)
    if shield:
        t = 0.2; inset = 0.25
        for z0 in (inset, W - inset - t):
            b = b.union(cq.Workplane('XY').workplane(offset=z0).circle(ro_i + 0.02).circle(ri_o - 0.02).extrude(t))
    return b


def heat_set_insert(od, L, bore, flutes=14, flute_d=0.18, bands=2, taper=0.15):
    body = cq.Workplane('XY').circle(od / 2).extrude(-L).faces('<Z').chamfer(taper)
    band_h = L / (bands * 2 + 1)
    for bnd in range(bands):                              # knurl: axial flutes in bands with a smooth waist
        z_top = -(band_h * (2 * bnd + 0.5)); z_bot = z_top - band_h
        for i in range(flutes):
            a = math.radians(360.0 / flutes * i); cx, cy = od / 2 * math.cos(a), od / 2 * math.sin(a)
            fl = cq.Workplane('XY').workplane(offset=z_bot).center(cx, cy).rect(flute_d * 2, 0.35).extrude(band_h)
            fl = fl.rotate((cx, cy, 0), (cx, cy, 1), math.degrees(a))
            body = body.cut(fl)
    body = body.cut(cq.Workplane('XY').workplane(offset=0.1).circle(bore / 2).extrude(-(L + 0.2)))
    return body


def hex_nut_iso4032(d, s_af, m, hole):
    body = cq.Workplane('XY').polygon(6, s_af / math.cos(math.radians(30))).extrude(m)
    body = body.edges('|Z').chamfer(0.25)
    cone = cq.Workplane('XY').circle(s_af / 2 * 1.08).extrude(m)           # double chamfer look
    body = body.intersect(cq.Workplane('XY').circle(s_af / 2 * 1.08).extrude(m).faces('>Z').chamfer(0.35).faces('<Z').chamfer(0.35))
    body = body.cut(cq.Workplane('XY').workplane(offset=-0.1).circle(hole / 2).extrude(m + 0.2))
    return body


def ball(d):
    return cq.Workplane('XY').sphere(d / 2).translate((0, 0, d / 2))   # bottom of the ball at z = 0


parts = {
    'Ball_steel_12.7_half_inch': ball(12.7),
    'Screw_ISO7045_M2x4_pan':  pan_head_iso7045(2.0, 4.0, 4.0, 1.6, 0.6, 2.4, 0.9),
    'Screw_ISO7045_M2x6_pan':  pan_head_iso7045(2.0, 6.0, 4.0, 1.6, 0.6, 2.4, 0.9),
    'Screw_ISO7045_M2x8_pan':  pan_head_iso7045(2.0, 8.0, 4.0, 1.6, 0.6, 2.4, 0.9),
    'Screw_ISO7045_M3x16_pan': pan_head_iso7045(3.0, 16.0, 6.0, 2.4, 0.8, 3.4, 1.2),
    'Screw_ISO7380_M3x10_button': button_head_iso7380(3.0, 10.0, 5.7, 1.65, 2.0, 1.04),
    'Screw_ISO7380_M3x25_button': button_head_iso7380(3.0, 25.0, 5.7, 1.65, 2.0, 1.04),
    'Nut_ISO4032_M3': hex_nut_iso4032(3.0, 5.5, 2.4, 2.5),
    'Nut_ISO10511_M3_nyloc': hex_nut_iso4032(3.0, 5.5, 4.0, 2.5),
    'Screw_ISO7045_M2x10_pan': pan_head_iso7045(2.0, 10.0, 4.0, 1.6, 0.6, 2.4, 0.9),
    'Screw_ISO7045_M2x20_pan': pan_head_iso7045(2.0, 20.0, 4.0, 1.6, 0.6, 2.4, 0.9),
    'Screw_ISO7380_M3x8_button': button_head_iso7380(3.0, 8.0, 5.7, 1.65, 2.0, 1.04),
    'Dowel_ISO2338_5m6x10': dowel_iso2338(5.0, 10.0),
    'Bearing_MR85ZZ_5x8x2.5': bearing_mr(5.0, 8.0, 2.5),
    'Insert_heatset_M3_OD4.0_L5.0': heat_set_insert(4.0, 5.0, 2.5),
    'Insert_heatset_M2_OD3.2_L3.0': heat_set_insert(3.2, 3.0, 1.6, flutes=12, flute_d=0.15),
}
for name, shape in parts.items():
    path = os.path.join(OUT, name + '.step')
    cq.exporters.export(shape, path, 'STEP')
    bb = shape.val().BoundingBox()
    print('%-32s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  vol %.1f mm3' % (name, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, shape.val().Volume()))
