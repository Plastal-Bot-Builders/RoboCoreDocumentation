"""Relative torsion / bending stiffness of the tray base for the floor states: solid plate, S1+S2+S3 (current), + BAY.
4 mm voxel hex8 FE (E = 1, nu = 0.35): floor plate (1 layer), edge curbs (2 layers), motor walls (9 layers). Trusses,
windows in the walls, fillets and the line-sensor recess are left out (identical in all states). Rear band fixed; load
at the prong tips: torsion = +F right / -F left, bending = +F both. Numbers are relative only."""
import json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
import s1a_layout as L1, s1a3_layout as L3
H = 4.0
loops = json.load(open('/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad/floor_loops.json'))
outer = [l for l in loops if l['outer']][0]['pts']
def pip(pt, poly):
    x, y = pt; ins = False; n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0: ins = not ins
    return ins
NX, NY, NZ = 38, 44, 12          # x -76..76, y -88..88, z 10.5..58.5
def cx(i): return -76 + H * (i + 0.5)
def cy(j): return -88 + H * (j + 0.5)
POCKET = [(-23.5, 29.5), (23.5, 29.5), (23.5, 53.0), (-23.5, 53.0)]
def floor_mask(openings):
    m = np.zeros((NX, NY), bool)
    for i in range(NX):
        for j in range(NY):
            p = (cx(i), cy(j)); m[i, j] = pip(p, outer) and not pip(p, POCKET) and not any(pip(p, o) for o in openings)
    return m
def build(openings, bridge=False):
    fl = floor_mask(openings); base = floor_mask([])
    vox = np.zeros((NX, NY, NZ), bool); vox[:, :, 0] = fl
    edge = base & ~(np.roll(base, 1, 0) & np.roll(base, -1, 0) & np.roll(base, 1, 1) & np.roll(base, -1, 1))
    vox[:, :, 1:3] |= edge[:, :, None]
    for i in range(NX):
        if 34.2 <= abs(cx(i)) <= 38.2 or abs(abs(cx(i)) - 36.2) < 2.0:
            for j in range(NY):
                if -50 <= cy(j) <= 33: vox[i, j, 1:10] = True
    if bridge:
        for i in range(NX):
            if abs(cx(i)) <= 38.2:
                for j in range(NY):
                    if -34.0 <= cy(j) <= -26.0: vox[i, j, 6:8] = True
    return vox
def hex8_ke(E=1.0, nu=0.35, a=H):
    C = E / ((1 + nu) * (1 - 2 * nu)) * np.array([[1 - nu, nu, nu, 0, 0, 0], [nu, 1 - nu, nu, 0, 0, 0], [nu, nu, 1 - nu, 0, 0, 0], [0, 0, 0, (1 - 2 * nu) / 2, 0, 0], [0, 0, 0, 0, (1 - 2 * nu) / 2, 0], [0, 0, 0, 0, 0, (1 - 2 * nu) / 2]])
    g = [-1 / np.sqrt(3), 1 / np.sqrt(3)]; K = np.zeros((24, 24)); nodes = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    for xi in g:
        for et in g:
            for ze in g:
                Bm = np.zeros((6, 24))
                for n, (sx, sy, sz) in enumerate(nodes):
                    dN = np.array([sx * (1 + sy * et) * (1 + sz * ze), sy * (1 + sx * xi) * (1 + sz * ze), sz * (1 + sx * xi) * (1 + sy * et)]) / 8 * (2 / a)
                    Bm[0, 3 * n] = dN[0]; Bm[1, 3 * n + 1] = dN[1]; Bm[2, 3 * n + 2] = dN[2]
                    Bm[3, 3 * n] = dN[1]; Bm[3, 3 * n + 1] = dN[0]; Bm[4, 3 * n + 1] = dN[2]; Bm[4, 3 * n + 2] = dN[1]; Bm[5, 3 * n] = dN[2]; Bm[5, 3 * n + 2] = dN[0]
                K += Bm.T @ C @ Bm * (a / 2) ** 3
    return K
KE = hex8_ke()
def solve(vox):
    nid = -np.ones((NX + 1, NY + 1, NZ + 1), int); els = np.argwhere(vox)
    corners = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    for i, j, k in els:
        for dx, dy, dz in corners: nid[i + dx, j + dy, k + dz] = 1
    idx = np.argwhere(nid >= 0); nid[tuple(idx.T)] = np.arange(len(idx)); nn = len(idx)
    rows, cols, vals = [], [], []
    for i, j, k in els:
        dof = np.array([[3 * nid[i + dx, j + dy, k + dz] + d for d in range(3)] for dx, dy, dz in corners]).ravel()
        rows.append(np.repeat(dof, 24)); cols.append(np.tile(dof, 24)); vals.append(KE.ravel())
    K = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(3 * nn, 3 * nn)).tocsc()
    ny_ = np.array([-88 + H * j for j in idx[:, 1]]); nx_ = np.array([-76 + H * i for i in idx[:, 0]])
    fixed = np.where(ny_ < -74)[0]; free = np.setdiff1d(np.arange(3 * nn), np.concatenate([3 * fixed + d for d in range(3)]))
    tipR = np.where((ny_ > 78) & (nx_ > 30))[0]; tipL = np.where((ny_ > 78) & (nx_ < -30))[0]
    res = {}
    for case, (sR, sL) in (('torsion', (1, -1)), ('bending', (1, 1))):
        f = np.zeros(3 * nn); f[3 * tipR + 2] = sR / len(tipR); f[3 * tipL + 2] = sL / len(tipL)
        u = np.zeros(3 * nn); u[free] = spl.spsolve(K[free][:, free], f[free])
        uR, uL = u[3 * tipR + 2].mean(), u[3 * tipL + 2].mean()
        res[case] = (uR - uL) / 2 if case == 'torsion' else (uR + uL) / 2
    import scipy.ndimage as ndi
    ncomp = ndi.label(vox)[1]
    return res, len(els), nn, ncomp
sides = [p for n, p in L1.OPENINGS if n.startswith('S')]
states = [('solid plate (before 01B)', []), ('current: S1 + S2 + S3', sides), ('+ BAY (01A.3)', sides + [L3.OPENINGS[-1][1]]), ('+ BAY + one crossmember y -31.5..-23.5', sides + [L1.chamfered(L1.rect(-28, -60.8, 28, -31.5)), L1.chamfered(L1.rect(-28, -23.5, 28, 5.8))]), ('+ BAY + upper bridge between the walls (z 34..42)', 'BRIDGE')]
base = None
for name, ops in states:
    r, ne, nn, nc = solve(build(sides + [L3.OPENINGS[-1][1]], True)) if ops == 'BRIDGE' else solve(build(ops))
    if base is None: base = r
    print('%-42s elements %5d nodes %5d connected parts %d | torsion compliance %.3f x baseline | bending %.3f x baseline' % (name, ne, nn, nc, r['torsion'] / base['torsion'], r['bending'] / base['bending']))
