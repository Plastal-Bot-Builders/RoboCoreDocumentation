"""critic c4: tool access for every Stage 19 fastener (pc_check never looks at it) and the P1-left nyloc wrench room.
Tool envelope = cylinder on the screw axis from the head top outwards (r 1.6 = 3.2 mm screwdriver shaft or the bend of
a 2 mm hex key), 70 mm long; reported: free length before the first part it hits (assembled pose, lift +27.08).
Nyloc: open-end 5.5 mm wrench head = slab 3 mm thick (just off the seat face), 12 mm wide, from the nut axis out to
45 mm, tried every 30 deg around the axis. Robot mm. Usage: c4_access.py bc|s18"""
import sys
import math
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/critic')
import cadquery as cq
from OCP.gp import gp_Pnt, gp_Trsf, gp_Ax1, gp_Dir, gp_Vec
from common import load_part, hw_items, apply, common, HWA, HWS

T0 = time.time()
ROBOT = sys.argv[1] if len(sys.argv) > 1 else 'bc'
ST = ROBOT + '_after'
FK = 'tray' if ROBOT == 'bc' else 'frame18'
keys = [FK, 'arm_L', 'arm_R', 'link_L', 'link_R', 'head', 'servo_grip', 'servo_lift', 'jaw_L', 'jaw_R', 'horn_shoulder']
if ROBOT == 'bc':
    keys += ['caster_bridge', 'upper_bridge']
P = {k: load_part(ST, k) for k in keys}
HW = hw_items(ROBOT)
print('loaded %.0f s' % (time.time() - T0), flush=True)


def axis_of(h):
    t = h['t']
    p0, p1 = gp_Pnt(0, 0, 0).Transformed(t), gp_Pnt(0, 0, 1).Transformed(t)
    return (p0.X(), p0.Y(), p0.Z()), (p1.X() - p0.X(), p1.Y() - p0.Y(), p1.Z() - p0.Z())


def free_length(h, r=1.6, Lmax=70.0):
    (o, d) = axis_of(h)
    bb = h['shape'].BoundingBox()
    htop = max((bb.xmax - o[0]) * d[0] if d[0] > 0.5 else (bb.xmin - o[0]) * d[0] if d[0] < -0.5 else -1e9,
               (bb.ymax - o[1]) * d[1] if d[1] > 0.5 else (bb.ymin - o[1]) * d[1] if d[1] < -0.5 else -1e9,
               (bb.zmax - o[2]) * d[2] if d[2] > 0.5 else (bb.zmin - o[2]) * d[2] if d[2] < -0.5 else -1e9)
    start = htop + 0.05
    c = cq.Solid.makeCylinder(r, Lmax, cq.Vector(o[0] + d[0] * start, o[1] + d[1] * start, o[2] + d[2] * start), cq.Vector(*d))
    hits = []
    obst = list(P.items()) + [(g['label'], g['shape']) for g in HW if g is not h]
    for nm, s in obst:
        b, cb = s.BoundingBox(), c.BoundingBox()
        if b.xmax < cb.xmin or cb.xmax < b.xmin or b.ymax < cb.ymin or cb.ymax < b.ymin or b.zmax < cb.zmin or cb.zmax < b.zmin:
            continue
        try:
            x = common(c, s)
            if x.Volume() < 1e-3:
                continue
            xb = x.BoundingBox()
        except Exception:
            continue
        # nearest axial coordinate of the hit, measured from the head top
        cand = []
        for px in (xb.xmin, xb.xmax):
            for py in (xb.ymin, xb.ymax):
                for pz in (xb.zmin, xb.zmax):
                    cand.append((px - o[0]) * d[0] + (py - o[1]) * d[1] + (pz - o[2]) * d[2] - start)
        hits.append((max(0.0, min(cand)), nm))
    hits.sort()
    return start, hits[:2]


LBL = [h for h in HW if h['kind'] == 'screw']
print('--- driver / hex-key envelope r 1.6 along each screw axis (free mm from the head top; first hits)')
for h in LBL:
    o, d = axis_of(h)
    start, hits = free_length(h)
    dirn = '+x' if d[0] > 0.5 else '-x' if d[0] < -0.5 else '+y' if d[1] > 0.5 else '-y' if d[1] < -0.5 else '+z' if d[2] > 0.5 else '-z'
    print('  %-52s tool from %s: %s' % (h['label'][:52], dirn, ', '.join('%.1f mm -> %s' % (a, n[:34]) for a, n in hits) if hits else 'free >= 70 mm'), flush=True)
print('  (%.0f s)' % (time.time() - T0), flush=True)

print('--- nyloc wrench room (5.5 A/F open-end head 12 x 3 mm, slab just off the seat), free directions every 30 deg')
for h in HW:
    if 'nyloc' not in h['label']:
        continue
    o, d = axis_of(h)
    if abs(d[0]) < 0.5:
        continue
    sx = 1.0 if d[0] > 0 else -1.0
    x0 = o[0] + sx * 0.3
    free, blocked = [], []
    for k in range(12):
        a = math.radians(30 * k)
        slab = cq.Solid.makeBox(3.0, 12.0, 45.0, cq.Vector(min(x0, x0 + sx * 3.0), -6.0, 0.0))     # x, width (y), length (z) before turning
        tr = gp_Trsf()
        tr.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0)), a)
        t2 = gp_Trsf()
        t2.SetTranslation(gp_Vec(0, o[1], o[2]))
        t2.Multiply(tr)
        sl = apply(slab, t2)
        hit = None
        for nm, s in list(P.items()) + [(g['label'], g['shape']) for g in HW if g is not h and 'M3x14' not in g['label']]:
            b, cb = s.BoundingBox(), sl.BoundingBox()
            if b.xmax < cb.xmin or cb.xmax < b.xmin or b.ymax < cb.ymin or cb.ymax < b.ymin or b.zmax < cb.zmin or cb.zmax < b.zmin:
                continue
            try:
                v = common(sl, s).Volume()
            except Exception:
                v = float('nan')
            if v != v or v > 0.01:
                hit = nm
                break
        (free if hit is None else blocked).append((30 * k, hit))
    print('  %-44s free at %s; blocked: %s' % (h['label'][:44], [a for a, _ in free] or 'none',
                                              ', '.join('%d->%s' % (a, n[:20]) for a, n in blocked)), flush=True)
print('done %.0f s' % (time.time() - T0), flush=True)
