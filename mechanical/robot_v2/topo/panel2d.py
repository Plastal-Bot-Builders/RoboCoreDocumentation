"""Generic 2D plate (plane-stress) topology optimization of a panel with a print-direction rule: SIMP + OC, density
filter, Langelaar AM filter with the build direction = towards row 0 of the arrays (the bed is the last row), a bridge
stencil for fixed skin cells, a post-pass that enforces the same rule on the thresholded layout, cleanup and polygon
extraction. Arrays are (nrow = along the build direction, ncol = along the panel). Adapted from arm_topo.py."""
import math, numpy as np, cv2
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu


def lk(E=1.0, nu=0.3):
    k = np.array([1/2 - nu/6, 1/8 + nu/8, -1/4 - nu/12, -1/8 + 3*nu/8, -1/4 + nu/12, -1/8 - nu/8, nu/6, 1/8 - 3*nu/8])
    idx = [[0,1,2,3,4,5,6,7],[1,0,7,6,5,4,3,2],[2,7,0,5,6,3,4,1],[3,6,5,0,7,2,1,4],[4,5,6,7,0,1,2,3],[5,4,3,2,1,0,7,6],[6,3,4,1,2,7,0,5],[7,2,1,4,3,6,5,0]]
    return E / (1 - nu**2) * np.array([[k[j] for j in row] for row in idx])


class FE2D:
    """88-line conventions: nelx columns (panel direction), nely rows (build direction, row 0 = top of the print)."""
    def __init__(self, nelx, nely):
        self.nelx, self.nely = nelx, nely
        self.ndof = 2 * (nelx + 1) * (nely + 1)
        self.KE = lk()
        edof = np.zeros((nelx * nely, 8), dtype=int)
        for elx in range(nelx):
            for ely in range(nely):
                n1 = (nely + 1) * elx + ely; n2 = (nely + 1) * (elx + 1) + ely
                edof[ely + elx * nely] = [2*n1+2, 2*n1+3, 2*n2+2, 2*n2+3, 2*n2, 2*n2+1, 2*n1, 2*n1+1]
        self.edof = edof
        self.iK = np.kron(edof, np.ones((8, 1))).flatten(); self.jK = np.kron(edof, np.ones((1, 8))).flatten()
    def node(self, elx, ely): return (self.nely + 1) * elx + ely
    def assemble(self, x, penal=3.0, emin=1e-9):
        xe = x.T.ravel()
        sK = ((self.KE.flatten()[np.newaxis]).T * (emin + xe**penal * (1 - emin))).flatten(order='F')
        return coo_matrix((sK, (self.iK, self.jK)), shape=(self.ndof, self.ndof)).tocsc()
    def solve(self, x, F, fixed, penal=3.0):
        K = self.assemble(x, penal); free = np.setdiff1d(np.arange(self.ndof), fixed)
        lu = splu(K[free, :][:, free])
        comps, ce = [], np.zeros((self.nely, self.nelx))
        for c in range(F.shape[1]):
            u = np.zeros(self.ndof); u[free] = lu.solve(F[free, c])
            ue = u[self.edof]
            cec = (np.dot(ue, self.KE) * ue).sum(1).reshape(self.nelx, self.nely).T
            ce += cec; comps.append(float(F[:, c] @ u))
        return comps, ce


def density_filter(nelx, nely, rmin):
    r = int(math.ceil(rmin)); iH, jH, sH = [], [], []
    for i in range(nelx):
        for j in range(nely):
            row = i * nely + j
            for k in range(max(i - r, 0), min(i + r + 1, nelx)):
                for l in range(max(j - r, 0), min(j + r + 1, nely)):
                    fac = rmin - math.hypot(i - k, j - l)
                    if fac > 0: iH.append(row); jH.append(k * nely + l); sH.append(fac)
    Hm = coo_matrix((sH, (iH, jH)), shape=(nelx * nely, nelx * nely)).tocsc()
    return Hm, np.asarray(Hm.sum(1)).ravel()


