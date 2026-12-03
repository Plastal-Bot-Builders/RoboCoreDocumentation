"""v6: independent of BRepExtrema and of the crop boolean.
(A) exact surface parameters of the servo faces and of the FULL frame faces that bound the way in (read from the B-rep
    geometry: plane locations / cylinder axes and radii), and the gaps they imply as a function of the x offset dx.
(B) point classification against the FULL frame solid (BRepClass3d_SolidClassifier) on both sides of each critical gap
    at the critical poses: the point just short of the gap must be OUT, the point just past it must be IN (the material
    really is there in the uncut frame).
(C) servo surface mesh nodes of the spline and of the case near the critical gaps, at the critical poses, classified
    against the FULL frame: none may be IN.
usage: v6_analytic.py <case>"""
import sys, time, math
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool

case = sys.argv[1]
S = read_brep(W2 + 'servo_%s.brep' % case)
sols = subshapes(S, TopAbs_SOLID)
F = subshapes(read_brep(W2 + 'frame_full_%s.brep' % case), TopAbs_SOLID)[0]


def obb(s):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(s, b, False, False)
    return b.Get()


def plane_faces(shape, axis, sign):
    """planar faces whose outward normal is sign*axis: list of (offset, bbox, area, face)."""
    out = []
    k = 'xyz'.index(axis)
    for f in subshapes(shape, TopAbs_FACE):
        s = BRepAdaptor_Surface(TopoDS.Face_s(f))
        if s.GetType() != GeomAbs_Plane:
            continue
        pl = s.Plane()
        n = pl.Axis().Direction()
        sg = -1 if f.Orientation() == TopAbs_REVERSED else 1
        nn = (sg * n.X(), sg * n.Y(), sg * n.Z())
        if abs(nn[k] - sign) > 1e-9:
            continue
        o = pl.Location()
        out.append(((o.X(), o.Y(), o.Z())[k], obb(f), area(f), f))
    return out


def cyl_faces(shape, rmin, rmax):
    out = []
    for f in subshapes(shape, TopAbs_FACE):
        s = BRepAdaptor_Surface(TopoDS.Face_s(f))
        if s.GetType() != GeomAbs_Cylinder:
            continue
        c = s.Cylinder()
        if rmin <= c.Radius() <= rmax:
            a = c.Axis()
            out.append((c.Radius(), (a.Location().X(), a.Location().Y(), a.Location().Z()),
                        (a.Direction().X(), a.Direction().Y(), a.Direction().Z()), obb(f), area(f), f))
    return out


def inbox(b, x0, x1, y0, y1, z0, z1):
    return not (b[3] < x0 or b[0] > x1 or b[4] < y0 or b[1] > y1 or b[5] < z0 or b[2] > z1)


def pick(lst, val, tol, box=None):
    r = [e for e in lst if abs(e[0] - val) < tol and (box is None or inbox(e[1], *box))]
    return r


def fb(b):
    return 'x %.4f..%.4f y %.4f..%.4f z %.4f..%.4f' % (b[0], b[3], b[1], b[4], b[2], b[5])


print('== %s (A) exact parameters' % case)
# servo
sp_tip = max(plane_faces(sols[0], 'x', +1), key=lambda e: e[0])
print('servo spline tip plane x = %.6f  (%s, area %.3f)' % (sp_tip[0], fb(sp_tip[1]), sp_tip[2]))
tower = [e for e in cyl_faces(sols[1], 5.9, 6.1)]
for e in tower:
    print('servo tower cylinder r %.6f axis point (%.6f %.6f %.6f) dir (%.3f %.3f %.3f) %s' % (e[0], *e[1], *e[2], fb(e[3])))
r6, ax6 = tower[0][0], tower[0][1]
tabx = pick(plane_faces(sols[1], 'x', +1), 14.67, 0.05)
for e in tabx:
    print('servo tab +x face x = %.6f %s' % (e[0], fb(e[1])))
