// ============================================================================
// Screens, part 2: Radar, Brains, Party, Missions, My Pad.
// ============================================================================

// ---------------------------------------------------------------- Radar
const RADAR_CM = [120, 115, 112, 22, 20, 24, 130, 135, 120, 95, 90, 92, 100, 110, 125, 140, 150, 155, 150, 148, 150, 165, 185, 200, 200, 200, 200, 195, 140, 110, 95, 90, 92, 98, 105, 115];
const polar = (a, d) => { const r = a * Math.PI / 180; return [160 + d * 0.7 * Math.sin(r), 160 - d * 0.7 * Math.cos(r)]; };
function buildRadar(st = {}) {
  const a = st.scanning ? 200 : 360;
  const f = screen(st.scanning ? 'Radar · Scanning' : (st.route ? 'Radar · Drive out' : 'Radar'));
  topBar(f, 'Radar', 'Copper spins and maps the room with its sonar');
  const card = box(f, { name: 'Sonar map', w: 358, h: 358, radius: 24, fill: 'deep' });
  const seen = RADAR_CM.map((d, i) => [i * 10, d]).filter(x => x[0] <= a);
  const P = seen.map(x => polar(x[0], x[1]));
  let svg = '<svg width="320" height="320" viewBox="0 0 320 320" xmlns="http://www.w3.org/2000/svg">';
  for (const r of [35, 70, 105, 140]) svg += '<circle cx="160" cy="160" r="' + r + '" fill="none" stroke="#7FD6D6" stroke-opacity="' + (r === 140 ? 0.3 : 0.18) + '" stroke-width="' + (r === 140 ? 1.5 : 1) + '"/>';
  svg += '<line x1="160" y1="16" x2="160" y2="304" stroke="#7FD6D6" stroke-opacity="0.12"/><line x1="16" y1="160" x2="304" y2="160" stroke="#7FD6D6" stroke-opacity="0.12"/>';
  if (P.length > 1) svg += '<polygon points="160,160 ' + pts(P) + '" fill="#2BB3B3" fill-opacity="0.22" stroke="#2BB3B3" stroke-width="1.5" stroke-linejoin="round"/>';
  if (st.scanning) { const w0 = polar(a - 30, 200), w1 = polar(a, 200); svg += '<path d="M160,160 L' + w0[0].toFixed(1) + ',' + w0[1].toFixed(1) + ' A140,140 0 0 1 ' + w1[0].toFixed(1) + ',' + w1[1].toFixed(1) + ' Z" fill="#2BB3B3" fill-opacity="0.25"/>'; }
  const sw = polar(a, 200);
  svg += '<line x1="160" y1="160" x2="' + sw[0].toFixed(1) + '" y2="' + sw[1].toFixed(1) + '" stroke="#7FD6D6" stroke-width="2" stroke-linecap="round"/>';
  for (const [ang, d] of seen) { const p = polar(ang, d); svg += '<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="' + (d >= 200 ? 2 : 3.5) + '" fill="' + (d < 30 ? '#FF9A6B' : '#7FD6D6') + '"' + (d >= 200 ? ' fill-opacity="0.4"' : '') + '/>'; }
  if (st.route) { const g = polar(245, 175); svg += '<line x1="160" y1="160" x2="' + g[0].toFixed(1) + '" y2="' + g[1].toFixed(1) + '" stroke="#F2B01E" stroke-width="3" stroke-dasharray="6 6" stroke-linecap="round"/><circle cx="' + g[0].toFixed(1) + '" cy="' + g[1].toFixed(1) + '" r="7" fill="#F2B01E"/>'; }
  svg += '<polygon points="160,147 169,169 160,164 151,169" fill="#F2B01E" stroke="#0F1828" stroke-width="1.5" stroke-linejoin="round"/></svg>';
  svgArt(card, svg, { x: 10, y: 10, scale: 338 / 320, name: 'Map' });
  const k = 338 / 320;
  [['50 cm', 122], ['100', 87], ['150', 52], ['200', 17]].forEach(([s, y]) => txt(card, s, { size: 10, color: '#7FA9AE', x: 10 + 164 * k, y: 10 + (y - 9) * k, name: 'Ring ' + s }));
  label(card, 'Front', { x: 14, y: 12, color: 'info' });

  const stats = al(f, { name: 'Readings', dir: 'H', gap: 12, w: 'fill' });
  const done = !st.scanning;
  for (const [l, v, sub, c] of [['Closest', '20 cm', 'at 40°, a chair leg?', 'warn'], ['Way out', done ? '245°' : '…', done ? 'nothing for 2 m' : 'scanning', 'info']]) {
    const s = al(stats, { name: l, gap: 4, pad: [12, 14, 12, 14], radius: 18, fill: 'surface', grow: true });
    label(s, l);
    txt(s, v, { kind: 'display', size: 26, color: c });
    txt(s, sub, { size: 13, color: 'ink-soft' });
  }
  const ex = al(f, { name: 'How it works', pad: [12, 14, 12, 14], radius: 18, fill: 'surface-2', w: 'fill' });
  txt(ex, st.route ? 'Copper turns left 115°, then drives 1.7 m through the gap. It keeps pinging the sonar on the way.'
    : st.scanning ? 'Turning on the spot… the gyro tells Copper where it points, and the sonar pings every 10°.'
    : 'Copper spun once on the spot. The gyro knows the angle, the sonar measured the distance every 10°.', { size: 14, color: 'ink-soft', w: 'fill', lh: 1.45 });
  spacer(f);
  const br = al(f, { name: 'Buttons', dir: 'H', gap: 10, w: 'fill' });
  button(br, 'Primary', st.scanning ? 'Scanning…' : 'Scan 360°', 'arrow-clockwise', { grow: true, fill: 'block/sensors', ink: 'label', key: st.scanning ? null : 'radar_scanning' });
  button(br, 'Primary', 'Drive out', 'play', { grow: true, key: st.scanning ? null : (st.route ? 'radar' : 'radar_route') });
  return f;
}

