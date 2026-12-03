"""Stage 21b: the two JST motor leads modelled wire by wire (Fred, 2026-11-25: "Model the JST cables first, connecting the
motors and board").

Each lead = a JST PH 2.0 6-pin plug (PHR-6) seated in the motor's encoder header + a JST SH 1.0 6-pin plug (SHR-06V-S)
in the board's vertical socket (J301 / J302) + six 28 AWG wires (d 0.8) between them, wired REVERSED for the V2.0 board
(errata E-015: board pin k -> motor pin 7-k). The wires leave each plug at their own pin, gather into a 2 x 3 bundle
(2.5 x 1.65 mm) that follows the C1 / C2 centreline of c21_harness.py, and fan out again at the other plug.

Facts used (robot/body coordinates of the Stage 18 robot, mm):
  motor header   live model: right header x 31.6..35.5, y -58.0..-53.3, z 25.6..39.4 (left mirrored), entry from inboard;
                 PH pitch 2.0 -> pins z 27.5..37.5 (centre 32.5); PHR-6 plug 13.9 x 4.5, 5.5 mm outside the header
  motor pins     SparkFun order from one end: M+, M-, V, H1 (A), H2 (B), G. Pin 1 is ASSUMED at the top end (z 37.5)
                 - the motor model doesn't show the pin-1 mark; swap PIN1_TOP if the real motor shows otherwise
  board sockets  V2.0 KiCad: J301 pads x -25.8..-20.8 (pin 1 at -25.8), J302 pads x 20.8..25.8 (pin 1 at 20.8), pad row
                 y 18.22, socket centre y 19.55; BM06B-SRSS-TB 8.0 x 4.25, 4.25 tall; SHR-06V-S plug 8.0 x 2.95 seated
                 z 46.5..51.0 (PCB top 45.5)
Writes c21_jst.json (wires + plugs, read by c21_jst_fusion.py) and prints the checks.
Run: uv run --no-project --python 3.12 --with trimesh --with numpy --with scipy --with rtree --with networkx python c21_jst.py"""
import json
import os
import numpy as np
from c21_harness import CABLES, chaikin, spline, length

H = os.path.dirname(os.path.abspath(__file__))
WIRE_D = 0.8
PITCH = 0.9                                    # wire centres in the flat ribbon
PIN1_TOP = True
FUNC = ['M+', 'M-', 'V (3V3)', 'H1 (enc A)', 'H2 (enc B)', 'G (GND)']            # motor pin order 1..6
COLOUR = {'M+': (200, 30, 30), 'M-': (25, 25, 25), 'V (3V3)': (240, 140, 20), 'H1 (enc A)': (235, 205, 30),
          'H2 (enc B)': (40, 160, 70), 'G (GND)': (40, 90, 200)}
BOARD_PIN = ['M+', 'M-', '3V3', 'ENC A', 'ENC B', 'GND']                         # J301/J302 pin order 1..6
SH_TOP = 51.0


def lead(side):
    """side -1 = left motor -> J301, +1 = right motor -> J302."""
    c = next(k for k in CABLES if k['id'] == ('C1' if side < 0 else 'C2'))
    s = side
    hx = s * 31.6                                  # header face (inboard side)
    plug_ph = dict(name='JST PH 2.0 6-pin plug (PHR-6) on the %s motor' % ('left' if s < 0 else 'right'),
                   lo=[min(hx, s * 26.1), -58.05, 25.55], hi=[max(hx, s * 26.1), -53.55, 39.45])
    face = s * 26.1                                # wires leave the plug's back face here, heading inboard
    zpin = [(37.5 - 2.0 * i) if PIN1_TOP else (27.5 + 2.0 * i) for i in range(6)]
    E = [np.array([face, -55.8, z]) for z in zpin]                 # motor pin m (index m-1)
    dE = np.array([-s, 0.0, 0.0])
    pad1 = -25.8 if s < 0 else 20.8
    F = [np.array([pad1 + i * 1.0, 19.55, SH_TOP]) for i in range(6)]   # board pin k (index k-1)
    plug_sh = dict(name='JST SH 1.0 6-pin plug (SHR-06V-S) in %s' % ('J301' if s < 0 else 'J302'),
                   lo=[pad1 - 1.5, 18.08, 46.5], hi=[pad1 + 5.0 + 1.5, 21.03, SH_TOP])
    return c, E, dE, F, plug_ph, plug_sh


