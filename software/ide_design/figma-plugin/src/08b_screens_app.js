// ============================================================================
// As built in the app (robocore-ide main, v1.0.12, 15 Nov 2026): the screens that
// went into the app after the design (PRs #13–#20), drawn with the same components
// so they can be compared with the design, each with review notes beside it.
// Page 03 gets the open-workspace editor, page 04 "Who's coding today?" and Home.
// ============================================================================

const APP_TAG = 'v1.0.12';
const PEOPLE = [
  { name: 'Fredo', initial: 'F', color: 'color/ink/default', current: true },
  { name: 'Amahle', initial: 'A', color: 'color/block/movement', sub: 'Class 5' },
  { name: 'Thabo', initial: 'T', color: 'color/block/motors' },
];
const NOTES_WHO = [
  'Keep: it suits classroom and hub computers that several learners share.',
  'Teacher tools: rename or remove a learner and move their projects (today only your own profile can be edited).',
  'Many names: the 2-column grid has no search; a hub computer with 20+ learners needs search or a compact list.',
  'Say that projects are not private: anyone on this computer can open them.',
  'Ask for Cog consent per learner (compliance audit).',
  'Brand it like Welcome: the logo and the faint contour lines.',
  'Show Back only when someone is already signed in (it comes from Switch person).',
];
const NOTES_HOME = [
  'Matches the design’s Home closely: greeting, recent projects, board card, templates.',
  'Templates: Traffic light needs three LEDs the kit does not have. Kit-first instead: blink the LED, lift and grip, line follower, obstacle avoider.',
  'Card previews: v1.0.11 printed old block names (“set built-in LED to HIGH”); v1.0.12 shows plain bars. Later: real block thumbnails.',
  'Preview board: the board card and chip say Preview with a yellow dot; keep the same word everywhere.',
];
const NOTES_EDITOR = [
  'Keep: more room for blocks (no sidebar), the project name on the canvas, view tools on the right, a big Upload.',
  'Fix: the status disagrees. The chip says Preview, the plug says Connected, the status bar says Running.',
  'Decide: run controls sit in three places (board chip, plug, Serial / Verify / Stop / Upload bottom right). One group: top bar or bottom right.',
  'The floating buttons cover the canvas corner; check on 1366 × 768 school laptops.',
  '</> in the right rail repeats the Blocks / Code switch.',
  'Stop: say what it stops, or show it only while something runs.',
  'No Output / Problems panel by default: where do Verify errors and Cog’s Explain appear?',
  'If this layout stays: update page 03 and the prototype, the behaviour spec, the IDE manual, the Quick Start card, the box LED step and the launch video.',
];

// plain text on the canvas (a frame here would put its name label over the screens' labels)
function groupLabel(page, x, y, title, sub) {
  const t = txt('As built in the app · ' + title, { style: 'Heading/H1', name: 'As built · ' + title });
  page.appendChild(t); t.x = x; t.y = y;
  const s = txt(sub, { style: 'Body/Default', color: 'color/text/secondary', name: 'As built · note', w: 1440 });
  page.appendChild(s); s.x = x; s.y = y + 40;
  return t;
}
function reviewNotes(page, x, y, title, lines) {
  const c = box({ name: 'Review notes · ' + title, dir: 'V', gap: 10, pad: 24, w: 440, fill: 'color/bg/raised', radius: 12, stroke: 'color/border/ink' });
  page.appendChild(c); c.x = x; c.y = y;
  txt('Review notes · ' + APP_TAG, { style: 'Caption/Overline', parent: c, name: 'Overline' });
  txt(title, { style: 'Heading/H2', parent: c, name: 'Title' });
  for (const l of lines) {
    const r = box({ name: 'Note', dir: 'H', gap: 8, parent: c, wSize: 'fill' });
    txt('•', { style: 'Body/Small', parent: r, name: 'Bullet' });
    txt(l, { style: 'Body/Small', parent: r, name: 'Text', grow: true });
  }
  return c;
}
// the preview state the app shows: yellow dot + "Preview" on a board selector or board card
function previewStatus(node) {
  const con = nested(node, 'Connection');
  if (!con) return;
  con.setProperties({ Status: 'Busy' });
  setText(con, 'Label', 'Preview');
}

