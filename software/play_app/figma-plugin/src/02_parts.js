// ============================================================================
// Shared parts: components (top bar, tile, button, block chip) and small drawn pieces
// (pills, sliders, segmented controls, spacers). Screens use instances of the components.
// ============================================================================

const COMP = {};
const W = 358;            // content width inside a 390 px screen with 16 px gutters
const COL2 = 172;         // two columns in 358 with a 12 px gap (2 px slack so the wrap row keeps two columns)

const setText = (node, name, chars) => { const t = node.findOne(n => n.type === 'TEXT' && n.name === name); if (t) t.characters = String(chars); else warn('text layer ' + name + ' missing in ' + node.name); return t; };
function swapIcon(node, layer, name, color) {
  const i = node.findOne(n => n.type === 'INSTANCE' && n.name === layer);
  if (!i) { warn('icon layer ' + layer + ' missing in ' + node.name); return; }
  if (name && ICON[name]) { try { i.swapComponent(ICON[name]); } catch (e) { warn('swap ' + name + ': ' + e.message); } }
  if (color) for (const v of i.findAll(x => x.type === 'VECTOR')) v.fills = [paint(color)];
}

// ---- the robot pill ("Copper" with its light colour)
function robotPill(parent, o = {}) {
  const p = al(parent, { name: 'Robot pill', dir: 'H', gap: 7, align: 'center', pad: [0, 12, 0, 12], h: 36, fill: 'surface-2', radius: 18 });
  dot(p, { w: 8, fill: o.led || 'accent', name: 'Light' });
  txt(p, o.name || 'Copper', { kind: 'bodyS', size: 13, name: 'Robot name' });
  return p;
}

function buildComponents(parent) {
  const area = al(parent, { name: 'Play components', gap: 40, pad: 40, fill: 'bg', radius: 32 });
  head(area, 'Components', 44);
  txt(area, 'Instances of these build every screen. Icons are Phosphor Fill (MIT); colours are the Play · Color variables.', { size: 16, color: 'ink-soft', w: 760 });
  buildIconComponents(area);
  const row = al(area, { name: 'Parts', dir: 'H', gap: 40, align: 'start' });

  // Top bar: back, title + subtitle, robot pill
  const tb = figma.createComponent();
  tb.name = 'Play/Top bar';
  row.appendChild(tb);
  tb.layoutMode = 'HORIZONTAL'; tb.itemSpacing = 12; tb.counterAxisAlignItems = 'CENTER'; tb.fills = [];
  tb.resize(W, 44); tb.layoutSizingHorizontal = 'FIXED'; tb.layoutSizingVertical = 'HUG';
  const back = al(tb, { name: 'Back', dir: 'H', w: 44, h: 44, radius: 14, fill: 'surface-2', justify: 'center', align: 'center' });
  icon(back, 'caret-left', 20, 'ink', { name: 'Back icon' });
  const titles = al(tb, { name: 'Titles', gap: 2, grow: true });
  head(titles, 'Drive', 28, { name: 'Title' });
  txt(titles, 'Joystick, tilt and horn', { size: 13, color: 'ink-muted', name: 'Subtitle', w: 'fill' });
  robotPill(tb);
  tb.description = 'Every play screen: Back goes Home. Hide the robot pill where the screen needs the room.';
  COMP.topBar = tb;

  // Tile (Home): block-coloured, icon chip + title + subtitle
  const tile = figma.createComponent();
  tile.name = 'Play/Tile';
  row.appendChild(tile);
  tile.layoutMode = 'HORIZONTAL'; tile.itemSpacing = 10; tile.counterAxisAlignItems = 'CENTER';
  tile.paddingLeft = 12; tile.paddingRight = 12;
  tile.resize(COL2, 72); tile.layoutSizingHorizontal = 'FIXED'; tile.layoutSizingVertical = 'FIXED';
  tile.cornerRadius = 20; tile.fills = [paint('block/movement')];
  const chip = al(tile, { name: 'Icon chip', dir: 'H', w: 42, h: 42, radius: 13, fill: '#FFFFFF', fillOpacity: 0.18, justify: 'center', align: 'center' });
  icon(chip, 'steering-wheel', 26, 'label', { name: 'Icon' });
  const tt = al(tile, { name: 'Text', gap: 3, grow: true });
  head(tt, 'Drive', 21, { name: 'Title', color: 'label' });
  txt(tt, 'Joystick, tilt, horn', { size: 12, color: 'label', name: 'Subtitle', w: 'fill' });
  tile.description = 'Home screen game tile. Fill = the IDE block-category colour of what the game uses.';
  COMP.tile = tile;

  // Buttons: Primary (yellow), Secondary (navy), Danger (red), as a variant set
  const btns = [];
  for (const [style, fill, ink] of [['Primary', 'accent', 'on-accent'], ['Secondary', 'surface-2', 'ink'], ['Danger', 'danger', '#FFFFFF']]) {
    const b = figma.createComponent();
    b.name = 'Style=' + style;
    row.appendChild(b);
    b.layoutMode = 'HORIZONTAL'; b.itemSpacing = 10; b.primaryAxisAlignItems = 'CENTER'; b.counterAxisAlignItems = 'CENTER';
    b.paddingLeft = 18; b.paddingRight = 18;
    b.resize(220, 54); b.layoutSizingHorizontal = 'FIXED'; b.layoutSizingVertical = 'FIXED';
    b.cornerRadius = 18; b.fills = [paint(fill)];
    icon(b, 'play', 20, ink, { name: 'Icon' });
    head(b, 'Go, Copper!', 20, { name: 'Label', color: ink });
    btns.push(b);
  }
  const bset = figma.combineAsVariants(btns, row);
  bset.name = 'Play/Button';
  bset.layoutMode = 'VERTICAL'; bset.itemSpacing = 16; bset.paddingTop = bset.paddingBottom = bset.paddingLeft = bset.paddingRight = 16;
  bset.fills = [paint('surface')]; bset.cornerRadius = 16;
  COMP.button = {}; for (const b of bset.children) COMP.button[b.name.split('=')[1]] = b;

  // Block chips: the IDE block wording, in the block-category colour
  const chips = [];
  for (const [cat, fill, ink] of [['Events', 'accent', 'on-accent'], ['Movement', 'block/movement', 'label'], ['Motors', 'block/motors', 'label'], ['Light', 'block/light', 'label'], ['Sensors', 'block/sensors', 'label']]) {
    const c = figma.createComponent();
    c.name = 'Category=' + cat;
    row.appendChild(c);
    c.layoutMode = 'HORIZONTAL'; c.counterAxisAlignItems = 'CENTER';
    c.paddingLeft = 11; c.paddingRight = 11; c.paddingTop = 7; c.paddingBottom = 7;
    c.layoutSizingHorizontal = 'HUG'; c.layoutSizingVertical = 'HUG';
    c.cornerRadius = 8; c.fills = [paint(fill)];
    txt(c, 'move forward 30 cm', { kind: 'bodyS', size: 13, color: ink, name: 'Block' });
    chips.push(c);
  }
  const cset = figma.combineAsVariants(chips, row);
  cset.name = 'Play/Block chip';
  cset.layoutMode = 'VERTICAL'; cset.itemSpacing = 12; cset.paddingTop = cset.paddingBottom = cset.paddingLeft = cset.paddingRight = 16;
  cset.fills = [paint('surface')]; cset.cornerRadius = 16;
  COMP.block = {}; for (const c of cset.children) COMP.block[c.name.split('=')[1]] = c;
  REPORT.counts.components = 4;
  return area;
}

