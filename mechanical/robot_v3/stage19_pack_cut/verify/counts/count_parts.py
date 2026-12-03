"""Independent per-robot metal-part count from pc_hw_dump.json (verify id 'counts').

Written from scratch (does not import or copy pc_hw_build.py). Reads only:
  pc_hw_dump.json  [{path, component, world[16 row-major, translation cm], visible}]
  pc_counts.json   (the numbers being verified)
  pc_hw.json / pc_hw_s18.json (check inputs, only to see which dump items the geometry check covered)
Two independent robot-assignment rules:
  x rule    : nearest robot centre in world x (orig 0, bc -225.6, s17 -451.2, s18 -676.8 mm)
  path rule : first segment of the occurrence path (sub-assembly name)
Output: printed report + counts_result.json next to this script.
Usage: python3 -I count_parts.py
"""
import json
import math
import re
from collections import Counter, OrderedDict, defaultdict

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/counts/'

dump = json.load(open(PC + 'pc_hw_dump.json'))
ref = json.load(open(PC + 'pc_counts.json'))

CENTRES = OrderedDict([('orig', 0.0), ('bc', -225.6), ('s17', -451.2), ('s18', -676.8)])
TO_ROBOT = {'orig': (0.0, 0.0, 0.0), 'bc': (225.6, 0.0, 0.0), 's17': (451.2, 0.0, 0.0), 's18': (676.8, 0.0, 4.5)}
REF_KEY = {'orig': 'original (x 0)', 'bc': 'ball-caster lift', 's17': 'Stage 15/17 V-wheel', 's18': 'Stage 18 iteration'}


def split_path(path):
    # Fusion fullPathName joins occurrence names ('<component>:<n>') with '+'; component names may contain ' + '
    return re.findall(r'(.*?:\d+)(?:\+|$)', path)


def path_rule(path):
    first = split_path(path)[0]
    if first.startswith('RoboCore V3 – Stage 18 iteration'):
        return 's18'
    if first.startswith('RoboCore V3 lift robot - V-wheel version (Stage 15)'):
        return 's17'
    if '(tray copy)' in first or first.startswith('Ultrasonic housing(Mirror)'):
        return 'bc'
    return 'orig'


def x_rule(xmm):
    best = min(CENTRES, key=lambda k: abs(xmm - CENTRES[k]))
    return best, xmm - CENTRES[best]


# ---------------------------------------------------------------- name normalisation -> (purchase item, category)
# category: buy | bag (MG90S accessory bag) | salvaged | inside (part of a bought assembly) | assembly (bought assembly)
def normalise(comp):
    base = comp.split(' (')[0].strip()
    m = re.match(r'^Screw ISO (7380|7045) (M[\d.]+x[\d.]+) (button|pan)$', base)
    if m:
        return 'ISO %s %s %s' % m.groups(), 'buy'
    m = re.match(r'^Nut ISO 10511 (M\d+) nyloc$', base)
    if m:
        return 'ISO 10511 %s nyloc nut' % m.group(1), 'buy'
    m = re.match(r'^Nut ISO 4032 (M\d+)$', base)
    if m:
        return 'ISO 4032 %s hex nut' % m.group(1), 'buy'
    m = re.match(r'^Bearing (\w+ZZ) ([\d.]+x[\d.]+x[\d.]+)$', base)
    if m:
        return '%s bearing %s' % m.groups(), 'buy'
    m = re.match(r'^Heat-set insert (M\d) ([\d.]+)x([\d.]+)$', base)
    if m:
        f = lambda s: ('%g' % float(s))
        return '%s heat-set insert %sx%s' % (m.group(1), f(m.group(2)), f(m.group(3))), 'buy'
    if base.startswith('Ball steel 12.7'):
        return 'steel ball 12.7 (1/2 in)', 'buy'
    if base.startswith('Dowel ISO 2338'):
        return 'ISO 2338 dowel 5x10', 'buy'
    if base == 'Magnet':
        return 'encoder magnet (inside DG01D-E motor)', 'inside'
    if base.startswith('V-slot wheel POM 24'):
        return 'V-slot wheel POM 24 with 2 x 625ZZ (bought assembly)', 'assembly'
    if base.startswith('Screw MG90S kit tab'):
        return 'MG90S bag: tab self-tapper PWA2.0x8', 'bag'
    if base.startswith('Screw MG90S kit horn'):
        return 'MG90S bag: horn screw PM2.5x4', 'bag'
    if 'salvaged' in comp:
        return 'salvaged 2 mm self-tapper (not bought; M2x6 pan model)', 'salvaged'
    return 'UNMAPPED: ' + base, 'buy'


