// ============================================================================
// The page: header notes, the screen columns (main screen on top, its states below),
// prototype links and the flow starting point.
// ============================================================================

const COLUMNS = [
  ['1 · Find your robot', ['connect', 'connect_wifi', 'connect_shaken']],
  ['2 · Home', ['home', 'home_curious', 'home_ticklish', 'home_dizzy', 'home_stopped']],
  ['3 · Drive', ['drive', 'drive_forward', 'drive_honk']],
  ['4 · Dig', ['dig', 'dig_open', 'dig_play']],
  ['5 · Draw & Drive', ['draw', 'draw_driving', 'draw_empty', 'draw_saved']],
  ['6 · Radar', ['radar', 'radar_scanning', 'radar_route']],
  ['7 · Brains', ['brains_line', 'brains_line_run', 'brains_dodge', 'brains_dodge_run', 'brains_follow', 'brains_follow_run', 'brains_sumo', 'brains_sumo_run']],
  ['8 · Party', ['party', 'party_teal', 'party_pink', 'party_note', 'party_dance']],
  ['9 · Missions', ['missions']],
  ['10 · My Pad', ['pad', 'pad_a', 'pad_b', 'pad_edit']],
];
const BUILDERS = {
  connect: () => buildConnect(), connect_wifi: () => buildConnect({ tab: 'wifi' }), connect_shaken: () => buildConnect({ shaken: true }),
  home: () => buildHome(), home_curious: () => buildHome({ mood: 'curious' }), home_ticklish: () => buildHome({ mood: 'ticklish' }), home_dizzy: () => buildHome({ mood: 'dizzy' }), home_stopped: () => buildHome({ stopped: true }),
  drive: () => buildDrive(), drive_forward: () => buildDrive({ forward: true }), drive_honk: () => buildDrive({ honk: true }),
  dig: () => buildDig(), dig_open: () => buildDig({ open: true }), dig_play: () => buildDig({ play: true }),
  draw: () => buildDraw(), draw_driving: () => buildDraw({ driving: true }), draw_empty: () => buildDraw({ empty: true }), draw_saved: () => buildDraw({ saved: true }),
  radar: () => buildRadar(), radar_scanning: () => buildRadar({ scanning: true }), radar_route: () => buildRadar({ route: true }),
  brains_line: () => buildBrains({ mode: 'line' }), brains_line_run: () => buildBrains({ mode: 'line', running: true }),
  brains_dodge: () => buildBrains({ mode: 'dodge' }), brains_dodge_run: () => buildBrains({ mode: 'dodge', running: true }),
  brains_follow: () => buildBrains({ mode: 'follow' }), brains_follow_run: () => buildBrains({ mode: 'follow', running: true }),
  brains_sumo: () => buildBrains({ mode: 'sumo' }), brains_sumo_run: () => buildBrains({ mode: 'sumo', running: true }),
  party: () => buildParty(), party_teal: () => buildParty({ colour: 'Teal' }), party_pink: () => buildParty({ colour: 'Pink' }), party_note: () => buildParty({ note: true }), party_dance: () => buildParty({ dance: true }),
  missions: () => buildMissions(),
  pad: () => buildPad(), pad_a: () => buildPad({ last: 'A' }), pad_b: () => buildPad({ last: 'B' }), pad_edit: () => buildPad({ edit: true }),
};
// timed returns: [from, to, ms]
const TIMED = [['radar_scanning', 'radar', 2200], ['party_note', 'party', 700], ['party_dance', 'party', 3200], ['drive_honk', 'drive', 900], ['pad_a', 'pad', 2600], ['pad_b', 'pad', 2600]];