def centreline(c):
    S = spline(chaikin(c['route'], c.get('smooth', 3)), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    return S, d


def frame(S):
    T = np.gradient(S, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    L = np.cross([0, 0, 1.0], T)
    prev = np.array([1.0, 0, 0])
    for i in range(len(L)):
        n = np.linalg.norm(L[i])
        if n < 0.2:
            L[i] = prev
        else:
            L[i] /= n
            if np.dot(L[i], prev) < 0:
                L[i] = -L[i]
        prev = L[i]
    V = np.cross(T, L)
    return T, L, V


def fit_curve(Q, ds=0.1):
    """what Fusion builds from the points: an interpolating cubic, chord-length parameters (Fusion's fitted spline).
    Returns dense samples and the tightest bend radius. The dense 0.7 mm point sets of the first try made Fusion's
    spline overshoot (bend 0.29 mm < wire radius 0.4: ASM_SELF_INTER on C1 wire 3), so the checks run on this curve."""
    from scipy.interpolate import make_interp_spline
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    s = make_interp_spline(t, Q, k=3)
    u = np.linspace(0, t[-1], max(50, int(t[-1] / ds)))
    d1, d2 = s(u, 1), s(u, 2)
    k = np.linalg.norm(np.cross(d1, d2), axis=1) / np.linalg.norm(d1, axis=1) ** 3
    return s(u), 1.0 / k.max()


def decimate(P, step):
    """points evenly spaced by arc length along the designed path (uneven spacing is what makes the fitted spline
    overshoot), ends kept exactly."""
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(3, int(round(t[-1] / step)) + 1)
    u = np.linspace(0, t[-1], n)
    return np.stack([np.interp(u, t, P[:, i]) for i in range(3)], axis=1)


def fusion_points(P, r_min=0.8, dev_max=0.12):
    """sparse points for Fusion: the smallest spacing whose fitted curve bends no tighter than r_min and stays within
    dev_max of the designed path."""
    from scipy.spatial import cKDTree
    tried = []
    for step in (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0):
        Q = decimate(P, step)
        C, r = fit_curve(Q)
        dev = float(cKDTree(C).query(P)[0].max())
        tried.append((Q, C, r, dev, step))
        if r >= r_min and dev <= dev_max:
            return Q, C, r, dev, step
    return max(tried, key=lambda q: min(q[2] / r_min, dev_max / max(q[3], 1e-6)))


def wires(side, twist_deg=0, slot_of_board_pin=None):
    """flat ribbon: lane j at (j - 2.5) * PITCH along the horizontal frame L (perpendicular to the cable). Lane order is
    chosen at the motor end, so the E-015 reversal needs no twist: lane j goes to the board pin that lies at its place."""
    c, E, dE, F, _, _ = lead(side)
    S, d = centreline(c)
    T, L, V = frame(S)
    Ltot = d[-1]
    iend = int(np.searchsorted(d, Ltot - 6.0)) - 1
    s_end = 1.0 if np.dot(L[iend], [1.0, 0, 0]) > 0 else -1.0
    lane_board = [(j + 1) if s_end > 0 else (6 - j) for j in range(6)]       # board pin of lane j
    ibeg = int(np.searchsorted(d, 6.0))
    out = []
    for j in range(6):
        k = lane_board[j]
        m = 7 - k                                                           # motor pin (E-015 reversal)
        o = (j - 2.5) * PITCH
        y_lane = S[ibeg][1] + o * L[ibeg][1]
        x_lane = o * L[ibeg][0]                                             # small: the lead starts straight inboard
        e = E[m - 1]
        sx = dE[0]                                                          # -1 right motor (inboard = -x), +1 left
        y_mid = -55.8 + 0.5 * (y_lane + 55.8)
        if e[2] < 33.5:      # low wires: sideways to their own lane at their own height, then up inside the plug notch
            pts = [e, e + np.array([0.5 * sx, y_mid + 55.8, 0]) * [1, 1, 1] + np.array([0, 0, 0]),
                   np.array([e[0] + 0.95 * sx, y_lane, e[2]]), np.array([e[0] + 1.15 * sx, y_lane, e[2] + 1.6]),
                   np.array([e[0] + 1.25 * sx, y_lane, 34.1])]
            pts[1] = np.array([e[0] + 0.5 * sx, y_mid, e[2]])
        else:                # high wires: already above the cradle top, sideways and straight on inboard
            pts = [e, np.array([e[0] + 0.4 * sx, y_mid, e[2]]), np.array([e[0] + 0.8 * sx, y_lane, e[2]]),
                   np.array([e[0] + 1.6 * sx + 0.5 * x_lane, y_lane, e[2]]), np.array([e[0] + 3.2 * sx + x_lane, y_lane, 0.5 * (e[2] + 35.4)])]
        for i in range(len(S)):
            if 6.0 <= d[i] <= Ltot - 6.0:
                pts.append(S[i] + o * L[i])
        pts += [F[k - 1] + np.array([0, 0, 3.0]), F[k - 1]]
        P = spline(chaikin(np.array(pts), 2), 6)
        Q, C, r, dev, step = fusion_points(P)
        out.append(dict(board_pin=k, motor_pin=m, func=FUNC[m - 1], path=Q, curve=C, minR=r, dev=dev, step=step))
    return sorted(out, key=lambda w: w['board_pin'])


def min_pair(ws):
    from scipy.spatial import cKDTree
    best = (1e9, None)
    for a in range(6):
        for b in range(a + 1, 6):
            Pa, Pb = ws[a]['curve'], ws[b]['curve']
            dd, _ = cKDTree(Pb).query(Pa)
            i = int(np.argmin(dd))
            if dd[i] < best[0]:
                best = (float(dd[i]), (ws[a]['board_pin'], ws[b]['board_pin'], np.round(Pa[i], 1).tolist()))
    return best


def min_bend(P):
    d1 = np.gradient(P, axis=0); d2 = np.gradient(d1, axis=0)
    k = np.linalg.norm(np.cross(d1, d2), axis=1) / np.maximum(np.linalg.norm(d1, axis=1) ** 3, 1e-12)
    return 1.0 / k[2:-2].max()


if __name__ == '__main__':
    result = dict(wire_d=WIRE_D, pin1_top=PIN1_TOP, colours=COLOUR, leads=[])
    for side in (-1, 1):
        ws = wires(side)
        g, where = min_pair(ws)
        twist, perm = 0, 'flat ribbon'
        c, E, dE, F, pph, psh = lead(side)
        print('%s: twist %d deg, slots %s -> closest wire centres %.2f mm (wire d %.1f) at pins %s' % (c['id'], twist, perm, g, WIRE_D, where))
        for w in ws:
            print('   board pin %d %-6s <- motor pin %d %-11s length %5.1f mm, %3d Fusion points (%.1f mm), tightest bend %.2f mm, off design %.2f mm' % (
                w['board_pin'], BOARD_PIN[w['board_pin'] - 1], w['motor_pin'], w['func'], length(w['curve']), len(w['path']), w['step'], w['minR'], w['dev']))
        result['leads'].append(dict(id=c['id'], board=('J301' if side < 0 else 'J302'), twist=twist, slots=perm,
                                    plugs=[pph, psh],
                                    wires=[dict(board_pin=w['board_pin'], motor_pin=w['motor_pin'], func=w['func'],
                                                colour=COLOUR[w['func']], path=[[round(v, 3) for v in p] for p in w['path']]) for w in ws]))
    json.dump(result, open(os.path.join(H, 'c21_jst.json'), 'w'), indent=1)
    import trimesh
    from c21_scene import load
    from c21_harness import path as cpath
    from scipy.spatial import cKDTree
    M = {n: load(n) for n in ('frame', 'deck', 'bridge', 'cradle', 'pboard', 'pcb', 'lift')}
    fr = M['frame']
    M['frame'] = trimesh.util.concatenate([p for p in fr.split(only_watertight=False)
                                           if np.all(np.abs(p.bounds[:, 0]) < 120) and np.all(np.abs(p.bounds[:, 1]) < 130)])
    others = {k['id']: (cpath(k), k['dia'] / 2) for k in CABLES if k['id'] not in ('C1', 'C2')}
    print('\nclearance (wire surface to each part; the first and last 3 mm of each wire sit in their plug):')
    for ld in result['leads']:
        worst = []
        for w in ld['wires']:
            P = fit_curve(np.array(w['path']), 0.25)[0]
            dal = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            sel = (dal > 3) & (dal < dal[-1] - 3)
            for n, m in M.items():
                _, dist, _ = trimesh.proximity.closest_point(m, P[sel])
                inside = m.contains(P[sel])
                i = int(np.argmin(np.where(inside, -dist, dist)))
                worst.append((round(float(-dist[i] if inside[i] else dist[i] - WIRE_D / 2), 2), n, w['board_pin'], np.round(P[sel][i], 1).tolist()))
            for oid, (Q, r) in others.items():
                dd, _ = cKDTree(Q).query(P[sel])
                i = int(np.argmin(dd))
                worst.append((round(float(dd[i] - r - WIRE_D / 2), 2), oid, w['board_pin'], np.round(P[sel][i], 1).tolist()))
        worst.sort()
        print('  %s wires: %s' % (ld['id'], '; '.join('%s %.2f (pin %d at %s)' % (n, g, k, p) for g, n, k, p in worst[:5])))
        for pl in ld['plugs']:
            lo, hi = np.array(pl['lo']), np.array(pl['hi'])
            g = np.mgrid[lo[0]:hi[0]:0.4, lo[1]:hi[1]:0.4, lo[2]:hi[2]:0.4].reshape(3, -1).T
            hits = {n: int(m.contains(g).sum()) for n, m in M.items() if n not in ('pcb',)}
            print('    %-55s inside parts: %s' % (pl['name'][:55], {k: v for k, v in hits.items() if v} or 'none'))
