"""Stage 21c: the servo and sensor cables wire by wire (Fred, 2026-11-25: "Now model the servo and sensor cables wire by
wire"). Same method as the JST motor leads (c21_jst.py): a flat ribbon along the cable's centreline, each wire ending at
its own pin, points evenly spaced along the arc, checks run on the curve Fusion builds.

  C6 lift servo     MG90S factory lead, 3 wires d 1.0 (pitch 1.05), DuPont 1x3 on J401 (pins along y, pin 1 = signal
                    at the front); ribbon width vertical (on edge), so it bends straight down into the housing
  C7 gripper servo  as C6 on J402, plus the 150 mm extension: inline DuPont pair on the straight run along the lift arm
  C8 ultrasonic     4 DuPont jumpers d 1.2 (pitch 1.3), 1x4 housings on the HC-SR04P header and on J403 (pins along x)
  C9 line sensor    module lead 5 wires d 1.2 (pitch 1.3), 1x5 housings on the module and on J404; CROSSED: module GND
                    (wire 5) goes to board pin 2 over L, C, R (errata E-009)
Device ends: servo leads leave the case as a ribbon; sensor housings are placed square to the cable at the route start
(device header orientation approximate; the HC-SR04 instance in Stage 18 is misplaced, the TCRT5000 mount is a proposal).
Writes c21_wires.json (same schema as c21_jst.json, plugs may be oriented boxes: centre / axes / size).
Run: uv run --no-project --python 3.12 --with trimesh --with numpy --with scipy --with rtree --with networkx python c21_wires.py"""
import json
import os
import numpy as np
from c21_harness import CABLES, BOARD, chaikin, spline, length, DUPONT_TOP, PCB_TOP
from c21_jst import frame, fit_curve, fusion_points

H = os.path.dirname(os.path.abspath(__file__))
HOUSING_BOT = PCB_TOP + 2.5                    # DuPont housing sits on the header plastic
# KiCad v2.0-as-built pads (robot x, y), pin 1 first
PADS = {'J401': [(-26.6, 4.64), (-26.6, 2.1), (-26.6, -0.44)],
        'J402': [(26.6, 4.64), (26.6, 2.1), (26.6, -0.44)],
        'J403': [(-26.8, -25.75), (-24.26, -25.75), (-21.72, -25.75), (-19.18, -25.75)],
        'J404': [(15.2, -25.75), (17.74, -25.75), (20.28, -25.75), (22.82, -25.75), (25.36, -25.75)]}
