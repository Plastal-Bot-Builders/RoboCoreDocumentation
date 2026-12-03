"""Stage 21 cable harness for the Stage 18 V-wheel robot with a V2.0 controller (Fred, 2026-11-24: "We need to model the
cables to see how every thing connects"; V2.0 board, new contacts in our cradle, Stage 18 first, prepared offline while
Fusion's connection is down).

ONE source of truth for: every cable, its two connectors, the pin-by-pin map, the wire, a 3D route (waypoints in
robot/body coordinates, mm) and the length. Writes c21_harness.json (read by c21_preview.py and the Fusion builder
c21_fusion_build.py) and prints the cable schedule + a clearance check of every route against the offline scene.

Endpoint sources (accuracy):
  board connectors  V2.0 KiCad (v2.0-as-built tag), PCB top z 45.5 in Stage 18                       exact
  motor plugs       Stage 20 survey of the Stage 18 robot: PH headers x +-(31.6..35.5), y -58..-53.3, z 25.6..39.4  +-1 mm
  protection board  Stage 20 holder (placeholder board, pads facing out)                                +-2 mm (board not measured)
  lift servo lead   tab screws (12, 44.7/72.5, 77) from Stage 19 -> case y 47.0..69.8, lead at the y 47 end   +-5 mm
  gripper servo     tab screws in the live model (2026-11-25): case y 133..161, lead at the y 160 end     +-5 mm
  HC-SR04 pins      Stage 06 (PCB front y 74, bottom z 23.5; pins bent back as Stage 06 advised)          +-5 mm
  TCRT5000 module   PROPOSED position in the old line-sensor opening (mount not designed yet)           proposal
Run: uv run --no-project --python 3.12 --with trimesh --with numpy --with scipy --with rtree --with networkx python c21_harness.py"""
import json
import os
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
PCB_TOP = 45.5
DUPONT_TOP = PCB_TOP + 2.5 + 14.0          # header plastic + DuPont housing: wires leave the housing here
SH_TOP = PCB_TOP + 5.0                     # JST SH plug on a vertical socket
XT30_TOP = PCB_TOP + 18.5                  # XT30 female on the vertical male

# ---------------------------------------------------------------- board connectors (V2.0, robot x/y, pins in order)
BOARD = {
    'J102': dict(name='XT30 battery input (male, vertical)', pins=['BATT+', 'BATT-'], at=(-11.4, -26.25), pitch='5.0 mm'),
    'J301': dict(name='MOTOR 1 (left wheel), JST SH 1.0 6-pin vertical', pins=['M+', 'M-', '3V3', 'ENC A', 'ENC B', 'GND'], at=(-23.3, 19.55), pitch='1.0 mm'),
    'J302': dict(name='MOTOR 2 (right wheel), JST SH 1.0 6-pin vertical', pins=['M+', 'M-', '3V3', 'ENC A', 'ENC B', 'GND'], at=(23.3, 19.55), pitch='1.0 mm'),
    'J401': dict(name='SERVO 1 (IO38), 1x3 2.54 header', pins=['IO38 signal', '5.5V', 'GND'], at=(-26.6, 2.1), pitch='2.54 mm'),
    'J402': dict(name='SERVO 2 (IO39), 1x3 2.54 header', pins=['IO39 signal', '5.5V', 'GND'], at=(26.6, 2.1), pitch='2.54 mm'),
    'J403': dict(name='ULTRASONIC, 1x4 2.54 header', pins=['3V3', 'TRIG (IO40)', 'ECHO (IO41)', 'GND'], at=(-22.99, -25.75), pitch='2.54 mm'),
    'J404': dict(name='LINE, 1x5 2.54 header', pins=['3V3', 'GND', 'L (IO7)', 'C (IO10)', 'R (IO2)'], at=(20.28, -25.75), pitch='2.54 mm'),
}

