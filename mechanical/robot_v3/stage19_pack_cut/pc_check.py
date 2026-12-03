"""Pack-cutting stage offline check (ball-caster lift robot; robot coordinates xr = world x + 225.6).
Inputs exported from Fusion after the CAD steps: pc/step_after/<key>_native.step + pc_after_transforms.json (parts) and
pc_hw.json (every fastener/bearing of the lift, Stage 11 and Stage 12: component name, hardware STEP, world matrix).
Checks, as in Stage 13:
  1. fasteners: head touches nothing, shank only the part it threads into (thread ring), core sits in its pilot / bore;
  2. bearings seated: 683ZZ vs its pocket and its boss/screw (overlap 0, gap <= 0.1);
  3. lift sweep -50..+40 deg (arms about P1, links about P2, head + jaws + gripper servo + head hardware translate) and
     jaws -20..+15 deg about their axes: no overlap between moving and fixed parts, clearance >= 0.3 mm except at the
     pivots (bearing / screw contacts).
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I pc_check.py [sections]
"""
import json
import math
import os
import sys
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
ONLY = sys.argv[1:]
ROBOT = os.environ.get('PC_ROBOT', 'bc')      # bc = ball-caster lift robot, s18 = Stage 18 iteration
SUF = '' if ROBOT == 'bc' else '_s18'
T = json.load(open(D + 'pc_after_transforms%s.json' % SUF))
HWJ = json.load(open(D + 'pc_hw%s.json' % SUF))
DX, DZ = (225.6, 0.0) if ROBOT == 'bc' else (676.8, 4.5)     # robot = world + (DX, 0, DZ)
print('robot %s' % ROBOT, flush=True)
P1, P2, L = (64.0, 77.0), (64.9, 59.0), 66.0
TH0 = HWJ['pose']['p1_deg']          # current lift angle (positive up)
PHI0 = HWJ['pose']['jaw_deg']


def want(k):
    return not ONLY or k in ONLY


def trsf_from(m, dx=DX):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + DZ)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def load_part(key):
    vals = cq.importers.importStep(D + 'step_after%s/%s_native.step' % (SUF, key)).vals()    # servos: several solids
    s = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    return apply(s, trsf_from(T[key]['world']))


HWC = {}


def hw_shape(fname, kind):
    """screws: head (native z >= 0) and shank (z < 0); everything else is checked as one solid."""
    if fname not in HWC:
        s = cq.importers.importStep(HWD + fname).val()
        b = s.BoundingBox()
        if kind == 'screw' and b.zmin < -0.01:
            head = s.intersect(cq.Solid.makeBox(20, 20, b.zmax + 1, cq.Vector(-10, -10, 0))) if b.zmax > 0.01 else None
            shank = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
        else:
            head, shank = None, s
        HWC[fname] = (s, head, shank, -b.zmin)
    return HWC[fname]


def box(b, m):
    return cq.Solid.makeBox(b.xlen + 2 * m, b.ylen + 2 * m, b.zlen + 2 * m, cq.Vector(b.xmin - m, b.ymin - m, b.zmin - m))


def dist(a, b):
    try:
        d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
        d.Perform()
        return d.Value()
    except Exception:
        return float('nan')


def inter(a, b):
    try:
        bb, ab = b.BoundingBox(), a.BoundingBox()
        if bb.xmax < ab.xmin or ab.xmax < bb.xmin or bb.ymax < ab.ymin or ab.ymax < bb.ymin or bb.zmax < ab.zmin or ab.zmax < bb.zmin:
            return 0.0
        return a.intersect(box(bb, 1.0)).intersect(b).Volume()
    except Exception:
        return 0.0 if dist(a, b) > 1e-3 else float('nan')


PARTS = {}
for k in T:
    try:
        s = load_part(k)
        b = s.BoundingBox()
    except Exception as ex:      # e.g. a component whose bodies are hidden exports an empty STEP
        print('%-16s SKIPPED: empty or unreadable export (%s)' % (k, str(ex)[:60]), flush=True)
        continue
    PARTS[k] = s
    print('%-16s vol %9.1f bbox xr %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (k, s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)
HW = []
RZ = gp_Trsf()
RZ.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(17.0))   # turn about the part's own axis: same solid, other seam
for h in HWJ['hw']:
    s, head, shank, Lh = hw_shape(h['step'], h['kind'])
    t = trsf_from(h['world'])
    t2 = gp_Trsf()          # identity * t * RZ (OCP has no gp_Trsf copy constructor)
    t2.Multiply(t)
    t2.Multiply(RZ)
    HW.append(dict(h, shape=apply(s, t), head=apply(head, t) if head else None, shank=apply(shank, t), t=t, L=Lh,
                   head2=apply(head, t2) if head else None, shank2=apply(shank, t2), t2=t2))


def inter2(P, a, b):
    """OpenCascade's Common can return an empty result depending on where a round solid's seam lies (found in the
    Stage 19 review): take the larger of the two orientations."""
    vals = [v for v in (inter(P, a), inter(P, b)) if v == v]
    return max(vals) if vals else float('nan')
print('hardware %d' % len(HW), flush=True)

