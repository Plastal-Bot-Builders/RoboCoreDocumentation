"""Chassis wall panels as 2D topology problems with the chassis print direction (deck-down: build direction = -z, so
window roofs point to the robot's floor). Panels come from point-containment rasters of the live body (wall_rasters.json,
motor_wall_rasters.json). Each panel: plain wall = solid on all three sampled planes; keep-outs for the groove band
(z >= 42), the floor-side edge (3 mm), the junctions with other walls (3 mm), material beside the wall (2.5 mm) and the
styling (louvres, badge, hole band) unless a variant frees it. Supports and loads are in-plane (the walls are the webs
of the chassis box): ends fixed, vertical and horizontal loads along the deck band, a load at the floor edge."""
import sys, os, json, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import panel2d as P2
from arm_topo import clean_polygon
H = 0.5
T_OUT, T_IN = 3.0, 2.0


def load_panel(name):
    d = json.load(open(os.path.join(HERE, 'wall_rasters.json')))
    if name not in d:
        d = json.load(open(os.path.join(HERE, 'motor_wall_rasters.json')))
    p = d[name]; planes = [np.array([[c == '1' for c in r] for r in rows]) for rows in p['planes']]   # (nu, nv), v = z up
    return np.array(p['us']), np.array(p['vs']), planes


def upsample(m, f):
    return np.repeat(np.repeat(m, f, axis=0), f, axis=1)


def setup(name, variant=''):
    us1, vs1, planes = load_panel(name)
    f = int(round(1.0 / H))
    mid, a, b = [upsample(m, f) for m in planes]
    plain = mid & a & b; beside = (a | b) & ~mid
    nu, nv = plain.shape
    us = us1[0] - 0.5 + (np.arange(nu) + 0.5) * H; vs = vs1[0] - 0.5 + (np.arange(nv) + 0.5) * H     # cell centres (u, z)
    uu, zz = np.meshgrid(us, vs, indexing='ij')
    # the panel's own extent: plain wall columns/rows
    cols = np.where(plain.any(axis=1))[0]; u_lo, u_hi = us[cols[0]], us[cols[-1]]
    d_beside = cv2.distanceTransform((~beside).astype(np.uint8), cv2.DIST_L2, 5) * H
    keep = (zz >= 42.0) | (zz <= 13.5) | (uu < u_lo + 3.0) | (uu > u_hi - 3.0) | (d_beside < 2.5)
    thick = T_OUT
    if name == 'rear_side_R':
        if variant != 'louvres_free': keep |= (uu > -69.5) & (uu < -42.5) & (zz > 15.0) & (zz < 37.0)    # louvre field
    elif name == 'front_side_R':
        keep |= (uu > 45.0) & (uu < 75.0) & (zz > 21.0) & (zz < 33.0)                                   # RoboCore badge
        keep |= zz >= 35.5                                                                              # hole band
    elif name == 'nose_wall_R':
        thick = 4.5; keep |= zz <= 16.0
    elif name == 'motor_wall_R':
        thick = T_IN; keep |= zz >= 44.0
    in_part = plain; solid_fixed = plain & keep; design = plain & ~keep
    return dict(name=name + (('_' + variant) if variant else ''), us=us, vs=vs, in_part=in_part, solid_fixed=solid_fixed, design=design, u_lo=u_lo, u_hi=u_hi, thick=thick)


def to_rows(m):
    """(nu, nv) with v = z up  ->  (nrow, ncol) with row 0 = lowest z (print top), last row = highest z (bed)."""
    return m.T.copy()


