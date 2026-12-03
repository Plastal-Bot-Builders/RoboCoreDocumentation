"""Finish the V3 renders: soft shadows that never touch the edge, tight crops for the hero shots, web copies.
Same rules as RoboCore_Event_Branding/3d/finish_renders.py (the V2 event renders).

    python3 -I tools/finish.py [prefix ...]   renders/raw/*.png -> renders/full/*.png (print) + renders/web/*.webp (1600 px)

- Shadow: faded with distance from the model, then to zero across a thin band at the image edge.
- Straight-down views get no shadow (from above it only reads as a grey haze).
- Hero shots are trimmed to the model and its shadow; the orthographic views keep their framing so a views strip
  can scale them from the model's real size, and the arm pose series keeps one shared frame.
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
RAW, FULL, WEB = ROOT / 'renders' / 'raw', ROOT / 'renders' / 'full', ROOT / 'renders' / 'web'
KEEP_FRAMING = {'robot_front', 'robot_back', 'robot_left', 'robot_right', 'robot_top', 'robot_bottom'}
SHADOWLESS = {'robot_top', 'robot_bottom', 'box_closed_top'}
ROTATE_180 = {'box_closed_top'}            # Blender's top camera sees the lid upside down
SHADOW_REACH, SHADOW_GAIN = 0.05, 2.4
EDGE_BAND = 0.025
CROP_ALPHA, CROP_PAD = 6, 0.03
WEB_PX = 1600


def edge_fade(size, band):
    w, h = size
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    for i in range(band):
        d.rectangle((i, i, w - 1 - i, h - 1 - i), outline=round(255 * (i + 1) / band))
    d.rectangle((band, band, w - 1 - band, h - 1 - band), fill=255)
    return m


def finish(src):
    im = Image.open(src).convert('RGBA')
    if src.stem in ROTATE_180:
        im = im.rotate(180)
    a = im.getchannel('A')
    model = a.point(lambda v: 255 if v >= 250 else 0)
    reach = model.filter(ImageFilter.GaussianBlur(max(im.size) * SHADOW_REACH))
    keep = ImageChops.darker(a, model.filter(ImageFilter.MaxFilter(5)))      # the model and its anti-aliased edge
    # fade only the shadow: thin parts far from the body (the lift links) would otherwise turn see-through
    a = ImageChops.lighter(ImageChops.multiply(a, reach.point(lambda v: min(255, round(v * SHADOW_GAIN)))), keep)
    if src.stem in SHADOWLESS:
        a = ImageChops.darker(a, model.filter(ImageFilter.MaxFilter(5)))   # keep the model and its anti-aliased edge
    a = ImageChops.multiply(a, edge_fade(im.size, max(2, round(min(im.size) * EDGE_BAND))))
    im.putalpha(a)
    if src.stem not in KEEP_FRAMING and not src.stem.startswith('arm'):
        box = a.point(lambda v: 255 if v > CROP_ALPHA else 0).getbbox()
        pad = round(max(box[2] - box[0], box[3] - box[1]) * CROP_PAD)
        im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    return im


if __name__ == '__main__':
    FULL.mkdir(parents=True, exist_ok=True); WEB.mkdir(parents=True, exist_ok=True)
    import sys
    only = sys.argv[1:]                          # optional name prefixes, e.g. box_ kit-
    for src in sorted(RAW.glob('*.png')):
        if only and not any(src.stem.startswith(o) for o in only):
            continue
        im = finish(src)
        im.save(FULL / src.name, optimize=True)
        w = im.copy(); w.thumbnail((WEB_PX, WEB_PX), Image.LANCZOS)
        w.save(WEB / (src.stem + '.webp'), quality=88, method=6)
        print(src.name, im.size, '->', w.size)
