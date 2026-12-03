// ============================================================================
// Screens, part 1: Find your robot, Home, Drive, Dig, Draw & Drive.
// Each builder takes a state object and returns one 390 × 844 frame; states become
// separate frames that the prototype links between (Starter plan: no prototype variables).
// ============================================================================

function screen(name) {
  const f = figma.createFrame();
  f.name = name;
  f.resize(390, 844);
  f.layoutMode = 'VERTICAL';
  f.itemSpacing = 14;
  f.paddingTop = f.paddingBottom = f.paddingLeft = f.paddingRight = 16;
  f.primaryAxisSizingMode = 'FIXED'; f.counterAxisSizingMode = 'FIXED';
  f.fills = [paint('bg')];
  f.clipsContent = true;
  REPORT.counts.screens = (REPORT.counts.screens || 0) + 1;
  return f;
}
function svgArt(parent, svg, o = {}) {
  const n = figma.createNodeFromSvg(svg);
  n.name = o.name || 'Drawing';
  n.fills = [];
  if (parent) parent.appendChild(n);
  if (o.scale) n.rescale(o.scale);
  return absolute(n, o);
}
const rot = (p, c, deg) => { const t = deg * Math.PI / 180, dx = p[0] - c[0], dy = p[1] - c[1]; return [c[0] + dx * Math.cos(t) - dy * Math.sin(t), c[1] + dx * Math.sin(t) + dy * Math.cos(t)]; };
const pts = (list) => list.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');