# ---------------------------------------------------------------- cables
# pinmap: list of (device pin, board pin); 'route': waypoints from the device end to the board end
CABLES = [
    dict(id='C1', name='Motor 1 (left) - encoder motor lead, REVERSED', board='J301',
         device='Left DG01D-E (blue, ROB-16413) encoder board, JST PH 2.0 6-pin',
         device_pins=['M+', 'M-', 'V (3V3)', 'H1 (A)', 'H2 (B)', 'G (GND)'],
         wire='6 x 28 AWG, JST PH 2.0 6-pin housing at the motor, JST SH 1.0 6-pin at the board',
         pinmap=[(1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1)],
         note='V2.0 errata E-015: board pin k goes to motor pin 7-k. Check with the plug out: the motor coil (a few ohms) '
              'must read between BOARD pins 1 and 2.',
         dia=2.6, colour=(40, 40, 40),
         route=[(-26.1, -57.2, 33.5), (-24.6, -57.2, 34.8), (-21.0, -57.2, 35.6), (-19.3, -55.0, 35.6), (-18.0, -49.0, 35.6), (-17.6, -46.0, 35.6), (-16.6, -42.2, 35.6), (-16.6, -40.3, 38.6), (-16.0, -38.5, 42.8),
                (-10.0, -35.0, 43.1), (-3.0, -31.0, 42.8), (0.0, -27.5, 42.5), (-2.5, -22.0, 40.0), (-10.0, -8.0, 39.5), (-16.0, 8.0, 39.5),
                (-17.0, 22.0, 39.5), (-18.0, 32.5, 40.0), (-19.5, 36.5, 47.0), (-21.5, 30.5, 53.5), (-23.3, 19.55, 51.0)]),
    dict(id='C2', name='Motor 2 (right) - encoder motor lead, REVERSED', board='J302',
         device='Right DG01D-E (blue, ROB-16413) encoder board, JST PH 2.0 6-pin',
         device_pins=['M+', 'M-', 'V (3V3)', 'H1 (A)', 'H2 (B)', 'G (GND)'],
         wire='6 x 28 AWG, JST PH 2.0 6-pin housing at the motor, JST SH 1.0 6-pin at the board',
         pinmap=[(1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1)],
         note='as C1 (E-015 reversal); motor 2 = right wheel in the RoboCore library',
         dia=2.6, colour=(40, 40, 40),
         route=[(26.1, -57.2, 33.5), (24.6, -57.2, 34.8), (21.0, -57.2, 35.6), (19.0, -55.0, 35.6), (16.5, -50.0, 35.6), (15.0, -47.5, 35.6), (13.2, -45.0, 35.5), (12.0, -42.3, 35.5), (11.5, -40.3, 38.6), (11.5, -38.5, 42.4),
                (11.5, -33.0, 42.5), (11.5, -27.0, 42.4), (12.5, -22.0, 40.0), (16.0, 0.0, 39.5), (17.0, 22.0, 39.5), (18.0, 32.5, 40.0),
                (19.5, 36.5, 47.0), (21.5, 30.5, 53.5), (23.3, 19.55, 51.0)]),
    dict(id='C3', name='Battery lead - protection board P+/P- to the XT30', board='J102',
         device='1S protection board (5 A, DW01 + 4 x 8205A) P+ / P- pads, on the cradle rear face',
         device_pins=['P+', 'P-'],
         wire='2 x 20 AWG silicone (red P+, black P-), soldered to the pads, XT30 FEMALE at the board end',
         pinmap=[('P+', 'BATT+'), ('P-', 'BATT-')],
         note='V2.0 needs this protection board in the pack (E-001: rated 8 A or more recommended; the bought ones are '
              '5 A, so a long double stall can trip it, which is safe). Polarity: red to the XT30 pin marked +.',
         dia=3.6, colour=(200, 40, 40),
         route=[(6.75, -66.4, 25.0), (6.0, -68.5, 30.0), (2.0, -66.5, 35.4), (-4.0, -58.0, 35.5), (-9.5, -50.0, 35.3), (-10.5, -45.0, 37.0),
                (-10.5, -43.6, 43.0), (-10.5, -40.5, 48.0), (-11.0, -36.5, 56.0), (-11.4, -33.8, 63.0), (-11.4, -33.0, 66.5), (-11.4, -32.05, 68.8),
                (-11.4, -29.75, 69.75), (-11.4, -27.45, 68.8), (-11.4, -26.5, 66.5), (-11.4, -26.25, XT30_TOP)]),
    dict(id='C4', name='Cell bus minus - rear contacts to the protection board B-', board=None,
         device='rear (minus) contact bus of the 3 parallel cells, in the cradle rear end block',
         device_pins=['cells -'], wire='1 x 20 AWG black (or the board\'s nickel tab bent onto the bus)',
         pinmap=[('cells -', 'B-')],
         note='needs a wire slot in the new contact pockets (cradle contact redesign, next mechanical stage)',
         dia=1.8, colour=(20, 20, 20),
         route=[(-17.0, -60.5, 34.0), (-17.0, -64.5, 34.0), (-17.5, -66.6, 30.0), (-17.0, -66.3, 25.0)]),
    dict(id='C5', name='Cell bus plus - front contacts to the protection board B+', board=None,
         device='front (plus) contact bus of the 3 parallel cells, in the cradle front end block',
         device_pins=['cells +'], wire='1 x 20 AWG red',
         pinmap=[('cells +', 'B+')],
         note='runs over the cells under the board and the deck (lift it aside to change cells); bundle it with C3',
         dia=1.8, colour=(220, 60, 60), smooth=2,
         route=[(0.0, 22.0, 30.0), (2.0, 16.0, 35.4), (4.5, 0.0, 37.5), (6.0, -22.0, 39.8), (6.0, -27.0, 42.5), (6.0, -36.0, 42.6), (6.3, -38.6, 42.3),
                (6.6, -40.3, 38.6), (6.9, -41.4, 36.0), (7.2, -43.6, 35.4), (9.0, -50.0, 35.4), (13.0, -60.0, 35.4), (15.0, -65.0, 34.5), (16.5, -67.2, 30.5), (17.0, -66.3, 25.0)]),
    dict(id='C6', name='Lift servo (MG90S) - SERVO 1', board='J401',
         device='lift MG90S factory lead (about 250 mm, brown / red / orange), 3-pin DuPont',
         device_pins=['orange (signal)', 'red (+)', 'brown (GND)'],
         wire='the servo\'s own 3-wire lead (no extension)',
         pinmap=[('orange (signal)', 'IO38 signal'), ('red (+)', '5.5V'), ('brown (GND)', 'GND')],
         note='brown wire to the GND end of the header (pin 3, towards the rear of the board). Proposal: SERVO 1 = lift, '
              'SERVO 2 = gripper (the firmware and IDE examples should use the same numbers)',
         dia=2.2, colour=(200, 120, 40),
         route=[(-1.0, 46.0, 77.0), (-3.0, 40.0, 70.0), (-10.0, 34.0, 64.0), (-20.0, 20.0, 62.0), (-24.5, 8.0, 62.0), (-26.6, 2.1, DUPONT_TOP)]),
    dict(id='C7', name='Gripper servo (MG90S) - SERVO 2, along the lift arm', board='J402',
         device='gripper MG90S factory lead (about 250 mm), 3-pin DuPont, on the gripper head',
         device_pins=['orange (signal)', 'red (+)', 'brown (GND)'],
         wire='the servo\'s own lead + a 150 mm servo extension (the lead alone is too short with a service loop)',
         pinmap=[('orange (signal)', 'IO39 signal'), ('red (+)', '5.5V'), ('brown (GND)', 'GND')],
         note='follows the right lift arm with a service loop at the shoulder (P1, y 64, z 77) so the lift can travel '
              '-50..+40 deg; shown at the model pose (+27 deg). Tie it to the arm, not to the frame',
         dia=2.2, colour=(200, 120, 40),
         route=[(10.0, 160.0, 140.0), (22.0, 153.0, 143.0), (34.0, 136.0, 131.0), (34.5, 112.0, 108.0), (34.0, 88.0, 90.0), (34.0, 68.0, 76.0),
                (33.5, 55.0, 62.0), (31.0, 40.0, 51.0), (29.0, 22.0, 57.0), (26.6, 2.1, DUPONT_TOP)]),
    dict(id='C8', name='Ultrasonic (HC-SR04P) - ULTRASONIC', board='J403',
         device='HC-SR04P (3.3 V version) header VCC, TRIG, ECHO, GND (pins bent back, Stage 06)',
         device_pins=['VCC', 'TRIG', 'ECHO', 'GND'],
         wire='4 x DuPont female-female jumper, 150 mm, or a 1x4 housing both ends',
         pinmap=[('VCC', '3V3'), ('TRIG', 'TRIG (IO40)'), ('ECHO', 'ECHO (IO41)'), ('GND', 'GND')],
         note='same order on both ends: a STRAIGHT cable. Use the 3.3 V HC-SR04P (a 5 V HC-SR04 does not run on this '
              'header). The header is unkeyed (E-005): mark pin 1 on both ends',
         dia=2.6, colour=(60, 120, 200),
         route=[(0.0, 53.0, 46.0), (-5.0, 44.0, 45.5), (-12.0, 33.0, 47.0), (-18.0, 18.0, 51.0), (-21.0, -10.0, 55.0), (-23.0, -22.0, 60.0), (-22.99, -25.75, DUPONT_TOP)]),
    dict(id='C9', name='Line sensor (TCRT5000 3-channel) - LINE, CROSSED', board='J404',
         device='TCRT5000 3-channel module (67 x 27 mm) header VCC, L, C, R, GND',
         device_pins=['VCC', 'L', 'C', 'R', 'GND'],
         wire='the module\'s own 5-wire DuPont lead (about 200 mm), wires moved in the board-end housing',
         pinmap=[('VCC', '3V3'), ('L', 'L (IO7)'), ('C', 'C (IO10)'), ('R', 'R (IO2)'), ('GND', 'GND')],
         note='J404 is 3V3, GND, L, C, R but the module is VCC, L, C, R, GND: a straight lead would put GND on IO7. '
              'Re-pin the board-end housing (module pin 5 GND to board pin 2). Answers errata E-009. '
              'Module position is a PROPOSAL (new mount, next mechanical stage)',
         dia=2.8, colour=(60, 170, 90),
         route=[(-2.5, 68.0, 17.0), (6.0, 66.0, 26.0), (12.0, 60.0, 36.0), (14.0, 50.0, 44.0), (15.0, 36.0, 47.0), (16.0, 20.0, 52.0), (19.0, -10.0, 56.0),
                (20.28, -22.0, 60.0), (20.28, -25.75, DUPONT_TOP)]),
]


