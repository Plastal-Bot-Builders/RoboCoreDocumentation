"""Stage 19e regression, part 5 (independent of every boolean): point classification of the WHOLE 19d and 19e solids
(BRepClass3d_SolidClassifier, tolerance 1e-7) on three grids per changed part, robot coordinates:
  A  inside each cut_g region, spacing hA: 19e must be OUT everywhere (deeper than 0.01 mm), 19d IN count -> estimate
     of the removed volume (n * hA^3);
  B  the 1 mm shell around the region(s), spacing hB: 19d and 19e must agree at every point;
  C  the whole crop box of r4 (every changed face lies inside it), spacing hC, points not already in A/B: must agree.
Grids are cell-centred with an offset of 0.37 cell so no point sits on the round-number faces.
Usage: r5_sample.py [key ...]   Output: r5_sample_out.txt (r5_sample_<key>_out.txt when keys are given)"""
import json
import math
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/regress/')
from common import *  # noqa
import cadquery as cq

only = [a for a in sys.argv[1:] if not a.startswith('h')]
H = dict(hA=0.1, hB=0.2, hC=0.5)
for a in sys.argv[1:]:
    if a.startswith('h') and '=' in a:
        k, v = a.split('=')
        H[k] = float(v)
L = Log('r5_sample%s_out.txt' % ('_' + '_'.join(only) if only else ''))
L('spacings', H)
R3 = json.load(open(OUT + 'r3_faces.json'))
OFF = 0.37


def grid(b, h):
    x0, x1, y0, y1, z0, z1 = b
    nx, ny, nz = int(math.ceil((x1 - x0) / h)), int(math.ceil((y1 - y0) / h)), int(math.ceil((z1 - z0) / h))
    for i in range(nx):
        x = x0 + (i + OFF) * h
        for j in range(ny):
            y = y0 + (j + OFF) * h
            for k in range(nz):
                yield (x, y, z0 + (k + OFF) * h)


def reg_d(regs, p):
    """distance to the nearest region (0 inside) and depth inside (max over regions)."""
    best, depth = 1e9, -1.0
    for f in regs:
        dd, dp = region_dist(f, p)
        best = min(best, dd)
        depth = max(depth, dp)
    return best, depth


NAME = {TopAbs_IN: 'IN', TopAbs_OUT: 'OUT', TopAbs_ON: 'ON'}
for robot, key in TARGETS:
    if only and key not in only:
        continue
    regs = cut_g(key)
    t0 = time.time()
    d = cq.Shape.importBrep(OUT + 'brep/%s_%s_19d.brep' % (robot, key)).wrapped
    e = cq.Shape.importBrep(OUT + 'brep/%s_%s_19e.brep' % (robot, key)).wrapped
    Cd, Ce = Classifier(d), Classifier(e)
    ub = R3['%s/%s' % (robot, key)]['unmatched_box']
    for f in regs:
        rb = region_bbox(f)
        ub = (min(ub[0], rb[0]), max(ub[1], rb[1]), min(ub[2], rb[2]), max(ub[3], rb[3]), min(ub[4], rb[4]), max(ub[5], rb[5]))
    cb = (ub[0] - 1, ub[1] + 1, ub[2] - 1, ub[3] + 1, ub[4] - 1, ub[5] + 1)
    L('=== %s %s (load + classifier setup %.1fs); crop box %s' % (robot, key, time.time() - t0, fmt_bb(cb)))
    # A: inside the regions
    for i, f in enumerate(regs):
        t1 = time.time()
        h = H['hA']
        n = nd_in = ne_in = ne_on = nd_on = 0
        bad = []
        for p in grid(region_bbox(f), h):
            dd, dp = region_dist(f, p)
            if dd > 0.0:
                continue
            n += 1
            sd, se = Cd.state(p), Ce.state(p)
            nd_in += sd == TopAbs_IN
            nd_on += sd == TopAbs_ON
            if se != TopAbs_OUT:
                ne_in += se == TopAbs_IN
                ne_on += se == TopAbs_ON
                if dp > 0.01 and len(bad) < 10:
                    bad.append('(%.3f, %.3f, %.3f) 19e %s depth %.4f' % (*p, NAME.get(se, se), dp))
        L('  A region %d "%s": %d points (h %.3f) in %.1fs' % (i, f['name'][:50], n, h, time.time() - t1))
        L('      19d IN %d, ON %d -> removed-volume estimate %.3f mm3 (region %.4f mm3, region grid estimate %.3f)' % (
            nd_in, nd_on, nd_in * h ** 3, region_volume(f), n * h ** 3))
        L('      19e IN %d, ON %d (deeper than 0.01 mm: %d) -> %s' % (ne_in, ne_on, len(bad),
          'cut complete: no 19e material inside the region' if not bad else 'MATERIAL LEFT INSIDE THE REGION: ' + '; '.join(bad)))
    # B: 1 mm shell around the regions; C: rest of the crop box
    for tag, h, sel, box in (('B shell 0..1 mm', H['hB'], lambda dd: 0.0 < dd <= 1.0, None), ('C crop box', H['hC'], lambda dd: dd > 1.0, cb)):
        t1 = time.time()
        n = 0
        diff_near, diff_far = [], []
        n_rem = n_add = 0
        maxd_rem = 0.0
        boxes = [box] if box else [(rb[0] - 1, rb[1] + 1, rb[2] - 1, rb[3] + 1, rb[4] - 1, rb[5] + 1) for rb in map(region_bbox, regs)]
        for bx in boxes:
            for p in grid(bx, h):
                dd, dp = reg_d(regs, p)
                if not sel(dd):
                    continue
                n += 1
                sd, se = Cd.state(p), Ce.state(p)
                if sd == se:
                    continue
                if sd == TopAbs_IN and se == TopAbs_OUT:
                    n_rem += 1
                    maxd_rem = max(maxd_rem, dd)
                elif sd == TopAbs_OUT and se == TopAbs_IN:
                    n_add += 1
                (diff_near if dd <= 0.01 else diff_far).append('(%.3f, %.3f, %.3f) 19d %s 19e %s dist %.4f' % (
                    *p, NAME.get(sd, sd), NAME.get(se, se), dd))
        L('  %s: %d points (h %.3f) in %.1fs; state differs at %d (within 0.01 mm of a region %d, farther %d); removed-type %d, added-type %d' % (
            tag, n, h, time.time() - t1, len(diff_near) + len(diff_far), len(diff_near), len(diff_far), n_rem, n_add))
        for s in diff_far[:15]:
            L('      DIFFERENT AWAY FROM THE REGION: ' + s)
L('done', L.t())