// ---------------------------------------------------------------- Find your robot
const ROBOTS = [
  { name: 'Kafue', led: 'led/blue', batt: 64, bars: 2 },
  { name: 'Copper', led: 'led/yellow', batt: 82, bars: 3 },
  { name: 'Zambezi', led: 'led/teal', batt: 91, bars: 2 },
  { name: 'Luangwa', led: 'led/purple', batt: 40, bars: 1 },
];
function buildConnect(st = {}) {
  const wifi = st.tab === 'wifi';
  const f = screen(wifi ? 'Find your robot · Wi-Fi' : (st.shaken ? 'Find your robot · Shaken' : 'Find your robot'));
  f.paddingTop = 20;
  contourLines(f, 390, 844, 'ink', 0.08, { zoom: 2, x: 0, y: 0 });
  const t = al(f, { name: 'Title', gap: 6, w: 'fill' });
  head(t, 'Find your robot', 34);
  txt(t, 'Switch your robot on. It glows when it is ready to pair.', { size: 15, color: 'ink-muted', w: 'fill', lh: 1.4 });
  segmented(f, [
    { label: 'Bluetooth', icon: 'bluetooth', on: !wifi, key: 'connect' },
    { label: 'Wi-Fi', icon: 'wifi-high', on: wifi, key: 'connect_wifi' },
  ], { name: 'Connection type' });
  if (!wifi) {
    const card = al(f, { name: 'Shake card', dir: 'H', gap: 16, pad: 14, w: 'fill', fill: 'surface', radius: 22, align: 'center' });
    const ring = box(card, { name: 'Scanning', w: 84, h: 84, clip: false });
    dot(ring, { w: 84, x: 0, y: 0, stroke: 'bluetooth', strokeW: 2, strokeOpacity: 0.35 });
    dot(ring, { w: 62, x: 11, y: 11, stroke: 'bluetooth', strokeW: 2, strokeOpacity: 0.7 });
    const c = al(ring, { name: 'Phone', dir: 'H', w: 40, h: 40, radius: 20, fill: 'block/movement', justify: 'center', align: 'center', x: 22, y: 22 });
    icon(c, 'vibrate', 22, 'label');
    const tx = al(card, { name: 'Text', gap: 4, grow: true });
    head(tx, 'Shake your robot', 20);
    txt(tx, 'It flashes its light and jumps to the top of the list.', { size: 14, color: 'ink-soft', w: 'fill', lh: 1.35 });
    const tb = al(tx, { name: 'Try it', dir: 'H', h: 36, pad: [0, 14, 0, 14], radius: 10, fill: 'accent', align: 'center' });
    tb.paddingTop = 0;
    head(tb, st.shaken ? 'Shake again' : 'Try it', 15, { color: 'on-accent' });
    go(tb, st.shaken ? 'connect' : 'connect_shaken');
    const hr = al(f, { name: 'Robots nearby', dir: 'H', w: 'fill', justify: 'between', align: 'center' });
    head(hr, 'Robots nearby', 18, { ls: 4 });
    txt(hr, 'Searching…', { size: 13, color: 'ink-muted' });
    const list = al(f, { name: 'Robot list', gap: 10, w: 'fill' });
    const order = st.shaken ? [ROBOTS[1], ROBOTS[0], ROBOTS[2], ROBOTS[3]] : ROBOTS;
    for (const r of order) {
      const found = st.shaken && r.name === 'Copper';
      const row = al(list, { name: 'Robot · ' + r.name, dir: 'H', gap: 14, pad: [0, 14, 0, 14], h: 70, w: 'fill', radius: 18, fill: 'surface', align: 'center', stroke: found ? 'accent' : 'ink', strokeOpacity: found ? 1 : 0.08, strokeW: 2 });
      const d = dot(row, { w: 18, fill: r.led, name: 'Light' });
      if (found) d.effects = [{ type: 'DROP_SHADOW', color: Object.assign(hexToRgb(HEX['accent']), { a: 0.7 }), offset: { x: 0, y: 0 }, radius: 14, spread: 3, visible: true, blendMode: 'NORMAL' }];
      const mid = al(row, { name: 'Name', gap: 4, grow: true });
      const nm = al(mid, { name: 'Name row', dir: 'H', gap: 8, align: 'center' });
      head(nm, r.name, 22);
      if (found) { const tag = al(nm, { name: "That's yours", dir: 'H', pad: [3, 8, 3, 8], radius: 999, fill: 'accent' }); txt(tag, "That's yours!", { kind: 'bodyB', size: 12, color: 'on-accent' }); }
      txt(mid, 'RoboCore · battery ' + r.batt + '%', { size: 13, color: 'ink-muted' });
      const bars = al(row, { name: 'Signal ' + r.bars + ' of 3', dir: 'H', gap: 3, align: 'end', h: 16 });
      [6, 11, 16].forEach((h, i) => rect(bars, { w: 4, h, radius: 2, fill: 'ink', fillOpacity: i < r.bars ? 1 : 0.25 }));
      go(row, 'home');
    }
  } else {
    const card = al(f, { name: 'Browser steps', gap: 16, pad: 18, w: 'fill', fill: 'surface', radius: 22 });
    head(card, 'No app? Use any browser', 22);
    const steps = [
      'Hold the USER button for 3 seconds. The light turns blue: Wi-Fi mode.',
      'Join the Wi-Fi called RoboCore-Copper. The password is on the sticker under the robot.',
      'Open this address in the browser. The remote loads straight from the robot.',
    ];
    steps.forEach((s, i) => {
      const r = al(card, { name: 'Step ' + (i + 1), dir: 'H', gap: 12, w: 'fill' });
      const n = al(r, { name: 'Number', dir: 'H', w: 30, h: 30, radius: 15, fill: 'accent', justify: 'center', align: 'center' });
      head(n, String(i + 1), 16, { color: 'on-accent' });
      const k = s.indexOf('RoboCore-Copper');
      txt(r, s, { size: 15, w: 'fill', lh: 1.4, bold: k >= 0 ? [[k, k + 15]] : null });
    });
    const ar = al(card, { name: 'Address row', dir: 'H', pad: [0, 0, 0, 42] });
    const addr = al(ar, { name: 'Address', dir: 'H', pad: [10, 16, 10, 16], radius: 12, fill: 'deep' });
    txt(addr, '192.168.4.1', { kind: 'display', size: 24, color: 'accent', ls: 6 });
    const note = al(f, { name: 'Note', pad: [14, 16, 14, 16], radius: 18, fill: 'surface-2', w: 'fill' });
    txt(note, "While your phone is on the robot's Wi-Fi it has no internet. Bluetooth keeps you online, so the app uses Bluetooth first.", { size: 14, color: 'ink-soft', w: 'fill', lh: 1.45 });
    button(f, 'Primary', "I've joined RoboCore-Copper", null, { w: 'fill', key: 'home' });
  }
  spacer(f);
  const pr = al(f, { name: 'Practice', dir: 'H', w: 'fill', justify: 'center', pad: [12, 0, 12, 0] });
  go(txt(pr, 'No robot yet? Try practice mode', { kind: 'bodyS', size: 15, color: 'accent' }), 'home');
  return f;
}

