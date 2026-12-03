"""F6: MG90S servo-model tab holes / tab faces vs the 4 kit tab self-tappers, both robots (robot coordinates, mm).
Uses the same transform convention as pc_check.trsf_from (row-major world matrix, translation in cm)."""
import json, math, os, sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Dir, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
ROBOT = sys.argv[1]
SUF = '' if ROBOT == 'bc' else '_s18'
DX, DZ = (225.6, 0.0) if ROBOT == 'bc' else (676.8, 4.5)
T = json.load(open(D + 'pc_after_transforms%s.json' % SUF))
HWJ = json.load(open(D + 'pc_hw%s.json' % SUF))


def trsf_from(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + DZ)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float('nan')


AX = {0: 'x', 1: 'y', 2: 'z'}
screw = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
bb = screw.BoundingBox()
head_n = screw.intersect(cq.Solid.makeBox(20, 20, bb.zmax + 1, cq.Vector(-10, -10, 0)))
shank_n = screw.intersect(cq.Solid.makeBox(20, 20, -bb.zmin + 1, cq.Vector(-10, -10, bb.zmin - 1)))

for skey in ('servo_lift', 'servo_grip'):
    vals = cq.importers.importStep(D + 'step_after%s/%s_native.step' % (SUF, skey)).vals()
    sv = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    S = apply(sv, trsf_from(T[skey]['world']))
    labels = [h for h in HWJ['hw'] if 'kit tab' in h['label'] and ((skey == 'servo_lift') == (h['world'][11] * 10 + DZ < 100))]
    print('=== %s %s  (servo bbox xr %.3f..%.3f y %.3f..%.3f z %.3f..%.3f)' % (ROBOT, skey, *[getattr(S.BoundingBox(), k) for k in ('xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax')]))
    # servo tab holes (r <= 1.3) and tab planes in robot coordinates
    holes, planes = [], []
    for f in S.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() == GeomAbs_Cylinder:
            c = a.Cylinder()
            if c.Radius() > 1.3:
                continue
            d = c.Axis().Direction(); p = c.Axis().Location()
            ax = max(range(3), key=lambda i: abs((d.X(), d.Y(), d.Z())[i]))
            if abs(abs((d.X(), d.Y(), d.Z())[ax]) - 1) > 1e-6:
                continue
            fb = f.BoundingBox()
            holes.append((ax, c.Radius(), (p.X(), p.Y(), p.Z()), (fb.xmin, fb.xmax, fb.ymin, fb.ymax, fb.zmin, fb.zmax), f.Area()))
        elif a.GetType() == GeomAbs_Plane:
            n = a.Plane().Axis().Direction()
            fb = f.BoundingBox()
            planes.append(((n.X(), n.Y(), n.Z()), (fb.xmin, fb.xmax, fb.ymin, fb.ymax, fb.zmin, fb.zmax), f.Area()))
    for h in labels:
        m = h['world']
        seat = (m[3] * 10 + DX, m[7] * 10, m[11] * 10 + DZ)
        axis = (m[2], m[6], m[10])                       # screw +Z (towards the head)
        ai = max(range(3), key=lambda i: abs(axis[i]))
        perp = [i for i in range(3) if i != ai]
        # nearest servo hole with the same axis
        cand = [x for x in holes if x[0] == ai]
        best = min(cand, key=lambda x: math.hypot(x[2][perp[0]] - seat[perp[0]], x[2][perp[1]] - seat[perp[1]]))
        off = [seat[i] - best[2][i] for i in perp]
        doff = math.hypot(*off)
        lo, hi = best[3][2 * ai], best[3][2 * ai + 1]
        t_tab = hi - lo
        # head side of the tab: the tab face the head bears on
        head_side = 1 if axis[ai] > 0 else -1          # head extends towards +axis if axis[ai] > 0
        face = hi if head_side > 0 else lo
        pen = (face - seat[ai]) * head_side             # > 0: seat plane lies inside the tab by pen
        print('  %s' % h['label'])
        print('     screw seat (%.4f, %.4f, %.4f) axis %s%s, head towards %s%s' % (*seat, '+' if axis[ai] > 0 else '-', AX[ai], '+' if axis[ai] > 0 else '-', AX[ai]))
        print('     servo tab hole: d %.4f  centre %s %.4f %s %.4f  tab %s %.4f..%.4f (t %.3f)' % (2 * best[1], AX[perp[0]], best[2][perp[0]], AX[perp[1]], best[2][perp[1]], AX[ai], lo, hi, t_tab))
        print('     screw axis - hole axis: d%s %+.4f d%s %+.4f -> |offset| %.4f mm; seat plane %.4f vs tab face %.4f -> head %s %.4f mm' % (
            AX[perp[0]], off[0], AX[perp[1]], off[1], doff, seat[ai], face, 'INTO the tab by' if pen > 0 else 'clear of the tab by', abs(pen)))
        # analytic shank lune (equal radii r = 1.0 screw / hole radius best[1])
        r1, r2 = 1.0, best[1]
        dd = doff
        if dd < 1e-9:
            inter_a = math.pi * min(r1, r2) ** 2
        else:
            a1 = r1 * r1 * math.acos((dd * dd + r1 * r1 - r2 * r2) / (2 * dd * r1))
            a2 = r2 * r2 * math.acos((dd * dd + r2 * r2 - r1 * r1) / (2 * dd * r2))
            a3 = 0.5 * math.sqrt(max(0.0, (-dd + r1 + r2) * (dd + r1 - r2) * (dd - r1 + r2) * (dd + r1 + r2)))
            inter_a = a1 + a2 - a3
        lune = (math.pi * r1 * r1 - inter_a) * t_tab
        t = trsf_from(m)
        hd, sk = apply(head_n, t), apply(shank_n, t)
        vh, vs = vol(S, hd), vol(S, sk)
        # counterfactual: same screw moved onto the servo hole axis with the seat on the tab face
        mv = gp_Trsf(); dv = [0.0, 0.0, 0.0]
        for k, i in enumerate(perp):
            dv[i] = -off[k]
        dv[ai] = face - seat[ai]
        mv.SetTranslation(gp_Vec(*dv))
        t2 = gp_Trsf(); t2.Multiply(mv); t2.Multiply(t)
        hd2, sk2 = apply(head_n, t2), apply(shank_n, t2)
        vh2, vs2 = vol(S, hd2), vol(S, sk2)
        # only lateral move (seat unchanged) and only axial move
        mv3 = gp_Trsf(); dv3 = list(dv); dv3[ai] = 0.0; mv3.SetTranslation(gp_Vec(*dv3))
        t3 = gp_Trsf(); t3.Multiply(mv3); t3.Multiply(t)
        vs3 = vol(S, apply(shank_n, t3))
        mv4 = gp_Trsf(); dv4 = [0.0, 0.0, 0.0]; dv4[ai] = dv[ai]; mv4.SetTranslation(gp_Vec(*dv4))
        t4 = gp_Trsf(); t4.Multiply(mv4); t4.Multiply(t)
        vh4 = vol(S, apply(head_n, t4))
        print('     overlap with the servo model: head %.3f mm3, shank %.3f mm3 (analytic lune %.3f mm3 = (pi r^2 - lens) x t %.2f)' % (vh, vs, lune, t_tab))
        print('     screw on the hole axis + seat on the tab face: head %.4f, shank %.4f mm3 | lateral fix only: shank %.4f | seat fix only: head %.4f' % (vh2, vs2, vs3, vh4))
    # all r~1 holes in the servo with the tab axis, for the pitch
    ai = 0 if skey == 'servo_lift' else 2
    hs = sorted([x for x in holes if x[0] == ai and abs(x[1] - 1.0) < 0.05], key=lambda x: x[2][1])
    print('  servo r=1.0 holes along %s: ' % AX[ai] + '; '.join('y %.4f %s %.4f' % (x[2][1], AX[[i for i in range(3) if i not in (ai, 1)][0]], x[2][[i for i in range(3) if i not in (ai, 1)][0]]) for x in hs))
    if len(hs) == 2:
        print('  servo hole pitch %.4f mm, centre y %.4f' % (hs[1][2][1] - hs[0][2][1], (hs[1][2][1] + hs[0][2][1]) / 2))
    ys = sorted(h['world'][7] * 10 for h in labels)
    print('  screw pitch %.4f mm, centre y %.4f' % (ys[1] - ys[0], (ys[0] + ys[1]) / 2))
print('done')