// ---- instance helpers
function topBar(parent, title, subtitle, o = {}) {
  const i = COMP.topBar.createInstance();
  i.name = 'Top bar';
  parent.appendChild(i);
  i.layoutSizingHorizontal = 'FILL';
  setText(i, 'Title', title);
  setText(i, 'Subtitle', subtitle);
  const pill = i.findOne(n => n.name === 'Robot pill');
  if (pill && o.noPill) pill.visible = false;
  if (pill && o.led) { const l = pill.findOne(n => n.name === 'Light'); if (l) l.fills = [paint(o.led)]; }
  go(i.findOne(n => n.name === 'Back'), 'home');
  return i;
}
function tile(parent, title, subtitle, iconName, fill, key) {
  const i = COMP.tile.createInstance();
  i.name = 'Tile · ' + title;
  parent.appendChild(i);
  i.fills = [paint(fill)];
  const t = setText(i, 'Title', title);
  if (t && title.length > 9) t.fontSize = 18;   // "Draw & Drive" has to fit beside the icon chip
  setText(i, 'Subtitle', subtitle);
  swapIcon(i, 'Icon', iconName, 'label');
  return go(i, key);
}
// button(parent, 'Primary', 'Go, Copper!', 'play', { w: 'fill' | number, h }) → instance
function button(parent, style, labelText, iconName, o = {}) {
  const i = COMP.button[style].createInstance();
  i.name = 'Button · ' + labelText;
  parent.appendChild(i);
  if (o.w === 'fill') i.layoutSizingHorizontal = 'FILL';
  else if (typeof o.w === 'number') i.resize(o.w, i.height);
  else i.layoutSizingHorizontal = 'HUG';
  if (o.h) i.resize(i.width, o.h);
  if (o.grow && inAL(i)) i.layoutGrow = 1;
  setText(i, 'Label', labelText);
  if (iconName) swapIcon(i, 'Icon', iconName); else { const ic = i.findOne(n => n.name === 'Icon'); if (ic) ic.visible = false; }
  if (o.fill) i.fills = [paint(o.fill)];
  if (o.ink) { const t = i.findOne(n => n.type === 'TEXT'); if (t) t.fills = [paint(o.ink)]; swapIcon(i, 'Icon', null, o.ink); }
  return o.key ? go(i, o.key) : i;
}
function block(parent, cat, wording) {
  const i = COMP.block[cat].createInstance();
  i.name = 'Block · ' + wording;
  parent.appendChild(i);
  setText(i, 'Block', wording);
  return i;
}