// ---------------------------------------------------------------- Home
const MOODS = {
  happy: { name: 'Happy', line: 'Ready to roll! Tap a game.', led: 'led/yellow', next: 'home_curious' },
  curious: { name: 'Curious', line: 'Something is 34 cm ahead. Explore?', led: 'led/teal', next: 'home_ticklish' },
  ticklish: { name: 'Ticklish', line: 'Hee hee! You picked me up!', led: 'led/pink', next: 'home_dizzy' },
  dizzy: { name: 'Dizzy', line: 'Whoa! Who shook me?', led: 'led/purple', next: 'home' },
};
function buildHome(st = {}) {
  const m = MOODS[st.mood || 'happy'];
  const f = screen(st.stopped ? 'Home · Stopped' : (st.mood && st.mood !== 'happy' ? 'Home · ' + m.name : 'Home'));
  const top = al(f, { name: 'Header', dir: 'H', w: 'fill', h: 44, justify: 'between', align: 'center' });
  txtRun(top, 'RoboCore Play', 'Play', 'accent', { kind: 'display', size: 30, upper: true, name: 'RoboCore Play' });
  const pill = al(top, { name: 'Connection', dir: 'H', gap: 8, h: 40, pad: [0, 14, 0, 14], radius: 20, fill: 'surface-2', align: 'center' });
  icon(pill, 'bluetooth', 16, 'bluetooth');
  txt(pill, 'Copper', { kind: 'bodyS', size: 14 });
  icon(pill, 'battery-high', 20, 'ink');
  go(pill, 'connect');

  const hero = box(f, { name: 'Robot card', w: 'fill', h: 204, radius: 26, fill: 'surface' });
  contourLines(hero, W, 204, 'ink', 0.13, { zoom: 1.7, dx: 40, dy: 60 });
  glow(hero, m.led, { w: 250, h: 150, x: 118, y: 54, alpha: 0.55 });
  go(imageRect(hero, 'robot-iso.png', { w: 240, x: 144, y: 52, name: 'Robot render (tap to tickle)' }), st.stopped ? 'home' : m.next);
  label(hero, 'Your robot', { x: 18, y: 18, size: 11, ls: 14 });
  head(hero, 'Copper', 44, { x: 18, y: 33 });
  const mp = al(hero, { name: 'Mood', dir: 'H', gap: 7, pad: [5, 10, 5, 10], radius: 999, fill: 'surface-2', align: 'center', x: 18, y: 84 });
  dot(mp, { w: 10, fill: m.led });
  txt(mp, m.name, { kind: 'bodyS', size: 13 });
  const stats = al(hero, { name: 'Readings', gap: 4, x: 18, y: 130 });
  for (const s of ['Battery 82%', '34 cm clear ahead', 'Sitting flat']) txt(stats, s, { size: 13, color: 'ink-soft' });
  const bub = al(hero, { name: 'Speech bubble', dir: 'H', pad: [8, 12, 8, 12], fill: 'ink', radius: 14, x: 176, y: 14 });
  bub.bottomRightRadius = 4;
  txt(bub, st.stopped ? 'Stopped. Motors off.' : m.line, { kind: 'bodyS', size: 13, color: 'on-accent', w: 144, lh: 1.3 });

  const mi = al(f, { name: 'Missions', dir: 'H', h: 80, w: 'fill', pad: [0, 16, 0, 16], gap: 12, align: 'center', radius: 22, fill: 'accent' });
  const mc = al(mi, { name: 'Icon chip', dir: 'H', w: 46, h: 46, radius: 14, fill: 'on-accent', justify: 'center', align: 'center' });
  icon(mc, 'trophy', 26, 'accent');
  const mt = al(mi, { name: 'Text', gap: 6, grow: true });
  head(mt, 'Missions', 22, { color: 'on-accent' });
  txt(mt, 'Mission 3 of 12: draw a perfect square', { kind: 'bodyS', size: 13, color: 'on-accent', w: 'fill' });
  const bar = box(mt, { name: 'Progress', w: 'fill', h: 6, radius: 3, fill: '#1B2A41', fillOpacity: 0.2 });
  rect(bar, { w: 54, h: 6, radius: 3, fill: 'on-accent', x: 0, y: 0, name: 'Done' });
  head(mi, 'Play', 16, { color: 'on-accent' });
  go(mi, 'missions');

  const grid = al(f, { name: 'Games', dir: 'H', wrap: true, gap: 12, w: 'fill' });
  tile(grid, 'Drive', 'Joystick, tilt, horn', 'steering-wheel', 'block/movement', 'drive');
  tile(grid, 'Dig', 'Lift and gripper', 'shovel', 'block/motors', 'dig');
  tile(grid, 'Draw & Drive', 'Draw a path, it follows', 'path', 'block/variables', 'draw');
  tile(grid, 'Radar', 'Map the room', 'target', 'block/sensors', 'radar');
  tile(grid, 'Brains', 'Follow, dodge, sumo', 'brain', 'block/control', 'brains_line');
  tile(grid, 'Party', 'Lights, tunes, dance', 'confetti', 'block/light', 'party');
  tile(grid, 'My Pad', 'Buttons you code', 'game-controller', 'block/operators', 'pad');
  tile(grid, 'Build', 'Step-by-step 3D', 'robot', 'block/myblocks', null);

  spacer(f);
  const br = al(f, { name: 'Bottom', dir: 'H', gap: 12, w: 'fill' });
  const stop = al(br, { name: 'Stop everything', dir: 'H', h: 54, grow: true, radius: 18, fill: 'danger', justify: 'center', align: 'center' });
  head(stop, st.stopped ? 'Stopped · tap to wake' : 'Stop everything', 20, { color: '#FFFFFF', ls: 4 });
  go(stop, st.stopped ? 'home' : 'home_stopped');
  iconButton(br, 'bell-ringing', { size: 54, icon: 26, ink: 'accent', name: 'Horn' });
  return f;
}

