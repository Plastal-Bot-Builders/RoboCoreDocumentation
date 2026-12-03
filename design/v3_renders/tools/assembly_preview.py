"""Quick previews of the build-guide step pictures: white background, arrows from where a part starts to where it goes.
  python3 tools/assembly_preview.py [renders/assembly]   -> step_XX_preview.png
The real arrows are drawn in Figma from the same step_XX.json; this is only for checking the pictures."""
import sys, os, json, glob, math
from PIL import Image, ImageDraw

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders', 'assembly')
NAVY = (27, 42, 65, 255)
for js in sorted(glob.glob(os.path.join(D, 'step_[0-9][0-9].json'))):
    m = json.load(open(js)); im = Image.open(js[:-5] + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    dr = ImageDraw.Draw(bg); s = im.size[0] / 1400
    for mv in m['moves']:
        (x0, y0), (x1, y1) = mv['exploded'], mv['fitted']
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 25 * s:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        a, b = 0.30, 0.86                                  # draw only the middle of the path, clear of both parts
        sx, sy, ex, ey = x0 + ux * L * a, y0 + uy * L * a, x0 + ux * L * b, y0 + uy * L * b
        n = max(1, int(L * (b - a) / (14 * s)))
        for i in range(n):
            t0, t1 = i / n, (i + 0.55) / n
            dr.line([(sx + (ex - sx) * t0, sy + (ey - sy) * t0), (sx + (ex - sx) * t1, sy + (ey - sy) * t1)], fill=NAVY, width=round(3 * s))
        h = 16 * s
        dr.polygon([(ex + ux * h * 0.4, ey + uy * h * 0.4), (ex - ux * h - uy * h * 0.5, ey - uy * h + ux * h * 0.5),
                    (ex - ux * h + uy * h * 0.5, ey - uy * h - ux * h * 0.5)], fill=NAVY)
    dr.text((20, 16), 'Step %d · %s' % (m['step'], m['title']), fill=NAVY)
    out = js[:-5] + '_preview.png'; bg.convert('RGB').save(out); print(out)
