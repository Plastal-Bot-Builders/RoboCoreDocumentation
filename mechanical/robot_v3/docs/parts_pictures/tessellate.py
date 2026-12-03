"""Tessellate the hardware STEP models used in the lift robot for the parts pictures (writes parts_mesh.json)."""
import json
import os
import sys
import cadquery as cq

V3 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/'
PARTS = {
    'bearing_683zz': ('hardware/step/Bearing_683ZZ_3x7x3.step', 'steel'),
    'bearing_mr85zz': ('hardware/step/Bearing_MR85ZZ_5x8x2.5.step', 'steel'),
    'dowel_5x10': ('hardware/step/Dowel_ISO2338_5m6x10.step', 'steel'),
    'ball_12_7': ('hardware/step/Ball_steel_12.7_half_inch.step', 'chrome'),
    'screw_m3_button': ('hardware/step/Screw_ISO7380_M3x14_button.step', 'steel'),
    'nut_m3_nyloc': ('hardware/step/Nut_ISO10511_M3_nyloc.step', 'steel'),
    'nut_m3_hex': ('hardware/step/Nut_ISO4032_M3.step', 'steel'),
    'insert_m3': ('hardware/step/Insert_heatset_M3_OD4.0_L5.0.step', 'brass'),
    'screw_m2_pan': ('hardware/step/Screw_ISO7045_M2x6_pan.step', 'steel'),
    'washer_m2_din9021': ('hardware/step/Washer_DIN9021_M2.step', 'steel'),
    'screw_m5_button': ('stage15_vwheels/step/screw_ISO7380_M5x20.step', 'steel'),
    'washer_m5': ('stage15_vwheels/step/washer_DIN125_M5.step', 'steel'),
    'nut_m5': ('stage15_vwheels/step/nut_ISO4032_M5.step', 'steel'),
    'vwheel': ('stage15_vwheels/step/vwheel_24_625zz.step', 'pom'),
}
out = {}
for name, (rel, mat) in PARTS.items():
    shape = cq.importers.importStep(os.path.join(V3, rel)).val()
    solids = shape.Solids() if hasattr(shape, 'Solids') else [shape]
    items = []
    for s in solids:
        bb = s.BoundingBox()
        m = mat
        if mat == 'pom' and max(bb.xlen, bb.ylen) < 20:          # the bearings and spacer inside the wheel
            m = 'steel'
        vs, ts = s.tessellate(0.01, 0.15)
        items.append({'v': [[p.x, p.y, p.z] for p in vs], 't': [list(t) for t in ts], 'm': m})
    out[name] = items
    print('%-20s solids %d tris %d' % (name, len(items), sum(len(i['t']) for i in items)))
json.dump(out, open(os.path.join(sys.argv[1], 'parts_mesh.json'), 'w'))
