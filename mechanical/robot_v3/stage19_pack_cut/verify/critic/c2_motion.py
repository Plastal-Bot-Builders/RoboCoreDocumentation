"""critic c2: what the pc_check sweep does not look at.
 (a) the part pairs it exempts as a whole (contact_ok): servo_lift x arm_R over the lift sweep, jaw_L x jaw_R,
     jaw_R x servo_grip, horn x servo_grip over the jaw sweep - overlap volume and where it is, plus the distance with the
     designed contact cut away (spline r 3.2 around its axis);
 (b) the jaw pads (export empty; rebuilt from s10_build.build_pad) over the jaw sweep;
 (c) finer lift steps (2.5 deg) for the arms / links against the frame, the pivot zone (r 7 around P1 / P2) cut away so
     the concentric 0.2 / 0.3 fits do not mask other clearances;
 (d) ground: lowest point of the head group at lift -50 (bc ground = ball bottoms, z 0 / 0.5).
Kinematics exactly as pc_check.pose_items(). Usage: c2_motion.py bc|s18"""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import cadquery as cq
from common import load_part, crop, overlap, dist, dist_pts, apply, pose_trsf, bbs, TH0, P1, P2

T0 = time.time()
ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
ST = ROBOT + '_after'
FK = 'tray' if ROBOT == 'bc' else 'frame18'
fL = crop(ST, FK, 'armL', (-37.0, -19.0, 36.0, 90.0, 2.0, 92.0))
fR = crop(ST, FK, 'armR', (19.0, 37.0, 36.0, 90.0, 2.0, 92.0))
P = {k: load_part(ST, k) for k in ('arm_L', 'arm_R', 'link_L', 'link_R', 'servo_lift', 'head', 'servo_grip', 'jaw_L', 'jaw_R', 'horn_shoulder')}


def pad(sg):
    c = 1.5
    y0, y1, z0, z1 = 156.265, 185.265, 84.044, 110.044
    pts = [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)]
    return cq.Workplane('YZ', origin=(15.0 if sg > 0 else -17.0, 0, 0)).polyline(pts).close().extrude(2.0).val()


P['pad_L'], P['pad_R'] = pad(-1), pad(+1)
GRP = {'arm_L': 'arm', 'arm_R': 'arm', 'link_L': 'link', 'link_R': 'link', 'servo_lift': 'frame', 'head': 'head',
       'servo_grip': 'head', 'jaw_L': 'jawL', 'pad_L': 'jawL', 'jaw_R': 'jawR', 'pad_R': 'jawR', 'horn_shoulder': 'jawR'}


def xcyl(y, z, r, x0=-40.0, x1=40.0):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def zcyl(x, y, r, z0=60.0, z1=160.0):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))


armR_nospline = P['arm_R'].cut(xcyl(*P1, 3.2, 20.0, 27.5))
servo_nospline = P['servo_lift'].cut(xcyl(*P1, 3.2, 20.0, 27.5))
cutP1, cutP2 = xcyl(*P1, 7.0), xcyl(*P2, 7.0)
ARMS = {'arm_L': (P['arm_L'].cut(cutP1), fL), 'arm_R': (P['arm_R'].cut(cutP1), fR),
        'link_L': (P['link_L'].cut(cutP2), fL), 'link_R': (P['link_R'].cut(cutP2), fR)}
print('loaded %.0f s' % (time.time() - T0), flush=True)


def at(name, shape, theta, phi):
    return apply(shape, pose_trsf(GRP.get(name, 'frame'), theta, phi))


print('--- (a) servo_lift x arm_R over the lift sweep (contact_ok pair); static spline overlap is the reference')
for th in [-50 + 5 * i for i in range(19)]:
    a = at('arm_R', P['arm_R'], th, 0.0)
    v, loc = overlap(a, P['servo_lift'])
    d = dist(at('arm_R', armR_nospline, th, 0.0), servo_nospline)
    print('  lift %+5.1f: overlap %.3f mm3 %s | spline cut away: min dist arm R -> servo %.3f' % (th, v, bbs(loc), d), flush=True)

print('--- (c) arms / links vs frame (pivot zone r 7 cut away), lift -50..+40 step 2.5; worst per part')
worst = {k: (9e9, None) for k in ARMS}
for th in [-50 + 2.5 * i for i in range(37)]:
    for k, (s, fr) in ARMS.items():
        d = dist(at(k, s, th, 0.0), fr)
        d2 = dist(at(k, s, th, 0.0), P['servo_lift'])
        dd = min(d, d2)
        if dd < worst[k][0]:
            worst[k] = (dd, th, 'frame' if d <= d2 else 'servo_lift')
for k, w in worst.items():
    print('  %-7s min %.3f mm at lift %+5.1f (vs %s)' % (k, w[0], w[1], w[2]), flush=True)
print('  (%.0f s)' % (time.time() - T0), flush=True)

print('--- (a)+(b) jaw sweep -20..+15 step 2.5 at the current lift pose (relative motion inside the head does not depend on lift)')
JS = [-20 + 2.5 * i for i in range(15)]
gS = P['servo_grip']
gS_ns = gS.cut(zcyl(10.0, 141.8, 3.2, 100.0, 119.0))
for ph in JS:
    jl, jr = at('jaw_L', P['jaw_L'], TH0, ph), at('jaw_R', P['jaw_R'], TH0, ph)
    pl, pr = at('pad_L', P['pad_L'], TH0, ph), at('pad_R', P['pad_R'], TH0, ph)
    hn = at('horn_shoulder', P['horn_shoulder'], TH0, ph)
    vj, lj = overlap(jl, jr)
    dj = dist(jl, jr)
    dpp = dist(pl, pr)
    dpj = min(dist(pl, jr), dist(pr, jl))
    dph = min(dist(pl, P['head']), dist(pr, P['head']), dist(pr, gS))
    vh, lh = overlap(hn, gS)
    dhs = dist(hn, gS_ns)
    djs = dist(jr, gS)
    print('  jaw %+5.1f: jawL x jawR overlap %.3f %s min %.3f | pad-pad %.2f, pad-other jaw %.2f, pads-head/servo %.2f | '
          'horn x servo overlap %.3f (spline cut: %.3f) | jawR x servo %.3f'
          % (ph, vj, bbs(lj) if lj else '', dj, dpp, dpj, dph, vh, dhs, djs), flush=True)
print('  (%.0f s)' % (time.time() - T0), flush=True)

print('--- (d) lowest head-group point at lift -50 / +40 and jaw extremes')
for th in (-50.0, 40.0):
    for ph in (-20.0, 0.0, 15.0):
        zs = []
        for k in ('head', 'servo_grip', 'jaw_L', 'jaw_R', 'pad_L', 'pad_R', 'horn_shoulder'):
            b = at(k, P[k], th, ph).BoundingBox()
            zs.append((b.zmin, k, b.ymin, b.ymax))
        zmin = min(zs)
        print('  lift %+5.1f jaw %+5.1f: lowest z %.2f (%s), head-group y %.1f..%.1f' % (
            th, ph, zmin[0], zmin[1], min(z[2] for z in zs), max(z[3] for z in zs)), flush=True)
print('done %.0f s' % (time.time() - T0), flush=True)