def spline(P, n_per=24):
    """Catmull-Rom through the waypoints (the same idea as Fusion's fitted spline)."""
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for t in np.linspace(0, 1, n_per, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return np.array(out)


def chaikin(P, iters=3):
    """corner cutting with both ends kept: rounds every corner, so the pipe can follow it."""
    P = np.asarray(P, float)
    for _ in range(iters):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1])
        P = np.array(Q)
    return P


def path(c):
    """the smooth path Fusion builds (dense points), from the waypoints."""
    S = spline(chaikin(c['route'], c.get('smooth', 3)), 8)
    keep = [0]
    for i in range(1, len(S)):
        if np.linalg.norm(S[i] - S[keep[-1]]) >= 1.5:
            keep.append(i)
    if keep[-1] != len(S) - 1:
        if len(keep) > 1 and np.linalg.norm(S[-1] - S[keep[-1]]) < 1.5:
            keep[-1] = len(S) - 1          # no tiny last segment: Fusion's fitted spline kinks on it (C7, 25 Nov)
        else:
            keep.append(len(S) - 1)
    return S[keep]


def min_bend(P):
    d1 = np.gradient(P, axis=0); d2 = np.gradient(d1, axis=0)
    k = np.linalg.norm(np.cross(d1, d2), axis=1) / np.maximum(np.linalg.norm(d1, axis=1) ** 3, 1e-12)
    i = int(np.argmax(k[2:-2])) + 2
    return 1 / k[i], P[i]