RED, BLACK = (200, 30, 30), (25, 25, 25)
SPEC = {
    # servo leads start at the MG90S models' own wire stubs (Fred, 25 Nov: "the cables outlet on the servos is shown on the
    # side and that the right place to connect them from"); stub ends measured by c21_servo_probe.py (insulation ends,
    # d 1.2 at 1.2 pitch, colours as the model: yellow signal, red +, brown GND), device order signal, +, GND
    'C6': dict(d=1.2, p=1.2, axis='V', funcs=['signal (yellow)', '+ (red)', 'GND (brown)'],
               colours=[(255, 220, 0), (220, 20, 20), (150, 75, 0)], device_housing=False,
               stub=dict(ends=[(-1.331, 72.404, 78.196), (-1.331, 72.404, 76.996), (-1.331, 72.404, 75.796)], dir=(0, 1, 0)),
               # out forward, round the servo's bottom face at x -10 (case at x >= -6.3, tower top below z 68), back to J401
               route=[(-1.331, 72.404, 76.996), (-1.331, 75.4, 76.996), (-3.5, 78.3, 75.5), (-8.0, 77.5, 73.5), (-10.0, 72.0, 72.5),
                      (-10.0, 60.0, 72.5), (-11.5, 46.0, 71.5), (-16.0, 32.0, 71.0), (-21.5, 17.0, 71.5), (-26.6, 2.1, DUPONT_TOP)]),
    'C7': dict(d=1.2, p=1.2, axis='V', funcs=['signal (yellow)', '+ (red)', 'GND (brown)'],
               colours=[(255, 220, 0), (220, 20, 20), (150, 75, 0)], device_housing=False, inline_at=(34.2, 100.0, 99.0),
               twist_span=(0.04, 0.30),   # quarter turn done over the gripper head: the inline plug then stands on edge beside the arm
               stub=dict(ends=[(8.804, 133.361, 140.025), (10.004, 133.361, 140.025), (11.204, 133.361, 140.025)], dir=(0, -1, 0)),
               # out backwards over the gripper head, then the old run beside the right lift arm (x 34) down to J402
               route=[(10.004, 133.361, 140.025), (10.004, 130.4, 139.9), (13.0, 126.0, 138.5), (24.0, 121.0, 134.0), (31.0, 117.0, 124.0),
                      (34.5, 112.0, 108.0), (34.0, 88.0, 90.0), (34.0, 68.0, 76.0), (33.5, 55.0, 62.0), (31.0, 40.0, 51.0), (29.0, 22.0, 57.0),
                      (26.6, 2.1, DUPONT_TOP)]),
    'C8': dict(d=1.2, p=1.3, axis='L', funcs=['VCC', 'TRIG', 'ECHO', 'GND'],
               colours=[RED, (235, 205, 30), (40, 160, 70), BLACK], device_housing=True),
    'C9': dict(d=1.2, p=1.3, axis='L', funcs=['VCC', 'L', 'C', 'R', 'GND'],
               colours=[RED, (235, 235, 235), (235, 205, 30), (40, 90, 200), BLACK], device_housing=True, tail=14.0, rib_end=11.0,
               # inboard of the tube route, under the frame's front crossbar (y 39-44, z >= 50) (the 6.5 mm ribbon touched the C2 lead at y 34 and the frame at the
               # module end, 25 Nov); module end 1.5 mm further back (the mount is a proposal anyway)
               route=[(-2.5, 66.5, 17.0), (5.5, 64.5, 26.0), (10.0, 59.0, 36.0), (11.0, 50.0, 45.5), (11.0, 40.0, 47.6), (11.5, 30.0, 49.5), (14.0, 18.0, 54.0),
                      (19.0, -10.0, 56.0), (20.28, -22.0, 60.0), (20.28, -25.75, DUPONT_TOP)]),
}
TAIL_H = 10.0          # vertical last leg above the housing top
RIB_END = 7.0          # the ribbon stops this far (arc) before the housing top; wires then spread to the pins


def wire_route(c, sp):
    """the harness route with a vertical last leg into the housing (the tube model ended on a horizontal approach)."""
    R = [list(p) for p in sp.get('route', c['route'])]
    xc, yc, top = R[-1]
    h = sp.get('tail', TAIL_H)
    u = np.array([xc - R[-3][0], yc - R[-3][1]])
    u /= np.linalg.norm(u)
    R[-2] = [xc - 7.0 * u[0], yc - 7.0 * u[1], top + h]                   # 7 mm level run before the drop (soft corner)
    return np.array(R[:-1] + [[xc, yc, top + h], [xc, yc, top]], float)


def board_pin_of(c):
    """device pin index (0-based, device order) -> board pin index (0-based)."""
    pins = BOARD[c['board']]['pins']
    return [pins.index(b) for a, b in c['pinmap']]