// ---------------------------------------------------------------- Drive
function tri(parent, x, y, down) {
  const svg = '<svg width="14" height="9" viewBox="0 0 14 9" xmlns="http://www.w3.org/2000/svg"><polygon points="' + (down ? '0,0 14,0 7,9' : '0,9 7,0 14,9') + '" fill="#F6EFE0"/></svg>';
  const n = svgArt(parent, svg, { x, y, name: down ? 'Arrow down' : 'Arrow up' });
  for (const v of n.findAll(q => q.type === 'VECTOR')) v.fills = [paint('ink', 0.4)];
  return n;
}
function buildDrive(st = {}) {
  const fwd = !!st.forward;
  const f = screen(fwd ? 'Drive · Full speed ahead' : (st.honk ? 'Drive · Horn' : 'Drive'));
  topBar(f, 'Drive', 'Joystick, tilt and horn');
  const dist = fwd ? 26 : 120, lit = fwd ? 6 : 1;
  const son = al(f, { name: 'Bumper sonar', gap: 10, pad: [12, 14, 12, 14], w: 'fill', fill: 'surface', radius: 20 });
  const sr = al(son, { name: 'Header', dir: 'H', w: 'fill', justify: 'between', align: 'center' });
  label(sr, 'Bumper sonar');
  txt(sr, fwd ? 'Beep beep! Too close' : 'All clear', { kind: 'bodyS', size: 14, color: fwd ? 'warn' : 'info' });
  const sv = al(son, { name: 'Reading', dir: 'H', gap: 12, w: 'fill', align: 'center' });
  const dv = al(sv, { name: 'Distance', w: 92 });
  txt(dv, dist + ' cm', { kind: 'display', size: 34 });
  const segs = al(sv, { name: 'Segments', dir: 'H', gap: 5, grow: true });
  ['led/teal', 'led/teal', 'accent', 'accent', 'led/orange', 'led/orange'].forEach((c, i) => rect(segs, { w: 'fill', h: 14, radius: 4, fill: i < lit ? c : 'ink', fillOpacity: i < lit ? 1 : 0.12, name: 'Segment ' + (i + 1) }));

  const stage = robotStage(f, { h: 210, led: 'led/yellow', glowY: 48 });
  if (st.honk) { const b = al(stage, { name: 'Beep bubble', dir: 'H', pad: [8, 14, 8, 14], radius: 14, fill: 'accent', x: 124, y: 14 }); head(b, 'Beep beep!', 20, { color: 'on-accent' }); }
  const lc = al(stage, { name: 'Light chip', dir: 'H', pad: [6, 10, 6, 10], radius: 10, fill: 'surface-2', x: 252, y: 168 });
  txt(lc, 'Light: yellow', { kind: 'bodyS', size: 13 });

  const SPEEDS = [['Slow', 'person-simple-walk'], ['Fast', 'rabbit'], ['Turbo', 'lightning']];
  segmented(f, SPEEDS.map(([l, ic]) => ({ label: l, icon: ic, on: l === (fwd ? 'Turbo' : 'Fast') })), { name: 'Speed', h: 42, size: 16, gap: 6 });

  const ctl = al(f, { name: 'Controls', dir: 'H', gap: 16, w: 'fill', align: 'center' });
  const joy = box(ctl, { name: 'Joystick', w: 168, h: 168, radius: 84, fill: 'surface-2', stroke: 'ink', strokeOpacity: 0.14, strokeW: 2 });
  tri(joy, 77, 10, false); tri(joy, 77, 149, true);
  dot(joy, { name: 'Knob', w: 68, x: 50, y: fwd ? 4 : 50, fill: 'accent', shadow: 0.35 });
  go(joy, fwd ? 'drive' : 'drive_forward');
  const bg = al(ctl, { name: 'Buttons', gap: 12, grow: true });
  const r1 = al(bg, { name: 'Row 1', dir: 'H', gap: 12, w: 'fill' });
  actionTile(r1, 'bell-ringing', 'Horn', 'block/movement', { grow: true, key: st.honk ? 'drive' : 'drive_honk' });
  actionTile(r1, 'lightbulb', 'Lights', 'block/light', { grow: true });
  const r2 = al(bg, { name: 'Row 2', dir: 'H', gap: 12, w: 'fill' });
  actionTile(r2, 'arrow-clockwise', 'Spin 360°', 'block/sensors', { grow: true });
  actionTile(r2, 'device-mobile', 'Tilt drive', 'block/operators', { grow: true });

  const rd = al(f, { name: 'Wheels', dir: 'H', w: 'fill', justify: 'between', pad: [12, 14, 12, 14], radius: 16, fill: 'surface' });
  const pct = fwd ? '100%' : '0%';
  txtRun(rd, 'Left wheel ' + pct, pct, 'accent', { kind: 'bodyS', size: 14 });
  txtRun(rd, 'Right wheel ' + pct, pct, 'accent', { kind: 'bodyS', size: 14 });
  return f;
}

