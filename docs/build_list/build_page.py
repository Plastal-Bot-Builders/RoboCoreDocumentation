"""Build the RoboCore shopping-list page (shopping_list.html) for a tester who builds the robot.

    python3 build_page.py

Pictures: Blender studio renders of single parts (renders/raw, made with RoboCore_V3_Renders/tools/render_v3.py
and ONLY filters), the V3 kit renders, and the flat drawings in art.py. Everything is inlined, so the page is
one file.
"""
import base64
import html
import io
from pathlib import Path

from PIL import Image, ImageChops

from art import ART

HERE = Path(__file__).resolve().parent
RAW = HERE / 'renders' / 'raw'
V3 = Path('/Users/fred/RoboCoreProjects/RoboCore_V3_Renders/renders/full')
LOGO = Path('/Users/fred/RoboCoreProjects/RoboCore_Event_Branding/assets/robocore_logo.svg')


def raster(path, w=480, h=360, pad=0.08):
    im = Image.open(path)
    if im.mode != 'RGBA':
        im = im.convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    im = bg.convert('RGB')
    diff = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255)))
    box = diff.convert('L').point(lambda v: 255 if v > 6 else 0).getbbox()
    if box:
        im = im.crop(box)
    iw, ih = im.size
    s = min(w * (1 - 2 * pad) / iw, h * (1 - 2 * pad) / ih)
    im = im.resize((max(1, int(iw * s)), max(1, int(ih * s))), Image.LANCZOS)
    canvas = Image.new('RGB', (w, h), (255, 255, 255))
    canvas.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    buf = io.BytesIO()
    canvas.save(buf, 'JPEG', quality=84, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def drawing(name):
    return 'data:image/svg+xml;base64,' + base64.b64encode(ART[name]().encode()).decode()


def pic(key):
    if key.startswith('art:'):
        return drawing(key[4:])
    if key.startswith('v3:'):
        return raster(V3 / key[3:])
    return raster(RAW / key)


# section id, title, intro, items: (key, name, qty, qty_note, search, for_, note, picture, alt)
SECTIONS = [
    ('motors', 'Motors and sensors', '', [
        ('motor', 'Gearmotor with encoder', '2', 'motors', 'DG01D-E motor with encoder',
         'Driving the two wheels.',
         'SparkFun ROB-16413 (blue, metal gears) or ROB-24053 (red, plastic gears): same size and mounting. No screws come with them.',
         'part-motor_iso_fl.png', 'Yellow gearmotor with a red gearbox and an encoder board on its end'),
        ('servo', 'Micro servo MG90S', '2', 'servos', 'MG90S metal gear micro servo',
         'Lifting the arm and closing the gripper.', 'Comes with horns and the small screws you need.',
         'part-servo_iso_fl.png', 'Small black servo motor with a white horn'),
        ('sonar', 'Ultrasonic distance sensor', '1', 'sensor', 'HC-SR04P ultrasonic sensor 3.3V',
         'Seeing obstacles in front of the robot.',
         'Get the 3.3 V “P” version (or an RCWL-1601). The plain 5 V HC-SR04 will not work.',
         'part-sonar_iso_fl.png', 'Ultrasonic sensor board with two round transducers'),
        ('line', 'Line sensor module', '1', 'module', 'TCRT5000 3 channel line tracking sensor module',
         'Following a line on the floor.', 'Three sensors in a row, analog outputs, 5 pins: VCC, L, C, R, GND.',
         'art:line_sensor', 'Blue circuit board with three TCRT5000 sensors and a 5-pin header'),
    ]),
    ('battery', 'Battery', 'No charger or battery protection board needed: the controller charges the cells from USB-C and protects them.', [
        ('cells', '18650 Li-ion cells', '3', 'cells', 'Samsung 18650 26F 2600mAh',
         'Powering the robot.', 'Buy branded cells from a shop you trust. A genuine Samsung 26F weighs 46–47 g.',
         'v3:kit-battery_iso_fl.png', 'Three blue 18650 cells'),
        ('holder', '3-cell battery holder', '1', 'holder', '3 slot 18650 battery holder PCB pins',
         'Holding the three cells in the printed cradle.', 'Cells side by side, wired together in parallel.',
         'art:battery_holder', 'Black holder with three slots for 18650 cells'),
    ]),
    ('hardware', 'Screws, nuts and bearings', 'Buy the small screws in packs: a pack of 10 or 20 is plenty for one robot.', [
        ('bearing', 'Ball bearings 683ZZ', '10', 'bearings', '683ZZ bearing 3x7x3',
         'The lift and gripper pivots.', '3 mm hole, 7 mm across, 3 mm thick.', 'part-bearing_iso_fl.png', 'Small steel ball bearing'),
        ('m3', 'M3 button-head screws', '17 × 10 mm · 7 × 14 mm · 4 × 25 mm', '', 'M3 button head hex screw ISO 7380',
         'Holding the frame, lift and motors together.',
         'Button heads, not truss heads (a truss head rubs on the bearings). A 2 mm hex key fits them.',
         'part-m3screw_iso_fl.png', 'Steel M3 screw with a rounded button head'),
        ('nyloc', 'M3 nylon lock nuts', '7', 'nuts', 'M3 nylon insert lock nut', 'The lift pivots.', '',
         'part-nyloc_iso_fl.png', 'Steel lock nut with a nylon ring'),
        ('insert', 'M3 heat-set inserts', '4', 'inserts', 'M3 x 5 x 4 mm brass heat set insert',
         'The motor mounts in the frame.', 'Pressed into the printed frame with a soldering iron.',
         'part-insert_iso_fl.png', 'Small knurled brass insert'),
        ('m2', 'M2 pan-head screws, 6 mm', '6', 'screws', 'M2 x 6 pan head phillips screw',
         'The controller board (4) and the gripper horn (2).', '', 'part-m2screw_iso_fl.png', 'Small pan-head screw'),
        ('m5', 'M5 button-head screws, 25 mm', '4', 'screws', 'M5 x 25 button head hex screw',
         'The axles of the four corner wheels.', 'A 3 mm hex key fits them.', 'part-m5screw_iso_fl.png', 'Steel M5 screw with a button head'),
        ('m5nut', 'M5 nuts', '4', 'nuts', 'M5 hex nut', 'The corner-wheel axles.', '', 'part-m5nut_iso_fl.png', 'Steel hex nut'),
    ]),
    ('wheels', 'Wheels', 'The two big drive wheels and their tyres are printed: see Parts you print.', [
        ('vwheel', 'V-slot wheels', '4', 'wheels', 'POM V-slot wheel 24mm 625ZZ',
         'The four small corner wheels.', '24 mm across, 5 mm hole, with the bearings already inside.',
         'v3:kit-vwheel_iso_fl.png', 'Black plastic wheel with a V-shaped rim and a bearing in the middle'),
    ]),
    ('cables', 'Cables and wires', '', [
        ('motorcable', 'Motor cables, 200 mm', '2', 'cables', 'JST PH 2.0 6 pin cable double ended 200mm',
         'Connecting the motors to the controller.',
         'Same pin order at both ends (pin 1 to pin 1). Check pin 1 on your motor first: see Before you buy.',
         'art:ph_cable', 'Six-wire cable with a small white plug at each end'),
        ('xt30', 'XT30 battery lead', '1', 'lead', 'XT30 female connector with silicone wire',
         'Connecting the battery to the controller.', 'The female plug, with red and black wires about 10 cm long.',
         'art:xt30_lead', 'Yellow XT30 plug with red and black wires'),
        ('wire', 'Silicone wire, red and black', '1 m', 'of each', '20AWG silicone wire red black',
         'Joining the three cells on the holder.', '', 'art:silicone_wire', 'Coils of red and black wire'),
        ('jumpers', 'Jumper wires', '1', 'strip of 40', 'dupont jumper wire female to female 15cm',
         'The ultrasonic sensor (4 wires) and the line sensor (5 wires).',
         'The line sensor needs two wires swapped: the controller reads 3V3, GND, L, C, R and the module reads VCC, L, C, R, GND.',
         'art:jumpers', 'Rainbow strip of jumper wires with black plugs'),
        ('servoext', 'Servo extension lead, 150 mm', '1', 'lead', 'servo extension cable 15cm',
         'The gripper servo, if its own lead is too short.', 'You may not need it: try the servo’s own lead first.',
         'art:servo_extension', 'Three-wire servo lead with black plugs'),
        ('usbc', 'USB-C data cable', '1', 'cable', 'USB C data cable',
         'Programming the robot and charging its cells.', 'Must carry data, not only charge. Skip it if you have one.',
         'art:usb_c_cable', 'White USB-C cable'),
        ('shrink', 'Heat-shrink tubing', '1', 'small kit', 'heat shrink tubing assortment',
         'Covering the soldered battery joints.', '', 'art:heat_shrink', 'Assorted colourful heat-shrink tubes'),
        ('ties', 'Small cable ties', '1', 'pack', 'cable ties 2.5mm', 'Tidying the cables.', '',
         'art:cable_ties', 'Black cable ties'),
    ]),
    ('filament', 'Filament', 'For the printed parts. Amounts include about 15 % for failed prints.', [
        ('petg', 'PETG filament, 1.75 mm', '1', 'spool (1 kg)', 'PETG filament 1.75mm 1kg',
         'The frame, lift, gripper and wheels.',
         'One robot uses about 255 g. Navy for the body and yellow for the wheels gives the RoboCore look.',
         'art:petg', 'Navy filament spool'),
        ('tpu', 'TPU 95A filament, 1.75 mm', '1', 'small spool', 'TPU 95A filament 1.75mm',
         'The two tyres.', 'One robot uses about 14 g.', 'art:tpu', 'Black filament spool'),
    ]),
]

PRINTED = [  # part, pieces, material, grams per robot
    ('Frame', '1', 'PETG', 150), ('Upper bridge and carry handle', '1', 'PETG', 13), ('Rear deck', '1', 'PETG', 10),
    ('Battery cradle', '1', 'PETG', 32), ('Lift arms, links, gripper head and jaws', '1 set', 'PETG', 29),
    ('Drive wheels', '2', 'PETG', 19), ('Tyres', '2', 'TPU 95A', 14), ('Line-sensor mount (still being designed)', '1', 'PETG', 4),
]

ICON = {  # 48 x 48 line icons, drawn for this page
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
    ('printer', '3D printer', 'Prints PETG and TPU, bed at least 180 × 180 mm (the frame is about 145 × 177 mm).'),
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
     'Plug any 6-pin PH cable into a motor and measure across the wires: the motor coil (a few ohms) must be on the two wires that '
     'go to the square pin on the controller. If it is on the other end, buy reversed cables instead.'),
    ('Get the 3.3 V ultrasonic sensor', 'The HC-SR04P (or RCWL-1601) works at 3.3 V. The common 5 V HC-SR04 does not.'),
    ('Use button-head M3 screws', 'Truss-head screws look similar but their wider heads rub on the bearings.'),
    ('Buy genuine 18650 cells', 'Fakes are common. A genuine Samsung 26F weighs 46–47 g; much lighter cells are not real.'),
]


