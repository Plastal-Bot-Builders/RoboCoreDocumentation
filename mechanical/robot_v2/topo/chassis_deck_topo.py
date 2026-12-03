"""Topology optimization of the chassis deck (the bed face, 2.5 mm): through-windows between the walls that carry it.
Geometry comes from a point-containment raster of the live Fusion body (chassis_state.json, 1 mm, four heights), so
Fred's hand edits are in. Keep-out: 13 mm inside the outline (bus clip tabs and the groove band), 2.5 mm round every
wall below, 3 mm round every existing opening, the front dock/sonar region, the line-sensor and board bosses.
Supports: deck nodes over wall material at z 44. Loads: a 20 N hand on the centre, 10 N at the rear, 10 N at the front."""
import sys, os, json, math, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import topo3d as T3
from arm_topo import clean_polygon

H = 1.25; T = 2.5
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chassis_state.json')))
xs1, ys1 = np.array(d['xs']), np.array(d['ys'])
def raster(z): return np.array([[c == '1' for c in r] for r in d['rasters'][z]])      # (nx1, ny1) at 1 mm
deck1, walls1 = raster('50.75'), raster('44.00')


def resample(m, xs, ys):
    ix = np.clip(np.round(xs - xs1[0]).astype(int), 0, len(xs1) - 1); iy = np.clip(np.round(ys - ys1[0]).astype(int), 0, len(ys1) - 1)
    return m[np.ix_(ix, iy)]


def build():
    X0, Y0 = xs1[0] - 0.5, ys1[0] - 0.5
    nx, ny = int(math.ceil(len(xs1) / H)), int(math.ceil(len(ys1) / H))
    xs = X0 + (np.arange(nx) + 0.5) * H; ys = Y0 + (np.arange(ny) + 0.5) * H
    deck = resample(deck1, xs, ys); walls = resample(walls1, xs, ys)
    xx, yy = np.meshgrid(xs, ys, indexing='ij')
    # distance from the outside of the deck outline (holes filled) and from the holes
    filled = cv2.morphologyEx(deck.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(filled.T.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    outer = np.zeros(filled.T.shape, np.uint8); cv2.drawContours(outer, cnts, -1, 1, -1); outer = outer.T.astype(bool)
    d_out = cv2.distanceTransform(outer.astype(np.uint8), cv2.DIST_L2, 5) * H
    holes = outer & ~deck
    d_hole = cv2.distanceTransform((~holes).astype(np.uint8), cv2.DIST_L2, 5) * H
    d_wall = cv2.distanceTransform((~walls).astype(np.uint8), cv2.DIST_L2, 5) * H
    keep = (d_out < 13.0) | (d_hole < 3.0) | (d_wall < 2.5) | (yy > 36.0)
    for (cx, cy, r) in ((-25.8, 40, 7), (25.8, 40, 7), (-28.5, -38, 7), (28.5, -38, 7), (-28.5, 24.5, 7), (28.5, 24.5, 7)):
        keep |= np.hypot(xx - cx, yy - cy) < r
    in_part = deck; solid_fixed = deck & keep; design = deck & ~keep
    return xs, ys, in_part, solid_fixed, design, walls, (X0, Y0)


def run(volfrac=0.5, iters=60, log=print):
    xs, ys, in_part, solid_fixed, design, walls, (X0, Y0) = build()
    nx, ny = in_part.shape; nz = int(round(T / H))
    grid = T3.Grid(nx, ny, nz, H, (X0, Y0, 49.5))
    log('deck grid %d x %d x %d (%.2f mm), %d dofs, design %d of %d cells (%.0f of %.0f mm2)' % (nx, ny, nz, H, grid.ndof, design.sum(), in_part.sum(), design.sum() * H * H, in_part.sum() * H * H))
    X, Y, Z = grid.node_xyz()
    ip = np.pad(in_part, 1); touch2 = ip[:-1, :-1] | ip[1:, :-1] | ip[:-1, 1:] | ip[1:, 1:]
    wp = np.pad(walls, 1); over_wall = wp[:-1, :-1] | wp[1:, :-1] | wp[:-1, 1:] | wp[1:, 1:]
    touch = np.repeat(touch2.ravel(), nz + 1); over = np.repeat(over_wall.ravel(), nz + 1)
    fixed_nodes = np.where(touch & over)[0]
    fixed = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])
    top = (Z > 49.5 + T - 0.01)
    sp = np.pad(solid_fixed, 1); over_keep = sp[:-1, :-1] | sp[1:, :-1] | sp[:-1, 1:] | sp[1:, 1:]
    keepn = np.repeat(over_keep.ravel(), nz + 1)
    F = np.zeros((grid.ndof, 3))
    # loads only on nodes of material that always stays (bosses, bands, rings): a hand on the board and the deck
    # centre, a lift at the rear band, a push on the front wings
    sel = [touch & top & keepn & (np.abs(X) < 45) & (Y > -60) & (Y < 30), touch & top & keepn & (Y < -62), touch & top & keepn & (Y > 24) & (Y < 36) & (np.abs(X) > 30)]
    for c, (s, f) in enumerate(zip(sel, (20.0, 10.0, 10.0))):
        n = np.where(s)[0]; F[3 * n + 2, c] = -f / len(n)
    W = (1.0, 0.5, 0.5)
    for c in range(3): F[:, c] *= W[c]
    log('fixed dofs %d, load nodes %s' % (len(fixed), [int(s.sum()) for s in sel]))
    ex, ey = grid.col
    t0 = time.time(); comps0, _, _ = grid.solve(in_part[ex, ey].astype(float), F, fixed); log('full deck compliance %s (%.0f s per solve)' % (['%.4g' % c for c in comps0], time.time() - t0))
    xPhys = T3.optimize_plate(grid, in_part, solid_fixed, design, F, fixed, volfrac, [1.0] * 3, iters=iters, rmin_cells=2.0, log=log)
    s = T3.cleanup2d(xPhys > 0.5, in_part, solid_fixed, 2.0 / H, 4.0 / H)
    comps, _, _ = grid.solve(s[ex, ey].astype(float), F, fixed)
    E, t_mm = 2000.0, T
    log('deflection under the 20 N hand (worst loaded node): full %.3f mm, optimized %.3f mm' % (comps0[0] / 20.0 / (E * H), comps[0] / 20.0 / (E * H)))
    polys = [clean_polygon(p, notch_area=1.0, grid=0.5) for p in T3.void_polys(s, in_part, grid, eps_mm=0.5, min_area_mm2=25.0)]
    a0, a1 = in_part.sum() * H * H, s.sum() * H * H
    log('deck %.0f -> %.0f mm2 (%+.0f %%, %.1f -> %.1f g solid); compliance %s -> %s; %d windows' % (a0, a1, 100 * (a1 / a0 - 1), a0 * T * 1.27e-3, a1 * T * 1.27e-3, ['%.4g' % c for c in comps0], ['%.4g' % c for c in comps], len(polys)))
    json.dump(dict(polys=polys, area0=a0, area=a1, comp0=comps0, comp=comps), open('chassis_deck_result.json', 'w'), indent=1)
    np.savez('chassis_deck_layout.npz', xPhys=xPhys, solid=s, in_part=in_part, solid_fixed=solid_fixed, design=design, xs=xs, ys=ys)
    return polys