body_py = pick(plane_faces(sols[1], 'y', +1), 69.904, 0.01)
body_my = pick(plane_faces(sols[1], 'y', -1), 47.204, 0.01)
body_px = pick(plane_faces(sols[1], 'x', +1), 16.469, 0.01)
body_mx = pick(plane_faces(sols[1], 'x', -1), -6.331, 0.01)
case_bot = min(plane_faces(sols[1], 'z', -1), key=lambda e: e[0])
for nm, l in (('main body +y face', body_py), ('main body -y face', body_my), ('main body +x face (top of body)', body_px),
              ('main body -x end face', body_mx)):
    for e in l:
        print('servo %s = %.6f %s' % (nm, e[0], fb(e[1])))
print('servo case bottom z = %.6f %s' % (case_bot[0], fb(case_bot[1])))
lab = []
for i in (2, 3, 4, 5):
    lab += plane_faces(sols[i], 'z', -1)
lab_bot = min(lab, key=lambda e: e[0])
print('servo bottom-label lowest plane z = %.6f %s (min z of the 4 label solids by optimal bbox: %.6f)' % (
    lab_bot[0], fb(lab_bot[1]), min(obb(sols[i])[2] for i in (2, 3, 4, 5))))
cab_mx = min(obb(sols[i])[0] for i in (6, 7, 8, 9, 14, 15))
print('servo cable stub min x = %.6f' % cab_mx)
# frame (FULL solid, no crop)
fx_m = plane_faces(F, 'x', -1)
fx_p = plane_faces(F, 'x', +1)
fy_m = plane_faces(F, 'y', -1)
fy_p = plane_faces(F, 'y', +1)
fz_p = plane_faces(F, 'z', +1)
REG = (-30, 34, 36, 81, 60, 90)
up_in = pick(fx_m, 23.5, 0.01, REG)
wall_py = pick(fy_m, 70.31, 0.01, REG)
wall_my = pick(fy_p, 46.71, 0.01, REG)
post_py = pick(fy_m, 70.5, 0.01, REG)
post_my = pick(fy_p, 47.0, 0.01, REG)
plate_mx = pick(fx_m, 14.75, 0.01, REG)
floor_blk = pick(fz_p, 70.75, 0.01, REG)
floor_u = pick(fz_p, 70.7, 0.01, REG)
left_up = pick(fx_p, -23.5, 0.01, REG)
hole = [e for e in cyl_faces(F, 4.69, 4.71) if inbox(e[3], *REG)]
for nm, l in (('right upright inner face (n -x)', up_in), ('U-plate opening +y wall (n -y)', wall_py),
              ('U-plate opening -y wall (n +y)', wall_my), ('+y post inner face (n -y)', post_py),
              ('-y post inner face (n +y)', post_my), ('U-plate -x face (n -x)', plate_mx),
              ('floor block top (n +z)', floor_blk), ('U floor top (n +z)', floor_u), ('left upright inner face (n +x)', left_up)):
    for e in l:
        print('frame %-34s = %.6f  %s area %.3f' % (nm, e[0], fb(e[1]), e[2]))
for e in hole:
    print('frame drive hole cylinder r %.6f axis (%.6f %.6f %.6f) dir (%.2f %.2f %.2f) %s' % (e[0], *e[1], *e[2], fb(e[3])))
x_up = up_in[0][0]
y_wall = wall_py[0][0]
y_wallm = wall_my[0][0]
y_post = post_py[0][0]
x_plate = plate_mx[0][0]
z_blk = floor_blk[0][0]
z_u = floor_u[0][0]
x_left = left_up[0][0]
x_tip = sp_tip[0]
ytw = ax6[1] + r6
print('-- implied gaps (mm):')
print('  spline tip vs right upright inner face: %.6f - (%.6f + dx) = %.6f - dx  -> dx -2.7: %.4f, -2.8694: %.4f, -2.9: %.4f, '
      '-3.0: %.4f, -3.2: %.4f, -3.5: %.4f; 0.2 mm needs dx <= %.4f, 0.3 mm needs dx <= %.4f' % (
          x_up, x_tip, x_up - x_tip, x_up - x_tip + 2.7, x_up - x_tip + 2.8694, x_up - x_tip + 2.9, x_up - x_tip + 3.0,
          x_up - x_tip + 3.2, x_up - x_tip + 3.5, x_up - x_tip - 0.2, x_up - x_tip - 0.3))
