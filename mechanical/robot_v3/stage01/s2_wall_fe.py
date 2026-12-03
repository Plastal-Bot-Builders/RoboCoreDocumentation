"""2D plane-stress comparison of one motor wall: old plate with three windows vs the Stage 02 side frame.
1 mm Q4 elements, E = 1, nu = 0.35, thickness 4; bottom 1.5 mm fixed (root in the floor); loads at the two motor bolt
holes (y -20, z 19.1 / 36.9): case A vertical (motor weight / bump), case B fore-aft (drive reaction), case C a moment
pair (torque about the shaft: +F at the upper bolt, -F at the lower). Ratios only."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
Y0, Y1, Z0, Z1 = -50.0, 33.0, 14.5, 52.0
def inpoly(py, pz, poly):
    ins = False; n = len(poly)
    for i in range(n):
        y0, z0 = poly[i]; y1, z1 = poly[(i + 1) % n]
        if (z0 > pz) != (z1 > pz) and py < (y1 - y0) * (pz - z0) / (z1 - z0 + 1e-12) + y0: ins = not ins
    return ins
def mask(new):
    ny, nz = int(Y1 - Y0), int(Z1 - Z0); m = np.ones((ny, nz), bool)
    for i in range(ny):
        for j in range(nz):
            y, z = Y0 + i + 0.5, Z0 + j + 0.5
            if y < -48 and z > 50: m[i, j] = False
            if (abs(y + 20) < 1.7 and (abs(z - 19.1) < 1.7 or abs(z - 36.9) < 1.7)): m[i, j] = False   # bolt holes
            if not new:
                if 24 < z < 40 and (-46 < y < -27 or -13 < y < 9 or 13 < y < 29): m[i, j] = False
            else:
                if 24 < z < 40 and (-46 < y < -27 or -13 < y < 9 or 13 < y < 29): m[i, j] = False
                if -45 < y < -27 and 21 < z < 24.5: m[i, j] = False
                if -45 < y < -38 and 39.5 < z < 46: m[i, j] = False
                if -38 < y < -27 and 39.5 < z < 41: m[i, j] = False
                if -13 < y < 29 and 21 < z < 24.5: m[i, j] = False
                if -13 < y < 29 and 39.5 < z < 46: m[i, j] = False
                if 8.5 < y < 13.5 and 23.5 < z < 40.5: m[i, j] = False
                for poly in ([(-47.5, 20), (-45, 20), (-45, 47), (-47.5, 47)], [(-48.1, 20), (-41.9, 20), (-23.9, 47), (-30.1, 47)], [(-17.1, 20), (-10.6, 20), (12.1, 47), (5.6, 47)], [(26.6, 20), (33.1, 20), (10.4, 47), (3.9, 47)]):
                    if inpoly(y, z, poly): m[i, j] = True
    return m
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
        dof = np.array([[2 * nid[i + di, j + dj] + d for d in range(2)] for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]).ravel()
        rows.append(np.repeat(dof, 8)); cols.append(np.tile(dof, 8)); vals.append(KE.ravel())
    K = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(2 * nn, 2 * nn)).tocsc()
    yy = Y0 + idx[:, 0]; zz = Z0 + idx[:, 1]
    fixed = np.where(zz < Z0 + 1.6)[0]; free = np.setdiff1d(np.arange(2 * nn), np.concatenate([2 * fixed, 2 * fixed + 1]))
    lo = np.where((abs(yy + 20) < 2.5) & (abs(zz - 19.1) < 2.5) & m[np.clip(idx[:, 0], 0, ny - 1), np.clip(idx[:, 1], 0, nz - 1)] == False)[0]
    def ring(zc): return np.where((abs(yy + 20) <= 2.0) & (abs(zz - zc) <= 2.0) & (np.hypot(yy + 20, zz - zc) >= 1.5))[0]
    r1, r2 = ring(19.1), ring(36.9); res = {}
    for case, (f1, f2) in (('A vertical', ((0, -1), (0, -1))), ('B fore-aft', ((1, 0), (1, 0))), ('C torque', ((1, 0), (-1, 0)))):
        f = np.zeros(2 * nn)
        for r, (fy, fz) in ((r1, f1), (r2, f2)): f[2 * r] += fy / len(r); f[2 * r + 1] += fz / len(r)
        u = np.zeros(2 * nn); u[free] = spl.spsolve(K[free][:, free], f[free]); res[case] = float(f @ u)
    return res, len(els)
old, n_old = solve(mask(False)); new, n_new = solve(mask(True))
print('wall area: old %d mm2 (%.2f cm3 at 4 mm), new %d mm2 (%.2f cm3): %.0f %% less material' % (n_old, n_old * 4 / 1000, n_new, n_new * 4 / 1000, 100 * (1 - n_new / n_old)))
for c in old: print('  %-12s compliance new/old = %.2f' % (c, new[c] / old[c]))