if __name__ == '__main__':
    if 'test' in sys.argv:
        xs, ys, in_part, solid_fixed, design, walls, (X0, Y0) = build()
        nx, ny = in_part.shape; nz = int(round(T / H)); grid = T3.Grid(nx, ny, nz, H, (X0, Y0, 49.5))
        print('grid', nx, ny, nz, 'dofs', grid.ndof, 'design', design.sum(), 'of', in_part.sum())
        ex, ey = grid.col; X, Y, Z = grid.node_xyz()
        fixed_nodes = np.where(Y < Y0 + 2)[0]; fixed = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])
        F = np.zeros((grid.ndof, 1)); F[2::3, 0] = -1e-4
        t = time.time(); grid.solve(in_part[ex, ey].astype(float), F, fixed); print('one solve %.1f s' % (time.time() - t))
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        img = np.zeros(in_part.shape + (3,)); img[in_part] = (0.94, 0.70, 0.16); img[solid_fixed] = (0.55, 0.40, 0.08); img[walls & in_part] = (0.2, 0.2, 0.2)
        plt.figure(figsize=(7, 7)); plt.imshow(np.transpose(img, (1, 0, 2)), origin='lower', extent=(xs[0], xs[-1], ys[0], ys[-1])); plt.title('deck: light = design region, dark = keep-out, black = walls below'); plt.savefig('chassis_deck_domain.png', dpi=110); print('wrote chassis_deck_domain.png')
    else:
        run()
