"""Local: pc_hw_dump.json + pc_after_transforms.json (from pc_export_after.py in Fusion) -> pc_hw.json for pc_check.py
(ball-caster lift robot hardware with STEP file, kind, thread radii, motion group, designed contacts) and pc_counts.json
(metal parts per robot, by purchase item). Robots sit side by side in the design; an occurrence belongs to the robot
whose world-x offset is nearest: 0 (original), -225.6 (ball-caster lift), -451.2 (Stage 15/17 V-wheel), -676.8 (Stage 18).
Usage: python3 -I pc_hw_build.py"""
import json
import math
import os
import re
from collections import Counter, defaultdict

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
ROBOT = os.environ.get('PC_ROBOT', 'bc')      # bc = ball-caster lift robot, s18 = Stage 18 iteration
SUF = '' if ROBOT == 'bc' else '_s18'
DUMP = json.load(open(D + 'pc_hw_dump.json'))
T = json.load(open(D + 'pc_after_transforms%s.json' % SUF))
ROBOTS = {'original (x 0)': 0.0, 'ball-caster lift': -225.6, 'Stage 15/17 V-wheel': -451.2, 'Stage 18 iteration': -676.8}
CHECK_PARENTS = ('Stage 10 Lift + gripper (tray copy):1', 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1',
                 'Stage 12 Running gear + sensors (tray copy):1')
DX, DZ = (225.6, 0.0) if ROBOT == 'bc' else (676.8, 4.5)     # robot = world + (DX, 0, DZ)
RNAME = 'ball-caster lift' if ROBOT == 'bc' else 'Stage 18 iteration'
FRAME = 'tray' if ROBOT == 'bc' else 'frame18'


def in_lift(path):
    return '+Stage 10 Lift + gripper (tray copy):' in path or path.startswith('Stage 10 Lift + gripper (tray copy):')


def in_check(path):
    return in_lift(path) or (ROBOT == 'bc' and path.startswith(CHECK_PARENTS[1:]))
P1, P2, L = (64.0, 77.0), (64.9, 59.0), 66.0


def step_of(n):
    if n.startswith('Screw MG90S kit tab'):
        return 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step', 'screw', 1.0, 0.85, 'MG90S kit tab self-tapper 2.0x8 (servo bag)'
    if n.startswith('Screw MG90S kit horn'):
        return 'Screw_MG90S_kit_horn_PM2.5x4_pan.step', 'screw', 1.25, None, 'MG90S kit horn screw M2.5x4 (servo bag)'
    if n.startswith('Screw 2 mm self-tapper'):
        return 'Screw_ISO7045_M2x6_pan.step', 'screw', 1.0, 0.85, '2 mm self-tapper, salvaged (not bought)'
    m = re.match(r'Nut ISO (\d+) M(\d+)', n)
    if m and m.group(2) != '3':
        return None, 'nut', None, None, 'ISO %s M%s %s' % (m.group(1), m.group(2), 'nyloc nut' if m.group(1) == '10511' else 'hex nut')
    m = re.match(r'Screw ISO (\d+) M(\d+)x(\d+) (\w+)', n)
    if m:
        d = int(m.group(2))
        return ('Screw_ISO%s_M%sx%s_%s.step' % m.groups(), 'screw', d / 2.0, {3: 1.25, 2: 0.85}.get(d),
                'ISO %s M%sx%s %s' % m.groups())
    for pre, f, kind, item in (('Nut ISO 10511 M3', 'Nut_ISO10511_M3_nyloc.step', 'nut', 'ISO 10511 M3 nyloc nut'),
                               ('Nut ISO 4032 M3', 'Nut_ISO4032_M3.step', 'nut', 'ISO 4032 M3 hex nut'),
                               ('Bearing 683ZZ', 'Bearing_683ZZ_3x7x3.step', 'bearing', '683ZZ bearing 3x7x3'),
                               ('Bearing MR85ZZ', 'Bearing_MR85ZZ_5x8x2.5.step', 'bearing', 'MR85ZZ bearing 5x8x2.5'),
                               ('Bearing MR63ZZ', 'Bearing_MR63ZZ_3x6x2.5.step', 'bearing', 'MR63ZZ bearing'),
                               ('Washer DIN 9021 M2', 'Washer_DIN9021_M2.step', 'washer', 'DIN 9021 M2 washer'),
                               ('Dowel ISO 2338', 'Dowel_ISO2338_5m6x10.step', 'dowel', 'ISO 2338 dowel 5x10'),
                               ('Ball steel', 'Ball_steel_12.7_half_inch.step', 'ball', 'steel ball 12.7')):
        if n.startswith(pre):
            return f, kind, None, None, item
    if n.startswith('V-slot wheel'):
        return None, 'wheel', None, None, 'V-slot wheel POM 24 with 2 x 625ZZ (bought assembly)'
    if n.startswith('Insert') or n.startswith('Heat-set'):
        if 'M2' in n.split('(')[0]:
            return 'Insert_heatset_M2_OD3.2_L3.0.step', 'insert', None, None, 'M2 heat-set insert'
        return 'Insert_heatset_M3_OD4.0_L5.0.step', 'insert', None, None, 'M3 heat-set insert 4x5'
    m = re.match(r'(Screw|Bolt|Nut)\D*M5', n)
    if m:
        return None, 'screw' if m.group(1) != 'Nut' else 'nut', 2.5, None, ('M5x25 screw' if 'x25' in n else n.split('(')[0].strip())
    return None, 'other', None, None, n.split('(')[0].strip()