// ---- drawn pieces
// square icon button (44 or 54 px)
function iconButton(parent, iconName, o = {}) {
  const s = o.size || 44;
  const b = al(parent, { name: o.name || 'Icon button · ' + iconName, dir: 'H', w: s, h: s, radius: o.radius || (s > 48 ? 18 : 14), fill: o.fill || 'surface-2', justify: 'center', align: 'center' });
  icon(b, iconName, o.icon || 20, o.ink || 'ink');
  return o.key ? go(b, o.key) : b;
}
// coloured action tile with an icon above a caps label (Drive buttons, Honk)
function actionTile(parent, iconName, labelText, fill, o = {}) {
  const b = al(parent, { name: o.name || labelText, w: o.w || 81, h: o.h || 78, radius: 20, fill, justify: 'center', align: 'center', gap: 6, grow: o.grow });
  icon(b, iconName, o.icon || 28, o.ink || 'label');
  head(b, labelText, 15, { color: o.ink || 'label' });
  if (o.dash) { b.strokes = [paint('ink', 0.6)]; b.strokeWeight = 2; b.dashPattern = [6, 4]; }
  return o.key ? go(b, o.key) : b;
}
// segmented control: items [{label, icon, on, key}]
function segmented(parent, items, o = {}) {
  const s = al(parent, { name: o.name || 'Segmented', dir: 'H', gap: o.gap || 4, pad: 4, w: 'fill', fill: 'surface', radius: 16 });
  for (const it of items) {
    const b = al(s, { name: it.label, dir: 'H', h: o.h || 44, grow: true, radius: 12, fill: it.on ? 'accent' : null, justify: 'center', align: 'center', gap: 8 });
    b.layoutSizingHorizontal = 'FILL';
    if (it.icon) icon(b, it.icon, 18, it.on ? 'on-accent' : 'ink');
    head(b, it.label, o.size || 17, { color: it.on ? 'on-accent' : 'ink', ls: 3 });
    if (it.key) go(b, it.key);
  }
  return s;
}
// slider: track + filled part + thumb, value 0..1
function slider(parent, value, o = {}) {
  const w = o.w || 230;
  const b = box(parent, { name: o.name || 'Slider', w: o.fill ? 'fill' : w, h: 28, clip: false, grow: o.grow });
  const tw = o.fill ? (o.trackW || w) : w;
  rect(b, { name: 'Track', w: tw, h: 6, y: 11, x: 0, radius: 3, fill: 'surface-2' });
  rect(b, { name: 'Value', w: Math.max(4, tw * value), h: 6, y: 11, x: 0, radius: 3, fill: 'accent' });
  dot(b, { name: 'Thumb', w: 22, x: Math.max(0, Math.min(tw - 22, tw * value - 11)), y: 3, fill: 'accent', shadow: 0.3 });
  return b;
}
const spacer = (parent) => { const s = al(parent, { name: 'Spacer', h: 1, w: 'fill' }); s.layoutGrow = 1; return s; };
// caps label row with an icon (Party sections)
function sectionLabel(parent, iconName, text) {
  const r = al(parent, { name: 'Section · ' + text, dir: 'H', gap: 8, align: 'center' });
  icon(r, iconName, 18, 'accent');
  head(r, text, 16, { ls: 4 });
  return r;
}
// text with one coloured run, e.g. "Left wheel 62%"
function txtRun(parent, chars, run, runColor, o = {}) {
  const t = txt(parent, chars, o);
  const i = chars.indexOf(run);
  if (i >= 0) t.setRangeFills(i, i + run.length, [paint(runColor)]);
  return t;
}
// robot card: block-tinted card with the robot render, its light glowing underneath
function robotStage(parent, o) {
  const b = box(parent, { name: o.name || 'Robot', w: 'fill', h: o.h, radius: 24, fill: 'surface' });
  if (o.led && o.led !== 'off') glow(b, o.led, { w: o.glowW || 300, h: o.glowH || 160, x: (W - (o.glowW || 300)) / 2, y: o.glowY !== undefined ? o.glowY : o.h * 0.5 - 70, alpha: 0.6 });
  const iw = o.imgW || 250, ih = iw * 664 / 1000;
  imageRect(b, 'robot-iso.png', { w: iw, x: (W - iw) / 2 + (o.dx || 0), y: o.imgY !== undefined ? o.imgY : 22, rotation: o.rotation || 0, name: 'Robot render' });
  return b;
}
