"""Stage 19e regression, part 4: local booleans for the three changed parts, in robot coordinates.
Crop box = union box of every face that differs between 19d and 19e (from r3_faces.json) and of the cut_g regions,
grown by 1 mm. All faces outside that box are identical in both states (r3), so from any point outside the (convex)
box a ray that misses the box crosses the same faces in both states: the material outside the box is identical, and
the box holds every change.
  removed = crop(19d) - crop(19e), added = crop(19e) - crop(19d)   (plain and fuzzy 1e-4 booleans)
  removed vs cut_g:  removed - region(+0.01) (outside volume), removed & region(+0.01)
  cut complete:      19e & region(-0.01) (must be empty), 19d & region (what the cut should remove)
  expected 19e:      crop(19d) - region, compared with crop(19e) (volume, area, both one-sided differences)
Round regions (upper bridge pilots) are also evaluated turned 17 / 90 deg about their own axis (other seam).
Output: r4_local_out.txt, r4_local.json, brep/removed_<key>.brep"""
import json
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/regress/')
from common import *  # noqa
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.TopTools import TopTools_ListOfShape
from OCP.BRepCheck import BRepCheck_Analyzer

L = Log('r4_local_out.txt')
R3 = json.load(open(OUT + 'r3_faces.json'))
only = sys.argv[1:]


def bop(kind, a, b, fuzzy=0.0):
    op = {'common': BRepAlgoAPI_Common, 'cut': BRepAlgoAPI_Cut, 'fuse': BRepAlgoAPI_Fuse}[kind]()
    la, lb = TopTools_ListOfShape(), TopTools_ListOfShape()
    la.Append(a)
    lb.Append(b)
    op.SetArguments(la)
    op.SetTools(lb)
    if fuzzy:
        op.SetFuzzyValue(fuzzy)
    op.SetRunParallel(False)
    op.Build()
    if not op.IsDone():
        return None, 'ERROR'
    return op.Shape(), 'ok'


def V(s):
    return 0.0 if s is None or s.IsNull() else volume(s)


def A(s):
    return 0.0 if s is None or s.IsNull() else area(s)


def BB(s):
    return None if s is None or s.IsNull() or count(s, TopAbs_FACE) == 0 else bbox(s)


def fuse_all(shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out, _ = bop('fuse', out, s)
    return out


def grow_box(b, m):
    return (b[0] - m, b[1] + m, b[2] - m, b[3] + m, b[4] - m, b[5] + m)


def union_box(a, b):
    return (min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4]), max(a[5], b[5]))


