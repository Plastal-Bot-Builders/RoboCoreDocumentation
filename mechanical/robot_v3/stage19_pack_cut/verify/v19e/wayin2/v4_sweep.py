"""v4: sampled way-in sweep of the lift servo against the frame crop, one robot per run.
usage: v4_sweep.py <case> <path> [<path> ...]
paths:  slide0 | slide05            slide along x from -2.7 to 0 at dz 0 / 0.5 (0.05 steps, 0.01 in the last 0.25 mm)
        desc:<dx>                   descent at fixed dx from dz 25 to 0 (0.5 steps above dz 12, 0.1 below, 0.02 in the
                                    transition bands and in the last 0.4 mm)
Per pose and per servo group (case+tabs, spline, bottom label, top label, cable): BRepExtrema distance to the crop
solid, with the supports of the first solution (crop face / edge / vertex and servo face / edge / vertex).
Cross-check: whole servo against the face subset of the FULL frame (no boolean) every 5th pose and whenever the
minimum is < 0.1 mm. Interference test when a group distance is < 1e-3: point classification of the group's
mesh nodes against the crop solid.
Output: v4_<case>_<path>.jsonl (one record per pose) and a readable log on stdout."""
import sys, time, json
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool

case = sys.argv[1]
paths = sys.argv[2:]
S = read_brep(W2 + 'servo_%s.brep' % case)
sols = subshapes(S, TopAbs_SOLID)
assert len(sols) == 16
grp = {g: compound([s for i, s in enumerate(sols) if GROUP_OF[i] == g]) for g in GROUPS}
C = subshapes(read_brep(W2 + 'crop_%s.brep' % case), TopAbs_SOLID)[0]
Fs = read_brep(W2 + 'faces_%s.brep' % case)
cidx = FaceIndex(C)
sidx = FaceIndex(S, sols)


def sub_desc(sub, kind):
    if kind == 'face':
        return face_info(sub)
    b = bbox(sub)
    return '%s bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (kind, b[0], b[3], b[1], b[4], b[2], b[5])


CDESC = {}


def frame_sup(sub, kind, unmove):
    """frame side: the crop was moved by -(dx, 0, dz) for the distance call; undo that move to identify and describe."""
    _, fid = cidx.ident(sub, kind, unmove)
    if fid == 'f0' or fid == 'e0' or fid == 'v0':
        return fid + '?'
    if fid not in CDESC:
        CDESC[fid] = sub_desc(sub.Moved(unmove), kind)
    return fid


SDESC = {}


def servo_sup(sub, kind):
    """servo side: the servo shapes are never moved (the frame is moved instead), so the lookup is direct."""
    si, fid = sidx.ident(sub, kind)
    if fid in ('f0', 'e0', 'v0'):
        return si, fid + '?', '?'
    if fid not in SDESC:
        SDESC[fid] = sub_desc(sub, kind)
    return si, fid, SDESC[fid]


def frange(a, b, step):
    n = max(1, int(round(abs(b - a) / step)))
    return [round(a + (b - a) * i / n, 5) for i in range(n + 1)]


def poses_for(path):
    if path in ('slide0', 'slide05'):
        dz = 0.0 if path == 'slide0' else 0.5
        xs = sorted(set(frange(-2.7, -0.25, 0.05) + frange(-0.25, 0.0, 0.01) + [-1.7194, -1.72, -1.715]))
        return [(x, dz) for x in xs]
    if path == 'test':
        return [(-2.7, 12.0), (-2.7, 5.0), (-2.7, 0.0), (0.0, 0.0), (-1.35, 0.5)]
    if path.startswith('desc:'):
        dx = float(path.split(':')[1])
        zs = set(frange(25.0, 12.0, 0.5) + frange(12.0, 0.0, 0.1))
        for a, b in ((10.3, 10.6), (8.3, 8.7), (2.1, 2.4), (0.0, 0.4), (14.5, 14.7), (11.4, 11.8)):
            zs |= set(frange(a, b, 0.02))
        return [(dx, z) for z in sorted(zs, reverse=True)]
    raise SystemExit('bad path %s' % path)