def robot_of(m):
    x = m[3] * 10
    return min(ROBOTS, key=lambda k: abs(x - ROBOTS[k]))


def rpos(m):
    return (m[3] * 10 + DX, m[7] * 10, m[11] * 10 + DZ), (m[2], m[6], m[10])


# ---------------------------------------------------------------- pose
a = T['arm_L']['world']
p1_deg = math.degrees(math.atan2(a[9], a[5]))
j = T['jaw_R']['world']
jaw_deg = math.degrees(math.atan2(j[4], j[0]))
H1 = (P1[0] + L * math.cos(math.radians(p1_deg)), P1[1] + L * math.sin(math.radians(p1_deg)))
H2 = (P2[0] + L * math.cos(math.radians(p1_deg)), P2[1] + L * math.sin(math.radians(p1_deg)))
dy = L * (math.cos(math.radians(p1_deg)) - 1.0)
JY = 141.8
print('pose: lift %.2f deg (H1 %.2f %.2f, H2 %.2f %.2f, head dy %.2f), jaw R %.2f deg' % (p1_deg, H1[0], H1[1], H2[0], H2[1], dy, jaw_deg))

# ---------------------------------------------------------------- groups of the parts
GROUPS = {FRAME: 'frame', 'caster_bridge': 'frame', 'upper_bridge': 'frame', 'servo_lift': 'frame',
          'arm_L': 'arm', 'arm_R': 'arm', 'link_L': 'link', 'link_R': 'link', 'head': 'head', 'servo_grip': 'head',
          'jaw_L': 'jawL', 'pad_L': 'jawL', 'jaw_R': 'jawR', 'pad_R': 'jawR'}
for k in T:
    if k.startswith('horn_shoulder'):
        p, ax = rpos(T[k]['world'])
        GROUPS[k] = 'jawR'     # the gripper horn: in 'RG Stage 10 jawR' with jaw R (turns with it, rides with the head)
        print('%s at %.1f %.1f %.1f -> %s' % (k, p[0], p[1], p[2], GROUPS[k]))
CONTACT = [('servo_lift', 'arm_R'), ('servo_grip', 'jaw_R'), ('jaw_L', 'jaw_R'),
           (FRAME, 'arm_R')]      # P1 right: arm R's d9.0 boss runs in the upright's d9.4 hole (plain bearing, 0.2 radial, Stage 10 rev 4)
for k in T:
    if k.startswith('horn_shoulder'):
        CONTACT += [(k, 'jaw_R'), (k, 'servo_grip'), (k, 'pad_R')]


def on_x_axis(p, ax, c):
    return abs(abs(ax[0]) - 1) < 1e-3 and math.hypot(p[1] - c[0], p[2] - c[1]) < 0.6


def on_z_axis(p, ax, x, y):
    return abs(abs(ax[2]) - 1) < 1e-3 and math.hypot(p[0] - x, p[1] - y) < 0.6


