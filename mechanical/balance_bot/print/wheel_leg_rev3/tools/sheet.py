"""Plate thumbnails (rendered by Bambu Studio into each sliced file) -> ../preview/*_bambu.png and the overview
../preview/all_plates.png. Run: uv run --no-project --python 3.12 --with pillow python sheet.py"""
import json, os, zipfile
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
man = json.load(open(os.path.join(ROOT, 'manifest.json')))
tiles = []
for p in man['plates']:
    png = os.path.join(ROOT, 'preview', os.path.basename(p['file']).replace('.3mf', '_bambu.png'))
    with zipfile.ZipFile(os.path.join(ROOT, p['sliced'])) as z:
        open(png, 'wb').write(z.read('Metadata/plate_1.png'))
    im = Image.open(png).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    tiles.append((p, bg.convert('RGB')))
W, H = 512, 512
sheet = Image.new('RGB', (W * 3, (H + 70) * 2), 'white')
d = ImageDraw.Draw(sheet)
f1 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
f2 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 18)
for i, (p, im) in enumerate(tiles):
    x, y = (i % 3) * W, (i // 3) * (H + 70)
    sheet.paste(im.resize((W, H)), (x, y + 60))
    d.text((x + 14, y + 8), 'Plate %s  %s' % (p['plate'], p['name'].replace('_', ' ')), fill=(20, 20, 20), font=f1)
    d.text((x + 14, y + 36), '%d min  |  %.0f g %s%s' % (p['print_time_min'], p['filament_g'], 'TPU' if 'TPU' in p['filament'] else 'PETG',
           '  |  supports from the plate' if p['settings'].get('enable_support') == '1' else ''), fill=(70, 70, 70), font=f2)
x, y = 2 * W, H + 70
tot = sum(p['print_time_min'] for p in man['plates'])
pg = sum(p['filament_g'] for p in man['plates'] if 'PETG' in p['filament'])
tg = sum(p['filament_g'] for p in man['plates'] if 'TPU' in p['filament'])
for k, line in enumerate(['Wheel-leg bot rev 3', 'Bambu Lab A1 mini, 0.4 nozzle', 'Textured PEI plate, 0.20 mm layers', '',
                          'Total %d h %02d min' % (tot // 60, tot % 60), 'PETG %.0f g, TPU %.0f g' % (pg, tg), '',
                          'Print plate 0 first:', 'it tunes the bearing, insert', 'and wheel-hub fits.']):
    d.text((x + 30, y + 40 + 34 * k), line, fill=(20, 20, 20), font=f1 if k in (0, 4) else f2)
sheet.save(os.path.join(ROOT, 'preview', 'all_plates.png'))
print('total %d min, PETG %.1f g, TPU %.1f g' % (tot, pg, tg))