// ---------------------------------------------------------------- Who's coding today? (shared computer)
function personTile(parent, p) {
  const t = box({ name: 'Person ' + p.name, dir: 'H', gap: 14, pad: [14, 16, 14, 16], w: 313, h: 74, cross: 'center', radius: 10, parent,
    fill: p.add ? undefined : 'color/bg/panel', stroke: p.current || p.add ? 'color/border/ink' : 'color/border/default', strokeW: p.current ? 1.5 : 1 });
  const av = box({ name: 'Avatar', dir: 'H', w: 42, h: 42, align: 'center', cross: 'center', radius: 999, fill: p.color, parent: t });
  if (p.add) iconSlot(av, 'plus', 'color/icon/strong', 20, 'Icon');
  else txt(p.initial, { style: 'Heading/H2', color: 'color/text/on-ink', parent: av, name: 'Initial' });
  const col = box({ name: 'Text', dir: 'V', gap: 2, parent: t, grow: true });
  txt(p.name, { style: 'Heading/H3', parent: col, name: 'Name' });
  if (p.sub) txt(p.sub, { style: 'Caption/Default', color: 'color/text/tertiary', parent: col, name: 'Class' });
  return t;
}
function whoScreen(page, x, y) {
  const f = screenFrame(page, 'App · Who’s coding today? (shared computer)', x, y);
  f.primaryAxisAlignItems = 'CENTER'; f.counterAxisAlignItems = 'CENTER';
  const col = box({ name: 'Who', dir: 'V', gap: 16, w: 640, parent: f });
  txt('Who’s coding today?', { style: 'Heading/Display', parent: col, name: 'Title' });
  const grid = box({ name: 'People', dir: 'H', wrap: true, gap: 12, rowGap: 12, parent: col, wSize: 'fill' });
  for (const p of PEOPLE) personTile(grid, p);
  personTile(grid, { name: 'I’m new here', add: true, color: 'color/brand/default' });
  txt('Each person has their own name and projects on this computer.', { style: 'Body/Small', color: 'color/text/secondary', parent: col, name: 'Note', fill: true });
  const b = inst('Button', { Variant: 'Secondary', State: 'Default' }, col, { name: 'Back' }); setProp(b, 'Label', 'Back'); setProp(b, 'Icon', ICON['undo'].id);
  return finishScreen(f);
}

// ---------------------------------------------------------------- Home as built (preview board)
function homeAppScreen(page, x, y) {
  const f = homeScreen(page, x, y, { name: 'App · Home (' + APP_TAG + ', preview board)' });
  // only inside the welcome banner: the sidebar has its own Overline and Tagline texts
  const hero = f.findOne(n => n.name === 'Hero text') || f;
  const ov = hero.findOne(n => n.type === 'TEXT' && n.name === 'Overline'); if (ov) ov.visible = false;
  setText(hero, 'Greeting', 'Welcome back, Fredo');
  setText(hero, 'Tagline', 'Program your RoboCore.');
  const top = nested(f, 'Top bar');
  const bs = top && nested(top, 'Board selector');
  if (bs) { setText(bs, 'Details', 'ESP32-S3 · preview'); previewStatus(bs); }
  const av = top && nested(top, 'Account'); if (av) setText(av, 'Initials', 'F');
  const bi = nested(f, 'Board info');
  if (bi) { previewStatus(bi); setText(bi, 'Value Port', 'Preview board (simulator)'); }
  const row = f.findOne(n => n.name === 'Recent cards');
  if (row) {
    for (const c of row.children.slice()) c.remove();
    for (const p of [{ name: 'Blink LED', mode: 'Blocks' }, { name: 'Distance monitor', mode: 'Blocks' }, { name: 'Button LED', mode: 'Code' }]) projectCard(row, Object.assign({ board: 'RoboCore V2', edited: 'Edited just now' }, p));
  }
  const st = nested(f, 'Status bar');
  if (st) setStatus(st, { status: 'Ready', detail: '5 projects · saved on this device', board: 'RoboCore V2 · Preview board (simulator) · 115200 baud', cursor: '' });
  return f;
}