rows = []
for i, e in enumerate(dump):
    m = e['world']
    t = (m[3] * 10, m[7] * 10, m[11] * 10)
    axis = (m[2], m[6], m[10])                         # local +Z (head side) in world
    det = (m[0] * (m[5] * m[10] - m[6] * m[9]) - m[1] * (m[4] * m[10] - m[6] * m[8]) + m[2] * (m[4] * m[9] - m[5] * m[8]))
    pr = path_rule(e['path'])
    xr_, dx = x_rule(t[0])
    item, cat = normalise(e['component'])
    off = TO_ROBOT[pr]
    rc = (t[0] + off[0], t[1] + off[1], t[2] + off[2])
    segs = split_path(e['path'])
    sub = segs[1] if pr in ('s17', 's18') and len(segs) > 2 else (segs[0] if len(segs) > 1 else '(root)')
    rows.append(dict(i=i, path=e['path'], comp=e['component'], vis=e['visible'], world_mm=t, robot_mm=rc, axis=axis, det=det,
                     path_robot=pr, x_robot=xr_, dx=dx, item=item, cat=cat, sub=sub, note=(e['component'].split(' (', 1) + [''])[1].rstrip(')')))

print('occurrences in dump:', len(rows), '| not visible:', sum(not r['vis'] for r in rows))
print('distinct first path segments -> path rule:')
for first, n in Counter(split_path(r['path'])[0] if len(split_path(r['path'])) > 1 else '(root-level hardware)' for r in rows).most_common():
    print('  %3d  %-75s -> %s' % (n, first[:75], path_rule(first) if first != '(root-level hardware)' else 'orig'))
bad_split = [r['path'] for r in rows if '+'.join(split_path(r['path'])) != r['path']]
print('paths that do not re-join exactly after splitting:', bad_split)

# ---------------------------------------------------------------- rule agreement
dis = [r for r in rows if r['path_robot'] != r['x_robot']]
print('\nrule disagreements (x rule vs path rule):', len(dis))
for r in dis:
    print('  #%d %s x=%.1f -> x:%s path:%s' % (r['i'], r['comp'][:60], r['world_mm'][0], r['x_robot'], r['path_robot']))
far = [r for r in rows if abs(r['dx']) > 70.0]
print('items more than 70 mm from their robot centre in x:', len(far))
for r in far:
    print('  #%d %s dx=%.1f' % (r['i'], r['comp'][:60], r['dx']))
print('max |dx| per robot:', {k: round(max(abs(r['dx']) for r in rows if r['x_robot'] == k), 1) for k in CENTRES})
zero = [r for r in rows if max(abs(v) for v in r['world_mm']) < 1.0]
print('occurrences with origin at world (0,0,0) (built-in-place bodies, position unknown from the dump):', [(r['i'], r['comp'][:45], r['path_robot']) for r in zero])
print('mirrored (det<0) occurrences:', [(r['i'], r['comp'][:40]) for r in rows if r['det'] < 0])
print('unmapped names:', sorted(set(r['comp'] for r in rows if r['item'].startswith('UNMAPPED'))))

# ---------------------------------------------------------------- duplicates (same item, same robot, within 0.5 mm)
print('\ncoincident duplicates (same item, same robot, centre within 0.5 mm):')
nd = 0
for a in range(len(rows)):
    for b in range(a + 1, len(rows)):
        ra, rb = rows[a], rows[b]
        if ra['item'] == rb['item'] and ra['path_robot'] == rb['path_robot'] and math.dist(ra['world_mm'], rb['world_mm']) < 0.5:
            nd += 1
            print('  #%d / #%d %s at %s' % (ra['i'], rb['i'], ra['item'], tuple(round(v, 1) for v in ra['world_mm'])))
print('  total', nd)

# ---------------------------------------------------------------- per-robot counts
counts = {k: Counter() for k in CENTRES}
cats = {}
for r in rows:
    if r['path_robot'] == r['x_robot']:
        counts[r['path_robot']][r['item']] += 1
        cats[r['item']] = r['cat']


def fmt(p):
    return '(%.1f, %.1f, %.1f)' % p


def axis_word(a):
    if a[2] < -0.9:
        return 'head below (from below)'
    if a[2] > 0.9:
        return 'head up (from above)'
    if abs(a[0]) > 0.9:
        return 'axis x, head %s' % ('outboard' if a[0] > 0 else 'inboard')  # sign refined per side below
    return 'axis (%.2f, %.2f, %.2f)' % a


for robot in ('bc', 's18'):
    print('\n' + '=' * 110)
    print('ROBOT', robot, ' robot coords = world mm +', TO_ROBOT[robot])
    rr = [r for r in rows if r['path_robot'] == robot]
    order = {'buy': 0, 'bag': 1, 'salvaged': 2, 'assembly': 3, 'inside': 4}
    for item in sorted(counts[robot], key=lambda k: (order[cats[k]], k)):
        its = [r for r in rr if r['item'] == item]
        print('\n%-62s %3d   [%s]' % (item, len(its), cats[item]))
        grp = defaultdict(list)
        for r in its:
            grp[(r['sub'][:48], r['note'][:70])].append(r)
        for (sub, note), lst in grp.items():
            print('   %d x  sub=%s | note=%s' % (len(lst), sub, note))
            for r in sorted(lst, key=lambda r: r['robot_mm']):
                ax = r['axis']
                side = ''
                if abs(ax[0]) > 0.9:
                    side = 'head toward %s' % ('+x' if ax[0] > 0 else '-x')
                elif ax[2] < -0.9:
                    side = 'head down (inserted from below)'
                elif ax[2] > 0.9:
                    side = 'head up (inserted from above)'
                else:
                    side = 'axis (%.2f,%.2f,%.2f)' % ax
                print('        robot %-24s %s   [#%d %s]' % (fmt(r['robot_mm']), side, r['i'], split_path(r['path'])[-1][-6:]))

