"""v10: summarise the v4 sweeps (JSONL) per robot and path: overall minimum and where, minimum per servo group,
the distinct servo-feature / frame-feature pairs that come within 0.3 mm (with their gap and the pose range),
interference flags, the face-subset (no boolean) cross-check and the Lipschitz lower bound between samples."""
import json, glob, os, re, sys
W2 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/'

sys.path.insert(0, W2)
from lib2 import *

_maps = {}


def _get(case):
    """id -> geometric description, from the very BREP files the sweep used (maps are rebuilt the same way)."""
    if case not in _maps:
        C = subshapes(read_brep(W2 + 'crop_%s.brep' % case), TopAbs_SOLID)[0]
        S = read_brep(W2 + 'servo_%s.brep' % case)
        _maps[case] = (FaceIndex(C), FaceIndex(S, subshapes(S, TopAbs_SOLID)))
    return _maps[case]


def _describe(fi, sid):
    k, i = sid[0], int(sid[1:].rstrip('?') or 0)
    if i == 0:
        return sid
    m = {'f': fi.fmap, 'e': fi.emap, 'v': fi.vmap}[k]
    sub = m.FindKey(i)
    if k == 'f':
        return face_info(sub)
    b = bbox(sub)
    return '%s bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % ('edge' if k == 'e' else 'vertex', b[0], b[3], b[1], b[4], b[2], b[5])


class _D(dict):
    pass


desc = {}


def _desc_of(case, side, sid):
    fi = _get(case)[0 if side == 'frame' else 1]
    d = desc.setdefault(case, {'frame': {}, 'servo': {}})[side]
    if sid not in d:
        d[sid] = _describe(fi, sid)
    return d[sid]


def nums(s):
    return [float(v) for v in re.findall(r'-?\d+\.\d+', s)]


def frame_label(case, fid):
    s = _desc_of(case, 'frame', fid)
    rules = [('plane x=23.5000 n-x', 'right upright inner face (x 23.5)'), ('plane y=70.3100 n-y', 'U-plate opening +y wall (y 70.31)'),
             ('plane y=46.7100 n+y', 'U-plate opening -y wall (y 46.71)'), ('plane y=70.5000 n-y', '+y post face (y 70.5)'),
             ('plane y=47.0000 n+y', '-y post face (y 47.0)'), ('plane z=70.7500 n+z', 'floor block top (z 70.75)'),
             ('plane z=70.7000 n+z', 'U-plate floor (z 70.7)'), ('plane x=14.7500 n-x', 'U-plate -x face (x 14.75)'),
             ('cyl r4.7000', 'drive hole bore (r 4.7)')]
    for k, v in rules:
        if s.startswith(k):
            return v
    n = nums(s)
    if s.startswith('edge') or s.startswith('vertex'):
        x0, x1, y0, y1, z0, z1 = n[:6]
        if abs(y0 - 70.31) < 1e-3 and abs(y1 - 70.31) < 1e-3:
            return 'U-plate +y wall edge (x %.2f, y 70.31, z %.1f..%.1f)' % (x0, z0, z1)
        if abs(y0 - 70.31) < 1e-3 and abs(z0 - 85.5) < 1e-3:
            return 'U-plate top edge at the +y wall (z 85.5)'
        if abs(x0 - 23.5) < 1e-3 and abs(x1 - 23.5) < 1e-3 and y1 - y0 > 15:
            return 'right upright top edge (R8 arc, x 23.5)'
        if abs(x0 - 23.5) < 1e-3 and abs(x1 - 23.5) < 1e-3:
            return 'drive hole edge (x 23.5)'
        if abs(z0 - 70.75) < 1e-3 and abs(z1 - 70.75) < 1e-3:
            return 'floor block top edge/corner (z 70.75)'
        if abs(x0 - 14.75) < 1e-3 and abs(x1 - 14.75) < 1e-3:
            return 'U-plate -x face edge (x 14.75, y %.2f..%.2f, z %.2f..%.2f)' % (y0, y1, z0, z1)
    return s


def servo_label(case, g, sid):
    s = _desc_of(case, 'servo', sid)
    n = nums(s)
    if g == 'spline':
        if s.startswith('cyl r2.45'):
            return 'spline teeth (r 2.45)'
        if (s.startswith('vertex') or s.startswith('edge')) and len(n) >= 2 and abs(n[0] - 26.169) < 0.002 and abs(n[1] - 26.169) < 0.002:
            return 'spline tip end (x 26.169 in final place)'
        if s.startswith('edge') and len(n) >= 2 and abs(n[1] - 26.169) < 0.002:
            return 'spline tip end (x 26.169 in final place)'
        if s.startswith('plane x=26.1694'):
            return 'spline tip end face (x 26.169 in final place)'
        if s.startswith('edge') and abs(n[1] - 26.169) < 0.002:
            return 'spline tooth edge reaching the tip'
        return 'spline: ' + s
    if g == 'case':
        if s.startswith('cyl r6.0000'):
            return 'gear boss (r 6 cylinder)'
        if s.startswith('vertex') or s.startswith('edge'):
            x0, x1, y0, y1, z0, z1 = n[:6]
            if abs(x0 - 16.469) < 0.002 and abs(x1 - 16.469) < 0.002 and y1 > 69.95 and y0 > 69.8:
                return 'gear boss base edge at the body top (x 16.469)'
            if abs(x0 - 16.469) < 0.002 and abs(y0 - 69.904) < 0.002 and abs(y1 - 69.904) < 0.002:
                return 'main body +x/+y corner (x 16.469, y 69.904)'
            if abs(x0 - 14.669) < 0.002 and abs(x1 - 14.669) < 0.002:
                return 'tab +x face (x 14.669)'
            if abs(z0 - 70.896) < 0.002 and abs(z1 - 70.896) < 0.002:
                return 'case bottom (z 70.896)'
            if abs(x0 - 22.169) < 0.002 and abs(x1 - 22.169) < 0.002:
                return 'gear boss top face edge (x 22.169)'
        if s.startswith('plane z=70.8959'):
            return 'case bottom (z 70.896)'
        if s.startswith('plane x=14.6694'):
            return 'tab +x face (x 14.669)'
        if s.startswith('plane y=69.9041'):
            return 'main body +y face (y 69.904)'
        return 'case: ' + s
    if g == 'label_bot':
        return 'bottom label underside (z 70.796)'
    return g + ': ' + s


