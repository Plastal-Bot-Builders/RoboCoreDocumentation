"""Icon comparison sheet: the same 13 RoboCore icons in six icon libraries, drawn as brand chips.

    python3 -I make_sheet.py     -> sheet.html (render it with headless Chrome)

Sources (downloaded into src/): Lucide (current, from the IDE design builder), Google Material Symbols Rounded Fill,
Phosphor Duotone and Fill, Flaticon UIcons Solid Rounded (font), Microsoft Fluent Emoji 3D (PNG).
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src'
Y, NAVY, CREAM = '#F2B01E', '#1B2A41', '#F6EFE0'
KEYS = ['robot', 'blocks', 'zap', 'cpu', 'radio', 'light', 'wifi-off', 'sparkles', 'play', 'globe', 'gauge', 'usb', 'graduation']
LABELS = ['Robot', 'Blocks', 'Power', 'Chip', 'Sensor', 'Light', 'Offline', 'Cog / AI', 'Run', 'World', 'Speed', 'USB', 'Learn']
LUCIDE = dict(re.findall(r"'([a-z0-9-]+)':\s*'([^']*)'", (Path.home() / 'RoboCoreProjects/RoboCore_IDE_Design/figma-plugin/src/03_icons.js').read_text()))
LUCIDE_NAMES = ['bot', 'blocks', 'zap', 'cpu', 'radio', 'lightbulb', 'wifi-off', 'sparkles', 'play', 'globe', 'gauge', 'usb', 'graduation']
UICONS = ['robot', 'puzzle-alt', 'bolt', 'microchip', 'signal-stream', 'bulb', 'wifi-slash', 'sparkles', 'play-circle', 'globe', 'dashboard', 'usb-pendrive', 'graduation-cap']


def inline(path, color):
    svg = path.read_text()
    svg = re.sub(r'<\?xml[^>]*>|<!--.*?-->', '', svg, flags=re.S)
    svg = re.sub(r'\s(width|height)="[^"]*"', '', svg, count=2)
    svg = re.sub(r'fill="(#000000|#000|black|currentColor)"', f'fill="{color}"', svg)
    svg = re.sub(r'stroke="(#000000|#000|black|currentColor)"', f'stroke="{color}"', svg)
    if 'fill=' not in svg.split('>', 1)[0]:
        svg = svg.replace('<svg', f'<svg fill="{color}"', 1)
    return svg


def lucide(name, color):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{LUCIDE[name]}</svg>')


ROWS = [
    ('Lucide (now)', 'Thin outline. Clean but plain. ISC licence.', lambda i: lucide(LUCIDE_NAMES[i], Y)),
    ('Material Symbols Rounded, filled', 'Google Fonts. Soft, solid, friendly; 3,000+ icons. Apache 2.0, no credit needed.',
     lambda i: inline(SRC / f'material-{KEYS[i]}.svg', Y)),
    ('Phosphor Duotone', 'Two tones: a solid shape with a lighter fill. Lots of character. MIT licence.',
     lambda i: inline(SRC / f'phosphor-{KEYS[i]}.svg', Y)),
    ('Phosphor Fill', 'Bold solid shapes, rounded corners. MIT licence.', lambda i: inline(SRC / f'phfill-{KEYS[i]}.svg', Y)),
    ('Flaticon UIcons, solid rounded', 'Flaticon\'s own set. Chunky and playful. Free with credit ("Uicons by Flaticon"), or Premium.',
     lambda i: f'<span class="fi fi-sr-{UICONS[i]}"></span>'),
    ('Microsoft Fluent Emoji 3D', 'Full-colour 3D objects. Most character, but not one-ink. MIT licence.',
     lambda i: f'<img src="src/fluent-{KEYS[i]}.png" alt="">'),
]

css = f'''
@font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("../../videos/robocore-ide-launch/assets/fonts/BarlowCondensed-700.woff2"); }}
@font-face {{ font-family: "Barlow"; font-weight: 500; src: url("../../videos/robocore-ide-launch/assets/fonts/Barlow-500.woff2"); }}
@font-face {{ font-family: "Barlow"; font-weight: 700; src: url("../../videos/robocore-ide-launch/assets/fonts/Barlow-700.woff2"); }}
@font-face {{ font-family: uicons-solid-rounded; src: url("src/uicons-solid-rounded.woff2") format("woff2"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ width: 1840px; background: {CREAM}; color: {NAVY}; font-family: Barlow; padding: 48px 56px 56px; }}
h1 {{ font: 700 64px/1 "Barlow Condensed"; text-transform: uppercase; }}
.sub {{ font: 500 22px/1.4 Barlow; margin: 10px 0 30px; opacity: .8; }}
.row {{ display: grid; grid-template-columns: 300px repeat(13, 1fr); align-items: center; gap: 10px; padding: 18px 0; border-top: 2px solid rgba(27,42,65,.12); }}
.name {{ font: 700 30px/1 "Barlow Condensed"; text-transform: uppercase; }}
.note {{ font: 500 15px/1.35 Barlow; opacity: .78; margin-top: 6px; }}
.chip {{ width: 92px; height: 92px; border-radius: 50%; background: {NAVY}; display: flex; align-items: center; justify-content: center; margin: 0 auto; }}
.chip svg {{ width: 52px; height: 52px; }}
.chip.color {{ background: #FFFFFF; outline: 3px solid {NAVY}; }}
.chip img {{ width: 64px; height: 64px; }}
.fi:before {{ font-family: uicons-solid-rounded; font-style: normal; color: {Y}; font-size: 48px; line-height: 1; display: block; }}
.labels {{ display: grid; grid-template-columns: 300px repeat(13, 1fr); gap: 10px; font: 700 18px/1 "Barlow Condensed"; text-transform: uppercase; text-align: center; padding-bottom: 6px; }}
'''
uicons_css = (SRC / 'uicons-sr.css').read_text()
rules = ''.join(m.group(0) for n in UICONS for m in [re.search(rf'\.fi-sr-{re.escape(n)}:before\{{[^}}]*\}}', uicons_css)] if m)
body = ['<h1>RoboCore icons: library options</h1>',
        '<p class="sub">The same 13 icons in six popular libraries, in the RoboCore chip (navy, yellow ink). Fluent 3D keeps its own colours.</p>',
        '<div class="labels"><span></span>' + ''.join(f'<span>{l}</span>' for l in LABELS) + '</div>']
for name, note, fn in ROWS:
    cls = 'chip color' if 'Fluent' in name else 'chip'
    body.append(f'<div class="row"><div><div class="name">{name}</div><div class="note">{note}</div></div>'
                + ''.join(f'<div class="{cls}">{fn(i)}</div>' for i in range(13)) + '</div>')
(HERE / 'sheet.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><title>RoboCore icon options</title><style>{css}{rules}</style></head><body>{"".join(body)}</body></html>')
print('sheet.html written')