# ---------------------------------------------------------------- forbidden items
FORBID = OrderedDict([
    ('MR85ZZ', r'MR85'),
    ('dowel', r'dowel'),
    ('M3x8', r'\bM3x8\b'),
    ('M3x40', r'\bM3x40\b'),
    ('M3 hex nut (ISO 4032 M3)', r'ISO 4032 M3\b|\bM3 hex'),
    ('M2x4', r'\bM2x4\b'),
    ('M2x8', r'\bM2x8\b'),
    ('M2x10', r'\bM2x10\b'),
    ('washer', r'washer'),
])
print('\n' + '=' * 110)
forb = {}
for robot in ('bc', 's18', 's17', 'orig'):
    hits = []
    for r in rows:
        if r['path_robot'] != robot:
            continue
        for lab, pat in FORBID.items():
            if re.search(pat, r['comp'], re.I) or re.search(pat, r['path'], re.I):
                hits.append((lab, r['i'], r['comp'][:70]))
    forb[robot] = hits
    print('forbidden in %-4s: %d %s' % (robot, len(hits), Counter(h[0] for h in hits)))
    if robot in ('bc', 's18'):
        for h in hits:
            print('   ', h)

# ---------------------------------------------------------------- compare with pc_counts.json
REFMAP = {
    'MG90S kit tab self-tapper 2.0x8 (servo bag)': 'MG90S bag: tab self-tapper PWA2.0x8',
    'MG90S kit horn screw M2.5x4 (servo bag)': 'MG90S bag: horn screw PM2.5x4',
    '2 mm self-tapper, salvaged (not bought)': 'salvaged 2 mm self-tapper (not bought; M2x6 pan model)',
    'Magnet': 'encoder magnet (inside DG01D-E motor)',
    'steel ball 12.7': 'steel ball 12.7 (1/2 in)',
    'V-slot wheel POM 24 with 2 x 625ZZ (bought assembly)': 'V-slot wheel POM 24 with 2 x 625ZZ (bought assembly)',
    'ISO 2338 dowel 5x10': 'ISO 2338 dowel 5x10',
    'MR85ZZ bearing 5x8x2.5': 'MR85ZZ bearing 5x8x2.5',
    'M2 heat-set insert': 'M2 heat-set insert 3.2x3',
}
print('\n' + '=' * 110)
disc = []
for robot in ('bc', 's18', 's17', 'orig'):
    mine = counts[robot]
    theirs = Counter()
    for k, v in ref[REF_KEY[robot]].items():
        theirs[REFMAP.get(k, k)] += v
    keys = sorted(set(mine) | set(theirs))
    bad = [(k, theirs.get(k, 0), mine.get(k, 0)) for k in keys if theirs.get(k, 0) != mine.get(k, 0)]
    print('%-4s mine %3d items / %3d parts | pc_counts %3d items / %3d parts | mismatches: %s' % (
        robot, len(mine), sum(mine.values()), len(theirs), sum(theirs.values()), bad if bad else 'none'))
    for k, a, b in bad:
        disc.append('%s: %s pc_counts %d vs independent %d' % (robot, k, a, b))

# ---------------------------------------------------------------- which dump items did the geometry check cover?
print('\n' + '=' * 110)
for robot, f in (('bc', 'pc_hw.json'), ('s18', 'pc_hw_s18.json')):
    hw = json.load(open(PC + f))['hw']
    pos = [(h['world'][3] * 10, h['world'][7] * 10, h['world'][11] * 10) for h in hw]
    rr = [r for r in rows if r['path_robot'] == robot]
    miss = [r for r in rr if not any(math.dist(r['world_mm'], p) < 0.05 for p in pos)]
    extra = [h for h, p in zip(hw, pos) if not any(math.dist(r['world_mm'], p) < 0.05 for r in rr)]
    print('%s: dump %d, check input %d, dump items NOT in the check input: %d %s; check items not in dump: %d' % (
        robot, len(rr), len(hw), len(miss), Counter(r['item'] for r in miss), len(extra)))

json.dump({'counts': {k: dict(v) for k, v in counts.items()}, 'categories': cats, 'disagreements': [r['i'] for r in dis],
           'forbidden': forb, 'discrepancies': disc}, open(OUT + 'counts_result.json', 'w'), indent=1)
print('\nwritten', OUT + 'counts_result.json')