hw, seen = [], Counter()
for h in DUMP:
    if not in_check(h['path']) or robot_of(h['world']) != RNAME:
        continue
    f, kind, maj, pil, item = step_of(h['component'])
    p, ax = rpos(h['world'])
    short = item.replace('ISO ', '').replace(' (servo bag)', '')
    lab = '%s @(%.1f,%.1f,%.1f)' % (short, p[0], p[1], p[2])
    seen[lab] += 1
    if seen[lab] > 1:
        lab += ' #%d' % seen[lab]
    if f is None:
        print('  no STEP for %s (%s) - skipped' % (h['component'][:60], lab))
        continue
    if on_x_axis(p, ax, P1):
        grp, ok = 'frame', ['arm_L', 'arm_R', FRAME, 'servo_lift'] + [k for k in T if k.startswith('horn_shoulder')]
    elif on_x_axis(p, ax, P2):
        grp, ok = 'frame', ['link_L', 'link_R', FRAME]
    elif on_x_axis(p, ax, H1):
        grp, ok = 'head', ['arm_L', 'arm_R', 'head']
    elif on_x_axis(p, ax, H2):
        grp, ok = 'head', ['link_L', 'link_R', 'head']
    elif on_z_axis(p, ax, -10.0, JY):
        grp, ok = 'head', ['jaw_L', 'head', 'pad_L']
    elif on_z_axis(p, ax, 10.0, JY):
        grp, ok = 'head', ['jaw_R', 'head', 'servo_grip']
    elif in_lift(h['path']) and p[1] > 100 and 'tab' in short and p[2] > 110:
        grp, ok = 'head', ['servo_grip', 'head']
    elif in_lift(h['path']) and p[1] > 100 and p[0] > 12 and p[2] < 116:
        grp, ok = 'jawR', ['jaw_R', 'servo_grip']
    elif in_lift(h['path']) and p[1] < 100 and 'tab' in short:
        grp, ok = 'frame', ['servo_lift', FRAME]
    elif in_lift(h['path']):
        grp, ok = 'head' if p[1] > 100 else 'frame', []
        print('  ?? unclassified lift hardware %s' % lab)
    else:
        grp, ok = 'frame', []
    GROUPS[lab] = grp
    CONTACT += [(lab, o) for o in ok if o in T]
    hw.append({'label': lab, 'component': h['component'], 'step': f, 'world': h['world'], 'kind': kind, 'major_r': maj, 'pilot_r': pil,
               'item': item, 'visible': h.get('visible', True)})
# hardware sharing a pivot touches each other by design (screw in the bearing, nyloc on the screw)
for i, a_ in enumerate(hw):
    for b_ in hw[i + 1:]:
        pa, _ = rpos(a_['world'])
        pb, _ = rpos(b_['world'])
        if math.dist(pa, pb) < 16 and GROUPS[a_['label']] != GROUPS[b_['label']]:
            CONTACT.append((a_['label'], b_['label']))
json.dump({'pose': {'p1_deg': p1_deg, 'jaw_deg': jaw_deg, 'jaw_y': JY}, 'hw': hw, 'groups': GROUPS, 'contact_ok': CONTACT},
          open(D + 'pc_hw%s.json' % SUF, 'w'), indent=0)
print('check hardware %d (groups %s)' % (len(hw), Counter(GROUPS[h['label']] for h in hw)))
for h in hw:
    print('  %-58s %-6s %s' % (h['label'][:58], GROUPS[h['label']], h['step'][:44]))

# ---------------------------------------------------------------- per-robot counts (whole design)
counts = defaultdict(Counter)
origin = []
for h in DUMP:
    f, kind, maj, pil, item = step_of(h['component'])
    m = h['world']
    if abs(m[3]) + abs(m[7]) + abs(m[11]) < 1e-6:
        origin.append(h['path'])
    counts[robot_of(m)][item] += 1
json.dump({k: dict(v) for k, v in counts.items()}, open(D + 'pc_counts.json', 'w'), indent=1)
for r in ROBOTS:
    c = counts.get(r, {})
    print('--- %s: %d metal parts' % (r, sum(c.values())))
    for item, n in sorted(c.items()):
        print('   %3d  %s' % (n, item))
origin = []      # occurrences at the world origin belong to the original robot (x 0), which is not checked here
if origin:
    print('!! %d hardware occurrences sit at the world origin (unplaced?): %s' % (len(origin), origin[:8]))
