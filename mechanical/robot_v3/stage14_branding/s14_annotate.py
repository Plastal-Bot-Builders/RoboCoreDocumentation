"""Draw the recommended branding zones (lettered) on the raw Fusion renders."""
import json
from PIL import Image, ImageDraw, ImageFont

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/'
PICK = {  # zone name prefix -> (letter, colour)
    'Z3 ': ('A', (230, 40, 120)), 'Z1 ': ('B', (230, 40, 120)), 'Z12 ': ('C', (230, 40, 120)),
    'Z7 ': ('D', (230, 40, 120)), 'Z5 ': ('E', (40, 140, 230)), 'Z9L': ('F', (40, 140, 230)),
    'Z9R': ('F', (40, 140, 230)), 'Z10 ': ('G', (40, 140, 230)),
}
TITLES = {'front34': 'Front 3/4', 'rear34': 'Rear 3/4 (from above)', 'underside': 'Underside'}
r = json.load(open(D + 'stage14_branding/s14_render.json'))
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
    small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 18)
except Exception:
    font = small = ImageFont.load_default()
for view, v in r['views'].items():
    im = Image.open(v['image']).convert('RGBA')
    over = Image.new('RGBA', im.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(over)
    for z in v['zones']:
        key = next((k for k in PICK if z['name'].startswith(k)), None)
        if key is None or not z['facing']:
            continue
        letter, col = PICK[key]
        k = 1.0 / v.get('scale', 1.0)
        poly = [(p[0] * k, p[1] * k) for p in z['px'][:4]]
        if not all(0 <= x <= im.size[0] and 0 <= y <= im.size[1] for x, y in poly):
            continue
        dr.polygon(poly, fill=col + (90,), outline=col + (255,))
        dr.line(poly + [poly[0]], fill=col + (255,), width=4)
        cx = min(p[0] for p in poly) - 24; cy = sum(p[1] for p in poly) / 4
        dr.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=col + (255,), outline=(255, 255, 255, 255), width=3)
        tw = dr.textlength(letter, font=font)
        dr.text((cx - tw / 2, cy - 13), letter, fill=(255, 255, 255, 255), font=font)
    im = Image.alpha_composite(im, over)
    d2 = ImageDraw.Draw(im)
    d2.rectangle([0, 0, 360, 40], fill=(255, 255, 255, 230))
    d2.text((14, 9), 'RoboCore V3 lift robot - ' + TITLES[view], fill=(27, 42, 65, 255), font=small)
    out = D + 'renders/stage14_branding_%s.png' % view
    im.convert('RGB').save(out)
    print(out)
