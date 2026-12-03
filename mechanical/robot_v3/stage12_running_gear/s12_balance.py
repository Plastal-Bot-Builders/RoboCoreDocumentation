"""Stage 12 balance study (offline, from s12_mass_dump.json).

Mass model: printed parts = volume x effective density (PETG 1.27 solid x fill factor), TPU, steel/brass hardware by
volume; bought modules at catalogue mass spread over their own body centroids. Lift poses are reached from the dumped
pose (theta0) exactly like the joints move them: arms about P1, links about P2, head + jaws translate.
"""
import json
import math
import re
import sys

HERE = __file__.rsplit('/', 1)[0]
P1 = (64.0, 77.0); P2 = (64.9, 59.0); L = 66.0
WHEEL_X = 68.6                                   # tyre mid-plane (contact line)
FRONT = (73.0, 6.9); REAR = (-82.5, 6.3); R_BALL = 6.35
G = 9.81

CATALOGUE = {                                    # g per module (each module = all bodies under one occurrence)
    'MG90S': 13.4, 'DG01D-E motor with encoder': 35.0, 'RoboCore_V2': 25.0,
    'HCSR04 Ultrasonic Sensor': 8.5, 'RoboCore_LineSensor': 6.0, 'Battery cells': 46.0 * 3,
}


def module_of(path):
    parts = re.split(r'(?<=:\d)\+|(?<=:\d\d)\+', path)
    for p in parts:
        base = re.sub(r':\d+$', '', p)
        for k in CATALOGUE:
            if base.startswith(k):
                return k, '+'.join(parts[:parts.index(p) + 1])
    return None, None


def density(comp, petg):
    c = comp.lower()
    if 'tyre' in c or 'tpu' in c:
        return 1.21 * 0.9
    if 'heat-set insert' in c:
        return 8.5
    if any(k in c for k in ('screw', 'nut ', 'washer', 'dowel', 'ball steel', 'bearing')):
        return 7.85
    if 'horn' in c:
        return 1.15
    return 1.27 * petg                            # printed PETG (tray, frames, lift, head, jaws, wheels, bridges)


def build(rows, petg=0.8, motor=35.0, wiring=20.0):
    cat = dict(CATALOGUE); cat['DG01D-E motor with encoder'] = motor
    mods = {}
    items = []                                    # (mass g, [x,y,z], grp, label)
    for r in rows:
        k, key = module_of(r['path'])
        if k:
            m = mods.setdefault(key, {'k': k, 'grp': r['grp'], 'v': 0.0, 'c': [0, 0, 0]})
            m['v'] += r['vol']
            for i in range(3):
                m['c'][i] += r['vol'] * r['c'][i]
            continue
        items.append((r['vol'] * density(r['comp'], petg), r['c'], r['grp'], r['comp']))
    for key, m in mods.items():
        items.append((cat[m['k']], [v / m['v'] for v in m['c']], m['grp'], m['k']))
    if wiring:
        items.append((wiring, [0.0, -5.0, 40.0], 'chassis', 'wiring, switch, connectors (allowance)'))
    return items


def pose(items, th, th0, payload=0.0):
    a = math.radians(th - th0)
    dy = L * (math.cos(math.radians(th)) - math.cos(math.radians(th0)))
    dz = L * (math.sin(math.radians(th)) - math.sin(math.radians(th0)))
    out = []
    for m, c, g, lab in items:
        x, y, z = c
        if g in ('arms', 'links'):
            py, pz = P1 if g == 'arms' else P2
            y, z = py + (y - py) * math.cos(a) - (z - pz) * math.sin(a), pz + (y - py) * math.sin(a) + (z - pz) * math.cos(a)
        elif g in ('head', 'jawR', 'jawL'):
            y, z = y + dy, z + dz
        out.append((m, (x, y, z), g, lab))
    if payload:
        out.append((payload, (0.0, 180.0 + dy, 67.0 + dz), 'payload', 'payload between the pads'))
    return out


def cg(pts):
    M = sum(p[0] for p in pts)
    return M, [sum(p[0] * p[1][i] for p in pts) / M for i in range(3)]


def edge_dist(x, y, a, b):
    (x1, y1), (x2, y2) = a, b
    return abs((y2 - y1) * x - (x2 - x1) * y + x2 * y1 - y2 * x1) / math.hypot(y2 - y1, x2 - x1)