def mesh_nodes(shape, defl=0.02):
    BRepMesh_IncrementalMesh(shape, defl, False, 0.2, False)
    pts = []
    for f in subshapes(shape, TopAbs_FACE):
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(TopoDS.Face_s(f), loc)
        if tri is None:
            continue
        tr = loc.Transformation()
        for i in range(1, tri.NbNodes() + 1):
            p = tri.Node(i).Transformed(tr)
            pts.append((p.X(), p.Y(), p.Z()))
    return pts


GNODES = {}
for path in paths:
    P = poses_for(path)
    fn = W2 + 'v4_%s_%s.jsonl' % (case, path.replace(':', '_'))
    fo = open(fn, 'w')
    print('== %s %s: %d poses -> %s' % (case, path, len(P), fn), flush=True)
    T0 = time.time()
    for k, (dx, dz) in enumerate(P):
        rec = {'case': case, 'path': path, 'dx': dx, 'dz': dz, 'g': {}}
        Lmove = TopLoc_Location(translation(-dx, 0, -dz))   # move the frame by -(dx, 0, dz) instead of moving the servo
        Cm = C.Moved(Lmove)
        unmove = Lmove.Inverted()
        for g in GROUPS:
            d, D = dist(grp[g], Cm)
            n, sl = solutions(D, 12)
            sup, seen = [], set()
            for s_ in sl:
                fsup = frame_sup(s_['sub2'], s_['kind2'], unmove)
                si, sfid, sdesc = servo_sup(s_['sub1'], s_['kind1'])
                key = (si, sfid, fsup)
                if key in seen:
                    continue
                seen.add(key)
                sh = lambda p: (p[0] + dx, p[1], p[2] + dz)
                sup.append({'p_servo': sh(s_['p1']), 'p_frame': sh(s_['p2']), 'frame': fsup, 'frame_kind': s_['kind2'],
                            'servo_solid': si, 'servo': sfid, 'servo_kind': s_['kind1'], 'servo_desc': sdesc})
            rec['g'][g] = {'d': d, 'nsol': n, 'sup': sup}
            if d < 1e-3:
                if g not in GNODES:
                    GNODES[g] = mesh_nodes(grp[g])
                pts = GNODES[g]
                nin = sum(1 for p in pts if classify(C, (p[0] + dx, p[1], p[2] + dz)) == 'IN')
                rec['g'][g]['interf_nodes_in'] = nin
                rec['g'][g]['interf_nodes'] = len(pts)
        dmin = min(v['d'] for v in rec['g'].values())
        rec['dmin'] = dmin
        rec['nearest'] = min(rec['g'], key=lambda q: rec['g'][q]['d'])
        if k % 5 == 0 or dmin < 0.1:
            rec['d_faces_all'] = dist(S, moved(Fs, -dx, 0, -dz))[0]
        fo.write(json.dumps(rec) + '\n')
        fo.flush()
        ng = rec['nearest']
        s0 = rec['g'][ng]['sup'][0] if rec['g'][ng]['sup'] else {}
        print('%-9s dx %+7.4f dz %7.3f  dmin %.4f %-9s [%s %s %s vs frame %s %s] %s%s  (%.0f s)' % (
            path, dx, dz, dmin, ng, s0.get('servo_kind'), s0.get('servo'), s0.get('servo_desc', '')[:40], s0.get('frame', ''),
            CDESC.get(s0.get('frame', ''), '')[:40],
            ' '.join('%s=%.4f' % (g[:5], rec['g'][g]['d']) for g in GROUPS),
            (' faces=%.4f' % rec['d_faces_all']) if 'd_faces_all' in rec else '', time.time() - T0), flush=True)
    fo.close()
    print('== done %s %s in %.0f s' % (case, path, time.time() - T0), flush=True)
json.dump({'frame': CDESC, 'servo': SDESC}, open(W2 + 'v4_%s_desc_%s.json' % (case, paths[0].replace(':', '_')), 'w'), indent=1)
print('done', flush=True)