print('  tower (gear boss r %.4f, +y extreme y %.6f) vs U-plate +y wall y %.6f: %.6f (independent of dx while the boss '
      'x range %.4f+dx..%.4f+dx overlaps the wall x range; boss vs +y post face y %.6f: %.6f)' % (
          r6, ytw, y_wall, y_wall - ytw, tower[0][3][0], tower[0][3][3], y_post, y_post - ytw))
print('  main body +y face %.6f vs +y wall: %.6f; -y face %.6f vs -y wall %.6f: %.6f (only once the body enters the plate, '
      'dx > %.4f)' % (body_py[0][0], y_wall - body_py[0][0], body_my[0][0], y_wallm, body_my[0][0] - y_wallm,
                      x_plate - body_px[0][0]))
print('  tab +x faces %.6f vs U-plate -x face %.6f: %.6f - dx (end stop, 0 at dx = %.4f)' % (
    tabx[0][0], x_plate, x_plate - tabx[0][0], x_plate - tabx[0][0]))
print('  case bottom %.6f vs floor block top %.6f: %.6f + dz; vs U floor %.6f: %.6f + dz' % (
    case_bot[0], z_blk, case_bot[0] - z_blk, z_u, case_bot[0] - z_u))
print('  bottom label %.6f vs floor block top: %.6f + dz' % (lab_bot[0], lab_bot[0] - z_blk))
print('  main body vertical edge (x %.4f+dx, y %.4f) vs U-plate edge (x %.4f, y %.4f): sqrt((%.4f-dx)^2+%.4f^2) -> '
      'dx -2.7: %.4f' % (body_px[0][0], body_py[0][0], x_plate, y_wall, x_plate - body_px[0][0], y_wall - body_py[0][0],
                         math.hypot(x_plate - body_px[0][0] + 2.7, y_wall - body_py[0][0])))
print('  servo -x end %.6f+dx vs left upright inner face %.6f: %.6f + dx -> 0.2 mm reached at dx = %.4f' % (
    body_mx[0][0], x_left, body_mx[0][0] - x_left, -(body_mx[0][0] - x_left) + 0.2))
r_tip = max(math.hypot(y - ax6[1], z - ax6[2]) for (y, z) in ((sp_tip[1][1], ax6[2]), (sp_tip[1][4], ax6[2]),
                                                             (ax6[1], sp_tip[1][2]), (ax6[1], sp_tip[1][5])))
hc = hole[0][1]
off = math.hypot(ax6[1] - hc[1], ax6[2] - hc[2])
print('  spline tip outline radius ~%.4f, spline axis offset from the hole axis %.5f: the tip faces the upright face '
      'for dz in (%.3f, %.3f) (hole r %.4f, upright top R8 about the hole axis)' % (
          r_tip, off, hole[0][0] - r_tip, 8.0 + r_tip, hole[0][0]))

print('== %s (B) classification against the FULL frame on both sides of each gap' % case)
T0 = time.time()


def cl(p):
    return classify(F, p, 1e-7)


checks = []
# 1 spline tip vs upright at dx -2.7, dz 5
dx, dz = -2.7, 5.0
for (y, z) in ((ax6[1], ax6[2] + dz + 2.0), (ax6[1] - 1.8, ax6[2] + dz + 1.2), (ax6[1] + 1.8, ax6[2] + dz + 1.2)):
    for dlt, exp in ((0.01, 'OUT'), (0.025, 'OUT'), (0.036, 'IN'), (0.05, 'IN')):
        checks.append(('spline tip +x %.3f @dx-2.7 dz5' % dlt, (x_tip + dx + dlt, y, z), exp))
# 2 boss vs U wall at dx -2.7, dz 5 (and dz 0)
for dz_ in (5.0, 0.0):
    for x in (14.9, 16.5, 18.4):
        for dlt, exp in ((0.1, 'OUT'), (0.29, 'OUT'), (0.32, 'IN'), (0.4, 'IN')):
            checks.append(('boss +y %.2f @dx-2.7 dz%.0f x%.1f' % (dlt, dz_, x), (x, ytw + dlt, ax6[2] + dz_), exp))
