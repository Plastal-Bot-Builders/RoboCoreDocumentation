"""Step 1: upper bridge vs the four Stage 11 M3x10 (bc robot), 19d (pc/before_19e) and 19e (pc), all in robot mm.
Per screw (t = distance from the head seat along the shank, 0..10; tip cone 9.7..10):
  core   r <= 1.2: Boolean Common (two seam angles) + axial rays + radial rays + axis-to-boundary distance;
  ring   r 1.25..1.5, t 0..10: Boolean (two seams) + axial-ray integration + radial-ray integration;
  shank  (real screw solid) x bridge as pc_check.py (thread mm3 / ring area);
  walls  radial rays (2D, per slice) + B-rep face-to-face distances (3D) from the thread-ring cylinder and the pilot faces;
  pilot  B-rep cylinder axes r~1.25 near the screw + circle fits of the radial-ray hole-wall hits;
  19d->19e removed material: Boolean Cut (both ways) + radial-ray interval difference; net sections of the pad.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I s1_bridge.py"""
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/bridge/')
from common import *
import time
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder

T0 = time.time()
L = 10.0
RA = math.pi * (1.5 ** 2 - 1.25 ** 2)
RES = {'ring_area_mm2': RA, 'L': L, 'screws': {}}


def log(*a):
    print(*a, flush=True)


class Cls:
    """one classifier per solid, re-used with Perform."""
    def __init__(self, shape):
        sols = shape.Solids()
        self.cls = [BRepClass3d_SolidClassifier(s.wrapped) for s in sols]

    def inside(self, p, tol=1e-7):
        g = gp_Pnt(*p)
        for c in self.cls:
            c.Perform(g, tol)
            if c.State() == TopAbs_IN:
                return True
        return False


class Ray:
    def __init__(self, shape):
        self.ints = IntCurvesFace_ShapeIntersector()
        self.ints.Load(shape.wrapped, 1e-7)
        self.cl = Cls(shape)

    def intervals(self, P, d, w0, w1):
        self.ints.Perform(gp_Lin(gp_Pnt(*P), gp_Dir(*d)), w0, w1)
        ws = sorted(set(round(self.ints.WParameter(i), 7) for i in range(1, self.ints.NbPnt() + 1)))
        pts = [w0] + [w for w in ws if w0 < w < w1] + [w1]
        out = []
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            if b - a < 1e-6:
                continue
            wm = 0.5 * (a + b)
            if self.cl.inside(tuple(P[k] + wm * d[k] for k in range(3))):
                if out and abs(out[-1][1] - a) < 1e-6:
                    out[-1] = (out[-1][0], b)
                else:
                    out.append((a, b))
        return out


def clip_len(iv, a, b):
    return sum(max(0.0, min(y, b) - max(x, a)) for x, y in iv)


def clip_area(iv, r0, r1):
    """integral of r dr over the material intervals clipped to r0..r1."""
    s = 0.0
    for x, y in iv:
        x2, y2 = max(x, r0), min(y, r1)
        if y2 > x2:
            s += 0.5 * (y2 * y2 - x2 * x2)
    return s


