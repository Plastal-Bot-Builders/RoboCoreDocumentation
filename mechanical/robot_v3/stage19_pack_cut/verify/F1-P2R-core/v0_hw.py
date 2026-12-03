"""F1-P2R-core: hardware model dimensions (M3x14 button, nyloc, 683ZZ)."""
import cadquery as cq
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
for f in ('Screw_ISO7380_M3x14_button.step', 'Nut_ISO10511_M3_nyloc.step', 'Bearing_683ZZ_3x7x3.step'):
    vals = cq.importers.importStep(HWD + f).vals()
    for s in vals:
        b = s.BoundingBox()
        print(f, type(s).__name__, 'vol %.3f' % s.Volume(), 'bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    s = vals[0]
    # radial profile along z: slab volumes / cross-section radius
    import math
    b = s.BoundingBox()
    z = b.zmin
    while z < b.zmax - 1e-6:
        dz = 0.25
        slab = cq.Solid.makeBox(40, 40, dz, cq.Vector(-20, -20, z))
        try:
            v = s.intersect(slab).Volume()
        except Exception:
            v = float('nan')
        sb = None
        try:
            ss = s.intersect(slab)
            bb = ss.BoundingBox()
            sb = (bb.xmax - bb.xmin) / 2
        except Exception:
            pass
        print('  z %.2f..%.2f area %.3f  eq_r %.3f  half_width %s' % (z, z + dz, v / dz, math.sqrt(max(v / dz, 0) / math.pi), '%.3f' % sb if sb else '-'))
        z += dz