// ---------------------------------------------------------------- Brains
const BRAINS = {
  line: { name: 'Line follower', icon: 'path', desc: 'Copper looks at the floor with its three line sensors and steers to keep the black line in the middle.', sees: 'L ○   C ●   R ○', knob: 'Wiggle', val: '40%', v: 0.4, hint: 'How hard it steers back to the line. Too much and it zig-zags.' },
  dodge: { name: 'Obstacle dodger', icon: 'eye', desc: 'Copper drives around on its own. When the sonar sees something close, it backs up, turns and tries a new way.', sees: 'Sonar 64 cm', knob: 'Look ahead', val: '25 cm', v: 0.3, hint: 'Copper turns away when something is closer than this.' },
  follow: { name: 'Follow my hand', icon: 'hand-waving', desc: 'Hold your hand in front of the sonar. Copper creeps forward when you move away and backs off when you come close.', sees: 'Hand 22 cm', knob: 'Keep distance', val: '20 cm', v: 0.25, hint: 'Copper tries to stay exactly this far from your hand.' },
  sumo: { name: 'Sumo', icon: 'flag-checkered', desc: 'Two robots in a ring. Copper hunts the other robot with its sonar, charges, and backs off when its line sensors see the white edge.', sees: 'Edge ○ · Rival 40 cm', knob: 'Push power', val: '80%', v: 0.8, hint: 'How hard Copper charges when it finds the rival.' },
};
function buildBrains(st = {}) {
  const key = st.mode || 'line', m = BRAINS[key], run = !!st.running;
  const f = screen('Brains · ' + m.name + (run ? ' · Running' : ''));
  topBar(f, 'Brains', 'Give Copper a brain and let it think for itself');
  const grid = al(f, { name: 'Choose a brain', dir: 'H', wrap: true, gap: 12, w: 'fill' });
  for (const [k, b] of Object.entries(BRAINS)) {
    const on = k === key;
    const c = al(grid, { name: 'Brain · ' + b.name, w: COL2, h: 88, pad: 12, radius: 20, fill: 'block/control', justify: 'between', stroke: on ? 'accent' : null, strokeW: 3 });
    icon(c, b.icon, 28, 'label');
    head(c, b.name, 19, { color: 'label' });
    if (!on) go(c, 'brains_' + k);
  }
  const d = al(f, { name: 'Details', gap: 14, pad: 16, w: 'fill', fill: 'surface', radius: 22 });
  const dt = al(d, { name: 'About', gap: 6, w: 'fill' });
  head(dt, m.name, 24);
  txt(dt, m.desc, { size: 14, color: 'ink-soft', w: 'fill', lh: 1.4 });
  const sees = al(d, { name: 'Copper sees', dir: 'H', w: 'fill', justify: 'between', align: 'center', pad: [10, 12, 10, 12], radius: 14, fill: 'deep' });
  label(sees, 'Copper sees');
  txt(sees, m.sees, { kind: 'display', size: 18, color: 'info', ls: 4, opacity: run ? 1 : 1 });
  for (const [l, val, v, hint] of [['Speed', '50%', 0.45, null], [m.knob, m.val, m.v, m.hint]]) {
    const s = al(d, { name: l, gap: 4, w: 'fill' });
    const r = al(s, { name: 'Label', dir: 'H', w: 'fill', justify: 'between' });
    txt(r, l, { kind: 'bodyS', size: 14 });
    txt(r, val, { kind: 'bodyS', size: 14, color: 'accent' });
    slider(s, v, { w: 326 });
    if (hint) txt(s, hint, { size: 12, color: 'ink-muted', w: 'fill', lh: 1.3 });
  }
  button(f, run ? 'Danger' : 'Primary', run ? 'Stop · take over' : 'Start ' + m.name, run ? 'stop' : 'play', { w: 'fill', h: 56, key: run ? 'brains_' + key : 'brains_' + key + '_run' });
  if (run) {
    const s = al(f, { name: 'Running', dir: 'H', gap: 8, align: 'center' });
    dot(s, { w: 8, fill: 'info' });
    txt(s, 'Copper is thinking for itself. Tap Stop to take over.', { kind: 'bodyS', size: 13, color: 'info' });
  }
  spacer(f);
  const n = al(f, { name: 'IDE note', dir: 'H', gap: 12, pad: [12, 14, 12, 14], radius: 18, fill: 'surface-2', w: 'fill', align: 'center' });
  icon(n, 'code', 28, 'accent');
  const s = 'This brain is the ' + m.name + ' example in RoboCore IDE. Open it, change it, make it yours.';
  txt(n, s, { size: 13, color: 'ink-soft', w: 'fill', lh: 1.4, bold: [[18, 18 + m.name.length]] });
  return f;
}