def length(P):
    return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


STD = [100, 150, 200, 250, 300]


def schedule():
    rows = []
    for c in CABLES:
        L = length(path(c))
        need = L + 20.0 + (40.0 if c['id'] == 'C7' else 0.0)        # 2 x 10 mm into the housings, + loop for the lift
        std = next((s for s in STD if s >= need), None)
        rows.append(dict(id=c['id'], routed_mm=round(L), needed_mm=round(need), standard_mm=std))
    return rows


def check():
    import trimesh
    from c21_scene import load
    M = {n: load(n) for n in ('frame', 'deck', 'bridge', 'cradle', 'pboard', 'pcb', 'motors', 'lift')}
    fr = M['frame']
    M['frame'] = trimesh.util.concatenate([p for p in fr.split(only_watertight=False)
                                           if np.all(np.abs(p.bounds[:, 0]) < 120) and np.all(np.abs(p.bounds[:, 1]) < 130)])
    res = {}
    for c in CABLES:
        S = path(c)
        r = c['dia'] / 2
        d_along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
        sel = (d_along > 6) & (d_along < d_along[-1] - 6)          # the first / last 6 mm enter their connector or pad
        worst = []
        for n, m in M.items():
            _, dist, _ = trimesh.proximity.closest_point(m, S[sel])
            inside = m.contains(S[sel])
            i = int(np.argmin(np.where(inside, -dist, dist)))
            gap = -dist[i] if inside[i] else dist[i] - r
            worst.append((round(float(gap), 2), n, np.round(S[sel][i], 1).tolist(), int(inside.sum())))
        worst.sort()
        res[c['id']] = worst[:3]
    # cable against cable (closest approach of the two surfaces)
    from scipy.spatial import cKDTree
    S = {c['id']: (path(c), c['dia'] / 2) for c in CABLES}
    pairs = []
    ids = list(S)
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            (Pa, ra), (Pb, rb) = S[ids[a]], S[ids[b]]
            d, i = cKDTree(Pb).query(Pa)
            k = int(np.argmin(d))
            pairs.append((round(float(d[k] - ra - rb), 2), ids[a], ids[b], np.round(Pa[k], 1).tolist()))
    pairs.sort()
    res['cable-cable'] = pairs[:6]
    return res