const NOTES = [
  ['What we take from ELEGOO', 'ELEGOO\'s ElegooKit app drives their robot cars: a joystick remote, one-tap auto modes (line tracking, obstacle avoidance, follow), block coding, assembly steps and a DIY pad of custom buttons, over Wi-Fi or Bluetooth.\n\nWhat we fix: their Wi-Fi setup sends you into phone settings (the top complaint in reviews), an update broke saved programs, and there is no help for firmware updates.'],
  ['Bluetooth first, Wi-Fi as a backup', 'The ESP32-S3 has Bluetooth LE 5 (no classic Bluetooth). Pairing happens inside the app, the phone stays online, and each robot shows its own name and light colour, so a class of 20 can tell them apart. Shake your robot to find it.\n\nWi-Fi is the no-install option: hold USER for 3 s and the robot serves a simple remote at 192.168.4.1 to any browser, for locked school tablets, iPhones and event visitors.'],
  ['The app leads into the IDE', 'Each Brain is a RoboCore IDE example you can open and change. Draw & Drive turns your line into move and turn blocks; Dig records servo poses as blocks.\n\nMy Pad needs a few new App blocks in the IDE: "when app button A pressed", "app slider value", "show on app". Kids drive first, then code what the buttons do.'],
  ['Using this page', 'Columns: the main screen on top, its states underneath. Press Present on "Find your robot" (flow "RoboCore Play") and tap through: tiles open games, Back goes Home, buttons switch states.\n\nBuilt by RoboCore_Play_App/figma-plugin. Rebuilding replaces only this page. The canvas prototype with working joystick, drawing and sound: claude.ai/artifact/TWJvQvYBrxEMPDdEgzkQNA'],
];
function buildHeader(page, width) {
  const h = al(page, { name: 'RoboCore Play · read me', gap: 28, pad: 56, w: width, fill: 'bg', radius: 40, x: 0, y: 0 });
  const t = al(h, { name: 'Title', gap: 10, w: 'fill' });
  txtRun(t, 'RoboCore Play · phone companion app', 'RoboCore Play', 'accent', { kind: 'display', size: 72, upper: true, name: 'Title' });
  txt(t, 'A playful remote for the RoboCore robot over Bluetooth or Wi-Fi: every feature of the robot becomes a game. Concept design, 2 November 2026.', { size: 22, color: 'ink-soft', w: 'fill' });
  const row = al(h, { name: 'Notes', dir: 'H', gap: 24, w: 'fill' });
  for (const [title, body] of NOTES) {
    const c = al(row, { name: title, gap: 14, pad: 28, radius: 24, fill: 'surface', grow: true });
    head(c, title, 28, { color: 'accent', w: 'fill' });
    txt(c, body, { size: 17, color: 'ink-soft', w: 'fill', lh: 1.45 });
  }
  return h;
}

function navTo(dest, smart) {
  return { type: 'NODE', destinationId: dest.id, navigation: 'NAVIGATE', transition: smart ? { type: 'SMART_ANIMATE', easing: { type: 'EASE_OUT' }, duration: 0.25 } : { type: 'DISSOLVE', easing: { type: 'EASE_OUT' }, duration: 0.15 }, resetScrollPosition: true, resetInteractiveComponents: true };
}
async function react(node, dest, trigger, smart) {
  let top = node; while (top.parent && top.parent.type !== 'PAGE') top = top.parent;
  if (top.id === dest.id) { REPORT.counts.selfLinksSkipped = (REPORT.counts.selfLinksSkipped || 0) + 1; return; }
  try {
    await node.setReactionsAsync([{ trigger: trigger || { type: 'ON_CLICK' }, actions: [navTo(dest, smart)] }]);
    REPORT.counts.reactions = (REPORT.counts.reactions || 0) + 1;
  } catch (e) {
    REPORT.counts.reactionFailures = (REPORT.counts.reactionFailures || 0) + 1;
    if (REPORT.counts.reactionFailures <= 20) warn('reaction on ' + node.name + ': ' + e.message);
  }
}
async function wirePrototype(page, SCREENS) {
  const family = (k) => k.split('_')[0];
  const famOf = {};
  for (const [k, f] of Object.entries(SCREENS)) famOf[f.id] = family(k);
  for (const [node, key] of LINKS) {
    if (!key) continue;
    const dest = SCREENS[key];
    if (!dest) { warn('link to missing screen ' + key + ' from ' + node.name); continue; }
    let top = node; while (top.parent && top.parent.type !== 'PAGE') top = top.parent;
    await react(node, dest, null, famOf[top.id] === family(key));
  }
  for (const [from, to, ms] of TIMED) if (SCREENS[from] && SCREENS[to]) await react(SCREENS[from], SCREENS[to], { type: 'AFTER_TIMEOUT', timeout: ms }, true);
  if (SCREENS.connect) page.flowStartingPoints = [{ nodeId: SCREENS.connect.id, name: 'RoboCore Play' }];
}