// ---------------------------------------------------------------- Party
const PARTY_COLOURS = [['Yellow', 'led/yellow'], ['Orange', 'led/orange'], ['Red', 'led/red'], ['Pink', 'led/pink'], ['Purple', 'led/purple'], ['Blue', 'led/blue'], ['Teal', 'led/teal'], ['White', 'led/white']];
function buildParty(st = {}) {
  const colour = st.colour || 'Yellow', led = PARTY_COLOURS.find(c => c[0] === colour)[1];
  const f = screen(st.dance ? 'Party · Dancing' : (st.note ? 'Party · Piano' : (colour !== 'Yellow' ? 'Party · ' + colour : 'Party')));
  topBar(f, 'Party', 'Light, buzzer and dance moves', { led });
  const stage = robotStage(f, { h: 156, led, imgW: 200, imgY: st.dance ? 2 : 10, rotation: st.dance ? 6 : 0, glowW: 320, glowH: 160, glowY: 8 });
  if (st.note) { const b = al(stage, { name: 'Note', dir: 'H', pad: [6, 10, 6, 10], radius: 10, fill: 'ink', x: 316, y: 14 }); head(b, 'C', 18, { color: 'on-accent' }); }
  if (st.dance) { const b = al(stage, { name: 'Dancing', dir: 'H', pad: [6, 10, 6, 10], radius: 10, fill: 'accent', x: 14, y: 14 }); head(b, 'Dance party!', 16, { color: 'on-accent' }); }

  const lc = al(f, { name: 'Light colour', gap: 8, w: 'fill' });
  sectionLabel(lc, 'palette', 'Light colour');
  const sw = al(lc, { name: 'Swatches', dir: 'H', wrap: true, gap: 6, w: 'fill' });
  for (const [name, tok] of PARTY_COLOURS) {
    const on = name === colour;
    const s = rect(sw, { name: name, w: 84, h: 44, radius: 14, fill: tok, stroke: on ? 'ink' : null, strokeW: 3 });
    if (!on) go(s, { Pink: 'party_pink', Teal: 'party_teal' }[name] || 'party');
  }
  const pc = al(f, { name: 'Buzzer piano', gap: 8, w: 'fill' });
  sectionLabel(pc, 'music-notes', 'Buzzer piano');
  const keys = al(pc, { name: 'Keys', dir: 'H', gap: 4, w: 'fill' });
  for (const n of ['C', 'D', 'E', 'F', 'G', 'A', 'B', 'C']) {
    const on = st.note && n === 'C' && keys.children.length === 0;
    const kf = al(keys, { name: 'Key ' + n, h: 124, grow: true, fill: on ? 'accent' : 'ink', justify: 'end', align: 'center', pad: [0, 0, 10, 0] });
    kf.topLeftRadius = 0; kf.topRightRadius = 0; kf.bottomLeftRadius = 12; kf.bottomRightRadius = 12;
    head(kf, n, 15, { color: 'on-accent' });
    if (!st.note) go(kf, 'party_note');
  }
  const tunes = al(f, { name: 'Melodies', dir: 'H', wrap: true, gap: 10, w: 'fill' });
  for (const t of ['Power up', 'Victory', 'Siren', 'Giggle']) {
    const b = al(tunes, { name: t, dir: 'H', w: COL2, h: 48, radius: 16, fill: 'block/light', justify: 'center', align: 'center' });
    head(b, t, 17, { color: 'label' });
  }
  spacer(f);
  button(f, 'Primary', st.dance ? 'Dancing…' : 'Dance party!', 'confetti', { w: 'fill', h: 56, key: st.dance ? null : 'party_dance' });
  return f;
}

