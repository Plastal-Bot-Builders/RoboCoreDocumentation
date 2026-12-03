"""Build Fred's own parts list (two prototypes, V2.0 controller) as an A4 PDF with pictures.

    python3 build_parts_pdf.py

Mirrors the Claude Doc "RoboCore Robot Parts List" (https://claude.ai/artifact/B7rhhzcSRiCgRKCcoNtXbR).
Reuses the tester shopping list's look, photos and drawings (build_pdf.py, art.py); output RoboCore_Robot_Parts_List.pdf.
"""
import re
import shutil
import subprocess
from pathlib import Path

from art import ART
from build_pdf import CHROME, FONTS, ICON, LOGO, PRINTED, TEMPLATE, TOOLS, V3, e, squared

HERE = Path(__file__).resolve().parent
OUT = HERE / 'parts_pdf_build'
PDF = HERE / 'RoboCore_Robot_Parts_List.pdf'
BOARD = Path('/Users/fred/RoboCoreProjects/RoboCore/hardware/controller_v2/renders/web/robocore-controller-hero-front-white.jpg')
AS_OF = '2 December 2026'

STATUS = {'Have': 'have', 'On the way': 'way', 'Being made': 'made', 'To buy': 'buy', 'Check': 'check'}

# (key, name, per robot, 2 robots, used for, note, picture, status, count)
#   picture: photo name in photos/ | 'board' | 'art:<name>';  count = bought items the card stands for
SECTIONS = [
    ('Controller, motors and sensors', '', [
        ('controller', 'RoboCore controller', '1', '2', 'Running the whole robot.', 'The V2.0 board now; V2.1 later.', 'board', 'Have', 1),
        ('motor', 'Gearmotor with encoder', '2', '4', 'Driving the two wheels.',
         'DG01D-E, blue metal gears (SparkFun ROB-16413). No screws come with them.', 'motor', 'Have', 1),
        ('servo', 'MG90S micro servo', '2', '4', 'Lifting the arm and closing the gripper.', 'Metal gears. Horns and screws included.', 'servo', 'Have', 1),
        ('sonar', 'Ultrasonic sensor, 3.3 V', '1', '2', 'Seeing obstacles in front.',
         'HC-SR04P or RCWL-1601. One that needs 5 V will not work with the controller.', 'sonar', 'Check', 1),
        ('line', '3-channel line tracker', '1', '2', 'Following a line on the floor.', 'TCRT5000 module, pins VCC, L, C, R, GND.', 'line', 'On the way', 1),
    ]),
    ('Battery', 'No charger needed: the controller charges the cells from USB-C.', [
        ('cells', '18650 Li-ion cells', '3', '6', 'Powering the robot.',
         'Samsung 26F, 2600 mAh. A genuine cell weighs 46–47 g; much lighter ones are fakes.', 'cells', 'Have', 1),
        ('contacts', '18650 contacts', '3 + 3', '6 + 6', 'Holding the cells in the printed cradle.',
         'One spring and one flat contact for each cell.', 'contacts', 'Check', 1),
        ('protection', '1S protection board, 5 A', '1', '2', 'Protecting the cells.',
         'V2.0 controller only: V2.1 has this built in.', 'protection', 'On the way', 1),
    ]),
    ('Wheels, screws and bearings', 'The two big drive wheels and their tyres are printed: see Parts you print.', [
        ('vwheel', 'V-slot wheel, 24 mm', '4', '8', 'The four corner wheels.', '625ZZ bearings already inside.', 'vwheel', 'On the way', 1),
        ('bearing', '683ZZ ball bearing', '10', '20', 'Lift and gripper pivots.', '3 mm hole, 7 mm across, 3 mm thick.', 'bearing', 'On the way', 1),
        ('m3', 'M3 button-head screws', '17 × 10 mm<br>7 × 14 mm<br>4 × 25 mm', '34 × 10 mm<br>14 × 14 mm<br>8 × 25 mm',
         'Frame, lift pivots and motor mounts.', 'Button heads, not truss heads: a truss head rubs on the bearings.', 'm3', 'On the way', 3),
        ('nyloc', 'M3 nylon lock nuts', '7', '14', 'Lift pivots.', '', 'nyloc', 'On the way', 1),
        ('insert', 'M3 heat-set inserts', '4', '8', 'Motor mounts in the frame.', 'M3 × 5 × 4 mm, pressed in with a soldering iron.', 'insert', 'On the way', 1),
        ('m2', 'M2 × 6 pan-head screws', '4', '8', 'Holding the controller.', '', 'm2', 'On the way', 1),
        ('selftap', 'Self-tapping screws', '2', '4', 'Servo horn on the gripper jaw.', 'About 2 × 6 mm, 7 mm long at most.', 'selftap', 'Check', 1),
        ('m5', 'M5 × 25 button-head screws', '4', '8', 'Corner-wheel axles.', 'A 3 mm hex key fits them.', 'm5', 'To buy', 1),
        ('m5nut', 'M5 nuts', '4', '8', 'Corner-wheel axles.', '', 'm5nut', 'To buy', 1),
    ]),
    ('Cables and wires', '', [
        ('motorcable', 'Motor cable, reversed', '2', '4', 'Motors to the V2.0 controller.',
         'PH 2.0 to SH 1.0, 6 pin, both plugs facing the same way (pin 1 to pin 6). V2.1 takes straight PH-to-PH cables.',
         'motorcable', 'Being made', 1),
        ('xt30', 'XT30 battery lead', '1', '2', 'Battery to the controller.', 'Female plug, red and black wires about 10 cm.', 'xt30', 'Have', 1),
        ('wire', 'Silicone wire, red and black', '1 m each', '1 m each', 'Joining the three cells.', '', 'wire', 'Check', 1),
        ('jumpers', 'Jumper wires, female-female', '9', '18', 'Ultrasonic sensor (4) and line tracker (5).',
         'The line tracker wires cross over: the controller reads 3V3, GND, L, C, R and the module VCC, L, C, R, GND.', 'jumpers', 'Have', 1),
        ('servoext', 'Servo extension, 150 mm', '1', '2', 'Gripper servo, only if its own lead is too short.', '', 'art:servo_extension', 'Check', 1),
        ('usbc', 'USB-C data cable', '1', '1', 'Programming the robot and charging the cells.', 'Must carry data, not only charge.', 'art:usb_c_cable', 'Check', 1),
        ('shrink', 'Heat-shrink tubing', '1 kit', '1 kit', 'Covering the battery joints.', '', 'shrink', 'Have', 1),
        ('ties', 'Small cable ties', '1 pack', '1 pack', 'Tidying the cables.', '', 'art:cable_ties', 'Check', 1),
    ]),
    ('Filament', 'For the printed parts, 1.75 mm.', [
        ('petg_navy', 'PETG, navy', 'about 240 g', '1 kg spool', 'Frame, lift, gripper and battery cradle.', '', 'petg_navy', 'Check', 1),
        ('petg_yellow', 'PETG, yellow', 'about 20 g', '1 small spool', 'The two drive wheels.', '', 'petg_yellow', 'Check', 1),
        ('tpu', 'TPU 95A, black', 'about 14 g', '1 small spool', 'The two tyres.', '', 'tpu', 'Check', 1),
    ]),
]

