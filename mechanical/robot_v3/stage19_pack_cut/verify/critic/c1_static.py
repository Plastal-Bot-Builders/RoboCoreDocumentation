"""critic c1: STATIC part-vs-part overlaps at the assembled pose, for every pair (pc_check never tests frame-vs-frame
or same-group pairs, and skips the 6 part pairs in contact_ok). bc before vs after (servo models and horn were not
exported before Stage 19: their after-export is used for both, Stage 19 did not move them) and s18 frame vs the lift
servo. Jaw pads rebuilt from s10_build.build_pad (x +-15..17, y 156.265..185.265, z 84.044..110.044, 1.5 chamfers).
Robot coordinates, mm. Output: c1_static_out.txt"""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import cadquery as cq
from common import load_part, crop, overlap, dist, bbs

T0 = time.time()
FRONT = (-40.0, 40.0, 36.0, 90.0, 2.0, 92.0)
REAR = (-42.0, 42.0, -45.0, -15.0, 28.0, 92.0)


def pad(sg):
    c = 1.5
    y0, y1, z0, z1 = 156.265, 185.265, 84.044, 110.044
    pts = [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)]
    x0 = 15.0 if sg > 0 else -17.0
    return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts).close().extrude(2.0).val()


def run(state, frame_key, extra_parts, with_rear):
    print('=== %s' % state, flush=True)
    P = {}
    P[frame_key + '[front]'] = crop(state, frame_key, 'front', FRONT)
    if with_rear:
        P[frame_key + '[rear]'] = crop(state, frame_key, 'rear', REAR)
    for k in extra_parts:
        P[k] = load_part(state, k)
    if 'jaw_R' in P:
        P['pad_L(rebuilt)'] = pad(-1)
        P['pad_R(rebuilt)'] = pad(+1)
    for k, s in P.items():
        b = s.BoundingBox()
        print('  %-22s vol %10.1f  %s' % (k, s.Volume(), bbs(b)), flush=True)
    keys = list(P)
    res = {}
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            ba, bb = P[a].BoundingBox(), P[b].BoundingBox()
            m = 0.3
            if ba.xmax + m < bb.xmin or bb.xmax + m < ba.xmin or ba.ymax + m < bb.ymin or bb.ymax + m < ba.ymin or ba.zmax + m < bb.zmin or bb.zmax + m < ba.zmin:
                continue
            v, loc = overlap(P[a], P[b])
            d = dist(P[a], P[b]) if not (v == v and v > 1e-3) else 0.0
            res[(a, b)] = (v, loc, d)
            if (v != v) or v > 1e-3 or d < 0.3:
                print('  %-22s x %-22s overlap %9.3f mm3 %s | min dist %.3f' % (a, b, v, ('at ' + bbs(loc)) if loc is not None else '', d), flush=True)
    print('  (%.0f s)' % (time.time() - T0), flush=True)
    return res


LIFT = ['caster_bridge', 'upper_bridge', 'servo_lift', 'arm_L', 'arm_R', 'link_L', 'link_R', 'head', 'servo_grip', 'jaw_L', 'jaw_R', 'horn_shoulder']
which = sys.argv[1:] or ['bc_after', 'bc_before', 's18_after', 's18_before']
for st in which:
    if st.startswith('bc'):
        run(st, 'tray', LIFT, True)
    else:
        run(st, 'frame18', ['servo_lift', 'arm_L', 'arm_R', 'link_L', 'link_R'], False)
print('done %.0f s' % (time.time() - T0), flush=True)