// ---------------------------------------------------------------- Missions
function buildMissions() {
  const f = screen('Missions');
  topBar(f, 'Missions', 'Earn stars, level up, beat your class', { noPill: true });
  const lv = al(f, { name: 'Level', gap: 12, pad: [14, 16, 14, 16], radius: 22, fill: 'accent', w: 'fill' });
  const lh = al(lv, { name: 'Header', dir: 'H', w: 'fill', justify: 'between', align: 'end' });
  head(lh, 'Level 3 · Explorer', 24, { color: 'on-accent' });
  txt(lh, '340 / 500 stars', { kind: 'bodyS', size: 13, color: 'on-accent' });
  const bar = box(lv, { name: 'Progress', w: 'fill', h: 8, radius: 4, fill: '#1B2A41', fillOpacity: 0.2 });
  rect(bar, { w: 221, h: 8, radius: 4, fill: 'on-accent', x: 0, y: 0, name: 'Done' });
  const bd = al(lv, { name: 'Badges', dir: 'H', w: 'fill', justify: 'between' });
  for (const [n, ic, earned] of [['Driver', 'steering-wheel', true], ['Digger', 'shovel', true], ['Artist', 'path', false], ['Scientist', 'target', false]]) {
    const b = al(bd, { name: 'Badge · ' + n, gap: 5, align: 'center', w: 72 });
    const c = al(b, { name: 'Medal', dir: 'H', w: 48, h: 48, radius: 24, fill: earned ? 'on-accent' : '#1B2A41', fillOpacity: earned ? 1 : 0.18, justify: 'center', align: 'center' });
    icon(c, ic, 24, earned ? 'accent' : 'on-accent');
    head(b, n, 13, { color: 'on-accent' });
  }
  const list = al(f, { name: 'Missions', gap: 8, w: 'fill' });
  const MISSIONS = [
    [1, 'Park in the box', 'Drive', 'block/movement', 3, 'done'],
    [2, 'Bottle-top delivery', 'Dig', 'block/motors', 2, 'done'],
    [3, 'Draw a perfect square', 'Draw & Drive', 'block/variables', 0, 'play'],
    [4, 'Escape the maze', 'Radar', 'block/sensors', 0, 'locked'],
    [5, 'Follow the Copperbelt track', 'Brains · print the track mat', 'block/control', 0, 'locked'],
    [6, 'Teach Copper a new trick', 'RoboCore IDE', 'block/operators', 0, 'locked'],
  ];
  for (const [n, title, mode, colour, stars, state] of MISSIONS) {
    const r = al(list, { name: 'Mission ' + n, dir: 'H', gap: 12, pad: [0, 12, 0, 12], h: 58, w: 'fill', radius: 16, fill: 'surface', align: 'center', stroke: state === 'play' ? 'accent' : null, strokeW: 2, opacity: state === 'locked' ? 0.6 : 1 });
    const num = al(r, { name: 'Number', dir: 'H', w: 34, h: 34, radius: 11, fill: colour, justify: 'center', align: 'center' });
    head(num, String(n), 17, { color: 'label' });
    const mid = al(r, { name: 'Text', gap: 4, grow: true });
    head(mid, title, 17);
    const meta = al(mid, { name: 'Meta', dir: 'H', gap: 6, align: 'center' });
    txt(meta, mode, { size: 12, color: 'ink-muted' });
    for (let i = 0; i < 3; i++) icon(meta, 'star', 12, i < stars ? 'accent' : 'ink-muted');
    if (state === 'play') { const p = al(r, { name: 'Play', dir: 'H', h: 36, pad: [0, 14, 0, 14], radius: 12, fill: 'accent', align: 'center' }); head(p, 'Play', 15, { color: 'on-accent' }); go(p, 'draw'); }
    else if (state === 'done') txt(r, 'DONE', { kind: 'display', size: 14, color: 'info' });
    else icon(r, 'lock-simple', 20, 'ink-muted', { name: 'Locked' });
  }
  spacer(f);
  const cb = al(f, { name: 'Class challenge', gap: 10, pad: [14, 16, 14, 16], radius: 20, fill: 'surface', w: 'fill' });
  const ch = al(cb, { name: 'Header', dir: 'H', w: 'fill', justify: 'between', align: 'end' });
  head(ch, 'Class 7B challenge', 18);
  txt(ch, 'this week', { size: 12, color: 'ink-muted' });
  for (const [n, p, w, c] of [['Copper', 340, 1, 'led/yellow'], ['Kafue', 295, 0.87, 'led/blue'], ['Zambezi', 260, 0.76, 'led/teal']]) {
    const r = al(cb, { name: n, dir: 'H', gap: 10, w: 'fill', align: 'center' });
    txt(r, n, { kind: 'bodyS', size: 14, w: 64 });
    const b = box(r, { name: 'Bar', w: 'fill', h: 10, radius: 5, fill: 'ink', fillOpacity: 0.1, grow: true });
    rect(b, { w: Math.round(200 * w), h: 10, radius: 5, fill: c, x: 0, y: 0 });
    txt(r, String(p), { kind: 'bodyS', size: 14, w: 32, align: 'RIGHT' });
  }
  return f;
}