// ---------------------------------------------------------------- Dig
// the V3 robot's parallel lift, side view: both links turn about the frame pivots P1 / P2, the gripper head stays level
function liftGeom(lift, grip) {
  const a = lift * Math.PI / 180, L = 112, d = [Math.cos(a), -Math.sin(a)];
  const P1 = [140, 114], P2 = [142, 134];
  const H1 = [P1[0] + L * d[0], P1[1] + L * d[1]], H2 = [P2[0] + L * d[0], P2[1] + L * d[1]];
  return { P1, P2, H1, H2, hx: H1[0], hm: (H1[1] + H2[1]) / 2, gap: 2 + grip * 0.3 };
}
function liftSvg(lift, grip) {
  const g = liftGeom(lift, grip), f = (v) => v.toFixed(1);
  const line = (p, q) => '<line x1="' + f(p[0]) + '" y1="' + f(p[1]) + '" x2="' + f(q[0]) + '" y2="' + f(q[1]) + '" stroke="#F2B01E" stroke-width="9" stroke-linecap="round"/>';
  const bolt = (p) => '<circle cx="' + f(p[0]) + '" cy="' + f(p[1]) + '" r="3.5" fill="#C4C6C9"/>';
  const rect = (x, y, w, h, fill, extra) => '<rect x="' + f(x) + '" y="' + f(y) + '" width="' + f(w) + '" height="' + f(h) + '" rx="3" fill="' + fill + '"' + (extra || '') + '/>';
  const jx = g.hx + 20;
  return '<svg width="326" height="230" viewBox="0 0 326 230" xmlns="http://www.w3.org/2000/svg">' +
    '<line x1="0" y1="220" x2="326" y2="220" stroke="#F6EFE0" stroke-opacity="0.25" stroke-width="2" stroke-dasharray="6 6"/>' +
    '<path d="M74 148 V118 H108 V148" fill="none" stroke="#F7F1E3" stroke-width="6" stroke-linejoin="round"/>' +
    '<rect x="16" y="140" width="46" height="9" rx="2" fill="#F7F1E3"/>' +
    '<rect x="14" y="148" width="142" height="48" rx="8" fill="#2E4A73" stroke="#4D6C9C" stroke-width="2"/>' +
    '<polygon points="126,148 158,148 151,104 131,104" fill="#2E4A73" stroke="#4D6C9C" stroke-width="2" stroke-linejoin="round"/>' +
    '<circle cx="28" cy="212" r="7" fill="#1A1A1A" stroke="#4D6C9C" stroke-width="2"/><circle cx="144" cy="212" r="7" fill="#1A1A1A" stroke="#4D6C9C" stroke-width="2"/>' +
    '<circle cx="74" cy="198" r="21" fill="#0F1828"/><circle cx="74" cy="198" r="13" fill="#F2B01E"/><circle cx="74" cy="198" r="4" fill="#1B2A41"/>' +
    line(g.P2, g.H2) + line(g.P1, g.H1) +
    rect(g.hx - 8, g.H1[1] - 12, 30, g.H2[1] - g.H1[1] + 22, '#F7F1E3') +
    rect(g.hx - 4, g.H1[1] - 27, 20, 15, '#111114') +
    rect(jx, g.hm - g.gap - 7, 40, 7, '#F2B01E', ' stroke="#D99A0F" stroke-width="1.5"') +
    rect(jx, g.hm + g.gap, 40, 7, '#F2B01E', ' stroke="#D99A0F" stroke-width="1.5"') +
    [g.P1, g.P2, g.H1, g.H2].map(bolt).join('') + '</svg>';
}
const DIG_POSES = [[-40, 35], [-40, 0], [30, 0], [30, 35]];   // lift deg, grip: pick up, then put down
function buildDig(st = {}) {
  const lift = st.play ? 30 : 0, grip = st.play ? 0 : (st.open ? 35 : 10), open = grip > 17;
  const f = screen(st.play ? 'Dig · Playing moves' : (st.open ? 'Dig · Gripper open' : 'Dig'));
  topBar(f, 'Dig', 'Lift, grip, save moves, play them back');
  const card = box(f, { name: 'Lift', w: 'fill', h: 216, radius: 24, fill: 'surface' });
  svgArt(card, liftSvg(lift, grip), { x: 38, y: 12, scale: 200 / 230, name: 'Lift and gripper, side view' });
  const chips = al(card, { name: 'Readings', dir: 'H', gap: 8, x: 14, y: 12 });
  for (const s of ['Lift ' + lift + '°', 'Gripper ' + (open ? 'open' : 'closed')]) { const c = al(chips, { name: s, dir: 'H', pad: [6, 10, 6, 10], radius: 10, fill: 'surface-2' }); txt(c, s, { kind: 'bodyS', size: 13 }); }

  const ctl = al(f, { name: 'Lift controls', gap: 12, pad: 14, w: 'fill', fill: 'surface', radius: 20 });
  for (const [name, sub, v] of [['Lift', 'servo 1', (lift + 44) / 84], ['Gripper', 'servo 2', grip / 35]]) {
    const r = al(ctl, { name: name + ' slider', dir: 'H', gap: 10, w: 'fill', align: 'center' });
    const lb = al(r, { name: 'Label', w: 96, gap: 2 });
    head(lb, name, 16);
    txt(lb, sub, { size: 12, color: 'ink-muted' });
    slider(r, v, { w: 210, name: name });
  }
  const br = al(ctl, { name: 'Buttons', dir: 'H', gap: 10, w: 'fill' });
  button(br, 'Primary', open ? 'Close gripper' : 'Open gripper', 'hand-grabbing', { grow: true, h: 50, fill: 'block/motors', ink: 'label', key: open ? 'dig' : 'dig_open' });
  button(br, 'Primary', 'Save pose', 'record', { grow: true, h: 50 });

  const mv = al(f, { name: 'My moves', gap: 12, pad: 14, w: 'fill', fill: 'surface', radius: 20 });
  mv.layoutGrow = 1;
  const hd = al(mv, { name: 'Header', dir: 'H', w: 'fill', justify: 'between', align: 'center' });
  const ht = al(hd, { name: 'Title', gap: 3 });
  head(ht, 'My moves', 18);
  txt(ht, '4 poses: pick up and put down', { size: 12, color: 'ink-muted' });
  const hb = al(hd, { name: 'Actions', dir: 'H', gap: 8 });
  iconButton(hb, 'trash', { name: 'Clear moves' });
  button(hb, 'Primary', st.play ? 'Playing…' : 'Play', 'play', { h: 44, key: st.play ? 'dig' : 'dig_play' });
  const pl = al(mv, { name: 'Poses', dir: 'H', wrap: true, gap: 8, w: 'fill' });
  DIG_POSES.forEach(([b, c], i) => {
    const on = st.play && i === 2;
    const p = al(pl, { name: 'Pose ' + (i + 1), dir: 'H', pad: [8, 10, 8, 10], radius: 12, fill: on ? 'accent' : 'surface-2' });
    txt(p, (i + 1) + ' · ' + b + '° · ' + (c > 17 ? 'open' : 'closed'), { kind: 'bodyS', size: 13, color: on ? 'on-accent' : 'ink' });
  });
  label(mv, 'The same moves as RoboCore IDE blocks');
  const bl = al(mv, { name: 'Blocks', dir: 'H', wrap: true, gap: 6, w: 'fill' });
  for (const s of ['set servo 1 to -40°', 'set servo 2 to 35°', 'set servo 1 to -40°', 'set servo 2 to 0°', '+ 4 more']) block(bl, 'Motors', s);
  return f;
}

