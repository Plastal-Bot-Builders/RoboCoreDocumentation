"""F2 verify, step 2: the four Stage 11 M3x10 (upper bridge to side frames) at (+-37.8, -33.0 / -25.1, 44.5).
For each screw, along its axis (t = 0 at the head seat, t > 0 into the shank, tip at t = 10), ray-cast lines parallel to
the axis at radial offsets r and angles a (a = 0 -> +y, a = 90 -> +z) through the upper bridge and the tray (side frame),
AFTER Stage 19 (pc/step_after) and BEFORE (pc/step). Prints the material intervals and the open (hole) radius vs t,
plus core (r 1.2, t 0.1..9.9, as pc_check.py) intersect bridge: volume + where.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I v2_probe.py"""
import json
import math
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt, gp_Dir, gp_Lin
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
DX = 225.6
TA = json.load(open(PC + 'pc_after_transforms.json'))
TB = json.load(open(PC + 'pc_transforms.json'))
HWJ = json.load(open(PC + 'pc_hw.json'))
ONLY_BRIDGE = 'bridge' in sys.argv[1:]


def trsf(m):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + DX, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10)
    return t


def apply(s, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


def load(path, m):
    v = cq.importers.importStep(path).vals()
    s = v[0] if len(v) == 1 else cq.Compound.makeCompound(v)
    return apply(s, trsf(m))


def boxcut(s, x0, x1, y0, y1, z0, z1):
    b = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    r = s.intersect(b)
    sols = r.Solids()
    return cq.Compound.makeCompound(sols) if len(sols) != 1 else sols[0]


SCREWS = [h for h in HWJ['hw'] if 'Stage 11: upper bridge to side frames' in h['component'] and '37.8,' in h['label']]
print('screws:', [h['label'] for h in SCREWS])


def axis_of(h):
    m = h['world']
    S = (m[3] * 10 + DX, m[7] * 10, m[11] * 10)
    head = (m[2], m[6], m[10])                       # native +Z = toward the head
    u = tuple(-c for c in head)                      # into the shank
    return S, u


def frame_vecs(u):
    # e1 = +y, e2 = +z (axis is along x for all four)
    return (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def intervals(shape, S, u, r, a_deg, t0=-4.0, t1=14.0):
    e1, e2 = frame_vecs(u)
    ca, sa = math.cos(math.radians(a_deg)), math.sin(math.radians(a_deg))
    P = [S[i] + r * (ca * e1[i] + sa * e2[i]) for i in range(3)]
    lin = gp_Lin(gp_Pnt(*P), gp_Dir(*u))
    ints = IntCurvesFace_ShapeIntersector()
    ints.Load(shape.wrapped, 1e-6)
    ints.Perform(lin, t0, t1)
    ws = sorted(set(round(ints.WParameter(i), 5) for i in range(1, ints.NbPnt() + 1)))
    pts = [t0] + ws + [t1]
    out = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if b - a < 1e-4:
            continue
        tm = 0.5 * (a + b)
        q = gp_Pnt(*[P[k] + tm * u[k] for k in range(3)])
        cl = BRepClass3d_SolidClassifier(shape.wrapped, q, 1e-6)
        if cl.State() == TopAbs_IN:
            if out and abs(out[-1][1] - a) < 1e-4:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
    return out


RADII = (0.0, 0.6, 1.0, 1.15, 1.2, 1.24, 1.26, 1.3, 1.45, 1.5, 1.6, 1.68, 1.72, 1.8, 2.0, 2.5)
ANG = tuple(range(0, 360, 30))


def open_profile(shape, S, u, label):
    """material intervals per (r, a); then for t on a 0.1 grid: open radius = smallest r with material at t (min over a)."""
    data = {}
    for r in RADII:
        for a in (ANG if r > 0 else (0,)):
            data[(r, a)] = intervals(shape, S, u, r, a)
    print('    %s: material intervals along t (mm from the seat) at r / angle:' % label)
    for r in RADII:
        rows = []
        for a in (ANG if r > 0 else (0,)):
            iv = data[(r, a)]
            rows.append('%d:%s' % (a, ','.join('%.2f..%.2f' % x for x in iv) if iv else '-'))
        # compress when all angles equal
        uniq = set(x.split(':', 1)[1] for x in rows)
        print('      r %.2f  %s' % (r, ('all a: ' + uniq.pop()) if len(uniq) == 1 else ' | '.join(rows)))
    prof = []
    t = -1.0
    while t <= 12.0 + 1e-9:
        rr = None
        for r in RADII:
            hit = any(any(x0 <= t <= x1 for x0, x1 in data[(r, a)]) for a in (ANG if r > 0 else (0,)))
            if hit:
                rr = r
                break
        prof.append((round(t, 2), rr))
        t += 0.1
    # summarise runs of equal open radius
    runs = []
    for t, rr in prof:
        if runs and runs[-1][2] == rr:
            runs[-1][1] = t
        else:
            runs.append([t, t, rr])
    print('    %s: open radius vs t (None = no material within r 2.5): %s' % (
        label, '; '.join('t %.1f..%.1f: %s' % (a, b, ('r<%.2f' % c) if c is not None else 'open') for a, b, c in runs)))
    return data


def core_check(shape, S, u, label):
    # core as pc_check.py: cylinder r = 1.25 - 0.05, from t 0.1 to t 9.9 (L - 0.2), then intersect
    c = cq.Solid.makeCylinder(1.2, 9.8, cq.Vector(*[S[i] + 0.1 * u[i] for i in range(3)]), cq.Vector(*u))
    x = shape.intersect(c)
    v = x.Volume()
    msg = '    %s: core r1.2 x part = %.3f mm3' % (label, v)
    if v > 1e-4:
        for so in x.Solids():
            b = so.BoundingBox()
            ts = sorted([(b.xmin - S[0]) * u[0], (b.xmax - S[0]) * u[0]])
            msg += '\n       piece vol %.3f bbox xr %.3f..%.3f y %.3f..%.3f z %.3f..%.3f (t %.3f..%.3f)' % (
                so.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, ts[0], ts[1])
    print(msg)
    sh = cq.Solid.makeCylinder(1.5, 10.0, cq.Vector(*S), cq.Vector(*u))
    vs = shape.intersect(sh).Volume()
    print('    %s: shank cylinder r1.5 t 0..10 x part = %.3f mm3' % (label, vs))


def seat_check(tray, S, u, h, label):
    s = cq.importers.importStep(HWD + h['step']).val()
    hd = s.intersect(cq.Solid.makeBox(20, 20, 3, cq.Vector(-10, -10, 0)))
    hd = apply(hd, trsf(h['world']))
    d = BRepExtrema_DistShapeShape(hd.wrapped, tray.wrapped)
    d.Perform()
    print('    %s: head (z>=0) to tray distance %.4f mm' % (label, d.Value()))


STATES = [('AFTER', PC + 'step_after/upper_bridge_native.step', TA['upper_bridge']['world'],
           PC + 'step_after/tray_native.step', TA['tray']['world']),
          ('BEFORE', PC + 'step/upper_bridge_bc_native.step', TB['upper_bridge_bc']['world'],
           PC + 'step/tray_copy_native.step', TB['tray_copy']['world'])]
for st, bpath, bm, tpath, tm in STATES:
    print('=' * 20, st, flush=True)
    br = load(bpath, bm)
    bb = br.BoundingBox()
    print('  upper bridge vol %.2f bbox xr %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (br.Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax), flush=True)
    tr = None
    if not ONLY_BRIDGE:
        tr_full = load(tpath, tm)
        print('  tray loaded vol %.1f' % tr_full.Volume(), flush=True)
    for h in SCREWS:
        S, u = axis_of(h)
        print('  --- %s  seat (%.2f, %.2f, %.2f) shank dir (%+.0f, %+.0f, %+.0f)' % (h['label'], S[0], S[1], S[2], u[0], u[1], u[2]), flush=True)
        xs = sorted([S[0] - 4 * u[0], S[0] + 14 * u[0]])
        bc_ = boxcut(br, xs[0], xs[1], S[1] - 6, S[1] + 6, S[2] - 6, S[2] + 6)
        open_profile(bc_, S, u, 'bridge')
        core_check(bc_, S, u, 'bridge')
        if not ONLY_BRIDGE:
            tc_ = boxcut(tr_full, xs[0], xs[1], S[1] - 6, S[1] + 6, S[2] - 6, S[2] + 6)
            open_profile(tc_, S, u, 'tray')
            core_check(tc_, S, u, 'tray')
            seat_check(tc_, S, u, h, 'seat')
print('done')
