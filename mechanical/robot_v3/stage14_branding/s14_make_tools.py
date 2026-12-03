"""Branding cutting tools for zones A-D (Fred, 2026-11-01: "A, B, C, D").

Each tool is a STEP solid in a local frame: X = reading direction, Y = up, Z = outward face normal, origin = zone
centre on the face. It spans z = -depth .. +1.0, so a Combine-cut debosses the mark by `depth`.
Marks come from the brand SVGs (single colour: letters + gear + inner ring; highlights/background dropped), parsed
here with even-odd fill per path so letter counters stay open.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -I s14_make_tools.py <out_dir>
"""
import math
import os
import re
import sys
import cadquery as cq

OUT = sys.argv[1]
ROBOCORE = '/Users/fred/RoboCoreProjects/RoboCore_Event_Branding/assets/robocore_logo.svg'
ICON = '/Users/fred/RoboCoreProjects/videos/robocore-ide-launch/assets/app-icon-dark.svg'
FONT_BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'


def parse_path(d, n_curve=10):
    toks = re.findall(r'[MmLlHhVvCcSsQqTtZz]|-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d)
    i = 0; cmd = None; x = y = 0.0; sx = sy = 0.0; subs = []; cur = []; lc = None

    def num():
        nonlocal i
        v = float(toks[i]); i += 1; return v
    while i < len(toks):
        t = toks[i]
        if re.match(r'[A-Za-z]', t):
            cmd = t; i += 1
            if cmd in 'Zz':
                if cur:
                    subs.append(cur); cur = []
                x, y = sx, sy
                continue
        rel = cmd.islower(); C = cmd.upper()
        if C == 'M':
            nx, ny = num(), num()
            if rel:
                nx += x; ny += y
            if cur:
                subs.append(cur)
            cur = [(nx, ny)]; x, y = nx, ny; sx, sy = nx, ny
            cmd = 'l' if rel else 'L'
        elif C == 'L':
            nx, ny = num(), num()
            if rel:
                nx += x; ny += y
            cur.append((nx, ny)); x, y = nx, ny
        elif C == 'H':
            nx = num(); nx = nx + x if rel else nx
            cur.append((nx, y)); x = nx
        elif C == 'V':
            ny = num(); ny = ny + y if rel else ny
            cur.append((x, ny)); y = ny
        elif C in 'CS':
            if C == 'C':
                x1, y1 = num(), num()
                if rel:
                    x1 += x; y1 += y
            else:
                x1, y1 = (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)
            x2, y2, nx, ny = num(), num(), num(), num()
            if rel:
                x2 += x; y2 += y; nx += x; ny += y
            for k in range(1, n_curve + 1):
                tt = k / n_curve; m = 1 - tt
                cur.append((m ** 3 * x + 3 * m * m * tt * x1 + 3 * m * tt * tt * x2 + tt ** 3 * nx,
                            m ** 3 * y + 3 * m * m * tt * y1 + 3 * m * tt * tt * y2 + tt ** 3 * ny))
            lc = (x2, y2); x, y = nx, ny
            continue
        elif C in 'QT':
            if C == 'Q':
                x1, y1 = num(), num()
                if rel:
                    x1 += x; y1 += y
            else:
                x1, y1 = (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)
            nx, ny = num(), num()
            if rel:
                nx += x; ny += y
            for k in range(1, n_curve + 1):
                tt = k / n_curve; m = 1 - tt
                cur.append((m * m * x + 2 * m * tt * x1 + tt * tt * nx, m * m * y + 2 * m * tt * y1 + tt * tt * ny))
            lc = (x1, y1); x, y = nx, ny
            continue
        lc = None
    if cur:
        subs.append(cur)
    out = []
    for s in subs:
        clean = [s[0]]
        for p in s[1:]:
            if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
                clean.append(p)
        if len(clean) > 2 and abs(clean[0][0] - clean[-1][0]) < 1e-6 and abs(clean[0][1] - clean[-1][1]) < 1e-6:
            clean = clean[:-1]
        if len(clean) >= 3:
            out.append(clean)
    return out


def svg_items(path):
    s = open(path).read()
    items = []
    for m in re.finditer(r'<(path|line)([^>]*)/?>', s):
        tag, attrs = m.group(1), m.group(2)
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs))
        if tag == 'line':
            x1, y1, x2, y2 = (float(a[k]) for k in ('x1', 'y1', 'x2', 'y2')); w = float(a.get('stroke-width', 1)) / 2
            items.append(('line', a.get('stroke'), [[(min(x1, x2), y1 - w), (max(x1, x2), y1 - w), (max(x1, x2), y1 + w), (min(x1, x2), y1 + w)]]))
        else:
            items.append(('path', a.get('fill'), parse_path(a['d'])))
    return items


def region(subs, tf):
    """Even-odd region of one path as a list of (outer, [holes]) after transform tf(x, y) -> (x, y)."""
    polys = [[tf(*p) for p in s] for s in subs]

    def inside(pt, poly):
        x, y = pt; c = False; n = len(poly)
        for k in range(n):
            x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c
    depth = []
    for i, p in enumerate(polys):
        probe = p[0]
        depth.append(sum(1 for j, q in enumerate(polys) if j != i and inside(probe, q)))
    return [(p, d % 2 == 1) for p, d in zip(polys, depth)]


