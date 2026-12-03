"""Stage 04 in-plane (plane-stress Q4, 1 mm) comparison of the old upright plate vs the new frame. Relative only."""
import json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
OPEN = {'A1': [(43.5, 22.0), (43.5, 40.0), (58.0, 40.0)], 'A2': [(48.0, 19.5), (59.5, 19.5), (59.5, 34.4)], 'B': [(45.0, 44.0), (59.5, 44.0), (59.5, 66.7)]}
POST = (38.0, 43.5, 26.0, 40.5); PIVOT = (64.0, 77.0)
DIAG = [(43.5, 22.0), (48.0, 19.5), (59.5, 34.4), (58.0, 40.0)]
HOLES = [(47.5, 56.0), (51.0, 62.0)]
d = json.load(open('s4_masks_chk.json')); Y0, Z0 = d['y0'], d['z0']
old = np.array(d['R'], bool).T          # rows z, cols y -> transpose to [y][z]
def inpoly(py, pz, poly):
    inside = False; n = len(poly)
    for i in range(n):
        (y1, z1), (y2, z2) = poly[i], poly[(i + 1) % n]
        if (z1 > pz) != (z2 > pz) and py < (y2 - y1) * (pz - z1) / (z2 - z1) + y1: inside = not inside
    return inside
new = old.copy()
ny, nz = new.shape
for i in range(ny):
    for j in range(nz):
        y, z = Y0 + i + 0.5, Z0 + j + 0.5
        if POST[0] < y < POST[1] and POST[2] < z < POST[3]: new[i, j] = True
        if inpoly(y, z, DIAG): new[i, j] = True
        if any(inpoly(y, z, p) for p in OPEN.values()): new[i, j] = False
        if any((y - hy)**2 + (z - hz)**2 < 1.7**2 for (hy, hz) in HOLES): new[i, j] = False
def q4_ke(E=1.0, nu=0.35, t=4.0):
    C = E / (1 - nu**2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]); K = np.zeros((8, 8)); g = [-1 / np.sqrt(3), 1 / np.sqrt(3)]
    for xi in g:
        for et in g:
            dN = np.array([[-(1 - et), (1 - et), (1 + et), -(1 + et)], [-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]]) / 4 * 2
            Bm = np.zeros((3, 8))
            for n in range(4): Bm[0, 2*n] = dN[0, n]; Bm[1, 2*n+1] = dN[1, n]; Bm[2, 2*n] = dN[1, n]; Bm[2, 2*n+1] = dN[0, n]
            K += Bm.T @ C @ Bm * 0.25 * t
    return K
KE = q4_ke()
def solve(m):
    ny, nz = m.shape; nid = -np.ones((ny + 1, nz + 1), int); els = np.argwhere(m)
    for i, j in els:
        for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): nid[i + di, j + dj] = 1
    idx = np.argwhere(nid >= 0); nid[tuple(idx.T)] = np.arange(len(idx)); nn = len(idx)
    rows, cols, vals = [], [], []
    for i, j in els:
        dof = np.array([[2 * nid[i + di, j + dj] + dd for dd in range(2)] for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]).ravel()
        rows.append(np.repeat(dof, 8)); cols.append(np.tile(dof, 8)); vals.append(KE.ravel())
    K = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(2 * nn, 2 * nn)).tocsc()
    yy = Y0 + idx[:, 0]; zz = Z0 + idx[:, 1]
    fixed = np.where((zz <= 14.5) | ((yy >= 38) & (yy <= 43.5) & (zz >= 22) & (zz <= 26)))[0]
    free = np.setdiff1d(np.arange(2 * nn), np.concatenate([2 * fixed, 2 * fixed + 1]))
    ring = np.where((np.hypot(yy - PIVOT[0], zz - PIVOT[1]) >= 2.3) & (np.hypot(yy - PIVOT[0], zz - PIVOT[1]) <= 4.6))[0]
    res = {}
    for case, (fy, fz) in (('A vertical (arm weight)', (0, -1)), ('B fore-aft (arm reach)', (1, 0)), ('C rearward', (-1, 0))):
        f = np.zeros(2 * nn); f[2 * ring] += fy / len(ring); f[2 * ring + 1] += fz / len(ring)
        u = np.zeros(2 * nn); u[free] = spl.spsolve(K[free][:, free], f[free]); res[case] = float(f @ u)
    return res, len(els)
ro, n_old = solve(old); rn, n_new = solve(new)
print('upright area: old %d mm2 (%.2f cm3 at 4 mm), new %d mm2 (%.2f cm3): %.1f %% less material' % (n_old, n_old * 4 / 1000, n_new, n_new * 4 / 1000, 100 * (1 - n_new / n_old)))
for c in ro: print('  %-26s compliance new/old = %.2f' % (c, rn[c] / ro[c]))
# ascii of the new mask
rows = []
for j in range(nz - 1, -1, -1):
    z = Z0 + j
    if z % 2: continue
    rows.append('z %2d |%s|' % (z, ''.join('#' if new[i, j] else '.' for i in range(ny))))
open('s4_fe_newmask_v3.txt', 'w').write('\n'.join(rows))
print('\n'.join(rows[:40]))
