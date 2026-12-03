"""Crop the Freestyle line drawings to the lines and make the cream copies (IDE dark mode, navy backgrounds).
    python3 tools/finish_lineart.py   renders/lineart/*.png -> renders/lineart/final/<name>.png (navy) + <name>_cream.png"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'renders' / 'lineart'
OUT = SRC / 'final'
NAVY, CREAM = (0x1B, 0x2A, 0x41), (0xF7, 0xF1, 0xE3)
PAD = 0.02

OUT.mkdir(exist_ok=True)
for f in sorted(SRC.glob('*.png')):
    im = Image.open(f).convert('RGBA')
    a = im.getchannel('A')
    box = a.point(lambda v: 255 if v > 10 else 0).getbbox()
    pad = round(max(box[2] - box[0], box[3] - box[1]) * PAD)
    a = a.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    for name, col in ((f.stem, NAVY), (f.stem + '_cream', CREAM)):
        out = Image.new('RGBA', a.size, col + (0,))
        out.putalpha(a)
        out.save(OUT / (name + '.png'), optimize=True)
    print(f.name, a.size)