def solid_from(regions, z0, z1):
    """Union of even-odd regions, extruded z0..z1. regions: list of lists of (poly, is_hole)."""
    acc = None
    for reg in regions:
        part = None
        for poly, hole in sorted(reg, key=lambda t: t[1]):
            pr = cq.Workplane('XY').workplane(offset=z0).polyline(poly).close().extrude(z1 - z0)
            if not hole:
                part = pr if part is None else part.union(pr)
            elif part is not None:
                part = part.cut(pr)
        if part is not None:
            acc = part if acc is None else acc.union(part)
    return acc


def mark(which, height, cx, cy, z0, z1, align='center'):
    """Brand mark scaled to `height` mm, placed with its centre (or left edge for align='left') at (cx, cy)."""
    if which in ('word', 'lockup'):
        items = svg_items(ROBOCORE)
        keep = []
        for k, (tag, col, subs) in enumerate(items):
            if col in ('white',):
                continue
            if which == 'word' and (tag == 'line' or (tag == 'path' and col == 'black' and min(p[1] for s in subs for p in s) > 600)):
                continue                      # drop the dashes and "Zambia"
            keep.append(subs)
    else:
        items = svg_items(ICON)
        keep = [subs for tag, col, subs in items if col != '#1B2A41']
        g = 1.1139                             # group transform of the glyph: scale about (512, 512)
        keep = [[[(512 + (x - 512) * g, 512 + (y - 512) * g) for x, y in s] for s in subs] for subs in keep]
    xs = [p[0] for subs in keep for s in subs for p in s]; ys = [p[1] for subs in keep for s in subs for p in s]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = height / (y1 - y0)
    w = (x1 - x0) * k
    ox = cx - w / 2 if align == 'center' else cx
    tf = lambda x, y: (ox + (x - x0) * k, cy + height / 2 - (y - y0) * k)    # SVG y down -> Y up
    regs = [region(subs, tf) for subs in keep]
    return solid_from(regs, z0, z1), w


def text_solid(txt, size, cx, cy, z0, z1, halign='left'):
    t = cq.Workplane('XY').workplane(offset=z0).text(txt, size, z1 - z0, fontPath=FONT_BOLD, halign=halign, valign='center')
    t = t.translate((cx, cy, 0))
    bb = t.val().BoundingBox()
    return t, bb


def export(name, wp, info):
    path = os.path.join(OUT, name + '.step')
    cq.exporters.export(wp, path, 'STEP')
    bb = wp.val().BoundingBox()
    print('%-8s %-52s bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f vol %.1f mm3' % (name, info, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, wp.val().Volume()))


TOP = 1.0
# A: sonar brow 52.8 x 7.8 -> RoboCore word, 6.4 mm tall, deboss 0.6
a, wa = mark('word', 6.4, 0.0, 0.0, -0.6, TOP)
export('tool_A', a, 'word %.1f x 6.4 mm, deboss 0.6' % wa)
# B: handle rear 54 x 13 -> lockup 11.5 mm tall, deboss 0.6
b, wb = mark('lockup', 11.5, 0.0, 0.0, -0.6, TOP)
export('tool_B', b, 'lockup %.1f x 11.5 mm, deboss 0.6' % wb)
# C: tower rear slope 40 x 14 -> Geared Ring 12 mm + word 4.2 mm, deboss 0.6, centred as a group
ring_h, word_h, gap = 8.5, 3.8, 1.5
_, ww = mark('word', word_h, 0, 0, -0.6, TOP)
_, wr = mark('icon', ring_h, 0, 0, -0.6, TOP)
total = wr + gap + ww
left = -total / 2
c1, _ = mark('icon', ring_h, left, 0.0, -0.6, TOP, align='left')
c2, _ = mark('word', word_h, left + wr + gap, 0.0, -0.6, TOP, align='left')
export('tool_C', c1.union(c2), 'icon %.1f + word %.1f x %.1f, total %.1f mm, deboss 0.6' % (wr, ww, word_h, total))
# D: underside 120.5 x 13 -> lockup 10.5 tall at left + 2 text lines, deboss 0.4 (fit the text to the space)
lock_h = 10.5
_, wl = mark('lockup', lock_h, 0, 0, -0.4, TOP)
avail = 118.0 - wl - 4.0
lines = ['Designed and built in Zambia', 'Plastal-Bot Builders · 2026']
size = 4.6
while True:
    widths = [text_solid(s, size, 0, 0, -0.4, TOP)[1].xlen for s in lines]
    if max(widths) <= avail or size < 3.0:
        break
    size -= 0.1
total = wl + 4.0 + max(widths)
left = -total / 2
d1, _ = mark('lockup', lock_h, left, 0.0, -0.4, TOP, align='left')
t1, _ = text_solid(lines[0], size, left + wl + 4.0, 2.7, -0.4, TOP)
t2, _ = text_solid(lines[1], size, left + wl + 4.0, -2.7, -0.4, TOP)
export('tool_D', d1.union(t1).union(t2), 'lockup %.1f x %.1f + text %.2f mm (lines %.1f/%.1f), total %.1f' % (wl, lock_h, size, widths[0], widths[1], total))

# top-view previews (SVG) for checking fill rules
for n in ('tool_A', 'tool_B', 'tool_C', 'tool_D'):
    shp = cq.importers.importStep(os.path.join(OUT, n + '.step'))
    sec = shp.faces('>Z').wires().toPending().extrude(0.01)
    cq.exporters.export(shp.section(0.5), os.path.join(OUT, n + '_top.svg'), opt={'projectionDir': (0, 0, 1), 'showAxes': False, 'width': 900, 'height': 260, 'strokeWidth': 0.15, 'showHidden': False})
