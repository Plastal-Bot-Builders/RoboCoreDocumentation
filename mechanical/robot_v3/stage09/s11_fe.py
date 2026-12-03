"""Relative hex8 voxel FE (2 mm) of the forward tray region (x -40..40, y 20..90, z 10..86): upright splay / twist / fore-aft
compliance for: tray as is; + portal tie; + servo bridge bonded (upper bound of a bolted part); + both.
Relative only: isotropic linear material, 2 mm voxels (3.9 mm plates = 2 voxels), fixed at the y = 20 cut face, no fasteners."""
import json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, sys
d = json.load(open('s11_voxels.json')); xs, ys, zs = d['xs'], d['ys'], d['zs']; h = d['h']
nx, ny, nz = len(xs), len(ys), len(zs)
T = np.array(d['tray'], bool).reshape(nz, ny, nx).transpose(2, 1, 0); B = np.array(d['bridge'], bool).reshape(nz, ny, nx).transpose(2, 1, 0)
def hex8_ke(E=1.0, nu=0.35, a=1.0):
    C = E/((1+nu)*(1-2*nu)) * np.array([[1-nu, nu, nu, 0, 0, 0], [nu, 1-nu, nu, 0, 0, 0], [nu, nu, 1-nu, 0, 0, 0], [0, 0, 0, (1-2*nu)/2, 0, 0], [0, 0, 0, 0, (1-2*nu)/2, 0], [0, 0, 0, 0, 0, (1-2*nu)/2]])
    g = [-1/np.sqrt(3), 1/np.sqrt(3)]; K = np.zeros((24, 24))
    corners = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    for xi in g:
        for et in g:
            for ze in g:
                Bm = np.zeros((6, 24))
                for n, (cx, cy, cz) in enumerate(corners):
                    dN = np.array([cx*(1+cy*et)*(1+cz*ze), cy*(1+cx*xi)*(1+cz*ze), cz*(1+cx*xi)*(1+cy*et)]) / 8 * (2/a)
                    Bm[0, 3*n] = dN[0]; Bm[1, 3*n+1] = dN[1]; Bm[2, 3*n+2] = dN[2]
                    Bm[3, 3*n] = dN[1]; Bm[3, 3*n+1] = dN[0]; Bm[4, 3*n+1] = dN[2]; Bm[4, 3*n+2] = dN[1]; Bm[5, 3*n] = dN[2]; Bm[5, 3*n+2] = dN[0]
                K += Bm.T @ C @ Bm * (a/2)**3
    return K
KE = hex8_ke(a=h)
def solve(mask):
    nid = -np.ones((nx+1, ny+1, nz+1), int); els = np.argwhere(mask)
    for i, j, k in els:
        nid[i:i+2, j:j+2, k:k+2] = 1
    idx = np.argwhere(nid >= 0); nid[tuple(idx.T)] = np.arange(len(idx)); nn = len(idx)
    order = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    rows, cols, vals = [], [], []
    for i, j, k in els:
        dof = np.array([[3*nid[i+di, j+dj, k+dk] + c for c in range(3)] for (di, dj, dk) in order]).ravel()
        rows.append(np.repeat(dof, 24)); cols.append(np.tile(dof, 24)); vals.append(KE.ravel())
    K = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3*nn, 3*nn)).tocsc()
    X = xs[0] - h/2 + idx[:, 0]*h; Y = ys[0] - h/2 + idx[:, 1]*h; Z = zs[0] - h/2 + idx[:, 2]*h
    fixed = np.where(Y <= ys[0] + 0.6)[0]
    free = np.setdiff1d(np.arange(3*nn), np.concatenate([3*fixed, 3*fixed+1, 3*fixed+2]))
    R = np.where((X > 22) & (Y > 58) & (Y < 72) & (Z > 70) & (Z < 86))[0]; Lf = np.where((X < -22) & (Y > 58) & (Y < 72) & (Z > 70) & (Z < 86))[0]
    Kf = K[free][:, free]; lu = spl.splu(Kf.tocsc())
    res = {}
    def case(name, f):
        u = np.zeros(3*nn); u[free] = lu.solve(f[free]); res[name] = float(f @ u)
    f = np.zeros(3*nn); f[3*R] += 1/len(R); f[3*Lf] -= 1/len(Lf); case('splay (+x right boss, -x left boss)', f)
    f = np.zeros(3*nn); f[3*R+1] += 1/len(R); f[3*Lf+1] -= 1/len(Lf); case('twist (+y right boss, -y left boss)', f)
    f = np.zeros(3*nn); f[3*R+1] += 1/len(R); f[3*Lf+1] += 1/len(Lf); case('fore-aft (+y both bosses)', f)
    f = np.zeros(3*nn); f[3*R+2] -= 1/len(R); f[3*Lf+2] -= 1/len(Lf); case('vertical (-z both bosses)', f)
    return res, len(els), nn
tie = np.zeros_like(T)
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        for k, z in enumerate(zs):
            if abs(x) <= 23.6 and 38 <= y <= 44 and 30 <= z <= 37: tie[i, j, k] = True
variants = [('tray as is', T), ('tray + portal tie (y 38..43.5, z 31..37)', T | tie), ('tray + servo bridge bonded (upper bound)', T | B), ('tray + bridge bonded + tie', T | B | tie)]
base = None
for name, m in variants:
    r, ne, nn = solve(m)
    if base is None: base = r
    print('%-45s elements %5d nodes %5d' % (name, ne, nn))
    for k, v in r.items(): print('   %-40s compliance %.4g  stiffness x%.2f' % (k, v, base[k]/v))
print('tie cells %d (%.2f cm3)' % (tie.sum(), tie.sum()*h**3/1000))