// ---------------------------------------------------------------- Draw & Drive
function resample(list, d) {
  if (list.length < 2) return list.slice();
  const out = [list[0]];
  let prev = list[0], acc = 0;
  for (let i = 1; i < list.length; i++) {
    const cur = list[i];
    let seg = Math.hypot(cur[0] - prev[0], cur[1] - prev[1]);
    while (acc + seg >= d && seg > 0) {
      const t = (d - acc) / seg, np = [prev[0] + (cur[0] - prev[0]) * t, prev[1] + (cur[1] - prev[1]) * t];
      out.push(np); prev = np; acc = 0;
      seg = Math.hypot(cur[0] - prev[0], cur[1] - prev[1]);
    }
    acc += seg; prev = cur;
  }
  const last = list[list.length - 1], lo = out[out.length - 1];
  if (Math.hypot(last[0] - lo[0], last[1] - lo[1]) > d * 0.4) out.push(last);
  return out;
}
// the drawing as move / turn steps: 1 unit = the 1 m pad, heading starts "up", turns of 20° or more become blocks
function drawSteps(list) {
  const rs = resample(list, 0.06), out = [];
  let heading = -90, run = 0;
  const norm = (a) => { while (a > 180) a -= 360; while (a <= -180) a += 360; return a; };
  for (let i = 1; i < rs.length; i++) {
    const dx = rs[i][0] - rs[i - 1][0], dy = rs[i][1] - rs[i - 1][1];
    const h = Math.atan2(dy, dx) * 180 / Math.PI, turn = norm(h - heading);
    if (Math.abs(turn) >= 20) {
      if (run > 0) out.push('move forward ' + Math.round(run * 100) + ' cm');
      out.push('turn ' + (turn > 0 ? 'right ' : 'left ') + Math.round(Math.abs(turn) / 5) * 5 + '°');
      heading = h; run = 0;
    }
    run += Math.hypot(dx, dy);
  }
  if (run > 0) out.push('move forward ' + Math.round(run * 100) + ' cm');
  return out;
}
const DRAW_SAMPLE = resample([[0.2, 0.85], [0.2, 0.45], [0.25, 0.32], [0.37, 0.25], [0.55, 0.25], [0.68, 0.32], [0.72, 0.45], [0.72, 0.6], [0.78, 0.72], [0.88, 0.78]], 0.02);
function buildDraw(st = {}) {
  const empty = !!st.empty, path = empty ? [] : DRAW_SAMPLE;
  const f = screen(empty ? 'Draw & Drive · Cleared' : (st.driving ? 'Draw & Drive · Driving' : (st.saved ? 'Draw & Drive · Sent to the IDE' : 'Draw & Drive')));
  f.itemSpacing = 12;
  topBar(f, 'Draw & Drive', 'Draw a path with your finger. Copper drives it.', { noPill: true });
  const cap = al(f, { name: 'Scale', dir: 'H', w: 'fill', justify: 'between' });
  txt(cap, '1 square = 10 cm', { kind: 'bodyS', size: 13, color: 'ink-muted' });
  txt(cap, 'Starts at the dot, facing up', { kind: 'bodyS', size: 13, color: 'ink-muted' });
  const pad = box(f, { name: 'Drawing pad', w: 358, h: 358, radius: 22, fill: 'surface' });
  const S = 3.58;
  let grid = '';
  for (let i = 1; i < 10; i++) grid += '<line x1="' + (i * 35.8).toFixed(1) + '" y1="0" x2="' + (i * 35.8).toFixed(1) + '" y2="358" stroke="#F6EFE0" stroke-width="1"/><line x1="0" y1="' + (i * 35.8).toFixed(1) + '" x2="358" y2="' + (i * 35.8).toFixed(1) + '" stroke="#F6EFE0" stroke-width="1"/>';
  const g = svgArt(pad, '<svg width="358" height="358" viewBox="0 0 358 358" xmlns="http://www.w3.org/2000/svg">' + grid + '</svg>', { x: 0, y: 0, name: 'Grid' });
  for (const v of g.findAll(q => q.type === 'VECTOR')) v.strokes = [paint('ink', 0.08)];
  if (!empty) {
    const P = path.map(p => [p[0] * 100 * S, p[1] * 100 * S]);
    const idx = st.driving ? Math.round(0.55 * (P.length - 1)) : 0;
    let art = '<svg width="358" height="358" viewBox="0 0 358 358" xmlns="http://www.w3.org/2000/svg">' +
      '<polyline points="' + pts(P) + '" fill="none" stroke="#F07BB6" stroke-width="6.4" stroke-linecap="round" stroke-linejoin="round"/>';
    if (st.driving) art += '<polyline points="' + pts(P.slice(0, idx + 1)) + '" fill="none" stroke="#F2B01E" stroke-width="6.4" stroke-linecap="round" stroke-linejoin="round"/>';
    art += '<circle cx="' + P[0][0].toFixed(1) + '" cy="' + P[0][1].toFixed(1) + '" r="7" fill="#F6EFE0"/>';
    const here = P[idx], nxt = P[Math.min(P.length - 1, idx + 1)];
    const hd = st.driving ? Math.atan2(nxt[1] - here[1], nxt[0] - here[0]) * 180 / Math.PI + 90 : 0;
    const T = (list) => list.map(p => rot([here[0] + p[0] * S, here[1] + p[1] * S], here, hd));
    art += '<polygon points="' + pts(T([[-4, -4.5], [4, -4.5], [4, 4.5], [-4, 4.5]])) + '" fill="#F2B01E" stroke="#142034" stroke-width="2.8"/>';
    art += '<polygon points="' + pts(T([[0, -7], [2.4, -4], [-2.4, -4]])) + '" fill="#F2B01E"/></svg>';
    svgArt(pad, art, { x: 0, y: 0, name: 'Path and robot' });
  } else {
    head(pad, 'Draw a path\nwith your finger', 22, { x: 0, y: 150, color: 'ink', colorOpacity: 0.5, align: 'CENTER', w: 358 });
  }
  const br = al(f, { name: 'Buttons', dir: 'H', gap: 10, w: 'fill' });
  iconButton(br, 'trash', { size: 54, icon: 22, name: 'Clear the drawing', key: empty ? null : 'draw_empty' });
  button(br, 'Primary', st.driving ? 'Driving…' : 'Go, Copper!', 'play', { grow: true, key: empty ? null : (st.driving ? 'draw' : 'draw_driving') });
  iconButton(br, 'code', { size: 54, icon: 22, name: 'Send to RoboCore IDE', key: empty ? null : 'draw_saved' });
  const steps = empty ? [] : drawSteps(path);
  const total = steps.filter(s => s.indexOf('move') === 0).reduce((n, s) => n + parseInt(s.replace(/\D+/g, ''), 10), 0);
  const bc = al(f, { name: 'Blocks', gap: 10, pad: 14, w: 'fill', fill: 'surface', radius: 20 });
  bc.layoutGrow = 1;
  const bh = al(bc, { name: 'Header', dir: 'H', w: 'fill', justify: 'between', align: 'center' });
  head(bh, 'Your drawing = ' + steps.length + ' blocks', 18);
  txt(bh, total + ' cm', { kind: 'bodyS', size: 13, color: 'ink-muted' });
  const chips = al(bc, { name: 'Block list', dir: 'H', wrap: true, gap: 6, w: 'fill' });
  steps.slice(0, 7).forEach(s => block(chips, 'Movement', s));
  if (steps.length > 7) block(chips, 'Movement', '+ ' + (steps.length - 7) + ' more');
  if (st.saved) {
    const t = al(bc, { name: 'Toast', pad: [10, 12, 10, 12], radius: 12, fill: 'ink', w: 'fill' });
    txt(t, 'Saved as "my-path". Open it in RoboCore IDE to change the blocks.', { kind: 'bodyS', size: 13, color: 'on-accent', w: 'fill', lh: 1.35 });
  }
  return f;
}