# 3 boss vs +y post at dx -2.7 dz 5
for dlt, exp in ((0.45, 'OUT'), (0.55, 'IN')):
    checks.append(('boss +y %.2f vs post @dx-2.7 dz5 x19.2' % dlt, (19.2, ytw + dlt, ax6[2] + 5.0), exp))
# 4 label vs floor block at the seat
for (x, y) in ((-1.849 + 2.7 - 2.7, 55.49), (4.437, 55.237), (1.0, 50.0)):
    for dlt, exp in ((0.02, 'OUT'), (0.04, 'OUT'), (0.052, 'IN'), (0.08, 'IN')):
        checks.append(('label -z %.3f @seat' % dlt, (x, 55.0 if y > 56 else y, lab_bot[0] - dlt), exp))
# 5 tabs vs plate at dx 0
for (y, z) in ((43.0, 80.0), (46.2, 72.0), (71.0, 80.0), (74.2, 72.0)):
    for dlt, exp in ((0.03, 'OUT'), (0.07, 'OUT'), (0.09, 'IN'), (0.15, 'IN')):
        checks.append(('tab +x %.2f @dx0 y%.1f' % (dlt, y), (tabx[0][0] + dlt, y, z), exp))
# 6 -x side: nothing between the servo's -x end and the left upright (dx -3.5, dz 0..25)
for x in (-9.9, -12.0, -16.0, -20.0, -23.4):
    for z in (71.5, 77.0, 83.0):
        checks.append(('-x side free x%.1f z%.1f' % (x, z), (x, 58.0, z), 'OUT'))
checks.append(('left upright material x -23.55', (-23.55, 58.0, 77.0), 'IN'))
bad = 0
for nm, p, exp in checks:
    st = cl(p)
    ok = st == exp
    bad += not ok
    print('  %-44s p (%.4f %.4f %.4f): %s (expected %s)%s' % (nm, p[0], p[1], p[2], st, exp, '' if ok else '  <-- MISMATCH'), flush=True)
print('  %d checks, %d mismatches (%.0f s)' % (len(checks), bad, time.time() - T0), flush=True)

print('== %s (C) servo mesh nodes near the critical gaps vs the FULL frame' % case)


def nodes(face, defl=0.01):
    BRepMesh_IncrementalMesh(face, defl, False, 0.1, False)
    loc = TopLoc_Location()
    tri = BRep_Tool.Triangulation_s(TopoDS.Face_s(face), loc)
    if tri is None:
        return []
    tr = loc.Transformation()
    out = []
    for i in range(1, tri.NbNodes() + 1):
        p = tri.Node(i).Transformed(tr)
        out.append((p.X(), p.Y(), p.Z()))
    return out


tip_nodes = nodes(sp_tip[3])
tower_nodes = nodes(tower[0][5])
tab_nodes = []
for e in tabx:
    tab_nodes += nodes(e[3])
lab_nodes = []
for i in (2,):
    for e in plane_faces(sols[i], 'z', -1):
        if abs(e[0] - lab_bot[0]) < 1e-6:
            lab_nodes += nodes(e[3], 0.05)
lab_nodes = lab_nodes[::max(1, len(lab_nodes) // 150)]
poses = [('spline tip nodes', tip_nodes, [(-2.7, z) for z in (2.4, 5.0, 8.0, 10.4)]),
         ('boss cylinder nodes', tower_nodes[::max(1, len(tower_nodes) // 200)], [(-2.7, 0.0), (-2.7, 5.0), (-3.5, 3.0), (0.0, 0.5)]),
         ('tab +x face nodes', tab_nodes[::max(1, len(tab_nodes) // 100)], [(0.0, 0.0), (0.0, 0.5)]),
         ('bottom label nodes', lab_nodes, [(-2.7, 0.0), (0.0, 0.0)])]
for nm, pts, pl in poses:
    for dx, dz in pl:
        t0 = time.time()
        nin = sum(1 for p in pts if cl((p[0] + dx, p[1], p[2] + dz)) == 'IN')
        print('  %-20s (%d nodes) at dx %+.2f dz %.2f: %d IN the full frame (%.0f s)' % (nm, len(pts), dx, dz, nin, time.time() - t0), flush=True)
print('done', flush=True)
