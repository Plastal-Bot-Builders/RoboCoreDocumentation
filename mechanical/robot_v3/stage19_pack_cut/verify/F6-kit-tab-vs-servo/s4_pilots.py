"""F6: pilot holes in the frame parts at the 4 MG90S tab positions, before vs after Stage 19 (robot coordinates, mm)."""
import json, math, sys
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
D = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/'
WHICH = sys.argv[1]


def trsf(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def tr_xyz(dx, dy, dz):
    t = gp_Trsf()
    t.SetValues(1, 0, 0, dx, 0, 1, 0, dy, 0, 0, 1, dz)
    return t


def load(path, t):
    v = cq.importers.importStep(path).vals()
    s = v[0] if len(v) == 1 else cq.Compound.makeCompound(v)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, False).Shape())


TA = json.load(open(D + 'pc/pc_after_transforms.json'))
TA18 = json.load(open(D + 'pc/pc_after_transforms_s18.json'))
TB = json.load(open(D + 'pc/pc_transforms.json'))
LIFT = [('front', 44.7), ('rear', 72.5)]
GRIP = [('front', 133.3), ('rear', 161.1)]
SERVO_LIFT = {'front': 44.5541, 'rear': 72.5541}       # servo-model tab hole centres (s3), z 76.9959
SERVO_GRIP = {'front': 133.2111, 'rear': 161.2111}     # x 10.0041
jobs = {
    'tray_after': (D + 'pc/step_after/tray_native.step', trsf(TA['tray']['world'], 225.6, 0.0), 'lift'),
    'tray_before': (D + 'pc/step/tray_copy_native.step', trsf(TB['tray_copy']['world'], 225.6, 0.0), 'lift'),
    'frame18_after': (D + 'pc/step_after_s18/frame18_native.step', trsf(TA18['frame18']['world'], 676.8, 4.5), 'lift'),
    'frame18g_before': (D + 's18/step/frame18g_native.step', tr_xyz(225.6, 0, 0), 'lift'),
    'frame18g2_before': (D + 's18/step/frame18g2_native.step', tr_xyz(225.6, 0, 0), 'lift'),
    'head_after': (D + 'pc/step_after/head_native.step', trsf(TA['head']['world'], 225.6, 0.0), 'grip'),
    'head_after_s18': (D + 'pc/step_after_s18/head_native.step', trsf(TA18['head']['world'], 676.8, 4.5), 'grip'),
    'head_before': (D + 'pc/step/head_native.step', trsf(TB['head']['world'], 225.6, 0.0), 'grip'),
}
for name in WHICH.split(','):
    path, t, kind = jobs[name]
    S = load(path, t)
    print('=== %s (%s)' % (name, path.split('/')[-1]), flush=True)
    spots = LIFT if kind == 'lift' else GRIP
    for nm, yh in spots:
        if kind == 'lift':
            box = cq.Solid.makeBox(14.0, 9.0, 9.0, cq.Vector(10.0, yh - 4.5, 72.5))
            ai, perp = 0, (1, 2)
            ref = (SERVO_LIFT[nm], 76.9959)
        else:
            box = cq.Solid.makeBox(9.0, 9.0, 13.0, cq.Vector(5.5, yh - 4.5, 113.0))
            ai, perp = 2, (0, 1)
            ref = (10.0041, SERVO_GRIP[nm])
        Z = S.intersect(box)
        cyl = set()
        for f in Z.Faces():
            a = BRepAdaptor_Surface(f.wrapped)
            if a.GetType() != GeomAbs_Cylinder:
                continue
            c = a.Cylinder(); d = c.Axis().Direction(); p = c.Axis().Location()
            dv = (d.X(), d.Y(), d.Z())
            if abs(abs(dv[ai]) - 1) > 1e-6 or c.Radius() > 1.6:
                continue
            fb = f.BoundingBox()
            pc = (p.X(), p.Y(), p.Z())
            lo, hi = (fb.xmin, fb.xmax) if ai == 0 else (fb.zmin, fb.zmax)
            cyl.add((round(2 * c.Radius(), 4), round(pc[perp[0]], 4), round(pc[perp[1]], 4), round(lo, 3), round(hi, 3)))
        print('  -- %s tab spot (screw axis at y %.2f)' % (nm, yh))
        for dd, u, v, lo, hi in sorted(cyl, key=lambda r: (r[3], r[1])):
            if kind == 'lift':
                print('     cyl d %.4f centre y %.4f z %.4f  x %.3f..%.3f   vs screw axis dy %+.4f | vs servo hole dy %+.4f dz %+.4f' % (dd, u, v, lo, hi, u - yh, u - ref[0], v - ref[1]))
            else:
                print('     cyl d %.4f centre x %.4f y %.4f  z %.3f..%.3f   vs screw axis dy %+.4f | vs servo hole dx %+.4f dy %+.4f' % (dd, u, v, lo, hi, v - yh, u - ref[0], v - ref[1]))
        # material along the screw axis and along the servo hole axis (probe line of 0.2 x 0.2 mm)
        for lab, (u0, v0) in (('screw axis', (yh, 77.0) if kind == 'lift' else (10.0, yh)), ('servo hole axis', ref)):
            if kind == 'lift':
                probe = cq.Solid.makeBox(14.0, 0.2, 0.2, cq.Vector(10.0, u0 - 0.1, v0 - 0.1))
            else:
                probe = cq.Solid.makeBox(0.2, 0.2, 13.0, cq.Vector(u0 - 0.1, v0 - 0.1, 113.0))
            try:
                P = Z.intersect(probe)
                segs = sorted(((s.BoundingBox().xmin, s.BoundingBox().xmax) if kind == 'lift' else (s.BoundingBox().zmin, s.BoundingBox().zmax)) for s in P.Solids())
                print('     material on the %s: %s' % (lab, ', '.join('%.2f..%.2f' % s for s in segs) if segs else 'none'))
            except Exception as ex:
                print('     material on the %s: none (%s)' % (lab, str(ex)[:40]))
print('done', flush=True)