res = {}
for robot, key in TARGETS:
    if only and key not in only:
        continue
    regs = cut_g(key)
    d = cq.Shape.importBrep(OUT + 'brep/%s_%s_19d.brep' % (robot, key)).wrapped
    e = cq.Shape.importBrep(OUT + 'brep/%s_%s_19e.brep' % (robot, key)).wrapped
    ub = R3['%s/%s' % (robot, key)]['unmatched_box']
    for f in regs:
        ub = union_box(ub, region_bbox(f))
    cb = grow_box(ub, 1.0)
    BOX = make_box(cb[0], cb[1], cb[2], cb[3], cb[4], cb[5])
    L('=== %s %s  crop box %s' % (robot, key, fmt_bb(cb)))
    Vd, Ve = V(d), V(e)
    cd, sd = bop('common', d, BOX)
    ce, se = bop('common', e, BOX)
    Vcd, Vce = V(cd), V(ce)
    L('  whole part: V19d %.4f V19e %.4f diff(19d-19e) %.4f' % (Vd, Ve, Vd - Ve))
    L('  crop: V19d %.4f (%s) V19e %.4f (%s) diff %.4f; outside the box 19d %.4f 19e %.4f (diff %.2e)' % (
        Vcd, sd, Vce, se, Vcd - Vce, Vd - Vcd, Ve - Vce, (Vd - Vcd) - (Ve - Vce)))
    r = dict(crop_box=cb, V19d=Vd, V19e=Ve, Vcrop19d=Vcd, Vcrop19e=Vce)
    for fz in (0.0, 1e-4):
        rem, s1 = bop('cut', cd, ce, fz)
        add, s2 = bop('cut', ce, cd, fz)
        tag = 'fuzzy 1e-4' if fz else 'plain'
        rs = items(rem, TopAbs_SOLID) if rem is not None else []
        as_ = items(add, TopAbs_SOLID) if add is not None else []
        L('  [%s] removed = 19d - 19e: %.4f mm3 (%s), %d solid(s), area %.4f, bbox %s' % (tag, V(rem), s1, len(rs), A(rem), fmt_bb(BB(rem))))
        for i, s in enumerate(rs):
            v, c = vol_centroid(s)
            L('      removed solid %d: %.4f mm3, centroid (%.3f, %.3f, %.3f), bbox %s, valid %s' % (
                i, v, *c, fmt_bb(bbox(s)), BRepCheck_Analyzer(s).IsValid()))
        L('  [%s] added = 19e - 19d: %.6f mm3 (%s), %d solid(s), bbox %s' % (tag, V(add), s2, len(as_), fmt_bb(BB(add))))
        for i, s in enumerate(as_):
            v, c = vol_centroid(s)
            L('      added solid %d: %.6f mm3, centroid (%.3f, %.3f, %.3f), bbox %s' % (i, v, *c, fmt_bb(bbox(s))))
        r[tag] = dict(removed=V(rem), added=V(add), removed_bbox=BB(rem), added_bbox=BB(add), n_removed=len(rs), n_added=len(as_))
        if not fz:
            REM = rem
            cq.Shape.cast(rem).exportBrep(OUT + 'brep/removed_%s.brep' % key)
    # removed vs the cut_g regions
    G = fuse_all([region_solid(f, 0.01) for f in regs])
    Rx = fuse_all([region_solid(f) for f in regs])
    S = fuse_all([region_solid(f, -0.01) for f in regs])
    out_v = V(bop('cut', REM, G)[0])
    in_v = V(bop('common', REM, G)[0])
    L('  removed inside region(+0.01): %.4f mm3; removed OUTSIDE region(+0.01): %.6f mm3 (%s)' % (
        in_v, out_v, 'all removed material inside the cut_g region(s)' if out_v <= 1e-4 else 'MATERIAL REMOVED OUTSIDE'))
    r.update(removed_in=in_v, removed_out=out_v)
    for i, f in enumerate(regs):
        Rf = region_solid(f)
        vals = {'as given': (V(bop('common', d, Rf)[0]), V(bop('common', e, region_solid(f, -0.01))[0]), V(bop('common', e, Rf)[0]))}
        if f['plane'] == 'YZ':
            for deg in (17.0, 90.0):
                Rr = region_solid_rot(f, deg)
                t = gp_Trsf()
                (cy, cz) = f['loops'][0]['c']
                t.SetRotation(gp_Ax1(gp_Pnt(0, cy, cz), gp_Dir(1, 0, 0)), math.radians(deg))
                Sr = apply(region_solid(f, -0.01), t)
                vals['turned %g deg' % deg] = (V(bop('common', d, Rr)[0]), V(bop('common', e, Sr)[0]), V(bop('common', e, Rr)[0]))
        rem_i = V(bop('common', REM, region_solid(f, 0.01))[0])
        L('  region %d "%s" (volume %.4f): removed material inside it %.4f mm3' % (i, f['name'][:58], region_volume(f), rem_i))
        for k, (vd, ves, ve) in vals.items():
            L('      [%s] 19d & region %.4f mm3 (what the cut must remove) | 19e & region(-0.01) %.6f | 19e & region %.6f' % (k, vd, ves, ve))
        r['region%d' % i] = dict(name=f['name'], removed_inside=rem_i, checks=vals)
    # expected 19e = crop(19d) - region
    exp, s3 = bop('cut', cd, Rx)
    d1 = V(bop('cut', exp, ce)[0])
    d2 = V(bop('cut', ce, exp)[0])
    L('  expected = crop19d - region(s): V %.4f area %.4f (%s) | crop19e: V %.4f area %.4f | diff V %.2e area %.2e | expected-19e %.6f mm3, 19e-expected %.6f mm3' % (
        V(exp), A(exp), s3, Vce, A(ce), V(exp) - Vce, A(exp) - A(ce), d1, d2))
    r.update(expected_V=V(exp), expected_A=A(exp), crop19e_A=A(ce), exp_minus_e=d1, e_minus_exp=d2)
    res['%s/%s' % (robot, key)] = r
json.dump(res, open(OUT + 'r4_local%s.json' % ('_' + '_'.join(only) if only else ''), 'w'), indent=1, default=str)
L('done', L.t())