def summarise(fn):
    R = [json.loads(l) for l in open(fn)]
    if not R:
        return
    case, path = R[0]['case'], R[0]['path']
    var = 'dz' if path.startswith('desc') else 'dx'
    print('== %s %s: %d poses, %s %.3f..%.3f' % (case, path, len(R), var, min(r[var] for r in R), max(r[var] for r in R)))
    m = min(R, key=lambda r: r['dmin'])
    print('  overall min %.4f at dx %+.4f dz %.3f (%s)' % (m['dmin'], m['dx'], m['dz'], m['nearest']))
    if path.startswith('desc'):
        R3 = [r for r in R if r['dz'] >= 0.3]
        m3 = min(R3, key=lambda r: r['dmin'])
        print('  min before the landing (dz >= 0.3): %.4f at dz %.3f (%s)' % (m3['dmin'], m3['dz'], m3['nearest']))
    for g in ('case', 'spline', 'label_bot', 'label_top', 'cable'):
        mg = min(R, key=lambda r: r['g'][g]['d'])
        print('  group %-9s min %.4f at dx %+.4f dz %.3f' % (g, mg['g'][g]['d'], mg['dx'], mg['dz']))
    pairs = {}
    for r in R:
        for g, v in r['g'].items():
            if v['d'] >= THR:
                continue
            labs = set()
            for s in v['sup']:
                labs.add((servo_label(case, g, s['servo']), frame_label(case, s['frame'])))
            for lab in labs:
                e = pairs.setdefault((g,) + lab, {'dmin': 9, 'dmax': -1, 'vmin': 1e9, 'vmax': -1e9, 'n': 0, 'at': None})
                e['n'] += 1
                if v['d'] < e['dmin']:
                    e['dmin'], e['at'] = v['d'], (r['dx'], r['dz'])
                e['dmax'] = max(e['dmax'], v['d'])
                e['vmin'] = min(e['vmin'], r[var])
                e['vmax'] = max(e['vmax'], r[var])
    print('  feature pairs within %.2f mm (servo feature | frame feature: gap range, over %s range, samples):' % (THR, var))
    for k, e in sorted(pairs.items(), key=lambda kv: kv[1]['dmin']):
        print('    [%s] %s | %s: %.4f..%.4f over %s %.3f..%.3f (%d samples)' % (k[0], k[1], k[2], e['dmin'], e['dmax'], var, e['vmin'], e['vmax'], e['n']))
    key = 'desc' if path.startswith('desc') else 'slide'
    byv = {round(r[var], 4): r for r in R}
    prof = []
    for v in PROF[key]:
        r = byv.get(round(v, 4))
        if r:
            prof.append('%s %g: %.4f %s' % (var, v, r['dmin'], r['nearest']))
    print('  profile: ' + '; '.join(prof))
    inter = [r for r in R if any(v['d'] < 1e-4 for v in r['g'].values())]
    nodes_in = [(r['dx'], r['dz'], g, v.get('interf_nodes_in')) for r in R for g, v in r['g'].items() if 'interf_nodes_in' in v]
    print('  poses with a group distance < 1e-4: %d; mesh-node interference tests: %s' % (len(inter), nodes_in if nodes_in else 'none needed'))
    cx = [(abs(r['d_faces_all'] - r['dmin']), r) for r in R if 'd_faces_all' in r]
    if cx:
        w = max(cx, key=lambda t: t[0])
        print('  face-subset cross-check (whole servo vs the full frame faces, no boolean): %d poses, max |difference| %.2e (at dx %+.3f dz %.3f)' % (
            len(cx), w[0], w[1]['dx'], w[1]['dz']))
    Rs = sorted(R, key=lambda r: r[var])
    if len(Rs) < 2:
        return
    lb = min(((a['dmin'] + b['dmin'] - abs(b[var] - a[var])) / 2, a[var], b[var]) for a, b in zip(Rs, Rs[1:]))
    print('  Lipschitz lower bound between samples: %.4f (worst interval %s %.3f..%.3f)' % (lb[0], var, lb[1], lb[2]))


THR = 0.35
PROF = {'desc': [25, 20, 15, 12, 11.6, 11, 10.6, 10.46, 10.44, 10.3, 9, 8.5, 8.4, 6, 4, 2.3, 2.26, 2.24, 2.2, 2, 1, 0.5, 0.3, 0.2, 0.1, 0.04, 0],
        'slide': [-2.7, -2.5, -2, -1.75, -1.72, -1.715, -1.5, -1, -0.5, -0.3, -0.25, -0.22, -0.2, -0.1, -0.05, -0.02, -0.01, 0]}
files = sorted(glob.glob(W2 + 'v4_*_19e_*.jsonl'))
only = sys.argv[1:]
for fn in files:
    if 'test' in fn:
        continue
    if only and not any(o in fn for o in only):
        continue
    summarise(fn)