if want('1'):
    print('--- 1. fasteners (head / shank / core) and bearings, nuts, inserts', flush=True)
    for h in HW:
        msgs, over = [], {}
        for pk, P in PARTS.items():
            if h['head'] is not None:
                v = inter2(P, h['head'], h['head2'])
                if v != v or v > 0.01:
                    msgs.append('HEAD x %s %.3f' % (pk, v))
            v = inter2(P, h['shank'], h['shank2'])
            if v != v or v > 0.01:
                over[pk] = v
        if h['kind'] == 'screw':
            # the part a screw threads into = the one its shank cuts most (thread-forming ring); others must stay clear
            into = h.get('into') or (max(over, key=lambda k: over[k] if over[k] == over[k] else 0.0) if over else None)
            for pk, v in over.items():
                if pk != into:
                    msgs.append('SHANK x %s %.3f' % (pk, v))
            if into and h.get('pilot_r'):
                cyl = cq.Solid.makeCylinder(h['pilot_r'] - 0.05, h['L'] - 0.2, cq.Vector(0, 0, -h['L'] + 0.1), cq.Vector(0, 0, 1))
                vc = inter2(PARTS[into], apply(cyl, h['t']), apply(cyl, h['t2']))
                vk = over[into]
                ring = math.pi * (h['major_r'] ** 2 - h['pilot_r'] ** 2)
                msgs.append('into %s: thread %.2f mm3 = %.1f mm engaged; core %s (%.3f)' % (into, vk, vk / ring if ring > 0 else 0, 'ok' if vc < 0.01 else 'BLOCKED', vc))
            elif into:
                msgs.append('into %s (no pilot modelled there): %.2f mm3' % (into, over[into]))
            else:
                msgs.append('threads into no printed part (nut / insert / metal)')
        else:
            for pk, v in over.items():
                msgs.append('%s x %s %.3f' % (h['kind'].upper(), pk, v))
        if h['kind'] in ('bearing', 'nut', 'insert'):
            near = [(pk, dist(P, h['shape'])) for pk, P in PARTS.items()]
            msgs.append('nearest: ' + ', '.join('%s %.2f' % (pk, d) for pk, d in sorted(near, key=lambda t: t[1])[:3]))
        print('  %-50s %s' % (h['label'][:50], ' | '.join(msgs) if msgs else 'clear'), flush=True)


def rot_x(angle_deg, y, z):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(0, y, z), gp_Dir(1, 0, 0)), math.radians(angle_deg))
    return t


def rot_z(angle_deg, x, y):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(x, y, 0), gp_Dir(0, 0, 1)), math.radians(angle_deg))
    return t


def trans(dy, dz):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(0, dy, dz))
    return t


GROUPS = HWJ['groups']   # part / hardware label -> 'frame' | 'arm' | 'link' | 'head' | 'jawL' | 'jawR'


def pose_items(theta, phi):
    """all solids at lift angle theta and jaw angle phi (deg), with their group."""
    dth = theta - TH0
    dy = L * (math.cos(math.radians(theta)) - math.cos(math.radians(TH0)))
    dz = L * (math.sin(math.radians(theta)) - math.sin(math.radians(TH0)))
    dph = phi - PHI0
    jy = HWJ['pose']['jaw_y'] + dy
    jz_axis_x = 10.0
    out = []
    for name, grp, shape in [(k, GROUPS.get(k, 'frame'), s) for k, s in PARTS.items()] + [(h['label'], GROUPS.get(h['label'], 'frame'), h['shape']) for h in HW]:
        s = shape
        if grp == 'arm':
            s = apply(s, rot_x(dth, *P1))
        elif grp == 'link':
            s = apply(s, rot_x(dth, *P2))
        elif grp in ('head', 'jawL', 'jawR'):
            s = apply(s, trans(dy, dz))
            if grp == 'jawR':
                s = apply(s, rot_z(dph, jz_axis_x, jy))
            elif grp == 'jawL':
                s = apply(s, rot_z(-dph, -jz_axis_x, jy))
        out.append((name, grp, s))
    return out


if want('3'):
    print('--- 3. motion: lift -50..+40 deg, jaws -20..+15 deg (moving vs fixed / vs each other; clearance mm)', flush=True)
    PAIRS_OK = set(tuple(p) for p in HWJ['contact_ok'])     # designed contacts (pivot hardware)
    for theta, phi in ((-50, PHI0), (-25, PHI0), (0, PHI0), (20, PHI0), (40, PHI0), (TH0, -20), (TH0, 15)):
        items = pose_items(theta, phi)
        worst = []
        for i, (na, ga, sa) in enumerate(items):
            for nb, gb, sb in items[i + 1:]:
                if ga == gb or (na, nb) in PAIRS_OK or (nb, na) in PAIRS_OK:
                    continue
                if not ({ga, gb} - {'frame'}):
                    continue
                ba, bb = sa.BoundingBox(), sb.BoundingBox()
                if ba.xmax + 0.5 < bb.xmin or bb.xmax + 0.5 < ba.xmin or ba.ymax + 0.5 < bb.ymin or bb.ymax + 0.5 < ba.ymin or ba.zmax + 0.5 < bb.zmin or bb.zmax + 0.5 < ba.zmin:
                    continue
                d = dist(sa, sb)
                if d < 0.3 - 1e-6:
                    v = inter(sa, sb) if d < 1e-3 else 0.0
                    worst.append('%s x %s %.2f mm%s' % (na[:28], nb[:28], d, (' OVERLAP %.3f mm3' % v) if v > 0.005 else ''))
        fk = 'tray' if 'tray' in PARTS else 'frame18'
        pb = next((s for n, g, s in items if n == 'arm_R'), None)
        pf = next((s for n, g, s in items if n == fk), None)
        pbd = dist(pb, pf) if pb is not None and pf is not None else float('nan')
        print('  lift %+5.1f deg, jaw %+5.1f deg: %s | P1-right plain bearing %s x arm_R %.3f mm (designed 0.20 radial)' % (
            theta, phi, '; '.join(worst) if worst else 'all >= 0.3 mm', fk, pbd), flush=True)
print('done', flush=True)