class AMFilter:
    P, EPS = 40.0, 1e-4
    def __init__(self, filtered, solid_fixed, in_part, bridge_cells):
        self.filtered, self.solid_fixed, self.in_part = filtered, solid_fixed, in_part
        self.wide = filtered & solid_fixed
        self.K = max(1, bridge_cells // 2)
        self.Q3 = self.P + math.log(3) / math.log(0.5); self.QK = self.P + math.log(2 * self.K + 1) / math.log(0.5)
        self.win = np.ones(2 * self.K + 1)
    def forward(self, rho):
        nely, nelx = rho.shape; xi = np.zeros_like(rho); self._cache = {}
        for i in range(nely - 1, -1, -1):
            if i == nely - 1: Si = np.ones(nelx); s3 = sK = None
            else:
                below = np.clip(xi[i + 1], 0, 1); bp = below**self.P
                s3 = bp + np.concatenate([[0.0], bp[:-1]]) + np.concatenate([bp[1:], [0.0]])
                sK = np.convolve(bp, self.win, 'same')
                Si = np.minimum(np.where(self.wide[i], sK**(1.0 / self.QK), s3**(1.0 / self.Q3)), 1.0)
            r = rho[i]; d = r - Si; root = np.sqrt(d * d + self.EPS)
            xi_i = 0.5 * (r + Si - root + math.sqrt(self.EPS))
            xi[i] = np.where(self.filtered[i], xi_i, np.where(self.solid_fixed[i], 1.0, np.where(~self.in_part[i], 0.0, r)))
            self._cache[i] = (s3, sK, d, root)
        self._xi = xi; return xi
    def backward(self, dxi, rho):
        nely, nelx = rho.shape; lam = dxi.copy(); drho = np.zeros_like(rho)
        for i in range(nely):
            s3, sK, d, root = self._cache[i]
            dxi_drho = 0.5 * (1.0 - d / root); dxi_dS = 0.5 * (1.0 + d / root); mask = self.filtered[i]
            drho[i] = np.where(self.in_part[i] & ~self.solid_fixed[i], np.where(mask, lam[i] * dxi_drho, lam[i]), 0.0)
            if i < nely - 1 and s3 is not None:
                g = np.where(mask, lam[i] * dxi_dS, 0.0); below = np.clip(self._xi[i + 1], 0, 1); bpm1 = below**(self.P - 1)
                with np.errstate(divide='ignore', invalid='ignore'):
                    b3 = np.where(s3 > 0, (1.0 / self.Q3) * np.power(np.maximum(s3, 1e-300), 1.0 / self.Q3 - 1.0) * self.P, 0.0)
                    bK = np.where(sK > 0, (1.0 / self.QK) * np.power(np.maximum(sK, 1e-300), 1.0 / self.QK - 1.0) * self.P, 0.0)
                c3 = np.where(self.wide[i], 0.0, g * b3); cK = np.where(self.wide[i], g * bK, 0.0)
                lam[i + 1] += (c3 + np.concatenate([c3[1:], [0.0]]) + np.concatenate([[0.0], c3[:-1]]) + np.convolve(cK, self.win, 'same')) * bpm1
        return drho


def optimize(in_part, solid_fixed, design, filtered, F, fixed, volfrac, weights, h, bridge_mm=12.0, iters=150, rmin_mm=1.5, penal=3.0, log=print):
    nely, nelx = in_part.shape; fe = FE2D(nelx, nely)
    Hm, Hs = density_filter(nelx, nely, rmin_mm / h)
    amf = AMFilter(filtered, solid_fixed, in_part, int(round(bridge_mm / h)))
    x = np.full((nely, nelx), volfrac); x[~in_part] = 0; x[solid_fixed] = 1
    W = np.array(weights)
    def physical(xv):
        rho = (Hm @ xv.T.ravel() / Hs).reshape(nelx, nely).T; rho[~in_part] = 0; rho[solid_fixed] = 1
        return amf.forward(rho), rho
    xPhys, rho = physical(x)
    for it in range(iters):
        K = fe.assemble(xPhys, penal); free = np.setdiff1d(np.arange(fe.ndof), fixed); lu = splu(K[free, :][:, free])
        comp, dc = 0.0, np.zeros((nely, nelx))
        for c in range(F.shape[1]):
            u = np.zeros(fe.ndof); u[free] = lu.solve(F[free, c]); ue = u[fe.edof]
            ce = (np.dot(ue, fe.KE) * ue).sum(1).reshape(nelx, nely).T
            comp += W[c] * float(F[:, c] @ u); dc += -W[c] * penal * xPhys**(penal - 1) * (1 - 1e-9) * ce
        dv = np.ones((nely, nelx)); amf.forward(rho); dc = amf.backward(dc, rho); dv = amf.backward(dv, rho)
        dc = (Hm.T @ (dc.T.ravel() / Hs)).reshape(nelx, nely).T; dv = (Hm.T @ (dv.T.ravel() / Hs)).reshape(nelx, nely).T
        l1, l2, move = 0.0, 1e9, (0.2 if it < 100 else 0.08); target = volfrac * design.sum()
        while (l2 - l1) / (l1 + l2 + 1e-12) > 1e-3:
            lmid = 0.5 * (l1 + l2)
            xnew = np.maximum(0.0, np.maximum(x - move, np.minimum(1.0, np.minimum(x + move, x * np.sqrt(np.maximum(-dc, 1e-12) / np.maximum(dv, 1e-9) / lmid)))))
            xnew[~design] = x[~design]; xPhys, rho = physical(xnew)
            if xPhys[design].sum() > target: l1 = lmid
            else: l2 = lmid
        change = float(np.abs(xnew - x).max()); x = xnew
        if it % 25 == 0 or it == iters - 1: log('    it %3d  comp %.4f  vol %.3f  change %.3f' % (it, comp, xPhys[design].mean(), change))
        if change < 0.01 and it > 110: break
    return xPhys, fe


def printable(solid, in_part, h, bridge_mm=12.0):
    nely, nelx = solid.shape; void = (~solid) & in_part; allowed = np.zeros_like(void); bridge_cells = int(round(bridge_mm / h))
    for i in range(nely):
        j = 0
        while j < nelx:
            if not void[i, j]: j += 1; continue
            a = j
            while j < nelx and void[i, j]: j += 1
            b = j - 1
            if i == 0: cand = np.zeros(b - a + 1, bool)
            else:
                above = allowed[i - 1]; cand = np.array([above[max(k - 1, 0)] or above[k] or above[min(k + 1, nelx - 1)] for k in range(a, b + 1)])
            if not cand.any():
                if b - a + 1 <= bridge_cells: cand[:] = True
                else:
                    mid = (a + b) // 2
                    for k in (mid, mid + 1):
                        if a <= k <= b: cand[k - a] = True
            allowed[i, a:b + 1] = cand
    return solid | (void & ~allowed)


def cleanup(solid, in_part, solid_fixed, h, min_member=1.6, min_void=3.0):
    s = solid.astype(np.uint8); km, kv = max(1, int(round(min_member / h))), max(1, int(round(min_void / h)))
    s = cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((km, km), np.uint8)); v = (1 - s) & in_part.astype(np.uint8)
    v = cv2.morphologyEx(v, cv2.MORPH_OPEN, np.ones((kv, kv), np.uint8)); s = (1 - v).astype(bool) & in_part
    s[solid_fixed] = True; s[~in_part] = False; return s


def void_polygons(solid, in_part, h, u0, v_of_row, eps_mm=0.3, min_area=6.0):
    """Closed void contours as (u, v) polygons; v_of_row(row) maps a row index to the panel's v coordinate."""
    void = ((~solid) & in_part).astype(np.uint8)
    cnts, _ = cv2.findContours(void, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); out = []
    for cnt in cnts:
        if cv2.contourArea(cnt) * h * h < min_area: continue
        ap = cv2.approxPolyDP(cnt, eps_mm / h, True).reshape(-1, 2)
        out.append([(u0 + (c + 0.5) * h, v_of_row(r + 0.5)) for (c, r) in ap])
    return out