OPEN = [
    ('Motor cable length', 'The cable maker is making 150 mm cables, but the left motor needs about 160 mm. Ask for 200 mm before they make the batch.'),
    ('Corner-wheel axles', 'The M5 × 25 screws and M5 nuts are not on any order yet.'),
    ('Battery contacts', 'Bought separately, or taken from the black 3-cell holder?'),
    ('Ultrasonic sensor', 'Does the one already bought run on 3.3 V?'),
    ('Filament', 'Which colours are in stock, and how much?'),
    ('Gripper horn screws', 'Are salvaged 2 × 6 mm self-tappers on hand?'),
]


def picture(key, src):
    dst = OUT / 'img' / (key + ('.svg' if src.startswith('art:') else '.jpg'))
    if src.startswith('art:'):
        dst.write_text(ART[src[4:]]())
    elif src == 'board':
        squared(BOARD, dst)
    elif src == 'protection':
        squared(HERE / 'photos' / 'protection.jpg', dst)
    else:
        shutil.copy(HERE / 'photos' / (src + '.jpg'), dst)
    return 'img/' + dst.name


def card(item):
    key, name, one, two, for_, note, src, status, _ = item
    return ('<article class="card"><div class="pic"><img src="%s" alt=""></div><div class="txt">'
            '<div class="row1"><h3>%s</h3><span class="st %s">%s</span></div>'
            '<div class="qs"><p><span class="lbl">Per robot</span><span class="qty">%s</span></p>'
            '<p><span class="lbl">2 robots</span><span class="qty">%s</span></p></div>'
            '<p class="for">%s</p>%s</div></article>'
            % (picture(key, src), e(name), STATUS[status], e(status), one, two, e(for_),
               ('<p class="note">%s</p>' % e(note)) if note else ''))