// ---------------------------------------------------------------- My Pad
function buildPad(st = {}) {
  const edit = !!st.edit, last = st.last || '';
  const f = screen(edit ? 'My Pad · Editing' : (last ? 'My Pad · Sent ' + last : 'My Pad'));
  const top = al(f, { name: 'Top bar', dir: 'H', gap: 12, w: 'fill', align: 'center' });
  iconButton(top, 'caret-left', { name: 'Back', key: 'home' });
  const tt = al(top, { name: 'Titles', gap: 2, grow: true });
  head(tt, 'My Pad', 28);
  txt(tt, 'Your buttons. You code what they do.', { size: 13, color: 'ink-muted', w: 'fill' });
  const eb = al(top, { name: 'Edit', dir: 'H', gap: 6, h: 40, pad: [0, 12, 0, 12], radius: 12, fill: edit ? 'accent' : 'surface-2', align: 'center' });
  icon(eb, 'sliders-horizontal', 16, edit ? 'on-accent' : 'ink');
  head(eb, edit ? 'Done' : 'Edit', 14, { color: edit ? 'on-accent' : 'ink' });
  go(eb, edit ? 'pad' : 'pad_edit');

  const pad = al(f, { name: 'Pad', dir: 'H', wrap: true, gap: 12, pad: 14, w: 'fill', fill: 'surface', radius: 22 });
  const dash = (n) => { if (edit) { n.strokes = [paint('ink', 0.6)]; n.strokeWeight = 2; n.dashPattern = [6, 4]; } return n; };
  for (const [k, fill, ink] of [['A', 'accent', 'on-accent'], ['B', 'block/movement', 'label']]) {
    const b = dash(al(pad, { name: 'Button ' + k, dir: 'H', w: 158, h: 104, radius: 24, fill, justify: 'center', align: 'center' }));
    txt(b, k, { kind: 'display', size: 52, color: ink });
    if (!edit) go(b, 'pad_' + k.toLowerCase());
  }
  const sl = dash(al(pad, { name: 'Slider · Arm', gap: 4, pad: [10, 14, 10, 14], radius: 18, fill: 'surface-2', w: 328 }));
  const sh = al(sl, { name: 'Label', dir: 'H', w: 'fill', justify: 'between' });
  head(sh, 'Slider: Arm', 16);
  txt(sh, '40', { kind: 'display', size: 16, color: 'accent' });
  slider(sl, 0.4, { w: 300 });
  dash(actionTile(pad, 'speaker-high', 'Honk', 'block/light', { w: 158, h: 76, icon: 26 }));
  const dt = dash(al(pad, { name: 'Display · Distance', w: 158, h: 76, radius: 20, fill: 'block/sensors', justify: 'center', align: 'center', gap: 4 }));
  label(dt, 'Distance', { color: 'label' });
  txt(dt, (last === 'B' ? 78 : 34) + ' cm', { kind: 'display', size: 30, color: 'label' });
  if (edit) {
    const add = al(pad, { name: 'Add control', dir: 'H', gap: 8, w: 328, h: 52, radius: 18, stroke: 'ink', strokeOpacity: 0.4, strokeW: 2, dash: [6, 4], justify: 'center', align: 'center' });
    icon(add, 'plus', 20, 'ink');
    head(add, 'Add a button, slider, joystick or display', 15);
  }
  const lg = al(f, { name: 'Log', dir: 'H', gap: 8, align: 'center', w: 'fill' });
  dot(lg, { w: 8, fill: 'info' });
  txt(lg, { A: 'Sent A · Copper plays Victory', B: 'Sent B · Copper turns right 90°' }[last] || (edit ? 'Drag controls to move them. Tap one to rename it.' : 'Press a button. Copper does what your code says.'), { kind: 'bodyS', size: 14, color: 'ink-soft', w: 'fill' });
  spacer(f);
  const ide = al(f, { name: 'In RoboCore IDE', gap: 8, pad: 14, w: 'fill', fill: 'surface', radius: 22 });
  const ih = al(ide, { name: 'Header', dir: 'H', gap: 8, align: 'center' });
  icon(ih, 'code', 20, 'accent');
  head(ih, 'What they do, in RoboCore IDE', 18);
  const ROWS = [
    ['A', 'when app button A pressed', 'play melody victory', 'Light'],
    ['B', 'when app button B pressed', 'turn right for 90°', 'Movement'],
    ['Arm', 'when slider Arm changes', 'set servo 1 to (slider)', 'Motors'],
    ['Honk', 'when app button Honk pressed', 'play beep C5', 'Light'],
    ['Distance', 'forever', 'show distance (cm) on app', 'Sensors'],
  ];
  for (const [k, when, does, cat] of ROWS) {
    const r = al(ide, { name: 'Program · ' + k, dir: 'H', gap: 6, pad: 4, radius: 10, align: 'center', stroke: k === last ? 'ink' : null, strokeW: 2 });
    const hat = block(r, 'Events', when);
    try { hat.bottomLeftRadius = 2; } catch (e) { /* override not allowed: keep the chip shape */ }
    block(r, cat, does);
    for (const b of r.children) {
      const t = b.findOne(n => n.type === 'TEXT'); if (t) t.fontSize = 12;
      try { b.paddingLeft = b.paddingRight = 9; b.paddingTop = b.paddingBottom = 6; } catch (e) { /* keep the component padding */ }
    }
  }
  txt(ide, 'New App blocks for the IDE. Change a block, upload, and your pad does something new.', { size: 12, color: 'ink-muted', w: 'fill', lh: 1.35 });
  return f;
}