def report(items, th0, poses=(-50, 0, 40), payloads=(0, 50, 100)):
    lines = []
    for th in poses:
        for pl in payloads:
            M, (x, y, z) = cg(pose(items, th, th0, pl))
            if y >= 0:
                front = M * y / FRONT[0]; wheels = M - front; rear = 0.0
                rock = G * y / z                                   # nose lifts off the front ball (rocks onto the rear ball)
                tip_pitch = G * (FRONT[0] - y) / z                 # braking: over the front ball
            else:
                rear = M * (-y) / (-REAR[0]); wheels = M - rear; front = 0.0
                rock = G * (-y) / z
                tip_pitch = G * (y - REAR[0]) / z
            side = min(edge_dist(x, y, (WHEEL_X, 0), (0, FRONT[0])), edge_dist(x, y, (-WHEEL_X, 0), (0, FRONT[0])),
                       edge_dist(x, y, (WHEEL_X, 0), (0, REAR[0])), edge_dist(x, y, (-WHEEL_X, 0), (0, REAR[0])))
            tip_payload = M * (FRONT[0] - y) / (180.0 + L * (math.cos(math.radians(th)) - 1) - FRONT[0]) if pl == 0 else None
            lines.append(dict(theta=th, payload=pl, mass=M, x=x, y=y, z=z, wheels=wheels / M, front=front / M, rear=rear / M,
                              rock=rock, tip_pitch=tip_pitch, side=side, a_side=G * side / z, tip_payload=tip_payload))
    return lines


def lift_torque(items, th0, payload):
    """Static torque at the lift servo (P1) to hold the head level-ish, N*m, worst pose (theta 0)."""
    pts = pose(items, 0, th0, payload)
    t = 0.0
    for m, (x, y, z), g, lab in pts:
        if g in ('head', 'jawR', 'jawL', 'payload'):
            t += m / 1000 * G * L / 1000                          # parallelogram: head weight acts at the link length
        elif g in ('arms', 'links'):
            piv = P1 if g == 'arms' else P2
            t += m / 1000 * G * (y - piv[0]) / 1000
    return t


if __name__ == '__main__':
    d = json.load(open(HERE + '/s12_mass_dump.json'))
    rows, th0 = d['rows'], d['theta0']
    base = build(rows)
    M, c = cg(pose(base, 0, th0))
    out = ['theta0 (dumped pose) %.2f deg' % th0, 'total %.0f g, CG x %.1f y %.1f z %.1f (lift level, no payload)' % (M, *c), '']
    groups = {}
    for m, cc, g, lab in base:
        k = lab.split(' (')[0][:44]
        e = groups.setdefault(k, [0, 0, 0, 0])
        e[0] += m
        for i in range(3):
            e[i + 1] += m * cc[i]
    out.append('%-44s %7s %7s %7s' % ('mass breakdown', 'g', 'y', 'z'))
    for k, e in sorted(groups.items(), key=lambda kv: -kv[1][0]):
        if e[0] >= 2.0:
            out.append('%-44s %7.1f %7.1f %7.1f' % (k, e[0], e[2] / e[0], e[3] / e[0]))
    out.append('')
    out.append('pose  payload  mass   CG y   CG z  wheels  front  rear  rock(m/s2) brake-tip(m/s2) side-margin(mm) turn-tip(m/s2) tip-payload(g)')
    for r in report(base, th0):
        out.append('%+4d  %5d g  %4.0f  %5.1f  %5.1f   %3.0f%%   %3.0f%%  %3.0f%%   %6.1f      %6.1f          %5.1f          %5.1f        %s' % (
            r['theta'], r['payload'], r['mass'], r['y'], r['z'], 100 * r['wheels'], 100 * r['front'], 100 * r['rear'],
            r['rock'], r['tip_pitch'], r['side'], r['a_side'], '%.0f' % r['tip_payload'] if r['tip_payload'] else ''))
    out.append('')
    for petg, motor in ((0.7, 30.0), (0.8, 35.0), (0.95, 40.0)):
        it = build(rows, petg, motor)
        rr = report(it, th0, poses=(0,), payloads=(0, 50))
        out.append('sensitivity PETG fill %.2f, motor %2.0f g: level CG y %.1f (empty) / %.1f (+50 g), mass %.0f g' % (
            petg, motor, rr[0]['y'], rr[1]['y'], rr[0]['mass']))
    out.append('')
    for pl in (0, 50, 100, 150):
        t = lift_torque(base, th0, pl)
        out.append('lift servo holding torque at level reach, payload %3d g: %.3f N*m = %.2f kg*cm (MG90S stall ~2.2 kg*cm @ 6 V)' % (pl, t, t / G * 100))
    txt = '\n'.join(out)
    open(HERE + '/s12_balance_results.txt', 'w').write(txt + '\n')
    print(txt)