EXTRA_CSS = '''
.st{flex:none;font:600 7pt/1 "Barlow Condensed";letter-spacing:.08em;text-transform:uppercase;border-radius:3mm;padding:1mm 2mm;white-space:nowrap}
.st.have{background:#E5F4E4;color:#1F6B2A}.st.way{background:#E7F1FB;color:#1D5A99}.st.made{background:#EFEDFF;color:#4B3FA8}
.st.buy{background:#FBEBEB;color:#A12B2B}.st.check{background:#F9EEDA;color:#8A5A00}
.qs{display:grid;grid-template-columns:1fr 1fr;gap:1.5mm;background:#F7F1E3;border-radius:4px;padding:1.2mm 2mm}
.qs p{display:grid;gap:.4mm}.qs .qty{font-size:11.5pt;line-height:1.05}
.legend{margin:4mm 13mm 0;color:var(--muted);font-size:8.6pt;display:flex;flex-wrap:wrap;gap:2mm;align-items:center}
.checks li::before{content:"?"}
.end{break-before:auto;margin-top:7mm}
.end h2{break-after:avoid}
.printed img,.tools{break-inside:avoid}
'''


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / 'img').mkdir(parents=True)
    (OUT / 'fonts').mkdir()
    for f in FONTS.glob('Barlow*.woff2'):
        shutil.copy(f, OUT / 'fonts' / f.name)
    squared(V3 / 'robot_iso_fl.png', OUT / 'img' / 'robot.jpg', w=1200, h=760, pad=0.03)
    squared(V3 / 'kit-printed_iso_fl.png', OUT / 'img' / 'printed.jpg', w=1000, h=620, pad=0.03)
    logo = re.sub(r'\s(width|height)="[^"]*"', '', LOGO.read_text(), count=2).replace('"black"', '"currentColor"')
    total = sum(i[8] for s in SECTIONS for i in s[2])
    secs = ''.join('<section class="group%s"><h2>%s <span>%d %s</span></h2>%s<div class="cards">%s</div></section>'
                   % (' first' if n == 0 else '', e(t), len(items), 'item' if len(items) == 1 else 'items',
                      ('<p class="gintro">%s</p>' % e(intro)) if intro else '', ''.join(card(i) for i in items))
                   for n, (t, intro, items) in enumerate(SECTIONS))
    rows = ''.join('<tr><td>%s</td><td class="n">%s</td><td>%s</td><td class="n">%d g</td></tr>' % (e(p), e(n), e(m), g) for p, n, m, g in PRINTED)
    navy = sum(g for _, _, m, g in PRINTED if m == 'PETG navy'); yel = sum(g for _, _, m, g in PRINTED if m == 'PETG yellow')
    tpu = sum(g for _, _, m, g in PRINTED if m.startswith('TPU'))
    rows += '<tr class="tot"><td>Total per robot</td><td></td><td></td><td class="n">%d g PETG navy<br>%d g PETG yellow<br>%d g TPU</td></tr>' % (navy, yel, tpu)
    tools = ''.join('<li><svg viewBox="0 0 48 48">%s</svg><div><h3>%s</h3><p>%s</p></div></li>' % (ICON[k], e(n), e(d)) for k, n, d in TOOLS)
    checks = ''.join('<li><h3>%s</h3><p>%s</p></li>' % (e(t), e(d)) for t, d in OPEN)
    legend = ''.join('<span class="st %s">%s</span>' % (c, e(s)) for s, c in STATUS.items())

    page = TEMPLATE.replace('RoboCore shopping list', 'RoboCore parts list').replace('<title>RoboCore Shopping List</title>', '<title>RoboCore Robot Parts List</title>')
    page = page.replace('</style>', EXTRA_CSS + '</style>')
    page = page.replace('<span>Shopping list</span>', '<span>Parts list</span>')
    page = page.replace('<h1>What to buy to build your RoboCore</h1>', '<h1>Everything the RoboCore robot needs</h1>')
    page = re.sub(r'<p class="lede">.*?</p>',
                  '<p class="lede">Parts for the <b>two RoboCore prototypes</b> (V3 robot, V-wheel version, on the V2.0 controller): '
                  'a picture of each part, how many one robot needs, how many for both, and where each part stands.</p>', page, flags=re.S)
    page = page.replace('things to buy</div>', 'bought items</div>')
    page = page.replace('<section class="checks"><h2>Before you buy</h2>', '<section class="checks"><h2>Still to sort out</h2>')
    page = page.replace('<p class="howto"><span class="box"></span>Tick the box on each part as you get it.</p>',
                        '<p class="legend">Status as of %s:%s</p>' % (AS_OF, legend))
    page = page.replace('<p class="foot">Pictures show typical parts; colours and small details may differ from what you buy. The servo extension, USB-C cable and cable ties are drawings.</p>',
                        '<p class="foot">Status as of %s. The live list is the doc "RoboCore Robot Parts List"; change statuses there as parts arrive. '
                        'Pictures show typical parts; the servo extension, USB-C cable and cable ties are drawings.</p>' % AS_OF)
    for k, v in {'{{LOGO}}': logo, '{{SECTIONS}}': secs, '{{ROWS}}': rows, '{{TOOLS}}': tools, '{{CHECKS}}': checks,
                 '{{TOTAL}}': str(total), '{{NPRINT}}': str(len(PRINTED)), '{{NTOOLS}}': str(len(TOOLS))}.items():
        page = page.replace(k, v)
    src = OUT / 'parts_list_print.html'
    src.write_text(page)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=8000',
                    '--print-to-pdf=' + str(PDF), src.as_uri()], check=True, capture_output=True)
    print(PDF, PDF.stat().st_size // 1024, 'KB,', total, 'items')


if __name__ == '__main__':
    build()
