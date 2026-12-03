"""Flat drawings for the shopping-list items that have no CAD render (cables, line sensor, holder, filament).

Each is a 400 x 300 SVG on white, drawn for this page; build_page.py inlines them as data URIs.
"""

def _svg(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">'
            '<rect width="400" height="300" fill="#fff"/>' + body + '</svg>')


def line_sensor():
    s = ['<rect x="36" y="92" width="328" height="126" rx="10" fill="#1d5aa6"/>',
         '<rect x="36" y="92" width="328" height="126" rx="10" fill="none" stroke="#164a8a" stroke-width="3"/>',
         '<circle cx="60" cy="114" r="8" fill="#fff"/><circle cx="60" cy="196" r="8" fill="#fff"/>',
         '<rect x="318" y="108" width="30" height="94" rx="4" fill="#1b1b1b"/>']
    for i in range(5):
        s.append('<rect x="327" y="%d" width="12" height="12" fill="#d9b54a"/>' % (113 + i * 18))
    for i, lab in enumerate('LCR'):
        x = 104 + i * 70
        s.append('<rect x="%d" y="112" width="44" height="80" rx="5" fill="#151515"/>' % x)
        s.append('<circle cx="%d" cy="135" r="12" fill="#3f8bf0"/>' % (x + 22))
        s.append('<circle cx="%d" cy="169" r="12" fill="#2a2a2a" stroke="#5a5a5a" stroke-width="2"/>' % (x + 22))
        s.append('<text x="%d" y="210" font-family="Arial" font-size="13" font-weight="700" fill="#fff" '
                 'text-anchor="middle">%s</text>' % (x + 22, lab))
    return _svg(''.join(s))


def ph_cable():
    cols = ['#d32f2f', '#222', '#1e88e5', '#43a047', '#f9c22e', '#9e9e9e']
    s = []
    for i, c in enumerate(cols):
        s.append('<path d="M96 %d C 175 %d, 225 %d, 304 %d" stroke="%s" stroke-width="6.5" fill="none" '
                 'stroke-linecap="round"/>' % (104 + i * 8, 40 + i * 8, 250 + i * 8, 176 + i * 8, c))
    for x, y in ((48, 92), (304, 164)):
        s.append('<rect x="%d" y="%d" width="50" height="62" rx="5" fill="#f4f1e8" stroke="#c8bfa8" stroke-width="2.5"/>' % (x, y))
        s.append('<rect x="%d" y="%d" width="10" height="38" rx="2" fill="#e3dccb"/>' % (x + (4 if x > 100 else 36), y + 12))
    s.append('<text x="200" y="282" font-family="Arial" font-size="15" fill="#666" text-anchor="middle">'
             'JST PH 2.0, 6 pins, same order at both ends</text>')
    return _svg(''.join(s))


def xt30_lead():
    s = ['<path d="M150 132 C 230 120, 270 70, 360 64" stroke="#d32f2f" stroke-width="13" fill="none" stroke-linecap="round"/>',
         '<path d="M150 168 C 240 176, 280 226, 360 232" stroke="#222" stroke-width="13" fill="none" stroke-linecap="round"/>',
         '<path d="M48 110 L 150 110 L 150 190 L 48 190 L 36 176 L 36 124 Z" fill="#f2b01e" stroke="#c98d0c" stroke-width="3"/>',
         '<rect x="58" y="124" width="26" height="22" rx="3" fill="#7a5a10"/>',
         '<rect x="58" y="154" width="26" height="22" rx="3" fill="#7a5a10"/>',
         '<text x="112" y="156" font-family="Arial" font-size="16" font-weight="700" fill="#7a5a10" text-anchor="middle">XT30</text>']
    return _svg(''.join(s))


def silicone_wire():
    s = []
    for cx, c in ((140, '#d32f2f'), (262, '#222')):
        for k in range(5):
            s.append('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="none" stroke="%s" stroke-width="7"/>'
                     % (cx, 150 + k * 3, 78 - k * 9, 92 - k * 10, c))
    s.append('<path d="M140 58 C 150 30, 190 24, 214 34" stroke="#d32f2f" stroke-width="7" fill="none" stroke-linecap="round"/>')
    s.append('<path d="M262 58 C 272 30, 312 26, 340 38" stroke="#222" stroke-width="7" fill="none" stroke-linecap="round"/>')
    return _svg(''.join(s))


def jumpers():
    cols = ['#8d6e63', '#d32f2f', '#fb8c00', '#fdd835', '#43a047', '#1e88e5', '#8e24aa', '#9e9e9e', '#fafafa', '#222']
    s = []
    for i, c in enumerate(cols):
        y = 70 + i * 17
        s.append('<path d="M92 %d C 170 %d, 230 %d, 308 %d" stroke="%s" stroke-width="9" fill="none"/>' % (y, y - 30, y + 30, y, c))
        if c == '#fafafa':
            s.append('<path d="M92 %d C 170 %d, 230 %d, 308 %d" stroke="#ccc" stroke-width="1" fill="none"/>' % (y - 5, y - 35, y + 25, y - 5))
        s.append('<rect x="52" y="%d" width="42" height="13" rx="2" fill="#1b1b1b"/>' % (y - 6))
        s.append('<rect x="306" y="%d" width="42" height="13" rx="2" fill="#1b1b1b"/>' % (y - 6))
    return _svg(''.join(s))


