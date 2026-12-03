"""Pair the Stage 17 / Stage 18 comparison renders side by side: same crop box for both (identical scale), labels on top.
renders/stage18_cmp_<shot>_s17.png + _s18.png -> renders/stage18_compare_<shot>.png
Usage: uv run --offline --no-project --python 3.12 --with pillow --with numpy python -I s18_pair.py
"""
import glob
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/renders/'
LABELS = ('Stage 17 (V-wheel version)', 'Stage 18g (iteration)')
try:
    FONT = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 30)
except Exception:
    FONT = ImageFont.load_default()


def content_box(im, tol=12):
    a = np.asarray(im.convert('RGB')).astype(int)
    bg = a[2, 2]
    m = (np.abs(a - bg).sum(axis=2) > tol)
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return 0, 0, im.width, im.height
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


for p17 in sorted(glob.glob(R + 'stage18_cmp_*_s17.png')):
    shot = os.path.basename(p17)[len('stage18_cmp_'):-len('_s17.png')]
    p18 = p17.replace('_s17.png', '_s18.png')
    if not os.path.exists(p18):
        continue
    a, b = Image.open(p17).convert('RGB'), Image.open(p18).convert('RGB')
    ba, bb = content_box(a), content_box(b)
    pad = 30
    box = (max(0, min(ba[0], bb[0]) - pad), max(0, min(ba[1], bb[1]) - pad),
           min(a.width, max(ba[2], bb[2]) + pad), min(a.height, max(ba[3], bb[3]) + pad))
    a, b = a.crop(box), b.crop(box)
    w, h = a.size
    top = 56
    out = Image.new('RGB', (2 * w + 20, h + top), (255, 255, 255))
    out.paste(a, (0, top))
    out.paste(b, (w + 20, top))
    d = ImageDraw.Draw(out)
    d.line([(w + 10, top), (w + 10, top + h)], fill=(200, 200, 200), width=2)
    for i, t in enumerate(LABELS):
        d.text((i * (w + 20) + 14, 12), t + '  -  ' + shot.replace('_', ' '), fill=(20, 30, 60), font=FONT)
    out.save(R + 'stage18_compare_%s.png' % shot)
    print('stage18_compare_%s.png' % shot, out.size)