if __name__ == '__main__':
    sched = schedule()
    for c in CABLES:
        rb, pb = min_bend(path(c))
        print('%s  tightest bend %.2f mm (cable radius %.2f)%s' % (c['id'], rb, c['dia'] / 2, '  <-- too tight for a pipe' if rb <= c['dia'] / 2 * 1.05 else ''))
    json.dump(dict(board=BOARD, cables=[dict(c, route=[list(p) for p in c['route']], path=[[round(v, 3) for v in q] for q in path(c)])
                                        for c in CABLES], schedule=sched),
              open(os.path.join(H, 'c21_harness.json'), 'w'), indent=1)
    for s in sched:
        c = next(k for k in CABLES if k['id'] == s['id'])
        print('%s  %-58s routed %4d mm, needed %4d -> %s' % (s['id'], c['name'][:58], s['routed_mm'], s['needed_mm'],
                                                          ('%d mm lead' % s['standard_mm']) if s['standard_mm'] else 'custom'))
    print('\nclearance (closest gap of the cable surface to each part; negative = through it):')
    for cid, w in check().items():
        if cid == 'cable-cable':
            print('  closest cable pairs: ' + '; '.join('%s-%s %.1f mm at %s' % (a, b, g, p) for g, a, b, p in w))
        else:
            print('  %s  %s' % (cid, '; '.join('%s %.1f mm at %s%s' % (n, g, p, (' (%d pts inside)' % k) if k else '') for g, n, p, k in w)))