// ---------------------------------------------------------------- Editor: open workspace (no sidebar, floating run buttons)
function fab(parent, label, icon, kind) {
  const big = kind === 'primary';
  const col = box({ name: 'Action ' + label, dir: 'V', gap: 6, cross: 'center', parent });
  const c = box({ name: 'Button', dir: 'H', w: big ? 76 : 52, h: big ? 76 : 52, align: 'center', cross: 'center', radius: 999, parent: col,
    fill: big ? 'color/ink/default' : (kind === 'disabled' ? 'color/bg/subtle' : 'color/bg/panel'), stroke: big ? undefined : 'color/border/subtle', effect: 'Elevation/Popover' });
  iconSlot(c, icon, big ? 'color/icon/brand' : (kind === 'disabled' ? 'color/icon/disabled' : 'color/icon/strong'), big ? 28 : 20, 'Icon');
  txt(label, { style: 'Label/Small', parent: col, name: 'Label' });
  return col;
}
function ideOpenScreen(page, x, y) {
  const f = screenFrame(page, 'App · IDE — Blocks · Open workspace (' + APP_TAG + ')', x, y);
  // top bar: home, save, project tab, new tab · Blocks / Code · board, Ask Cog, settings, account
  const top = box({ name: 'Top bar (open workspace)', dir: 'H', gap: 10, pad: [0, 16, 0, 12], h: 60, cross: 'center', fill: 'color/bg/brand', parent: f, wSize: 'fill' });
  const hb = box({ name: 'Home', dir: 'H', w: 44, h: 44, align: 'center', cross: 'center', radius: 10, fill: 'color/brand/soft', parent: top });
  iconSlot(hb, 'home', 'color/icon/strong', 22, 'Icon');
  const sv = iconBtn(top, 'save', { name: 'Save' }); tint(sv, 'color/icon/strong');
  const tab = box({ name: 'Project tab', dir: 'H', gap: 10, pad: [0, 12, 0, 16], h: 44, cross: 'center', radius: 10, fill: 'color/bg/panel', parent: top });
  txt('Blink LED', { style: 'Label/Strong', parent: tab, name: 'Project name' });
  iconSlot(tab, 'chevron-down', 'color/icon/strong', 16, 'Project menu chevron');
  txt('Saved', { style: 'Caption/Default', color: 'color/text/tertiary', parent: tab, name: 'Save label' });
  iconSlot(tab, 'x', 'color/icon/strong', 16, 'Close tab');
  const nt = iconBtn(top, 'plus', { name: 'New tab' }); tint(nt, 'color/icon/strong');
  spacer(top, 1, true);
  inst('Mode Switch', { Active: 'Blocks' }, top, { name: 'Mode switch' });
  spacer(top, 1, true);
  const bs = inst('Board Selector', { Status: 'Connected', State: 'Default' }, top, { name: 'Board selector' });
  setText(bs, 'Details', 'ESP32-S3 · preview'); previewStatus(bs);
  inst('Cog Button', { State: 'Default' }, top, { name: 'Ask Cog' });
  const sb = iconBtn(top, 'settings', { name: 'Settings' }); tint(sb, 'color/icon/strong');
  const av = inst('Avatar', null, top, { name: 'Account' }); setText(av, 'Initials', 'F');
  // body: closed palette + canvas
  const body = box({ name: 'Body', dir: 'H', parent: f, wSize: 'fill', grow: true });
  const pal = inst('Blockly Palette', { Category: 'None' }, body, { name: 'Blockly palette' }); pal.layoutSizingVertical = 'FILL';
  const cv = box({ name: 'Canvas', parent: body, grow: true, hSize: 'fill', fill: 'color/bg/canvas', clip: true });
  const st = inst('Status Bar', null, f, { name: 'Status bar' }); st.layoutSizingHorizontal = 'FILL';
  setStatus(st, { status: 'Running', dot: 'brand', detail: '6 blocks · saved 14:48', board: 'RoboCore V2 · Preview board (simulator) · 115200 baud', cursor: '' });
  const cw = Math.round(cv.width), chh = Math.round(cv.height);
  const g = gridDots(cw, chh, 24); cv.appendChild(g); g.constraints = { horizontal: 'STRETCH', vertical: 'STRETCH' };
  // the project name behind the blocks
  const wm = figma.createText(); wm.fontName = TS['Heading/Display'].font; wm.fontSize = 80; wm.characters = 'Blink LED'; wm.name = 'Project name (watermark)';
  wm.fills = [paint('color/border/default')]; cv.appendChild(wm); wm.x = 32; wm.y = 24;
  const prog = blinkProgram(); cv.appendChild(prog); prog.x = Math.round(cw * 0.45 - prog.width / 2); prog.y = 180;
  // view tools on the right
  const rail = box({ name: 'View tools', dir: 'V', gap: 2, pad: 6, cross: 'center', radius: 12, fill: 'color/bg/panel', stroke: 'color/border/subtle', effect: 'Elevation/Popover', parent: cv });
  iconBtn(rail, 'fit', { name: 'Fit' }); iconBtn(rail, 'zoom-in', { name: 'Zoom in' }); iconBtn(rail, 'zoom-out', { name: 'Zoom out' });
  divider(rail, 'H', 28);
  iconBtn(rail, 'undo', { name: 'Undo', state: 'Disabled' }); iconBtn(rail, 'redo', { name: 'Redo', state: 'Disabled' });
  divider(rail, 'H', 28);
  iconBtn(rail, 'trash', { name: 'Clear workspace' }); iconBtn(rail, 'code', { name: 'Show the code' });
  rail.x = cw - rail.width - 16; rail.y = Math.round(chh / 2 - rail.height / 2) + 20; rail.constraints = { horizontal: 'MAX', vertical: 'CENTER' };
  // connection: label + plug button, top right
  const con = box({ name: 'Connection', dir: 'H', gap: 12, cross: 'center', parent: cv });
  txt('Connected', { style: 'Label/Strong', parent: con, name: 'Label' });
  const plug = box({ name: 'Plug button', dir: 'H', w: 56, h: 56, align: 'center', cross: 'center', radius: 999, fill: 'color/brand/default', effect: 'Elevation/Popover', parent: con });
  iconSlot(plug, 'plug', 'color/icon/strong', 24, 'Icon');
  con.x = cw - con.width - 20; con.y = 20; con.constraints = { horizontal: 'MAX', vertical: 'MIN' };
  // run buttons, bottom right
  const run = box({ name: 'Run buttons', dir: 'H', gap: 14, cross: 'end', parent: cv });
  fab(run, 'Serial', 'terminal'); fab(run, 'Verify', 'check'); fab(run, 'Stop', 'stop', 'disabled'); fab(run, 'Upload', 'arrow-right', 'primary');
  run.x = cw - run.width - 20; run.y = chh - run.height - 24; run.constraints = { horizontal: 'MAX', vertical: 'MAX' };
  return f;
}

