"""Stage 18 offline pre-check: every new solid from s18_features.json against the parts in their Stage 18 positions
(robot frame coordinates). Join tools must not overlap any part; the PCB, deck and bridge changes are checked too.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I s18_precheck.py
"""
import json
import math
import os
import sys
import cadquery as cq

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
W = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage16_wheel_wells'
R15 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage15_vwheels/'
sys.path.insert(0, W)
os.chdir(W)
from s16_load import load, tr

F = json.load(open(S + 's18_features.json'))


def prism(f):
    """Solid for one feature (outer loop minus hole loops), in robot coordinates."""
    plane, a, b = f['plane'], f['a'], f['b']
    if plane == 'XZ':      # proper rotation (u, v, w) -> (x=u, y=-w, z=v): extrude w over [-b, -a] to land on y [a, b]
        a, b = -b, -a
    def wire(lp):
        if 'c' in lp:
            return cq.Workplane('XY').center(*lp['c']).circle(lp['r'])
        return cq.Workplane('XY').polyline([tuple(p) for p in lp['pts']]).close()
    outer = wire(f['loops'][0]).extrude(b - a).translate((0, 0, a))
    for h in f['loops'][1:]:
        outer = outer.cut(wire(h).extrude(b - a + 2).translate((0, 0, a - 1)))
    s = outer.val()
    if plane == 'XY':
        return s
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    t = gp_Trsf()
    if plane == 'YZ':      # (u, v, w) -> (x=w, y=u, z=v), det +1
        t.SetValues(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0)
    else:                  # (u, v, w) -> (x=u, y=-w, z=v), det +1
        t.SetValues(1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0)
    return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


def ov(a, b):
    try:
        if a.BoundingBox().xmax < b.BoundingBox().xmin - 0.01 or b.BoundingBox().xmax < a.BoundingBox().xmin - 0.01:
            return 0.0
        return a.intersect(b).Volume()
    except Exception as ex:
        return -1.0


print('features', len(F), flush=True)
tools = {}
for f in F:
    try:
        tools[f['name']] = prism(f)
    except Exception as ex:
        print('PRISM FAIL', f['name'], ex)
# wedges = A intersect B
for side in ('R', 'L'):
    A = tools.pop('wedge PCB front corner A ' + side)
    B = tools.pop('wedge PCB front corner B ' + side)
    tools['wedge PCB front corner ' + side] = A.intersect(B)
    print('wedge', side, 'volume %.1f mm3' % tools['wedge PCB front corner ' + side].Volume(), 'bbox', [round(v, 2) for v in (lambda b: (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))(tools['wedge PCB front corner ' + side].BoundingBox())])

# ---------------------------------------------------------------- parts in Stage 18 positions
parts = {}
mot = load('motor_R', tr('motor_R')).translate(cq.Vector(0, 0, 4.5))
parts['motor R'] = mot
parts['motor L'] = mot.mirror('YZ')
s11 = load('stage11', tr('stage11'))
sol = s11.Solids()
parts['cradle'] = sol[0]
parts['cells'] = cq.Compound.makeCompound(sol[1:4])
bridge17 = sol[4]
pcb = [s for i, s in enumerate(sol) if i >= 5 and s.BoundingBox().zmin > 47.0 and not (229 <= i <= 232)]
parts['PCB (-8)'] = cq.Compound.makeCompound(pcb).translate(cq.Vector(0, 0, -8.0))
parts['line sensor (+4.05)'] = load('linesensor', tr('linesensor')).translate(cq.Vector(0, 0, 4.05))
g = {}
src = open(R15 + 's15_make_parts.py').read().split("export('front_bracket_R'")[0].replace("OUT = sys.argv[1]", "OUT = '/tmp'")
exec(compile(src, 's15_defs', 'exec'), g)
wheel = g['vwheel']().toCompound()
screw = g['m5_button'](25.0).val()
nut = g['m5_nut']().val()
def placed(shape, origin, sx):
    return shape.rotate((0, 0, 0), (0, 1, 0), 90 * sx).translate(origin)
for key, ya, za, wx, hx, nx in (('front', 71.5, 16.5, 41.8, 57.03, 34.2), ('rear', -75.5, 17.0, 48.27, 63.55, 40.67)):
    for sx, sd in ((1, 'R'), (-1, 'L')):
        parts['V-wheel %s %s' % (key, sd)] = placed(wheel, (sx * wx, ya, za), sx)
        parts['M5x25 %s %s' % (key, sd)] = placed(screw, (sx * hx, ya, za), sx)
        parts['nut %s %s' % (key, sd)] = placed(nut, (sx * nx, ya, za), sx)