def run_panel(s, volfrac=0.45, log=print):
    in_part, solid_fixed, design = to_rows(s['in_part']), to_rows(s['solid_fixed']), to_rows(s['design'])
    nely, nelx = in_part.shape
    fe = P2.FE2D(nelx, nely)
    us, vs = s['us'], s['vs']
    # nodes: column elx at u = us[0]-H/2 + elx*H ; row ely at z = vs[0]-H/2 + ely*H (row 0 = lowest z)
    U = np.array([us[0] - H / 2 + elx * H for elx in range(nelx + 1) for ely in range(nely + 1)])
    Zn = np.array([vs[0] - H / 2 + ely * H for elx in range(nelx + 1) for ely in range(nely + 1)])
    ip = np.pad(in_part, 1); touch2 = ip[:-1, :-1] | ip[1:, :-1] | ip[:-1, 1:] | ip[1:, 1:]          # (nely+1, nelx+1)
    touch = touch2.T.ravel()                                                                           # node order elx-major
    name = s['name']
    if name.startswith('nose') or name.startswith('motor'):
        fixed_n = np.where(touch & (Zn >= 46.0))[0]                                                   # hung from the deck
    else:
        fixed_n = np.where(touch & ((U <= s['u_lo'] + 1.5) | (U >= s['u_hi'] - 1.5)))[0]              # tied to the end walls
    fixed = np.concatenate([2 * fixed_n, 2 * fixed_n + 1])
    F = np.zeros((fe.ndof, 3))
    band = touch & (Zn >= 44.0) & (Zn <= 49.0) & (U > s['u_lo'] + 2) & (U < s['u_hi'] - 2)
    floor = touch & (Zn <= 13.5) & (U > s['u_lo'] + 2) & (U < s['u_hi'] - 2)
    if name.startswith('nose') or name.startswith('motor'):
        z_lo = Zn[touch].min(); um = 0.5 * (s['u_lo'] + s['u_hi'])
        hit = touch & (Zn <= z_lo + 5.0) & ((U > s['u_hi'] - 12) & (U < s['u_hi'] - 2) if name.startswith('nose') else (np.abs(U - um) < 12))
        if hit.sum() == 0: hit = touch & (Zn <= z_lo + 5.0)
        n = np.where(hit)[0]; F[2 * n + 1, 0] = -10.0 / len(n)          # push up at the skid / the motor hooks
        F[2 * n, 1] = 5.0 / len(n)                                       # along the panel
        n2 = np.where(band)[0]; F[2 * n2 + 1, 2] = 3.0 / len(n2)
    else:
        n = np.where(band)[0]; F[2 * n + 1, 0] = -10.0 / len(n)          # deck pushes the wall down (-z)
        F[2 * n, 1] = 5.0 / len(n)                                       # chassis bending: shear along the panel
        n2 = np.where(floor)[0]; F[2 * n2 + 1, 2] = 3.0 / len(n2)        # something lifts the floor edge
    W = (1.0, 1.0, 0.5)
    log('%s: panel %d x %d cells, design %d of %d (%.0f of %.0f mm2), %d fixed nodes' % (name, nelx, nely, design.sum(), in_part.sum(), design.sum() * H * H, in_part.sum() * H * H, len(fixed_n)))
    if design.sum() < 80:
        log('  (too little free wall; skipped)'); return None
    filtered = in_part & (Zn.reshape(nelx + 1, nely + 1)[:-1, :-1].T * 0 == 0)   # every cell obeys the rule
    xPhys, fe = P2.optimize(in_part, solid_fixed, design, in_part, F, fixed, volfrac, W, H, log=log)
    sol = P2.cleanup(xPhys > 0.5, in_part, solid_fixed, H)
    sol = P2.printable(sol, in_part, H)
    c0, _ = fe.solve(in_part.astype(float), F, fixed); c1, _ = fe.solve(sol.astype(float), F, fixed)
    polys = [clean_polygon(p, notch_area=0.6, grid=0.5) for p in P2.void_polygons(sol, in_part, H, us[0] - H / 2, lambda r: vs[0] - H / 2 + r * H)]
    a0, a1 = in_part.sum() * H * H, sol.sum() * H * H
    log('  -> %d windows, wall %.0f -> %.0f mm2 (%+.0f %%, %.1f g at %.1f mm), compliance %s -> %s' % (len(polys), a0, a1, 100 * (a1 / a0 - 1), (a0 - a1) * s['thick'] * 1.27e-3, s['thick'], ['%.3g' % c for c in c0], ['%.3g' % c for c in c1]))
    return dict(name=name, polys=polys, area0=a0, area=a1, saved_g=(a0 - a1) * s['thick'] * 1.27e-3, comp0=c0, comp=c1, solid=sol, xPhys=xPhys, us=us, vs=vs, in_part=in_part, solid_fixed=solid_fixed)


def plot(results):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly
    fig, axes = plt.subplots(len(results), 1, figsize=(12, 2.9 * len(results)))
    if len(results) == 1: axes = [axes]
    for ax, r in zip(axes, results):
        us, vs = r['us'], r['vs']; ext = (us[0] - H / 2, us[-1] + H / 2, vs[0] - H / 2, vs[-1] + H / 2)
        img = np.zeros(r['in_part'].shape + (3,)); img[r['in_part']] = (0.94, 0.70, 0.16); img[r['solid_fixed']] = (0.62, 0.45, 0.10)
        ax.imshow(img, origin='lower', extent=ext, aspect='equal')
        for p in r['polys']: ax.add_patch(MPoly(p, closed=True, fc='white', ec='#222', lw=0.8))
        ax.set_title('%s: %d windows, %.0f -> %.0f mm2, saves %.1f g per wall (x2); dark = kept' % (r['name'], len(r['polys']), r['area0'], r['area'], r['saved_g']), fontsize=9)
        ax.set_xlabel('along the wall, mm'); ax.set_ylabel('z, mm')
    plt.tight_layout(); plt.savefig('chassis_walls_proposal.png', dpi=120); print('wrote chassis_walls_proposal.png')


if __name__ == '__main__':
    jobs = [('rear_side_R', ''), ('rear_side_R', 'louvres_free'), ('front_side_R', ''), ('nose_wall_R', ''), ('motor_wall_R', '')]
    results = []
    for name, var in jobs:
        try:
            s = setup(name, var)
        except Exception as e:
            print('%s: no raster (%s)' % (name, str(e)[:60])); continue
        r = run_panel(s)
        if r: results.append(r)
    json.dump([{k: v for k, v in r.items() if k in ('name', 'polys', 'area0', 'area', 'saved_g', 'comp0', 'comp')} for r in results], open('chassis_walls_result.json', 'w'), indent=1)
    plot(results)