def circle_fit(pts):
    """Kasa fit: a^2+b^2 + D a + E b + F = 0; returns centre, radius, rms residual."""
    n = len(pts)
    if n < 5:
        return None
    S = [[0.0] * 3 for _ in range(3)]
    v = [0.0] * 3
    for a, b in pts:
        row = (a, b, 1.0)
        rhs = -(a * a + b * b)
        for i in range(3):
            v[i] += row[i] * rhs
            for j in range(3):
                S[i][j] += row[i] * row[j]
    # solve 3x3
    M = [S[i] + [v[i]] for i in range(3)]
    for c in range(3):
        p = max(range(c, 3), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(4):
                    M[r][k] -= f * M[c][k]
    D, E, F = (M[i][3] / M[i][i] for i in range(3))
    ca, cb = -D / 2, -E / 2
    R = math.sqrt(max(0.0, ca * ca + cb * cb - F))
    rms = math.sqrt(sum((math.hypot(a - ca, b - cb) - R) ** 2 for a, b in pts) / n)
    return ca, cb, R, rms


def surf(f):
    a = BRepAdaptor_Surface(f.wrapped)
    return a, a.GetType()


def is_hole_cyl(f, S, u, rmax=1.6, dmax=0.35):
    a, ty = surf(f)
    if ty != GeomAbs_Cylinder:
        return None
    c = a.Cylinder()
    d = c.Axis().Direction()
    if abs(abs(d.X() * u[0] + d.Y() * u[1] + d.Z() * u[2]) - 1.0) > 1e-6 or c.Radius() > rmax:
        return None
    l = c.Axis().Location()
    w = (l.X() - S[0], l.Y() - S[1], l.Z() - S[2])
    along = sum(w[i] * u[i] for i in range(3))
    perp = [w[i] - along * u[i] for i in range(3)]
    off = math.sqrt(sum(p * p for p in perp))
    if off > dmax:
        return None
    return dict(r=c.Radius(), loc=(l.X(), l.Y(), l.Z()), dir=(d.X(), d.Y(), d.Z()), off=off, perp=perp)


def is_axial_plane(f, u):
    a, ty = surf(f)
    if ty != GeomAbs_Plane:
        return False
    n = a.Plane().Axis().Direction()
    return abs(abs(n.X() * u[0] + n.Y() * u[1] + n.Z() * u[2]) - 1.0) < 1e-6


def fdesc(f):
    a, ty = surf(f)
    b = f.BoundingBox()
    bb = 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
    if ty == GeomAbs_Cylinder:
        c = a.Cylinder()
        l, d = c.Axis().Location(), c.Axis().Direction()
        return 'cyl r%.3f axis(%.3f,%.3f,%.3f)/(%.0f,%.0f,%.0f) %s' % (c.Radius(), l.X(), l.Y(), l.Z(), d.X(), d.Y(), d.Z(), bb)
    if ty == GeomAbs_Plane:
        n = a.Plane().Axis().Direction()
        return 'plane n(%.0f,%.0f,%.0f) %s' % (n.X(), n.Y(), n.Z(), bb)
    return 'type %s %s' % (ty, bb)


def lateral_face(c):
    for f in c.Faces():
        if surf(f)[1] == GeomAbs_Cylinder:
            return f
    return None


def compound(shapes):
    comp = TopoDS_Compound()
    bld = BRep_Builder()
    bld.MakeCompound(comp)
    for s in shapes:
        bld.Add(comp, s.wrapped)
    return cq.Shape.cast(comp)


# ---------- screw solids (pc_check.py split: head native z >= 0, shank z < 0) ----------
SCR = cq.importers.importStep(HWD + 'Screw_ISO7380_M3x10_button.step').val()
_b = SCR.BoundingBox()
HEAD = SCR.intersect(cq.Solid.makeBox(20, 20, _b.zmax + 1, cq.Vector(-10, -10, 0)))
SHANK = SCR.intersect(cq.Solid.makeBox(20, 20, -_b.zmin + 1, cq.Vector(-10, -10, _b.zmin - 1)))
log('screw: L %.3f, head vol %.3f, shank vol %.3f' % (-_b.zmin, HEAD.Volume(), SHANK.Volume()))
RZ = gp_Trsf()
RZ.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(17.0))


def screw_solids(h):
    t = trsf_from(h['world'])
    t2 = gp_Trsf()
    t2.Multiply(t)
    t2.Multiply(RZ)
    return (apply(HEAD, t), apply(SHANK, t)), (apply(HEAD, t2), apply(SHANK, t2))


BR = {}
for st in ('19d', '19e'):
    br, tj = load_part(st, 'upper_bridge')
    BR[st] = br
    log('%s upper bridge: vol %.4f (json %.4f), solids %d, faces %d' % (st, br.Volume(), tj['volume_mm3'], len(br.Solids()), len(br.Faces())))
RES['bridge_volume'] = {st: BR[st].Volume() for st in BR}
RES['bridge_volume_diff_19d_minus_19e'] = BR['19d'].Volume() - BR['19e'].Volume()

TST = [0.05 + 0.1 * i for i in range(110)]          # radial-ray stations t 0.05..10.95
THS = [1.0 + 2.0 * j for j in range(180)]           # 1, 3, ..., 359 deg
WMAX = 6.5