def build(cid):
    c = next(k for k in CABLES if k['id'] == cid)
    sp = SPEC[cid]
    n = len(sp['funcs'])
    R = wire_route(c, sp)
    S = spline(chaikin(R, c.get('smooth', 3)), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    T, L, V = frame(S)
    W = V if sp['axis'] == 'V' else L
    Ltot = d[-1]
    iend = int(np.searchsorted(d, Ltot - sp.get('rib_end', RIB_END))) - 1
    F = [np.array([x, y, DUPONT_TOP]) for x, y in PADS[c['board']]]
    row = F[-1] - F[0]
    bp = board_pin_of(c)
    flip = 1.0 if np.dot(W[iend], row) > 0 else -1.0
    sp['twist'] = 0.0
    if 'stub' in sp:   # lane direction set by the stubs at the start and by the header row at the end, turned in between
        E = np.array(sp['stub']['ends'], float)
        u = E[-1] - E[0]
        ps = np.arctan2(np.dot(u, V[0]), np.dot(u, L[0]))
        pe = np.arctan2(np.dot(row, V[iend]), np.dot(row, L[iend]))
        pe += 2 * np.pi * np.round((ps - pe) / (2 * np.pi))
        a, b = sp.get('twist_span', (0.25, 0.75))
        tt = np.clip((d / Ltot - a) / (b - a), 0, 1)
        tt = tt * tt * (3 - 2 * tt)
        phi = ps + (pe - ps) * tt
        W = np.cos(phi)[:, None] * L + np.sin(phi)[:, None] * V
        flip = 1.0
        sp['twist'] = float(np.degrees(pe - ps))
    off = [flip * (j - (n - 1) / 2.0) * sp['p'] for j in range(n)]       # lane offset of device pin j
    plugs = []
    lo = np.min(np.array(F), 0) - [1.27, 1.27, 0]
    hi = np.max(np.array(F), 0) + [1.27, 1.27, 0]
    lo[2], hi[2] = HOUSING_BOT, DUPONT_TOP
    plugs.append(dict(name='DuPont 1x%d housing on %s' % (n, c['board']), lo=lo.tolist(), hi=hi.tolist()))
    d0 = 0.0
    if sp['device_housing']:
        t0, w0 = T[0], W[0] * flip
        nrm = np.cross(t0, w0)
        plugs.insert(0, dict(name='DuPont 1x%d housing on the %s header' % (n, 'HC-SR04P' if cid == 'C8' else 'TCRT5000 module'),
                             centre=(S[0] - 7.0 * t0).tolist(), axes=[t0.tolist(), w0.tolist(), nrm.tolist()], size=[14.0, n * 2.54, 2.54]))
        d0 = 6.0
    if 'inline_at' in sp:
        i = int(np.argmin(np.linalg.norm(S - np.array(sp['inline_at']), axis=1)))
        nrm = np.cross(T[i], W[i])
        plugs.append(dict(name='DuPont inline pair (servo lead to 150 mm extension)', centre=S[i].tolist(),
                          axes=[T[i].tolist(), W[i].tolist(), nrm.tolist()], size=[26.0, n * 2.54 + 0.3, 2.84]))
    wires = []
    for j in range(n):
        k = bp[j]
        pts = []
        if sp['device_housing']:
            pts.append(S[0] + flip * (j - (n - 1) / 2.0) * 2.54 * W[0])           # back face of the device housing, 2.54 pitch
        crossed = cid == 'C9' and j == n - 1
        ig = iend                    # (leaving 4 mm earlier was tried: 0.81 mm to the L wire on the way down)
        for i in range(len(S)):
            if d0 <= d[i] <= d[ig]:
                pts.append(S[i] + off[j] * W[i])
        if crossed:     # module GND over L, C, R to board pin 2: lift it off the ribbon on the outside of the bend
            nrm = np.cross(T[ig], W[ig])
            nrm *= 1.0 if nrm[1] >= 0 else -1.0            # towards +y, away from the drop
            a = S[ig] + off[j] * W[ig]
            b = a + 2.6 * nrm + 2.0 * T[ig]                                  # out of the ribbon first, no sideways move
            pts += [b, np.array([F[k][0], F[k][1], b[2] - 3.5]) + 2.6 * nrm, F[k] + [0, 0, 3.0] + 0.8 * nrm, F[k] + [0, 0, 1.2]]
        else:
            pts.append(F[k] + [0, 0, 3.5])
        pts.append(F[k])
        P = spline(chaikin(np.array(pts), 2), 6)
        Q, C, r, dev, step = fusion_points(P, r_min=max(0.8, sp['d'] * 0.75))
        wires.append(dict(device_pin=j + 1, board_pin=k + 1, func=sp['funcs'][j], board_func=BOARD[c['board']]['pins'][k],
                          colour=sp['colours'][j], path=Q, curve=C, minR=r, dev=dev, step=step, crossed=bool(crossed)))
    return c, sp, plugs, wires


def obox_points(pl, h=0.4):
    if 'lo' in pl:
        lo, hi = np.array(pl['lo']), np.array(pl['hi'])
        return np.mgrid[lo[0]:hi[0]:h, lo[1]:hi[1]:h, lo[2]:hi[2]:h].reshape(3, -1).T
    c, A, s = np.array(pl['centre']), np.array(pl['axes']), np.array(pl['size'])
    g = np.mgrid[-s[0] / 2:s[0] / 2:h, -s[1] / 2:s[1] / 2:h, -s[2] / 2:s[2] / 2:h].reshape(3, -1).T
    return c + g @ A


if __name__ == '__main__':
    import trimesh
    from scipy.spatial import cKDTree
    from c21_scene import load
    from c21_harness import path as cpath
    out = dict(leads=[])
    built = [build(cid) for cid in ('C6', 'C7', 'C8', 'C9')]
    for c, sp, plugs, ws in built:
        best = (9, None)
        for a in range(len(ws)):
            for b in range(a + 1, len(ws)):
                dd, _ = cKDTree(ws[b]['curve']).query(ws[a]['curve'])
                i = int(np.argmin(dd))
                if dd[i] < best[0]:
                    best = (float(dd[i]), (ws[a]['device_pin'], ws[b]['device_pin'], np.round(ws[a]['curve'][i], 1).tolist()))
        print('%s %s: wire d %.1f, ribbon turned %.0f deg, closest wire centres %.2f mm at %s' % (c['id'], c['name'][:40], sp['d'], sp['twist'], best[0], best[1]))
        for w in ws:
            print('   device pin %d %-15s -> board pin %d %-12s length %5.1f, %3d pts (%.2f), bend %.2f, off design %.2f%s' % (
                w['device_pin'], w['func'], w['board_pin'], w['board_func'], length(w['curve']), len(w['path']), w['step'], w['minR'], w['dev'],
                '  CROSSED' if w['crossed'] else ''))
        out['leads'].append(dict(id=c['id'], board=c['board'], wire_d=sp['d'], plugs=plugs,
                                 wires=[dict(device_pin=w['device_pin'], board_pin=w['board_pin'], func=w['func'], board_func=w['board_func'],
                                             colour=w['colour'], path=[[round(v, 3) for v in p] for p in w['path']]) for w in ws]))
    json.dump(out, open(os.path.join(H, 'c21_wires.json'), 'w'), indent=1)
    M = {nm: load(nm) for nm in ('frame', 'deck', 'bridge', 'cradle', 'pboard', 'pcb', 'motors')}
    for nm in ('tray', 'servo_1', 'servo_2'):       # live lift tray + servo cases from c21_servo_probe.py (25 Nov)
        M[nm] = trimesh.load(os.path.join(H, 'work', nm + '.obj'), force='mesh')
    fr = M['frame']
    M['frame'] = trimesh.util.concatenate([p for p in fr.split(only_watertight=False)
                                           if np.all(np.abs(p.bounds[:, 0]) < 120) and np.all(np.abs(p.bounds[:, 1]) < 130)])
    others = {k['id']: (cpath(k), k['dia'] / 2) for k in CABLES if k['id'] in ('C3', 'C4', 'C5')}
    J = json.load(open(os.path.join(H, 'c21_jst.json')))
    for ld in J['leads']:
        others[ld['id'] + ' wires'] = (np.vstack([fit_curve(np.array(w['path']), 0.3)[0] for w in ld['wires']]), J['wire_d'] / 2)
    mine = {c['id']: (np.vstack([w['curve'] for w in ws]), sp['d'] / 2) for c, sp, _, ws in built}
    print('\nclearance (wire surface; first/last 3 mm sit in the housings):')
    for c, sp, plugs, ws in built:
        worst = []
        for w in ws:
            P = w['curve']
            dal = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            sel = (dal > 3) & (dal < dal[-1] - 3)
            Ps = P[sel][::2]
            for nm, m in M.items():
                _, dist, _ = trimesh.proximity.closest_point(m, Ps)
                inside = m.contains(Ps)
                i = int(np.argmin(np.where(inside, -dist, dist)))
                worst.append((round(float(-dist[i] if inside[i] else dist[i] - sp['d'] / 2), 2), nm, w['device_pin'], np.round(Ps[i], 1).tolist()))
            for oid, (Qo, r) in list(others.items()) + [(k, v) for k, v in mine.items() if k != c['id']]:
                dd, _ = cKDTree(Qo).query(Ps)
                i = int(np.argmin(dd))
                worst.append((round(float(dd[i] - r - sp['d'] / 2), 2), oid, w['device_pin'], np.round(Ps[i], 1).tolist()))
        worst.sort()
        seen, rows = set(), []
        for g, nm, k, p in worst:
            if nm not in seen:
                seen.add(nm)
                rows.append('%s %.2f (wire %d at %s)' % (nm, g, k, p))
        print('  %s: %s' % (c['id'], '; '.join(rows[:6])))
        for pl in plugs:
            G = obox_points(pl)
            hits = {nm: int(m.contains(G).sum()) for nm, m in M.items() if nm != 'pcb'}
            print('    %-58s inside parts: %s' % (pl['name'][:58], {k: v for k, v in hits.items() if v} or 'none'))