def e(s):
    return html.escape(s, quote=True)


def card(item):
    key, name, qty, qty_note, search, for_, note, picture, alt = item
    qty_html = '<span class="qty">%s</span>' % e(qty) + (' <span class="unit">%s</span>' % e(qty_note) if qty_note else '')
    return (
        '<article class="item" data-k="%s">'
        '<div class="pic"><img src="%s" alt="%s" width="480" height="360"></div>'
        '<div class="body">'
        '<div class="head"><h3>%s</h3><label class="got"><input type="checkbox" id="got-%s" data-k="%s"><span>Got it</span></label></div>'
        '<p class="buy"><span class="buylbl">Buy</span> %s</p>'
        '<div class="search"><span class="slbl">Search for</span><span class="q">%s</span>'
        '<button type="button" class="copy" data-q="%s" aria-label="Copy the search words for %s">Copy</button></div>'
        '<p class="for">For: %s</p>%s'
        '</div></article>'
        % (e(key), pic(picture), e(alt), e(name), e(key), e(key), qty_html, e(search), e(search), e(name), e(for_),
           ('<p class="note">%s</p>' % e(note)) if note else ''))


def build():
    total = sum(len(s[3]) for s in SECTIONS)
    nav = ''.join('<a href="#%s">%s</a>' % (sid, e(title)) for sid, title, _, _ in SECTIONS)
    nav += '<a href="#print">Parts you print</a><a href="#tools">Tools</a>'
    secs = []
    for sid, title, intro, items in SECTIONS:
        secs.append('<section class="group" id="%s" aria-labelledby="h-%s"><div class="ghead"><h2 id="h-%s">%s</h2>'
                    '<span class="gcount">%d %s</span></div>%s<div class="cards">%s</div></section>'
                    % (sid, sid, sid, e(title), len(items), 'item' if len(items) == 1 else 'items',
                       ('<p class="gintro">%s</p>' % e(intro)) if intro else '', ''.join(card(i) for i in items)))
    petg = sum(g for _, _, m, g in PRINTED if m == 'PETG'); tpu = sum(g for _, _, m, g in PRINTED if m != 'PETG')
    rows = ''.join('<tr><td>%s</td><td class="num">%s</td><td>%s</td><td class="num">%d g</td></tr>' % (e(p), e(n), e(m), g)
                   for p, n, m, g in PRINTED)
    rows += '<tr class="tot"><td>Total</td><td></td><td></td><td class="num">%d g PETG<br>%d g TPU</td></tr>' % (petg, tpu)
    tools = ''.join('<li class="tool"><svg viewBox="0 0 48 48" aria-hidden="true">%s</svg><div><h3>%s</h3><p>%s</p></div></li>'
                    % (ICON[k], e(n), e(d)) for k, n, d in TOOLS)
    checks = ''.join('<li><h3>%s</h3><p>%s</p></li>' % (e(t), e(d)) for t, d in CHECKS)
    logo = LOGO.read_text()
    import re
    logo = re.sub(r'\s(width|height)="[^"]*"', '', logo, count=2).replace('"black"', '"currentColor"')
    logo = logo.replace('<svg', '<svg role="img" aria-label="RoboCore"', 1)
    page = (HERE / 'src' / 'shopping.template.html').read_text()
    for k, v in {'{{LOGO}}': logo, '{{HERO}}': raster(V3 / 'robot_iso_fl.png', 900, 560, 0.04),
                 '{{PRINTED_PIC}}': raster(V3 / 'kit-printed_iso_fl.png', 720, 420, 0.04),
                 '{{NAV}}': nav, '{{SECTIONS}}': ''.join(secs), '{{PRINT_ROWS}}': rows, '{{TOOLS}}': tools,
                 '{{CHECKS}}': checks, '{{TOTAL}}': str(total), '{{NPRINT}}': str(len(PRINTED)),
                 '{{NTOOLS}}': str(len(TOOLS)), '{{PETG}}': str(petg), '{{TPU}}': str(tpu)}.items():
        page = page.replace(k, v)
    out = HERE / 'shopping_list.html'
    out.write_text(page)
    print(out, len(page) // 1024, 'KB,', total, 'items')


if __name__ == '__main__':
    build()