for lab in LABELS:
    R_s = {}
    radial = {}
    for st in ('19d', '19e'):
        h = [x for x in screws(st) if x['label'] == lab][0]
        S, u, e1, e2 = axis_of(h)
        br = BR[st]
        bx = screw_box(S, u, rad=7.0, t0=-4.0, t1=13.0)
        bc = crop(br, *bx)
        ray = Ray(bc)
        r = dict(seat=S, dir=u)
        log('=== %s %s  seat (%.3f, %.3f, %.3f) dir (%+.0f, %+.0f, %+.0f); crop vol %.3f solids %d   [%.0f s]' % (
            st, lab, S[0], S[1], S[2], u[0], u[1], u[2], bc.Volume(), len(bc.Solids()), time.time() - T0))

        # ---- 1. core
        r['core_bool_t0_10'] = [common_vol(bc, cyl_along(S, u, 1.2, 0.0, L, rot)) for rot in (0.0, 17.0)]
        r['core_bool_t0.1_9.9'] = [common_vol(bc, cyl_along(S, u, 1.2, 0.1, L - 0.1, rot)) for rot in (0.0, 17.0)]
        core_rays = []
        for rr in (0.0, 0.3, 0.6, 0.9, 1.05, 1.15, 1.2):
            for a in ([0.0] if rr == 0 else [3.0 * k for k in range(120)]):
                iv = ray.intervals(pt(S, u, e1, e2, 0.0, rr, a), u, -0.5, L + 0.5)
                ln = clip_len(iv, 0.0, L)
                if ln > 1e-6:
                    core_rays.append((rr, a, ln, [(round(x, 3), round(y, 3)) for x, y in iv if y > 0 and x < L]))
        r['core_axial_rays_with_material'] = len(core_rays)
        r['core_axial_max_len'] = max([c[2] for c in core_rays], default=0.0)
        r['core_axial_examples'] = core_rays[:6]
        if core_rays:
            ts = [x for c in core_rays for iv in c[3] for x in iv]
            r['core_axial_t_range'] = (max(0.0, min(ts)), min(L, max(ts)))
        ax_edge = BRepBuilderAPI_MakeEdge(gp_Pnt(*S), gp_Pnt(*[S[i] + L * u[i] for i in range(3)])).Edge()
        dd, p1, p2 = dist_pts(ax_edge, compound(bc.Faces()))
        r['axis_to_boundary'] = dd
        r['axis_to_boundary_at_t'] = sum((p1[i] - S[i]) * u[i] for i in range(3)) if p1 else None
        r['axis_mid_inside'] = ray.cl.inside(tuple(S[i] + 0.5 * L * u[i] for i in range(3)))
        log('  core r<=1.2: Boolean t0..10 %s mm3, t0.1..9.9 %s mm3; axial rays with material %d (max %.3f mm, %s); axis-to-boundary %.4f mm at t %.3f (axis mid in material: %s)' % (
            ['%.4f' % v for v in r['core_bool_t0_10']], ['%.4f' % v for v in r['core_bool_t0.1_9.9']], len(core_rays),
            r['core_axial_max_len'], r.get('core_axial_t_range'), dd, r['axis_to_boundary_at_t'] or -1, r['axis_mid_inside']))

        # ---- 2. ring
        r['ring_bool'] = [common_vol(bc, ring_along(S, u, 1.25, 1.5, 0.0, L, rot)) for rot in (0.0, 17.0)]
        NR, NTH = 10, 360
        dr, dth = 0.025, 2 * math.pi / NTH
        V = 0.0
        tmin, tmax = 99.0, -99.0
        for i in range(NR):
            rr = 1.25 + (i + 0.5) * dr
            for j in range(NTH):
                a = (j + 0.5) * 360.0 / NTH
                iv = ray.intervals(pt(S, u, e1, e2, 0.0, rr, a), u, -0.5, L + 0.5)
                ln = clip_len(iv, 0.0, L)
                V += ln * rr * dr * dth
                for x, y in iv:
                    if y > 0 and x < L:
                        tmin, tmax = min(tmin, max(x, 0.0)), max(tmax, min(y, L))
        r['ring_axial'] = V
        r['ring_t_range'] = (tmin, tmax)
        (hd, sh), (hd2, sh2) = screw_solids(h)
        r['shank_bool'] = [common_vol(bc, sh), common_vol(bc, sh2)]
        r['head_bool'] = [common_vol(bc, hd), common_vol(bc, hd2)]
        r['head_dist'] = dist(hd, bc)
        log('  ring r1.25..1.5 t0..10: Boolean %s mm3, axial-ray integral %.4f mm3, ring material t %.3f..%.3f; real shank x bridge %s mm3; head x bridge %s, head-bridge distance %.3f' % (
            ['%.4f' % v for v in r['ring_bool']], V, tmin, tmax, ['%.4f' % v for v in r['shank_bool']], ['%.4f' % v for v in r['head_bool']], r['head_dist']))

        # ---- 3. radial rays (also used for the diff)
        rad = {}
        for t in TST:
            P = tuple(S[i] + t * u[i] for i in range(3))
            for a in THS:
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                d = tuple(ca * e1[i] + sa * e2[i] for i in range(3))
                rad[(round(t, 3), a)] = ray.intervals(P, d, 0.0, WMAX)
        radial[st] = rad
        dthr = math.radians(2.0)
        Vr = sum(clip_area(rad[(round(t, 3), a)], 1.25, 1.5) * dthr * 0.1 for t in TST if t < L for a in THS)
        Vc = sum(clip_area(rad[(round(t, 3), a)], 0.0, 1.2) * dthr * 0.1 for t in TST if t < L for a in THS)
        r['ring_radial'] = Vr
        r['core_radial'] = Vc
        # per-slice data
        prof = []
        wall_ring, wall_pilot = [], []
        for t in TST:
            if t > L:
                continue
            rows = [(a, rad[(round(t, 3), a)]) for a in THS]
            mat = [(a, iv) for a, iv in rows if iv]
            if not mat:
                continue
            r_open = min(iv[0][0] for a, iv in mat)
            ringA = sum(clip_area(iv, 1.25, 1.5) for a, iv in rows) * dthr
            circ15 = sum(1 for a, iv in rows if any(x <= 1.5 <= y for x, y in iv)) / len(rows)
            circ125 = sum(1 for a, iv in rows if any(x <= 1.2501 <= y for x, y in iv)) / len(rows)
            fits = [(iv[0][0] * math.cos(math.radians(a)), iv[0][0] * math.sin(math.radians(a))) for a, iv in mat if 0.01 < iv[0][0] < 2.0]
            fit = circle_fit(fits)
            for a, iv in mat:
                x, y = iv[0]
                if x < 1.5:                       # first material starts inside the ring: wall from the ring = y - 1.5
                    wall_ring.append((y - 1.5, t, a, x, y))
                if x > 0.01:
                    wall_pilot.append((y - x, t, a, x, y))
            prof.append((t, r_open, ringA, circ125, circ15, fit, len(fits)))
        r['profile'] = prof
        r['wall_ring_min'] = min(wall_ring) if wall_ring else None
        r['wall_pilot_min'] = min(wall_pilot) if wall_pilot else None
        # wall minima away from the breakout: rays whose first interval does not end on the bridge front face y = -24
        def not_front(w):
            _, t, a, x, y = w
            q = pt(S, u, e1, e2, t, y, a)
            return abs(q[1] - (-24.0)) > 1e-3
        wr2 = [w for w in wall_ring if not_front(w)]
        wp2 = [w for w in wall_pilot if not_front(w)]
        r['wall_ring_min_not_front'] = min(wr2) if wr2 else None
        r['wall_pilot_min_not_front'] = min(wp2) if wp2 else None
        def wtxt(w):
            if not w:
                return '-'
            q = pt(S, u, e1, e2, w[1], w[4], w[2])
            return '%.3f at t %.2f, angle %.0f (hole %.3f..%.3f; outer point y %.3f z %.3f)' % (w[0], w[1], w[2], w[3], w[4], q[1], q[2])
        log('  radial rays: ring integral %.4f mm3, core integral %.4f mm3' % (Vr, Vc))
        log('  2D wall from ring r1.5 (min over slices/angles): %s' % wtxt(r['wall_ring_min']))
        log('  2D wall from pilot surface: %s' % wtxt(r['wall_pilot_min']))
        log('  2D wall from ring, not ending on the front face y -24: %s' % wtxt(r['wall_ring_min_not_front']))
        log('  2D wall from pilot, not ending on the front face y -24: %s' % wtxt(r['wall_pilot_min_not_front']))
        # profile summary, compressed
        log('  slice profile (t: open radius, ring area mm2 [full %.4f], fraction of circumference in material at r1.25 / r1.5, fit centre dy dz r rms):' % RA)
        for (t, ro, rA, c125, c15, fit, nf) in prof:
            if abs((t * 10) % 5 - 0.5) < 1e-6 or 3.5 < t < 4.6 or t > 9.4:
                if fit:
                    q = pt(S, u, e1, e2, t, 0, 0)
                    cy = fit[0] * e1[1] + fit[1] * e2[1]
                    cz = fit[0] * e1[2] + fit[1] * e2[2]
                    ftxt = 'fit dy %+.4f dz %+.4f r %.4f rms %.4f (%d pts)' % (cy, cz, fit[2], fit[3], nf)
                else:
                    ftxt = 'no fit'
                log('     t %5.2f (x %7.2f): open r %.3f  ring %.4f  circ %.3f / %.3f  %s' % (t, S[0] + t * u[0], ro, rA, c125, c15, ftxt))

        # ---- 4. B-rep: pilot faces, candidate outside faces, face-to-face distances
        allf = br.Faces()
        x0, x1, y0, y1, z0, z1 = screw_box(S, u, rad=6.0, t0=2.0, t1=11.0)
        near = [f for f in allf if not (f.BoundingBox().xmax < x0 or f.BoundingBox().xmin > x1 or f.BoundingBox().ymax < y0 or
                                        f.BoundingBox().ymin > y1 or f.BoundingBox().zmax < z0 or f.BoundingBox().zmin > z1)]
        holes, cands = [], []
        for f in near:
            hc = is_hole_cyl(f, S, u)
            if hc:
                holes.append((f, hc))
            elif not is_axial_plane(f, u):
                cands.append(f)
        r['pilot_faces'] = []
        for f, hc in holes:
            b = f.BoundingBox()
            item = dict(r=hc['r'], axis_y=hc['loc'][1], axis_z=hc['loc'][2], offset=hc['off'], x_range=(b.xmin, b.xmax), area=f.Area())
            r['pilot_faces'].append(item)
            log('  hole face: r %.6f axis y %.6f z %.6f -> offset from the screw axis %.6f mm; x %.3f..%.3f; area %.3f' % (
                hc['r'], hc['loc'][1], hc['loc'][2], hc['off'], b.xmin, b.xmax, f.Area()))
        tr0, tr1 = r['ring_t_range']
        ringface = lateral_face(cyl_along(S, u, 1.5, max(tr0, 0.0), min(tr1, L)))
        hole_comp = compound([f for f, hc in holes]) if holes else None
        r['face_dist'] = []
        for f in cands:
            d_ring = dist(ringface, f)
            d_pil = dist(hole_comp, f) if hole_comp is not None else float('nan')
            r['face_dist'].append((d_ring, d_pil, fdesc(f)))
        r['face_dist'].sort()
        log('  3D distances to outside faces (thread-ring cylinder r1.5 over t %.2f..%.2f | pilot faces), nearest first:' % (tr0, tr1))
        for d_ring, d_pil, desc in r['face_dist'][:8]:
            log('     ring %.4f | pilot %.4f   %s' % (d_ring, d_pil, desc))
        # point-sampled 3D wall: points on r = 1.5 inside material, distance to all candidate faces
        cc = compound(cands)
        front = [f for f in cands if surf(f)[1] == GeomAbs_Plane and abs(abs(surf(f)[0].Plane().Axis().Direction().Y()) - 1) < 1e-6
                 and abs(f.BoundingBox().ymin + 24.0) < 1e-4 and abs(f.BoundingBox().ymax + 24.0) < 1e-4]
        cc2 = compound([f for f in cands if not any(f.wrapped.IsSame(g.wrapped) for g in front)])
        pmin2 = (99.0, None)
        pmin = (99.0, None)
        npt = nin = 0
        t = tr0 + 0.125
        while t < min(tr1, L):
            for k in range(72):
                a = 2.5 + 5.0 * k
                p = pt(S, u, e1, e2, t, 1.5, a)
                npt += 1
                if ray.cl.inside(p):
                    nin += 1
                    dd = dist(vertex(p), cc)
                    if dd < pmin[0]:
                        pmin = (dd, (round(t, 3), a))
                    dd2 = dist(vertex(p), cc2)
                    if dd2 < pmin2[0]:
                        pmin2 = (dd2, (round(t, 3), a))
            t += 0.25
        r['ring_points_inside'] = (nin, npt)
        r['ring_point_wall_min'] = pmin
        r['ring_point_wall_min_not_front'] = pmin2
        log('  point-sampled: %d of %d points on r1.5 inside material; their nearest outside face %.4f mm (t, angle %s); without the front face y -24 (%d faces): %.4f mm (t, angle %s)' % (
            nin, npt, pmin[0], pmin[1], len(front), pmin2[0], pmin2[1]))
        R_s[st] = r
        log('  [%.0f s]' % (time.time() - T0))

    # ---- 5. 19d -> 19e difference near this screw
    h = screws('19e')[LABELS.index(lab)]
    S, u, e1, e2 = axis_of(h)
    bx = screw_box(S, u, rad=7.0, t0=-4.0, t1=13.0)
    cd, ce = crop(BR['19d'], *bx), crop(BR['19e'], *bx)
    rem = cd.cut(ce)
    add = ce.cut(cd)
    diff = dict(crop_19d=cd.Volume(), crop_19e=ce.Volume(), removed_bool=rem.Volume(), added_bool=add.Volume())
    if rem.Volume() > 1e-6:
        rb = rem.BoundingBox()
        diff['removed_bbox'] = (rb.xmin, rb.xmax, rb.ymin, rb.ymax, rb.zmin, rb.zmax)
    # radial-ray difference (interval arithmetic along each ray)
    dthr = math.radians(2.0)
    vrem = vadd = 0.0
    rmax_rem, trange = 0.0, [99, -99]

    def iv_minus(A, B):
        out = []
        for x, y in A:
            segs = [(x, y)]
            for p, q in B:
                nxt = []
                for a, b in segs:
                    if q <= a or p >= b:
                        nxt.append((a, b))
                    else:
                        if p > a:
                            nxt.append((a, p))
                        if q < b:
                            nxt.append((q, b))
                segs = nxt
            out += [(a, b) for a, b in segs if b - a > 1e-6]
        return out
    for key, iv_d in radial['19d'].items():
        iv_e = radial['19e'][key]
        rm = iv_minus(iv_d, iv_e)
        ad = iv_minus(iv_e, iv_d)
        if rm:
            vrem += sum(0.5 * (b * b - a * a) for a, b in rm) * dthr * 0.1
            rmax_rem = max(rmax_rem, max(b for a, b in rm))
            trange = [min(trange[0], key[0]), max(trange[1], key[0])]
        if ad:
            vadd += sum(0.5 * (b * b - a * a) for a, b in ad) * dthr * 0.1
    diff.update(removed_radial=vrem, added_radial=vadd, removed_max_r_from_screw_axis=rmax_rem, removed_t_stations=trange)
    log('  19d -> 19e near %s: crop vol %.4f -> %.4f; Boolean removed %.4f, added %.4f mm3; radial-ray removed %.4f (r <= %.3f from the screw axis, t %s), added %.4f mm3; removed bbox %s' % (
        lab, diff['crop_19d'], diff['crop_19e'], diff['removed_bool'], diff['added_bool'], vrem, rmax_rem, trange, vadd,
        ('x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % diff['removed_bbox']) if 'removed_bbox' in diff else '-'))
    # net sections of the pad on planes normal to the screw axis (x const) and the horizontal plane through the axes
    secs = {}
    for xs in ([S[0] + tt * u[0] for tt in (3.95, 4.05, 4.25, 5.0, 7.0, 9.5)]):
        for st, c in (('19d', cd), ('19e', ce)):
            pl = cq.Face.makePlane(30, 30, cq.Vector(xs, S[1], S[2]), cq.Vector(1, 0, 0))
            try:
                a = c.intersect(pl).Area()
            except Exception:
                a = float('nan')
            secs.setdefault('x=%.2f' % xs, {})[st] = a
    for st, c in (('19d', cd), ('19e', ce)):
        pl = cq.Face.makePlane(30, 30, cq.Vector(S[0] + 7 * u[0], S[1], S[2]), cq.Vector(0, 0, 1))
        secs.setdefault('z=%.2f' % S[2], {})[st] = c.intersect(pl).Area()
        pl = cq.Face.makePlane(30, 30, cq.Vector(S[0] + 7 * u[0], S[1], S[2]), cq.Vector(0, 1, 0))
        secs.setdefault('y=%.2f' % S[1], {})[st] = c.intersect(pl).Area()
    diff['sections'] = secs
    log('  net sections of the pad crop (mm2, 19d -> 19e): ' + '; '.join('%s %.3f -> %.3f' % (k, v['19d'], v['19e']) for k, v in secs.items()))
    RES['screws'][lab] = dict(state=R_s, diff=diff)
    log('  [%.0f s]' % (time.time() - T0))

json.dump(RES, open(OUT + 's1_bridge_result.json', 'w'), indent=1, default=str)
log('done %.0f s' % (time.time() - T0))