def servo_extension():
    cols = ['#6d4c41', '#d32f2f', '#fb8c00']
    s = []
    for i, c in enumerate(cols):
        s.append('<path d="M108 %d C 190 %d, 210 %d, 292 %d" stroke="%s" stroke-width="7" fill="none"/>' % (136 + i * 9, 70 + i * 9, 230 + i * 9, 160 + i * 9, c))
    s.append('<rect x="58" y="122" width="52" height="42" rx="4" fill="#1b1b1b"/>')
    for i in range(3):
        s.append('<rect x="38" y="%d" width="22" height="4" fill="#c9a43a"/>' % (131 + i * 10))
    s.append('<rect x="290" y="146" width="52" height="42" rx="4" fill="#1b1b1b"/>')
    for i in range(3):
        s.append('<rect x="332" y="%d" width="6" height="6" fill="#555"/>' % (155 + i * 10))
    return _svg(''.join(s))


def usb_c_cable():
    s = ['<path d="M118 150 C 170 60, 260 60, 270 150 C 280 240, 170 250, 150 190 C 140 160, 180 120, 230 140 L 286 158" '
         'stroke="#e9e9e9" stroke-width="12" fill="none" stroke-linecap="round"/>',
         '<path d="M118 150 C 170 60, 260 60, 270 150 C 280 240, 170 250, 150 190 C 140 160, 180 120, 230 140 L 286 158" '
         'stroke="#cfcfcf" stroke-width="1.5" fill="none"/>',
         '<rect x="60" y="134" width="60" height="34" rx="8" fill="#f2f2f2" stroke="#c9c9c9" stroke-width="2"/>',
         '<rect x="34" y="141" width="30" height="20" rx="9" fill="#b9bcc2" stroke="#8e9197" stroke-width="2"/>',
         '<rect x="282" y="140" width="56" height="38" rx="6" fill="#f2f2f2" stroke="#c9c9c9" stroke-width="2"/>',
         '<rect x="334" y="146" width="36" height="26" rx="2" fill="#b9bcc2" stroke="#8e9197" stroke-width="2"/>',
         '<text x="49" y="196" font-family="Arial" font-size="14" fill="#666" text-anchor="middle">USB-C</text>']
    return _svg(''.join(s))


def heat_shrink():
    tubes = [('#d32f2f', 60, 80, -14), ('#222', 70, 130, 8), ('#1e88e5', 150, 70, 22), ('#43a047', 120, 190, -6),
             ('#fdd835', 220, 150, -24), ('#222', 230, 90, 4), ('#d32f2f', 200, 220, 12)]
    s = []
    for c, x, y, r in tubes:
        s.append('<g transform="rotate(%d %d %d)"><rect x="%d" y="%d" width="140" height="%d" rx="9" fill="%s"/>'
                 '<rect x="%d" y="%d" width="140" height="5" rx="2" fill="#fff" opacity=".25"/></g>'
                 % (r, x + 70, y + 10, x, y, 20 if c != '#222' else 16, c, x, y + 3))
    return _svg(''.join(s))


def cable_ties():
    s = []
    for i, (y, r) in enumerate(((90, -6), (130, 3), (170, -2), (210, 7))):
        s.append('<g transform="rotate(%d 200 %d)"><rect x="70" y="%d" width="250" height="9" rx="3" fill="#232323"/>'
                 '<rect x="318" y="%d" width="22" height="20" rx="3" fill="#232323"/></g>' % (r, y, y, y - 5))
    return _svg(''.join(s))


def spool(flange, filament, label):
    s = ['<circle cx="200" cy="146" r="118" fill="%s"/>' % flange,
         '<circle cx="200" cy="146" r="96" fill="%s"/>' % filament,
         '<circle cx="200" cy="146" r="96" fill="none" stroke="#000" stroke-opacity=".12" stroke-width="10" stroke-dasharray="2 5"/>',
         '<circle cx="200" cy="146" r="46" fill="%s"/>' % flange,
         '<circle cx="200" cy="146" r="22" fill="#fff"/>',
         '<rect x="150" y="128" width="100" height="36" rx="5" fill="#fff" opacity=".92"/>',
         '<text x="200" y="152" font-family="Arial" font-size="17" font-weight="700" fill="#333" text-anchor="middle">%s</text>' % label]
    return _svg(''.join(s))


def battery_holder():
    s = ['<rect x="50" y="64" width="300" height="172" rx="8" fill="#1c1c1c"/>']
    for i in range(3):
        y = 76 + i * 54
        s.append('<rect x="68" y="%d" width="264" height="44" rx="21" fill="#2e2e2e"/>' % y)
        s.append('<rect x="70" y="%d" width="10" height="28" rx="2" fill="#bfc3c8"/>' % (y + 8))
        s.append('<path d="M330 %d q -8 6 0 12 q -8 6 0 12 q -8 6 0 12" stroke="#bfc3c8" stroke-width="4" fill="none"/>' % (y + 4))
    for i in range(3):
        s.append('<text x="200" y="%d" font-family="Arial" font-size="12" fill="#777" text-anchor="middle">18650</text>' % (103 + i * 54))
    s.append('<text x="200" y="262" font-family="Arial" font-size="14" fill="#666" text-anchor="middle">3 cells side by side, pins underneath</text>')
    return _svg(''.join(s))


ART = {
    'line_sensor': line_sensor, 'ph_cable': ph_cable, 'xt30_lead': xt30_lead, 'silicone_wire': silicone_wire,
    'jumpers': jumpers, 'servo_extension': servo_extension, 'usb_c_cable': usb_c_cable, 'heat_shrink': heat_shrink,
    'cable_ties': cable_ties, 'battery_holder': battery_holder,
    'petg': lambda: spool('#2a3a55', '#1B2A41', 'PETG'), 'tpu': lambda: spool('#555', '#1d1d1d', 'TPU 95A'),
}
