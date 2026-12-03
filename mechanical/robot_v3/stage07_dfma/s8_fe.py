"""Relative hex8 voxel FE (4 mm) of the current tray: torsion (wheel-mount twist) and bending (nose load), vs a reference with the floor bays filled.
Relative stiffness only: 4 mm voxels, isotropic linear material, no layer anisotropy, no fasteners, bolted parts not included."""
import json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
d = json.load(open('s8_tray_voxels.json')); xs, ys, zs = d['xs'], d['ys'], d['zs']
nx, ny, nz = len(xs), len(ys), len(zs); h = 4.0
M = np.array(d['mask'], bool).reshape(nz, ny, nx).transpose(2, 1, 0)   # [ix][iy][iz]
def hex8_ke(E=1.0, nu=0.35, a=1.0):
    C = E/((1+nu)*(1-2*nu)) * np.array([[1-nu, nu, nu, 0, 0, 0], [nu, 1-nu, nu, 0, 0, 0], [nu, nu, 1-nu, 0, 0, 0], [0, 0, 0, (1-2*nu)/2, 0, 0], [0, 0, 0, 0, (1-2*nu)/2, 0], [0, 0, 0, 0, 0, (1-2*nu)/2]])
    g = [-1/np.sqrt(3), 1/np.sqrt(3)]; K = np.zeros((24, 24))
    corners = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    for xi in g:
        for et in g:
            for ze in g:
                B = np.zeros((6, 24))
                for n, (cx, cy, cz) in enumerate(corners):
                    dN = np.array([cx*(1+cy*et)*(1+cz*ze), cy*(1+cx*xi)*(1+cz*ze), cz*(1+cx*xi)*(1+cy*et)]) / 8 * (2/a)
                    B[0, 3*n] = dN[0]; B[1, 3*n+1] = dN[1]; B[2, 3*n+2] = dN[2]
                    B[3, 3*n] = dN[1]; B[3, 3*n+1] = dN[0]; B[4, 3*n+1] = dN[2]; B[4, 3*n+2] = dN[1]; B[5, 3*n] = dN[2]; B[5, 3*n+2] = dN[0]
                K += B.T @ C @ B * (a/2)**3
    return K
KE = hex8_ke(a=h)
def solve(mask, label):
    nid = -np.ones((nx+1, ny+1, nz+1), int); els = np.argwhere(mask)
    for i, j, k in els:
        for di in (0, 1):
            for dj in (0, 1):
                for dk in (0, 1): nid[i+di, j+dj, k+dk] = 1
    idx = np.argwhere(nid >= 0); nid[tuple(idx.T)] = np.arange(len(idx)); nn = len(idx)
    rows, cols, vals = [], [], []
    order = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    for i, j, k in els:
        dof = np.array([[3*nid[i+di, j+dj, k+dk] + c for c in range(3)] for (di, dj, dk) in order]).ravel()
        rows.append(np.repeat(dof, 24)); cols.append(np.tile(dof, 24)); vals.append(KE.ravel())
    K = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3*nn, 3*nn)).tocsc()
    X = np.array([xs[0] + i*h for i in range(nx+1)])[idx[:, 0]] - h/2; Y = np.array([ys[0] + j*h for j in range(ny+1)])[idx[:, 1]] - h/2; Z = np.array([zs[0] + k*h for k in range(nz+1)])[idx[:, 2]] - h/2
    res = {}
    # case T: torsion -> wheel mount zones (walls at |x|>=34, y -27..-13, z 15..40) : left fixed, right loaded +z at the front bolt and -z at the rear bolt (couple)
    fixed = np.where((X < -33) & (Y > -28) & (Y < -12) & (Z > 14) & (Z < 41))[0]
    f = np.zeros(3*nn); rz = np.where((X > 33) & (Y > -28) & (Y < -12) & (Z > 14) & (Z < 41))[0]
    front = rz[Y[rz] > -20]; rear = rz[Y[rz] <= -20]
    f[3*front + 2] += 1.0/len(front); f[3*rear + 2] -= 1.0/len(rear)
    free = np.setdiff1d(np.arange(3*nn), np.concatenate([3*fixed, 3*fixed+1, 3*fixed+2]))
    u = np.zeros(3*nn); u[free] = spl.spsolve(K[free][:, free], f[free]); res['torsion (couple at the right motor mount, left mount fixed)'] = float(f @ u)
    # case B: nose bending -> both motor mounts fixed, downward load on the prong tips (y > 78, z < 16)
    fixed2 = np.where((abs(X) > 33) & (Y > -28) & (Y < -12) & (Z > 14) & (Z < 41))[0]
    f2 = np.zeros(3*nn); tip = np.where((Y > 76) & (Z < 16))[0]; f2[3*tip + 2] -= 1.0/len(tip)
    free2 = np.setdiff1d(np.arange(3*nn), np.concatenate([3*fixed2, 3*fixed2+1, 3*fixed2+2]))
    u2 = np.zeros(3*nn); u2[free2] = spl.spsolve(K[free2][:, free2], f2[free2]); res['nose bending (motor mounts fixed, load on the prong tips)'] = float(f2 @ u2)
    # case U: upright pivot fore-aft -> motor mounts fixed, +y load at the pivot caps (|x|>22, y 60..70, z 72..84)
    f3 = np.zeros(3*nn); cap = np.where((abs(X) > 22) & (Y > 58) & (Y < 72) & (Z > 70) & (Z < 86))[0]; f3[3*cap + 1] += 1.0/len(cap)
    u3 = np.zeros(3*nn); u3[free2] = spl.spsolve(K[free2][:, free2], f3[free2]); res['arm pivot fore-aft (motor mounts fixed, +y at the pivot caps)'] = float(f3 @ u3)
    return res, len(els)
ref = M.copy()
# reference: fill the floor bays (battery bay x +-29.5 y -62..7, side openings S1/S2/S3 inside x 40..56) at the floor level z 11..15
iz = [k for k, z in enumerate(zs) if 10 <= z <= 15]
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        if (abs(x) <= 30 and -62 <= y <= 7) or (40 <= abs(x) <= 56 and -62 <= y <= 52):
            for k in iz: ref[i, j, k] = True
cur, n_cur = solve(M, 'current'); rf, n_ref = solve(ref, 'floor-filled reference')
print('voxel elements: current %d, floor-filled reference %d (+%.0f %% material in the model)' % (n_cur, n_ref, 100*(n_ref/n_cur - 1)))
for c in cur: print('  %-62s compliance current / floor-filled = %.2f' % (c, cur[c] / rf[c]))
print('limitations: 4 mm voxels (one voxel across 4 mm plates), isotropic linear PETG, no layer anisotropy, bolted parts (bridges, board, cradle) not included, loads as unit couples/forces at zones; relative ratios only.')