for k, v in parts.items():
    b = v.BoundingBox()
    print('part %-22s bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (k, b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)

# ---------------------------------------------------------------- join tools must not touch parts
print('--- join tools vs parts (overlap mm3; expected 0)', flush=True)
bad = 0
for f in F:
    if f['group'] not in ('join',) and not f['name'].startswith('wedge'):
        continue
for name, t in tools.items():
    if not (name.startswith('join') or name.startswith('wedge')):
        continue
    for pk, p in parts.items():
        v = ov(t, p)
        if v > 0.005:
            bad += 1
            print('  CLASH %-55s x %-22s %.3f' % (name, pk, v), flush=True)
print('join clashes', bad, flush=True)

# ---------------------------------------------------------------- frame (Stage 17) vs parts after cut1 (old frame regions the parts now hit)
fr = cq.importers.importStep('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/step/frame17_fred_native.step').val().translate(cq.Vector(225.6, 0, 0))
print('--- Stage 17 frame vs moved parts (where the frame must change)', flush=True)
for pk, p in parts.items():
    pb = p.BoundingBox()
    clip = cq.Solid.makeBox(pb.xlen + 2, pb.ylen + 2, pb.zlen + 2, cq.Vector(pb.xmin - 1, pb.ymin - 1, pb.zmin - 1))
    try:
        frc = fr.intersect(clip)
        v = frc.intersect(p).Volume()
    except Exception as ex:
        v = -1
    if abs(v) > 0.005:
        # which cut tools cover the clash?
        inter = frc.intersect(p)
        cov = []
        for name, t in tools.items():
            if name.startswith('cut'):
                w = ov(inter, t)
                if w > 0.005:
                    cov.append('%s %.2f' % (name, w))
        print('  %-22s overlaps the Stage 17 frame by %.3f mm3; covered by cuts: %s' % (pk, v, '; '.join(cov) if cov else 'NONE'), flush=True)

# ---------------------------------------------------------------- deck vs parts
deck = tools['deck plate (Technic/M4 grid 8 mm, 4 mm thick)']
print('--- deck volume %.1f mm3' % deck.Volume(), flush=True)
for pk, p in list(parts.items()) + [('bridge (Stage 17)', bridge17)]:
    v = ov(deck, p)
    if v > 0.005:
        print('  DECK CLASH', pk, round(v, 3))
for name, t in tools.items():
    if name.startswith('join'):
        v = ov(deck, t)
        if v > 0.005:
            print('  DECK vs frame join', name, round(v, 3))
v = ov(deck, fr)
print('  deck vs Stage 17 frame %.3f mm3' % v, flush=True)

# ---------------------------------------------------------------- bridge after the Stage 18 changes vs the PCB (-8)
br = bridge17
for name in ('bridge join: fill the old lockup on the rear face',):
    br = br.fuse(tools[name])
for name in ('bridge cut: pads above the bar under the PCB R', 'bridge cut: pads above the bar under the PCB L'):
    br = br.cut(tools[name])
for name in ('bridge join: rear PCB tab R', 'bridge join: rear PCB tab L'):
    br = br.fuse(tools[name])
for name in [n for n in tools if n.startswith('bridge cut:') and 'pads above' not in n]:
    br = br.cut(tools[name])
print('--- bridge after changes: volume %.1f (was %.1f) solids %d' % (br.Volume(), bridge17.Volume(), len(br.Solids())), flush=True)
for pk in ('PCB (-8)', 'cells', 'cradle', 'motor R', 'motor L'):
    v = ov(br, parts[pk])
    print('  bridge vs %-10s %.3f mm3' % (pk, v), flush=True)
cq.exporters.export(br, S + 'bridge18_offline.step')
# USB plug envelope: overmold 12.4 x 6.5 around the receptacle axis (x 0, z 46.8), from y -30 back to -60
usb = cq.Solid.makeBox(12.4, 30.0, 6.5, cq.Vector(-6.2, -60.0, 46.8 - 3.25))
print('  USB plug envelope vs bridge %.3f, vs deck %.3f' % (ov(usb, br), ov(usb, deck)), flush=True)
print('done', flush=True)
