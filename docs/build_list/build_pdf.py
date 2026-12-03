"""Build the RoboCore shopping list as an A4 PDF for the tester (RoboCore_Shopping_List.pdf).

    python3 build_pdf.py

Photos: Fred's product pictures in photos/ (squared on white). Where a photo is missing or shows the wrong part,
a RoboCore render (renders/raw) or a drawing from art.py is used. The page is HTML printed by headless Chrome.
"""
import html
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageChops

from art import ART

HERE = Path(__file__).resolve().parent
OUT = HERE / 'pdf_build'
V3 = Path('/Users/fred/RoboCoreProjects/RoboCore_V3_Renders/renders/full')
FONTS = Path('/Users/fred/RoboCoreProjects/RoboCore_Social/brand_kit/src/assets')
LOGO = Path('/Users/fred/RoboCoreProjects/RoboCore_Event_Branding/assets/robocore_logo.svg')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
PDF = HERE / 'RoboCore_Shopping_List.pdf'


def squared(src, dst, size=640, pad=0.07, w=None, h=None):
    """Composite on white, trim, centre on a white canvas (square unless w/h given)."""
    im = Image.open(src)
    im = im.convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 8 else 0).getbbox()
    if box:
        im = im.crop(box)
    W, H = (w or size), (h or size)
    s = min(W * (1 - 2 * pad) / im.width, H * (1 - 2 * pad) / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    c = Image.new('RGB', (W, H), (255, 255, 255)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    c.save(dst, 'JPEG', quality=88, optimize=True)


# (key, name, buy, unit, search, for, note, picture)  picture: photo name | 'render:<file>' | 'art:<name>'
SECTIONS = [
    ('Motors and sensors', '', [
        ('motor', 'Gearmotor with encoder', '2', 'motors', 'DG01D-E motor with encoder', 'Driving the two wheels.',
         'Red (plastic gears, SparkFun ROB-24053) or blue (metal gears, ROB-16413): same size and mounting. No screws come with them.', 'motor'),
        ('servo', 'Micro servo MG90S', '2', 'servos', 'MG90S metal gear micro servo', 'Lifting the arm and closing the gripper.',
         'Comes with horns and the small screws you need.', 'servo'),
        ('sonar', 'Ultrasonic distance sensor', '1', 'sensor', 'HC-SR04P ultrasonic sensor 3.3V', 'Seeing obstacles in front of the robot.',
         'It must run on 3.3 V: look for the HC-SR04P or RCWL-1601. Sensors that look like this but need 5 V will not work.', 'sonar'),
        ('line', 'Line tracker module', '1', 'module', '3 channel line tracker sensor module TCRT5000', 'Following a line on the floor.',
         'Three sensors in a row and 5 pins: VCC, L, C, R, GND.', 'line'),
    ]),
    ('Battery', 'No charger or battery protection board needed: the controller charges the cells from USB-C and protects them.', [
        ('cells', '18650 Li-ion cells', '3', 'cells', 'Samsung 18650 2600mAh', 'Powering the robot.',
         'Branded cells only (Samsung 26F or 26J). A genuine cell weighs about 46–47 g; much lighter ones are fakes.', 'cells'),
        ('contacts', '18650 battery contacts', '3 + 3', 'spring and flat', '18650 battery spring contact plate',
         'Holding the three cells in the printed battery cradle.', 'One spring contact and one flat contact for each cell.', 'contacts'),
    ]),
    ('Screws, nuts and bearings', 'Small screws come in packs; a pack of 10 or 20 of each is plenty for one robot.', [
        ('bearing', 'Ball bearings 683ZZ', '10', 'bearings', '683ZZ bearing 3x7x3', 'The lift and gripper pivots.',
         '3 mm hole, 7 mm across, 3 mm thick.', 'bearing'),
        ('m3', 'M3 button-head screws', '17 × 10 mm', '7 × 14 mm · 4 × 25 mm', 'M3 button head hex screw ISO 7380',
         'Holding the frame, lift and motors together.', 'Button heads, not truss heads: a truss head rubs on the bearings. A 2 mm hex key fits them.', 'm3'),
        ('nyloc', 'M3 nylon lock nuts', '7', 'nuts', 'M3 nylon insert lock nut', 'The lift pivots.', '', 'nyloc'),
        ('insert', 'M3 heat-set inserts', '4', 'inserts', 'M3 x 5 x 4 mm brass heat set insert', 'The motor mounts in the frame.',
         'Pressed into the printed frame with a soldering iron.', 'insert'),
        ('m2', 'M2 pan-head screws, 6 mm', '4', 'screws', 'M2 x 6 pan head phillips screw', 'Holding the controller board.', '', 'm2'),
        ('selftap', 'Small self-tapping screws', '2', 'screws', 'M2 x 6 self tapping pan head screw', 'Fixing the servo horn to the gripper jaw.',
         'About 2 × 6 mm, no longer than 7 mm.', 'selftap'),
        ('m5', 'M5 button-head screws, 25 mm', '4', 'screws', 'M5 x 25 button head hex screw', 'The axles of the four corner wheels.',
         'A 3 mm hex key fits them.', 'm5'),
        ('m5nut', 'M5 nuts', '4', 'nuts', 'M5 hex nut', 'The corner-wheel axles.', '', 'm5nut'),
    ]),
    ('Wheels', 'The two big drive wheels and their tyres are printed: see Parts you print.', [
        ('vwheel', 'V-slot wheels', '4', 'wheels', 'POM V-slot wheel 24mm 625ZZ', 'The four small corner wheels.',
         '24 mm across, 5 mm hole, bearings already inside.', 'vwheel'),
    ]),
    ('Cables and wires', '', [
        ('motorcable', 'Motor cables, 200 mm', '2', 'cables', 'JST PH 2.0 6 pin cable double ended 200mm', 'Connecting the motors to the controller.',
         'Same pin order at both ends (pin 1 to pin 1). Check pin 1 on your motor first: see Before you buy.', 'motorcable'),
        ('xt30', 'XT30 battery lead', '1', 'lead', 'XT30 female connector with silicone wire', 'Connecting the battery to the controller.',
         'The female plug, with red and black wires about 10 cm long.', 'xt30'),
        ('wire', 'Silicone wire, red and black', '1 m', 'of each', '20AWG silicone wire red black', 'Joining the three cells together.', '', 'wire'),
        ('jumpers', 'Jumper wires', '1', 'strip of 40', 'dupont jumper wire female to female 15cm',
         'The ultrasonic sensor (4 wires) and the line tracker (5 wires).',
         'Female plugs at both ends. The line tracker wires cross over: the controller reads 3V3, GND, L, C, R and the module reads VCC, L, C, R, GND.', 'jumpers'),
        ('servoext', 'Servo extension lead, 150 mm', '1', 'lead', 'servo extension cable 15cm', 'The gripper servo, if its own lead is too short.',
         'Try the servo’s own lead first: you may not need this.', 'art:servo_extension'),
        ('usbc', 'USB-C data cable', '1', 'cable', 'USB C data cable', 'Programming the robot and charging its cells.',
         'Must carry data, not only charge. Skip it if you already have one.', 'art:usb_c_cable'),
        ('shrink', 'Heat-shrink tubing', '1', 'small kit', 'heat shrink tubing assortment', 'Covering the soldered battery joints.', '', 'shrink'),
        ('ties', 'Small cable ties', '1', 'pack', 'cable ties 2.5mm', 'Tidying the cables.', '', 'art:cable_ties'),
    ]),
    ('Filament', 'For the printed parts. Amounts include about 15 % for failed prints.', [
        ('petg_navy', 'PETG filament, navy', '1', 'spool (1 kg)', 'PETG filament 1.75mm navy blue 1kg', 'The frame, lift, gripper and battery cradle.',
         'One robot uses about 240 g.', 'petg_navy'),
        ('petg_yellow', 'PETG filament, yellow', '1', 'spool', 'PETG filament 1.75mm yellow', 'The two drive wheels.',
         'One robot uses about 20 g. Any colour works; yellow gives the RoboCore look.', 'petg_yellow'),
        ('tpu', 'TPU 95A filament, black', '1', 'small spool', 'TPU 95A filament 1.75mm black', 'The two tyres.', 'One robot uses about 14 g.', 'tpu'),
    ]),
]

PRINTED = [  # part, pieces, material, grams per robot
    ('Frame', '1', 'PETG navy', 150), ('Upper bridge and carry handle', '1', 'PETG navy', 13), ('Rear deck', '1', 'PETG navy', 10),
    ('Battery cradle', '1', 'PETG navy', 32), ('Lift arms, links, gripper head and jaws', '1 set', 'PETG navy', 29),
    ('Line-tracker mount (still being designed)', '1', 'PETG navy', 4), ('Drive wheels', '2', 'PETG yellow', 19), ('Tyres', '2', 'TPU black', 14),
]

ICON = {
    'printer': '<rect x="7" y="6" width="34" height="36" rx="3"/><path d="M7 14h34M17 14v8h14v-8M14 34h20"/><path d="M24 22v6"/>',
    'iron': '<path d="M6 42l10-10"/><rect x="14" y="20" width="10" height="16" rx="3" transform="rotate(45 19 28)"/><path d="M26 22l14-14"/><path d="M38 6l4 4"/>',
    'solder': '<circle cx="24" cy="24" r="15"/><circle cx="24" cy="24" r="5"/><path d="M39 24c4 0 5 4 3 8"/>',
    'hex': '<path d="M12 8v26a6 6 0 0 0 6 6h20"/><path d="M8 8h8"/>',
    'screwdriver': '<path d="M30 6l12 12-8 8-12-12z"/><path d="M22 22L8 36l4 4 14-14"/>',
    'meter': '<rect x="10" y="4" width="28" height="40" rx="4"/><rect x="15" y="9" width="18" height="10" rx="1"/><circle cx="24" cy="31" r="6"/>',
    'stripper': '<path d="M8 40l14-14M40 40L26 26"/><path d="M18 22c-4-6-2-14 6-16 8 2 10 10 6 16"/><path d="M21 16h6"/>',
    'heatgun': '<path d="M6 12h26l8 6-8 6H6z"/><path d="M14 24v16h8V24"/><path d="M42 14v8"/>',
}
TOOLS = [
    ('printer', '3D printer', 'Prints PETG and TPU; bed at least 180 × 180 mm (the frame is about 145 × 177 mm).'),
    ('iron', 'Soldering iron', 'With a tip for M3 heat-set inserts.'),
    ('solder', 'Solder and flux', 'For the battery wiring.'),
    ('hex', 'Hex keys', '2 mm for the M3 screws, 3 mm for the M5 screws.'),
    ('screwdriver', 'Small Phillips screwdriver', 'PH0 and PH1, for the M2 and servo screws.'),
    ('meter', 'Multimeter', 'To check motor pin 1 and the battery wiring.'),
    ('stripper', 'Wire stripper and flush cutters', 'For the wires, and for cleaning up printed parts.'),
    ('heatgun', 'Heat gun or lighter', 'For the heat-shrink tubing.'),
]

CHECKS = [
    ('Check pin 1 on your motor before buying the motor cables',
     'Plug any 6-pin PH cable into a motor and measure across the wires. The motor coil (a few ohms) must be on the two wires '
     'that go to the square pin on the controller. If it is on the other end, buy reversed cables instead.'),
    ('Get the 3.3 V ultrasonic sensor', 'The 4-pin HC-SR04P (or RCWL-1601) works at 3.3 V. The common 5 V HC-SR04 does not.'),
    ('Use button-head M3 screws', 'Truss-head screws look similar, but their wider heads rub on the bearings.'),
    ('Buy genuine 18650 cells', 'Fakes are common. A genuine Samsung cell weighs 46–47 g; much lighter cells are not real.'),
]


def e(s):
    return html.escape(s, quote=True)


def picture(key, src):
    """Return the image path (relative to OUT) for a card."""
    dst = OUT / 'img' / (key + ('.svg' if src.startswith('art:') else '.jpg'))
    if src.startswith('art:'):
        dst.write_text(ART[src[4:]]())
    elif src.startswith('render:'):
        squared(HERE / 'renders' / 'raw' / src[7:], dst)
    else:
        shutil.copy(HERE / 'photos' / (src + '.jpg'), dst)
    return 'img/' + dst.name


def card(item):
    key, name, buy, unit, search, for_, note, src = item
    return ('<article class="card"><div class="pic"><img src="%s" alt=""></div><div class="txt">'
            '<div class="row1"><h3>%s</h3><span class="box" aria-hidden="true"></span></div>'
            '<p class="buy"><span class="lbl">Buy</span> <span class="qty">%s</span> <span class="unit">%s</span></p>'
            '<p class="search"><span class="lbl">Search for</span><br><b>%s</b></p>'
            '<p class="for">%s</p>%s</div></article>'
            % (picture(key, src), e(name), e(buy), e(unit), e(search), e(for_), ('<p class="note">%s</p>' % e(note)) if note else ''))


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / 'img').mkdir(parents=True)
    (OUT / 'fonts').mkdir()
    for f in FONTS.glob('Barlow*.woff2'):
        shutil.copy(f, OUT / 'fonts' / f.name)
    squared(V3 / 'robot_iso_fl.png', OUT / 'img' / 'robot.jpg', w=1200, h=760, pad=0.03)
    squared(V3 / 'kit-printed_iso_fl.png', OUT / 'img' / 'printed.jpg', w=1000, h=620, pad=0.03)
    import re
    logo = re.sub(r'\s(width|height)="[^"]*"', '', LOGO.read_text(), count=2).replace('"black"', '"currentColor"')
    total = sum(len(s[2]) for s in SECTIONS)
    secs = ''.join('<section class="group%s"><h2>%s <span>%d %s</span></h2>%s<div class="cards">%s</div></section>'
                   % (' first' if n == 0 else '', e(t), len(items), 'item' if len(items) == 1 else 'items', ('<p class="gintro">%s</p>' % e(intro)) if intro else '',
                      ''.join(card(i) for i in items)) for n, (t, intro, items) in enumerate(SECTIONS))
    rows = ''.join('<tr><td>%s</td><td class="n">%s</td><td>%s</td><td class="n">%d g</td></tr>' % (e(p), e(n), e(m), g) for p, n, m, g in PRINTED)
    navy = sum(g for _, _, m, g in PRINTED if m == 'PETG navy'); yel = sum(g for _, _, m, g in PRINTED if m == 'PETG yellow')
    tpu = sum(g for _, _, m, g in PRINTED if m.startswith('TPU'))
    rows += '<tr class="tot"><td>Total</td><td></td><td></td><td class="n">%d g PETG navy<br>%d g PETG yellow<br>%d g TPU</td></tr>' % (navy, yel, tpu)
    tools = ''.join('<li><svg viewBox="0 0 48 48">%s</svg><div><h3>%s</h3><p>%s</p></div></li>' % (ICON[k], e(n), e(d)) for k, n, d in TOOLS)
    checks = ''.join('<li><h3>%s</h3><p>%s</p></li>' % (e(t), e(d)) for t, d in CHECKS)
    page = TEMPLATE
    for k, v in {'{{LOGO}}': logo, '{{SECTIONS}}': secs, '{{ROWS}}': rows, '{{TOOLS}}': tools, '{{CHECKS}}': checks,
                 '{{TOTAL}}': str(total), '{{NPRINT}}': str(len(PRINTED)), '{{NTOOLS}}': str(len(TOOLS))}.items():
        page = page.replace(k, v)
    src = OUT / 'shopping_list_print.html'
    src.write_text(page)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=8000',
                    '--print-to-pdf=' + str(PDF), src.as_uri()], check=True, capture_output=True)
    print(PDF, PDF.stat().st_size // 1024, 'KB,', total, 'items')


TEMPLATE = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>RoboCore Shopping List</title><style>
@font-face{font-family:Barlow;font-weight:400;src:url(fonts/Barlow-400.woff2) format("woff2")}
@font-face{font-family:Barlow;font-weight:500;src:url(fonts/Barlow-500.woff2) format("woff2")}
@font-face{font-family:Barlow;font-weight:600;src:url(fonts/Barlow-600.woff2) format("woff2")}
@font-face{font-family:Barlow;font-weight:700;src:url(fonts/Barlow-700.woff2) format("woff2")}
@font-face{font-family:"Barlow Condensed";font-weight:600;src:url(fonts/BarlowCondensed-600.woff2) format("woff2")}
@font-face{font-family:"Barlow Condensed";font-weight:700;src:url(fonts/BarlowCondensed-700.woff2) format("woff2")}
@page{size:A4;margin:13mm 13mm 15mm;
  @bottom-left{content:"RoboCore shopping list";font:600 7.5pt "Barlow Condensed","Arial Narrow",Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#5B6474}
  @bottom-right{content:"Page " counter(page) " of " counter(pages);font:500 7.5pt Barlow,Arial,sans-serif;color:#5B6474}}
@page:first{margin-top:0;margin-left:0;margin-right:0}
:root{--navy:#1B2A41;--yellow:#F2B01E;--cream:#F7F1E3;--ink:#1B2A41;--muted:#5B6474;--line:#E2D7BE}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:400 9pt/1.35 Barlow,Arial,sans-serif;color:var(--ink)}
h1,h2,h3{font-family:"Barlow Condensed","Arial Narrow",sans-serif;font-weight:700;margin:0;line-height:1.05}
p{margin:0}
/* Cover */
.cover{background:var(--navy);color:var(--cream);padding:12mm 13mm 8mm}
.brand{display:flex;align-items:center;gap:10px}
.brand svg{height:22px;width:auto;color:var(--cream)}
.brand span{font:600 9pt "Barlow Condensed";letter-spacing:.14em;text-transform:uppercase;color:var(--yellow);border-left:1px solid #2E4467;padding-left:10px}
.cover h1{font-size:32pt;text-transform:uppercase;letter-spacing:.01em;margin:7mm 0 3mm;max-width:16ch}
.lede{color:#C9D0DB;font-size:10.5pt;max-width:120mm}
.lede b{color:#fff;font-weight:600}
.stats{display:flex;gap:6px;margin-top:5mm}
.stats div{border:1px solid #2E4467;border-radius:5px;padding:4px 10px;color:#C9D0DB;font-size:9pt}
.stats b{font:700 15pt "Barlow Condensed";color:var(--yellow);margin-right:3px}
.hero{background:#fff;border-radius:8px;margin-top:6mm;padding:3mm}
.hero img{display:block;width:100%;height:74mm;object-fit:contain}
.hero p{font:600 7.5pt "Barlow Condensed";letter-spacing:.1em;text-transform:uppercase;color:var(--muted);text-align:center;margin-top:1mm}
.checks{margin:7mm 13mm 0;background:#FBE8B4;border:1px solid #EBCB78;border-radius:8px;padding:5mm 6mm}
.checks h2{font-size:15pt;text-transform:uppercase;margin-bottom:3mm}
.checks ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:3mm 7mm}
.checks li{padding-left:7mm;position:relative}
.checks li::before{content:"!";position:absolute;left:0;top:0;width:4.6mm;height:4.6mm;border-radius:50%;background:var(--navy);color:var(--yellow);font:700 8pt/4.6mm Barlow;text-align:center}
.checks h3{font:600 9.5pt Barlow;margin-bottom:1mm}
.checks p{color:#4A5363;font-size:8.6pt}
.howto{margin:4mm 13mm 0;color:var(--muted);font-size:8.8pt}
.howto .box{vertical-align:-2px;margin-right:4px}
/* Groups */
.group{break-before:auto;margin-top:6mm}
.group.first{break-before:page;margin-top:0}
.group h2{font-size:17pt;text-transform:uppercase;border-bottom:1.5pt solid var(--ink);padding-bottom:1.5mm;margin-bottom:2.5mm;break-after:avoid}
.group h2 span{font:600 10pt "Barlow Condensed";color:var(--muted);letter-spacing:.04em;text-transform:none;margin-left:6px}
.gintro{color:var(--muted);margin-bottom:3mm;break-after:avoid}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:3.5mm}
.card{border:1px solid var(--line);border-radius:6px;overflow:hidden;break-inside:avoid;background:#fff}
.pic{height:30mm;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:center;background:#fff}
.pic img{max-width:100%;max-height:100%;object-fit:contain}
.txt{padding:2.2mm 2.8mm 2.6mm;display:grid;gap:1.2mm}
.row1{display:flex;justify-content:space-between;gap:2mm;align-items:flex-start}
.row1 h3{font-size:11.5pt}
.box{display:inline-block;width:4.2mm;height:4.2mm;border:1.2pt solid var(--ink);border-radius:1mm;flex:none}
.lbl{font:600 7pt "Barlow Condensed";letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.qty{font:700 14pt/1 "Barlow Condensed";color:var(--navy)}
.unit{font-weight:600}
.search{background:#F7F1E3;border-radius:4px;padding:1.2mm 2mm;line-height:1.22}
.search b{font-weight:600;font-size:8.5pt}
.for{font-size:8.5pt}
.note{font-size:7.9pt;line-height:1.28;color:var(--muted)}
/* Printed parts and tools */
.end{break-before:page}
.end h2{font-size:17pt;text-transform:uppercase;border-bottom:1.5pt solid var(--ink);padding-bottom:1.5mm;margin-bottom:3mm}
.end h2 span{font:600 10pt "Barlow Condensed";color:var(--muted);text-transform:none;margin-left:6px}
.printed img{display:block;width:100%;height:68mm;object-fit:contain;border:1px solid var(--line);border-radius:6px;margin-bottom:3mm}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:1.6mm 2mm;border-bottom:1px solid var(--line);vertical-align:top}
th{font:600 7.5pt "Barlow Condensed","Arial Narrow",Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
td.n,th.n{text-align:right;white-space:nowrap}
tr.tot td{font-weight:600;border-bottom:0}
.pnote{color:var(--muted);margin-top:2.5mm}
.tools{margin-top:6mm}
.tools ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:3mm 6mm}
.tools li{display:flex;gap:3mm;align-items:flex-start;break-inside:avoid}
.tools svg{width:9mm;height:9mm;flex:none;fill:none;stroke:var(--navy);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.tools h3{font:600 9.5pt Barlow}
.tools p{color:var(--muted);font-size:8.6pt}
.foot{margin-top:7mm;color:var(--muted);font-size:8pt;border-top:1px solid var(--line);padding-top:2.5mm}
</style></head><body>
<header class="cover">
  <div class="brand">{{LOGO}}<span>Shopping list</span></div>
  <h1>What to buy to build your RoboCore</h1>
  <p class="lede">The <b>RoboCore controller board is supplied</b>. Everything else the robot needs is in this list: a picture of each part, how many to buy, and the words to search for in a shop or online.</p>
  <div class="stats"><div><b>{{TOTAL}}</b> things to buy</div><div><b>{{NPRINT}}</b> parts to print</div><div><b>{{NTOOLS}}</b> tools</div></div>
  <div class="hero"><img src="img/robot.jpg" alt="The finished RoboCore robot"><p>What you're building</p></div>
</header>
<section class="checks"><h2>Before you buy</h2><ul>{{CHECKS}}</ul></section>
<p class="howto"><span class="box"></span>Tick the box on each part as you get it.</p>
{{SECTIONS}}
<section class="end">
  <div class="printed">
    <h2>Parts you print <span>{{NPRINT}} parts, from the RoboCore print files</span></h2>
    <img src="img/printed.jpg" alt="All the printed parts of one robot">
    <table><thead><tr><th>Part</th><th class="n">Pieces</th><th>Filament</th><th class="n">Uses about</th></tr></thead><tbody>{{ROWS}}</tbody></table>
    <p class="pnote">Print in PETG, not PLA: the snap fits and bearing pockets need PETG's toughness. Amounts come from the 3D model, with about 15 % added for failed prints.</p>
  </div>
  <div class="tools"><h2>Tools you need <span>{{NTOOLS}} tools</span></h2><ul>{{TOOLS}}</ul></div>
  <p class="foot">Pictures show typical parts; colours and small details may differ from what you buy. The servo extension, USB-C cable and cable ties are drawings.</p>
</section>
</body></html>'''

if __name__ == '__main__':
    build()
