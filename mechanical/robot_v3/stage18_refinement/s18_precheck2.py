"""Stage 18 pre-check, part 2 (point sampling instead of booleans on the re-imported frame):
1. parts in their Stage 18 positions vs the Stage 17 frame: every sample inside both must lie in a cut1/cut2 tool;
2. deck vs parts and frame; 3. reworked bridge (offline) vs PCB/cells/motors; 4. USB-C plug envelope.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -u -I s18_precheck2.py
"""
import json
import os
import sys
import numpy as np
import cadquery as cq

S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
sys.path.insert(0, S)
src = open(S + 's18_precheck.py', encoding='utf-8').read().split("# ---------------------------------------------------------------- join tools must not touch parts")[0]
exec(compile(src, 'precheck_head', 'exec'))          # defines F, prism, tools, parts, bridge17, ov, load, tr
from s16_load import classifier

fr = cq.importers.importStep('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/step/frame17_fred_native.step').val().translate(cq.Vector(225.6, 0, 0))
inF = classifier(fr)
cut_cls = [(n, t.BoundingBox(), classifier(t)) for n, t in tools.items() if n.startswith('cut')]
join_cls = [(n, t.BoundingBox(), classifier(t)) for n, t in tools.items() if n.startswith('join') or n.startswith('wedge')]


def in_any(cls, x, y, z):
    for n, b, c in cls:
        if b.xmin - 1e-6 <= x <= b.xmax + 1e-6 and b.ymin - 1e-6 <= y <= b.ymax + 1e-6 and b.zmin - 1e-6 <= z <= b.zmax + 1e-6 and c(x, y, z):
            return n
    return None


def solids_of(shape):
    s = shape.Solids()
    return s if s else [shape]


STEP = 0.6
print('--- 1. parts (Stage 18 positions) vs the Stage 17 frame; uncovered = inside frame, not removed by a cut', flush=True)
fb = fr.BoundingBox()
for pk, p in parts.items():
    tot = unc = 0
    ub = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
    jhit = {}
    for so in solids_of(p):
        b = so.BoundingBox()
        if b.xmax < fb.xmin or b.xmin > fb.xmax or b.zmin > fb.zmax:
            continue
        cs = classifier(so)
        xs = np.arange(b.xmin + STEP / 2, b.xmax, STEP)
        ys = np.arange(b.ymin + STEP / 2, b.ymax, STEP)
        zs = np.arange(b.zmin + STEP / 2, b.zmax, STEP)
        for x in xs:
            for y in ys:
                for z in zs:
                    if not cs(x, y, z):
                        continue
                    j = in_any(join_cls, x, y, z)
                    if j is not None and in_any(cut_cls, x, y, z) is None:
                        jhit[j] = jhit.get(j, 0) + 1
                    if not inF(x, y, z):
                        continue
                    tot += 1
                    if in_any(cut_cls, x, y, z) is None:
                        unc += 1
                        ub = [min(ub[0], x), max(ub[1], x), min(ub[2], y), max(ub[3], y), min(ub[4], z), max(ub[5], z)]
    line = '  %-22s samples in old frame %6d, NOT removed by cuts %5d' % (pk, tot, unc)
    if unc:
        line += ' at x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % tuple(ub)
    if jhit:
        line += ' | inside NEW joins (after cuts): ' + '; '.join('%s %d' % (k, v) for k, v in jhit.items())
    print(line, flush=True)

print('--- 2. deck', flush=True)
deck = tools['deck plate (Technic/M4 grid 8 mm, 4 mm thick)']
for pk, p in list(parts.items()) + [('bridge (Stage 17)', bridge17)]:
    try:
        v = deck.intersect(p).Volume()
    except Exception:
        v = -1
    if abs(v) > 0.005:
        print('  DECK vs %s %.3f' % (pk, v), flush=True)
cnt = 0
b = deck.BoundingBox()
cd = classifier(deck)
for x in np.arange(b.xmin + 0.25, b.xmax, 0.5):
    for y in np.arange(b.ymin + 0.25, b.ymax, 0.5):
        for z in np.arange(b.zmin + 0.25, b.zmax, 0.5):
            if cd(x, y, z) and (inF(x, y, z) or in_any(join_cls, x, y, z)):
                cnt += 1
print('  deck samples inside the frame or its new joins: %d' % cnt, flush=True)

print('--- 3. bridge rework (offline)', flush=True)
br = bridge17
try:
    br = br.fuse(tools['bridge join: fill the old lockup on the rear face'])
    for n in ('bridge cut: pads above the bar under the PCB R', 'bridge cut: pads above the bar under the PCB L'):
        br = br.cut(tools[n])
    for n in ('bridge join: rear PCB tab R', 'bridge join: rear PCB tab L'):
        br = br.fuse(tools[n])
    for n in [n for n in tools if n.startswith('bridge cut:') and 'pads above' not in n]:
        br = br.cut(tools[n])
    print('  bridge volume %.1f (was %.1f), solids %d' % (br.Volume(), bridge17.Volume(), len(br.Solids())), flush=True)
    for pk in ('PCB (-8)', 'cells', 'cradle', 'motor R', 'motor L'):
        try:
            v = br.intersect(parts[pk]).Volume()
        except Exception:
            v = -1
        print('  bridge vs %-10s %.3f mm3' % (pk, v), flush=True)
    cq.exporters.export(br, S + 'bridge18_offline.step')
except Exception as ex:
    print('  bridge rework failed offline', ex, flush=True)
usb = cq.Solid.makeBox(12.4, 30.0, 6.5, cq.Vector(-6.2, -60.0, 46.8 - 3.25))
for nm, s in (('bridge18', br), ('deck', deck)):
    try:
        print('  USB plug envelope vs %s %.3f mm3' % (nm, usb.intersect(s).Volume()), flush=True)
    except Exception as ex:
        print('  USB vs', nm, 'failed', ex)
cu = classifier(usb)
hits = 0
ub = usb.BoundingBox()
for x in np.arange(ub.xmin + 0.25, ub.xmax, 0.5):
    for y in np.arange(ub.ymin + 0.25, ub.ymax, 0.5):
        for z in np.arange(ub.zmin + 0.25, ub.zmax, 0.5):
            if inF(x, y, z) or in_any(join_cls, x, y, z):
                hits += 1
print('  USB plug envelope samples inside the frame/joins: %d' % hits, flush=True)
print('done', flush=True)
