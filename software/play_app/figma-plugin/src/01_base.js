// ============================================================================
// RoboCore Play — base helpers.
// Phone screens at 390 × 844 (1 px = 1 pt). Colours are the night-navy app palette of the
// canvas prototype, kept in their own "Play · Color" variable collection: the IDE builder
// only replaces its own collections, so an IDE rebuild leaves these alone. No text or
// effect styles here for the same reason (the IDE builder removes styles it did not make).
// ============================================================================

const REPORT = { errors: [], warnings: [], counts: {}, timings: {} };
function warn(m) { REPORT.warnings.push(m); }

// [variable, hex, use]
const TOKENS = [
  ['play/bg', '#142034', 'App background'],
  ['play/surface', '#1B2A41', 'Cards'],
  ['play/surface-2', '#243652', 'Pills, chips, cards inside cards'],
  ['play/deep', '#0F1828', 'Wells: radar, address box'],
  ['play/ink', '#F6EFE0', 'Text on navy'],
  ['play/ink-soft', '#D5D9E0', 'Body text on cards'],
  ['play/ink-muted', '#AEB6C4', 'Labels and captions'],
  ['play/accent', '#F2B01E', 'RoboCore yellow: primary buttons, selection, highlights'],
  ['play/on-accent', '#1B2A41', 'Text and icons on yellow'],
  ['play/label', '#F7F1E3', 'Text and icons on block colours'],
  ['play/danger', '#C2362F', 'Stop everything, Stop a brain'],
  ['play/info', '#7FD6D6', 'Sensor readings'],
  ['play/warn', '#FF9A6B', 'Too close, closest object'],
  ['play/bluetooth', '#7FB2FF', 'Bluetooth mark and scanning rings'],
  ['play/block/movement', '#2F6BBF', 'Drive tile, move and turn blocks'],
  ['play/block/motors', '#B84A26', 'Dig tile, servo blocks'],
  ['play/block/light', '#7A4FB5', 'Party tile, light and sound blocks'],
  ['play/block/sensors', '#0F7680', 'Radar tile, sensor blocks'],
  ['play/block/control', '#8A5A00', 'Brains tiles'],
  ['play/block/operators', '#2F7A4C', 'My Pad tile'],
  ['play/block/variables', '#B23E7A', 'Draw & Drive tile'],
  ['play/block/myblocks', '#5B6577', 'Build tile'],
  ['play/led/yellow', '#F2B01E', 'Robot light colour'],
  ['play/led/orange', '#E0662B', 'Robot light colour'],
  ['play/led/red', '#E04848', 'Robot light colour'],
  ['play/led/pink', '#E05AA0', 'Robot light colour'],
  ['play/led/purple', '#9B6BE0', 'Robot light colour'],
  ['play/led/blue', '#3D7DE0', 'Robot light colour'],
  ['play/led/teal', '#2BB3B3', 'Robot light colour'],
  ['play/led/white', '#F6EFE0', 'Robot light colour'],
];
const HEX = {};
for (const [n, h] of TOKENS) HEX[n.replace(/^play\//, '')] = h;
const VARS = {};

function hexToRgb(h) { const s = h.replace('#', ''); return { r: parseInt(s.slice(0, 2), 16) / 255, g: parseInt(s.slice(2, 4), 16) / 255, b: parseInt(s.slice(4, 6), 16) / 255 }; }
// paint('surface') binds the Play variable; a tint (opacity < 1) or a raw '#hex' stays a raw colour
function paint(c, opacity) {
  const hex = HEX[c] || c;
  const p = { type: 'SOLID', color: hexToRgb(hex), opacity: opacity === undefined ? 1 : opacity };
  const v = VARS[c];
  if (v && (opacity === undefined || opacity >= 1)) { try { return figma.variables.setBoundVariableForPaint(p, 'color', v); } catch (e) { /* raw */ } }
  return p;
}
async function setupVariables() {
  const C = figma.variables;
  let col = (await C.getLocalVariableCollectionsAsync()).find(c => c.name === 'Play · Color');
  if (!col) col = C.createVariableCollection('Play · Color');
  try { col.renameMode(col.modes[0].modeId, 'Night'); } catch (e) { /* ok */ }
  const existing = await C.getLocalVariablesAsync('COLOR');
  for (const [name, hex, desc] of TOKENS) {
    let v = existing.find(x => x.name === name && x.variableCollectionId === col.id);
    if (!v) v = C.createVariable(name, col, 'COLOR');
    v.setValueForMode(col.modes[0].modeId, Object.assign(hexToRgb(hex), { a: 1 }));
    v.description = desc;
    try { v.setVariableCodeSyntax('WEB', 'var(--' + name.replace(/\//g, '-') + ')'); } catch (e) { /* optional */ }
    VARS[name.replace(/^play\//, '')] = v;
  }
  REPORT.counts.variables = TOKENS.length;
}

// ---- fonts: Barlow Condensed (headings, buttons) + Barlow (text), as on the RoboCore box and the IDE
const FONT = {};
async function setupFonts() {
  const fonts = await figma.listAvailableFontsAsync();
  const fam = {};
  for (const f of fonts) (fam[f.fontName.family] = fam[f.fontName.family] || new Set()).add(f.fontName.style);
  const pick = (family, style) => {
    const s = fam[family];
    if (s && s.has(style)) return { family, style };
    if (s && style === 'SemiBold' && s.has('Semi Bold')) return { family, style: 'Semi Bold' };
    if (s && s.has('Bold') && /Bold|Black/.test(style)) return { family, style: 'Bold' };
    if (s && s.has('Regular')) return { family, style: 'Regular' };
    warn('font ' + family + ' ' + style + ' missing, Inter used');
    return { family: 'Inter', style: /Bold|Black|Semi/.test(style) ? 'Bold' : 'Regular' };
  };
  const want = { display: ['Barlow Condensed', 'Bold'], body: ['Barlow', 'Medium'], bodyR: ['Barlow', 'Regular'], bodyS: ['Barlow', 'SemiBold'], bodyB: ['Barlow', 'Bold'] };
  for (const [k, [f, s]] of Object.entries(want)) FONT[k] = pick(f, s);
  const seen = new Set();
  for (const f of Object.values(FONT).concat([{ family: 'Inter', style: 'Regular' }, { family: 'Inter', style: 'Bold' }])) {
    const key = f.family + '|' + f.style; if (seen.has(key)) continue; seen.add(key);
    try { await figma.loadFontAsync(f); } catch (e) { warn('font ' + key + ': ' + e.message); }
  }
  REPORT.fonts = FONT;
}

// ---- layout helpers
const inAL = (n) => !!(n.parent && n.parent.layoutMode && n.parent.layoutMode !== 'NONE');
// w / h: a number = fixed, 'fill' = fill the auto-layout parent, undefined = hug (auto-layout frames and text) or keep
function sizeNode(n, w, h) {
  if (typeof w === 'number' || typeof h === 'number') n.resize(typeof w === 'number' ? w : n.width, typeof h === 'number' ? h : n.height);
  const hugs = n.type === 'TEXT' || (n.layoutMode && n.layoutMode !== 'NONE');
  const mode = (v) => (v === 'fill' && inAL(n)) ? 'FILL' : (typeof v === 'number' || !hugs ? 'FIXED' : 'HUG');
  if (inAL(n) || hugs) { n.layoutSizingHorizontal = mode(w); n.layoutSizingVertical = mode(h); }
}
function absolute(n, o) {
  if (o.x === undefined && o.y === undefined) return n;
  if (inAL(n)) n.layoutPositioning = 'ABSOLUTE';
  if (o.x !== undefined) n.x = o.x;
  if (o.y !== undefined) n.y = o.y;
  return n;
}
function decorate(f, o) {
  f.fills = o.fill ? [paint(o.fill, o.fillOpacity)] : [];
  if (o.radius !== undefined) f.cornerRadius = o.radius;
  if (o.stroke) { f.strokes = [paint(o.stroke, o.strokeOpacity)]; f.strokeWeight = o.strokeW || 1; f.strokeAlign = 'INSIDE'; if (o.dash) f.dashPattern = o.dash; }
  if (o.opacity !== undefined) f.opacity = o.opacity;
  if (o.shadow) f.effects = [{ type: 'DROP_SHADOW', color: { r: 0, g: 0, b: 0, a: o.shadow }, offset: { x: 0, y: 6 }, radius: 14, spread: 0, visible: true, blendMode: 'NORMAL' }];
}
// auto-layout frame: dir 'V' | 'H', gap, pad (n | [t,r,b,l]), justify start|center|end|between, align start|center|end
function al(parent, o = {}) {
  const f = figma.createFrame();
  f.name = o.name || (o.dir === 'H' ? 'Row' : 'Stack');
  f.layoutMode = o.dir === 'H' ? 'HORIZONTAL' : 'VERTICAL';
  decorate(f, o);
  f.itemSpacing = o.gap || 0;
  const p = o.pad || 0; const [pt, pr, pb, pl] = Array.isArray(p) ? p : [p, p, p, p];
  f.paddingTop = pt; f.paddingRight = pr; f.paddingBottom = pb; f.paddingLeft = pl;
  f.primaryAxisAlignItems = { start: 'MIN', center: 'CENTER', end: 'MAX', between: 'SPACE_BETWEEN' }[o.justify || 'start'];
  f.counterAxisAlignItems = { start: 'MIN', center: 'CENTER', end: 'MAX' }[o.align || 'start'];
  if (o.wrap) { f.layoutWrap = 'WRAP'; f.counterAxisSpacing = o.wrapGap || o.gap || 0; }
  f.clipsContent = !!o.clip;
  if (parent) parent.appendChild(f);
  sizeNode(f, o.w, o.h);
  if (o.grow && inAL(f)) f.layoutGrow = 1;
  return absolute(f, o);
}
// plain frame for absolutely placed children (cards with overlaps, the joystick, the radar)
function box(parent, o = {}) {
  const f = figma.createFrame();
  f.name = o.name || 'Box';
  f.resize(Math.max(1, typeof o.w === 'number' ? o.w : 10), Math.max(1, o.h || 10));
  decorate(f, o);
  f.clipsContent = o.clip !== false;
  if (parent) parent.appendChild(f);
  if (inAL(f)) { f.layoutSizingHorizontal = o.w === 'fill' ? 'FILL' : 'FIXED'; f.layoutSizingVertical = 'FIXED'; if (o.grow) f.layoutGrow = 1; }
  if (o.w === 'fill' && !inAL(f)) warn('box ' + f.name + ': fill outside auto layout');
  return absolute(f, o);
}
function rect(parent, o = {}) {
  const r = figma.createRectangle();
  r.name = o.name || 'Rectangle';
  r.resize(Math.max(0.5, typeof o.w === 'number' ? o.w : 10), Math.max(0.5, o.h));
  decorate(r, o);
  if (parent) parent.appendChild(r);
  if (inAL(r)) { r.layoutSizingHorizontal = o.w === 'fill' ? 'FILL' : 'FIXED'; r.layoutSizingVertical = 'FIXED'; }
  if (o.rotation) r.rotation = o.rotation;
  return absolute(r, o);
}
function dot(parent, o = {}) {
  const e = figma.createEllipse();
  e.name = o.name || 'Dot';
  e.resize(o.w, o.h || o.w);
  decorate(e, o);
  if (parent) parent.appendChild(e);
  return absolute(e, o);
}
// text: kind display | body | bodyR | bodyS | bodyB; w 'fill' | number | undefined (hug)
function txt(parent, chars, o = {}) {
  const t = figma.createText();
  t.fontName = FONT[o.kind || 'body'] || FONT.body;
  t.fontSize = o.size || 14;
  t.characters = String(chars);
  t.name = o.name || String(chars).slice(0, 40);
  if (o.lh) t.lineHeight = { unit: 'PERCENT', value: o.lh * 100 };
  if (o.ls) t.letterSpacing = { unit: 'PERCENT', value: o.ls };
  if (o.upper) t.textCase = 'UPPER';
  t.fills = [paint(o.color || 'ink', o.colorOpacity)];
  t.textAlignHorizontal = o.align || 'LEFT';
  if (parent) parent.appendChild(t);
  if (o.w === 'fill' && inAL(t)) { t.textAutoResize = 'HEIGHT'; t.layoutSizingHorizontal = 'FILL'; }
  else if (typeof o.w === 'number') { t.textAutoResize = 'HEIGHT'; t.resize(o.w, Math.max(1, t.height)); }
  else t.textAutoResize = 'WIDTH_AND_HEIGHT';
  if (o.bold) for (const [a, b] of o.bold) t.setRangeFontName(a, b, FONT.bodyB);
  return absolute(t, o);
}
// display heading in caps (Barlow Condensed Bold)
const head = (parent, chars, size, o = {}) => txt(parent, chars, Object.assign({ kind: 'display', size, upper: true, lh: 1 }, o));
// small caps label
const label = (parent, chars, o = {}) => txt(parent, chars, Object.assign({ kind: 'bodyS', size: 12, upper: true, ls: 12, color: 'ink-muted' }, o));

// ---- icons: one component per Phosphor icon (24 px master), placed as instances and re-inked
const ICON = {};
function buildIconComponents(parent) {
  const grid = al(parent, { name: 'Icons · Phosphor Fill (MIT)', dir: 'H', gap: 16, wrap: true, w: 760, pad: 20, fill: 'surface', radius: 20 });
  for (const name of Object.keys(ICONS)) {
    try {
      const svg = '<svg width="24" height="24" viewBox="0 0 256 256" xmlns="http://www.w3.org/2000/svg" fill="#000000">' + ICONS[name] + '</svg>';
      const n = figma.createNodeFromSvg(svg);
      n.fills = [];
      for (const v of n.findAll(x => x.type === 'VECTOR')) { v.fills = [paint('ink')]; v.constraints = { horizontal: 'SCALE', vertical: 'SCALE' }; }
      const c = figma.createComponentFromNode(n);
      c.name = 'Icon/' + name;
      c.description = 'Phosphor Icons, Fill weight (MIT licence). Re-ink by overriding the vector fill.';
      grid.appendChild(c);
      ICON[name] = c;
    } catch (e) { warn('icon ' + name + ': ' + e.message); }
  }
  REPORT.counts.icons = Object.keys(ICON).length;
  return grid;
}
function icon(parent, name, size, color, o = {}) {
  const c = ICON[name];
  if (!c) { warn('icon missing: ' + name); return rect(parent, Object.assign({ w: size, h: size, fill: color || 'ink', fillOpacity: 0.3, radius: 4 }, o)); }
  const i = c.createInstance();
  i.name = o.name || name;
  if (parent) parent.appendChild(i);
  i.resize(size, size);
  for (const v of i.findAll(x => x.type === 'VECTOR')) v.fills = [paint(color || 'ink')];
  return absolute(i, o);
}

// ---- raster images: the plugin UI fetches them from test/server.py and hands over the bytes
const IMG = {};
let UI_OK = false;
function waitForUI(type, ms, match) {
  return new Promise((resolve) => {
    const t = setTimeout(() => { figma.ui.off('message', h); resolve(null); }, ms);
    const h = (msg) => { if (msg && msg.type === type && (!match || match(msg))) { clearTimeout(t); figma.ui.off('message', h); resolve(msg); } };
    figma.ui.on('message', h);
  });
}
async function openBridge() {
  try { figma.showUI(__html__, { visible: false, width: 240, height: 80 }); } catch (e) { return false; }
  for (let i = 0; i < 4 && !UI_OK; i++) {
    figma.ui.postMessage({ type: 'ping' });
    const r = await waitForUI('pong', 1500);
    UI_OK = !!(r && r.ok);
  }
  return UI_OK;
}
async function loadImage(name) {
  if (IMG[name] !== undefined) return IMG[name];
  IMG[name] = null;
  if (!UI_OK) { warn('image ' + name + ': no asset server, placeholder used'); return null; }
  figma.ui.postMessage({ type: 'asset', name });
  const r = await waitForUI('asset', 20000, (m) => m.name === name);
  if (!r || !r.ok || !r.bytes) { warn('image ' + name + ': ' + (r && r.error || 'timeout')); return null; }
  try { const img = figma.createImage(new Uint8Array(r.bytes)); IMG[name] = { hash: img.hash }; }
  catch (e) { warn('image ' + name + ': ' + e.message); }
  return IMG[name];
}
function imageRect(parent, name, o) {
  const [pw, ph] = IMG_SIZE[name] || [1, 1];
  const w = o.w || (o.h * pw / ph), h = o.h || (o.w * ph / pw);
  const r = figma.createRectangle(); r.resize(w, h);
  r.name = o.name || 'Image · ' + name;
  const im = IMG[name];
  if (im) r.fills = [{ type: 'IMAGE', imageHash: im.hash, scaleMode: 'FILL' }];
  else { r.fills = [paint('surface-2', 0.6)]; r.strokes = [paint('ink', 0.3)]; r.dashPattern = [6, 6]; }
  if (parent) parent.appendChild(r);
  absolute(r, o);
  if (o.rotation) r.rotation = o.rotation;
  return r;
}
// soft coloured glow (a radial gradient ellipse), e.g. the robot's light on the floor
function glow(parent, hex, o) {
  const e = figma.createEllipse();
  e.name = 'Glow';
  e.resize(o.w, o.h);
  const c = hexToRgb(HEX[hex] || hex);
  e.fills = [{ type: 'GRADIENT_RADIAL', gradientTransform: [[1, 0, 0], [0, 1, 0]], gradientStops: [
    { position: 0, color: Object.assign({}, c, { a: o.alpha || 0.55 }) }, { position: 1, color: Object.assign({}, c, { a: 0 }) }] }];
  if (parent) parent.appendChild(e);
  return absolute(e, o);
}
// topographic lines of the real Copperbelt, covering w × h
function contourLines(parent, w, h, color, opacity, o = {}) {
  const s = Math.max(w, h) * (o.zoom || 1), wt = o.weight || 1;
  const g = box(parent, { name: 'Contours · Copperbelt', w, h, x: o.x || 0, y: o.y || 0 });
  for (const [set, k, name] of [[CONTOURS, 1, 'Contour lines'], [CONTOURS_INDEX, 1.8, 'Index contours']]) {
    if (!set.length) continue;
    const svg = '<svg width="1080" height="1080" viewBox="0 0 1080 1080" fill="none" xmlns="http://www.w3.org/2000/svg">' +
      set.map(d => '<path d="' + d + '" stroke="#F6EFE0" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/>').join('') + '</svg>';
    const art = figma.createNodeFromSvg(svg); art.name = name; art.fills = [];
    art.rescale(s / 1080);
    for (const v of art.findAll(n => n.type === 'VECTOR')) { v.strokes = [paint(color, opacity)]; v.strokeWeight = wt * k; }
    g.appendChild(art); art.x = (w - art.width) / 2 + (o.dx || 0); art.y = (h - art.height) / 2 + (o.dy || 0);
  }
  return g;
}

// ---- prototype links, resolved after every screen exists: go(node, 'drive')
const LINKS = [];
function go(node, key, o = {}) { if (node) LINKS.push([node, key, o]); return node; }