// ---------------------------------------------------------------- pages
function buildAppIdeScreens(page) {
  const Y = 8600, F = {};
  groupLabel(page, 0, Y - 190, 'Editor', 'The editor on robocore-ide main (' + APP_TAG + ', 15 Nov 2026) next to the design above. Review notes on the right; the run controls are not decided yet.');
  try { F.ideOpen = ideOpenScreen(page, 0, Y); } catch (e) { REPORT.errors.push('app ideOpen: ' + e.message + ' ' + (e.stack || '').split('\n').slice(0, 3).join(' | ')); }
  try { reviewNotes(page, 1520, Y, 'Editor · open workspace', NOTES_EDITOR); } catch (e) { REPORT.errors.push('app notes editor: ' + e.message); }
  return F;
}
function buildAppMoreScreens(page) {
  const Y = 5000, F = {};
  groupLabel(page, 0, Y - 190, 'Who’s coding today? and Home', 'Screens on robocore-ide main (' + APP_TAG + ', 15 Nov 2026): the shared-computer picker is new, Home matches the design. Review notes on the right.');
  try { F.who = whoScreen(page, 0, Y); } catch (e) { REPORT.errors.push('app who: ' + e.message + ' ' + (e.stack || '').split('\n').slice(0, 3).join(' | ')); }
  try { F.home = homeAppScreen(page, 1600, Y); } catch (e) { REPORT.errors.push('app home: ' + e.message + ' ' + (e.stack || '').split('\n').slice(0, 3).join(' | ')); }
  try { const n1 = reviewNotes(page, 3120, Y, 'Who’s coding today?', NOTES_WHO); reviewNotes(page, 3120, Y + Math.round(n1.height) + 64, 'Home', NOTES_HOME); } catch (e) { REPORT.errors.push('app notes: ' + e.message); }
  return F;
}
