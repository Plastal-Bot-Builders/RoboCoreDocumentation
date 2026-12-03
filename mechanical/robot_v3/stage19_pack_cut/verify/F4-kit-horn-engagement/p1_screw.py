"""Probe the kit horn screw STEP: faces (type, radius, z extent), bbox, volume, head/shank split."""
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Cone, GeomAbs_Torus, GeomAbs_Sphere
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
for fn in ('Screw_MG90S_kit_horn_PM2.5x4_pan.step', 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step', 'Screw_ISO7045_M2x10_pan.step', 'Washer_DIN9021_M2.step'):
    s = cq.importers.importStep(HWD + fn).val()
    b = s.BoundingBox()
    print('==', fn, 'vol %.3f' % s.Volume(), 'bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), 'nfaces', len(s.Faces()))
    rows = []
    for f in s.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        t = a.GetType()
        fb = f.BoundingBox()
        if t == GeomAbs_Cylinder:
            rows.append(('cyl r=%.3f' % a.Cylinder().Radius(), fb.zmin, fb.zmax))
        elif t == GeomAbs_Plane:
            rows.append(('plane', fb.zmin, fb.zmax))
        elif t == GeomAbs_Cone:
            rows.append(('cone', fb.zmin, fb.zmax))
        elif t == GeomAbs_Torus:
            rows.append(('torus', fb.zmin, fb.zmax))
        elif t == GeomAbs_Sphere:
            rows.append(('sphere r=%.3f' % a.Sphere().Radius(), fb.zmin, fb.zmax))
        else:
            rows.append(('type%d' % int(t), fb.zmin, fb.zmax))
    from collections import Counter
    agg = Counter()
    for r in rows:
        agg[(r[0], round(r[1], 3), round(r[2], 3))] += 1
    for k, n in sorted(agg.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        print('   %-14s z %.3f..%.3f  x%d' % (k[0], k[1], k[2], n))
    if b.zmin < -0.01:
        sh = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
        print('   shank vol %.4f  -> equivalent full-cyl r = %.4f over L %.3f' % (sh.Volume(), (sh.Volume() / (3.14159265 * -b.zmin)) ** 0.5, -b.zmin))
        for z0 in (-0.5, -1.0, -2.0, -3.0, -3.5, -3.9):
            sec = s.intersect(cq.Solid.makeBox(20, 20, 0.02, cq.Vector(-10, -10, z0 - 0.01)))
            try:
                print('   slab at z %.2f: area %.4f -> r_eq %.4f' % (z0, sec.Volume() / 0.02, (sec.Volume() / 0.02 / 3.14159265) ** 0.5))
            except Exception as ex:
                print('   slab at z %.2f: %s' % (z0, ex))
