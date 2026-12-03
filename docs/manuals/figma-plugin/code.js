// RoboCore Docs Builder (local dev plugin).
// Builds page "01 Templates" (once) and rebuilds page "02 Quick Start" in the Figma file
// "RoboCore Docs 01 — Template + Quick Start" (jhYjLcrLKLDwdDy2pu9LbG), using the local components on "00 System".
// Words come from ../quick_start/content.md. Review exports go to ./out through serve.py (port 8771).
figma.showUI(__html__, { visible: false, width: 240, height: 120 });

const pending = {};
let seq = 0;
function ask(type, data) {
  return new Promise((res, rej) => {
    const id = ++seq;
    pending[id] = { res, rej };
    figma.ui.postMessage(Object.assign({ type, id }, data || {}));
    setTimeout(() => { if (pending[id]) { delete pending[id]; rej(new Error('UI timeout: ' + type)); } }, 90000);
  });
}
figma.ui.onmessage = (m) => { const p = pending[m.id]; if (p) { delete pending[m.id]; if (m.error) p.rej(new Error(m.error)); else p.res(m); } };

const report = { started: new Date().toISOString(), steps: [], warnings: [] };
const hex = h => ({ r: parseInt(h.slice(1, 3), 16) / 255, g: parseInt(h.slice(3, 5), 16) / 255, b: parseInt(h.slice(5, 7), 16) / 255 });
const VID = { ink: '2:5', inkSoft: '2:6', navy: '2:7', navyTint: '2:8', yellow: '2:9', cream: '2:10', paper: '2:11', line: '2:12', red: '2:13', green: '2:14', blue: '2:15', bEvents: '2:16', bLight: '2:17', bControl: '2:18' };
const HEX = { ink: '#1B2A41', inkSoft: '#4F5B6E', navy: '#1B2A41', navyTint: '#2E4467', yellow: '#F2B01E', cream: '#F7F1E3', paper: '#FFFFFF', line: '#E3D7BC', red: '#D7372B', green: '#2E9E4F', blue: '#2F6FDE', bEvents: '#F2B01E', bLight: '#7A4FB5', bControl: '#8A5A00' };
const SP = { 2: '2:19', 4: '2:20', 6: '2:21', 8: '2:22', 12: '2:23', 16: '2:24', 24: '2:25', 28: '2:26' };
const ST = {};
const vars = {}, spv = {}, C = { icon: {} };
const VNAME = { ink: 'color/ink', inkSoft: 'color/ink-soft', navy: 'color/navy', navyTint: 'color/navy-tint', yellow: 'color/yellow', cream: 'color/cream', paper: 'color/paper', line: 'color/line', red: 'color/led/red', green: 'color/led/green', blue: 'color/led/blue', bEvents: 'color/block/events', bLight: 'color/block/light', bControl: 'color/block/control' };
const SPNAME = { 2: 'space/2', 4: 'space/4', 6: 'space/6', 8: 'space/8', 12: 'space/12', 16: 'space/16', 24: 'space/24', 28: 'space/margin' };
const STNAME = { display: 'Docs/Display', h1: 'Docs/Heading 1', h2: 'Docs/Heading 2', stepnum: 'Docs/Step number', body: 'Docs/Body', bodyStrong: 'Docs/Body strong', small: 'Docs/Small', label: 'Docs/Label', block: 'Docs/Block' };
const CNAME = { cover: 'Cover header', footer: 'Doc footer', heading: 'Section heading', step: 'Step', ruler: 'Screw ruler / 40 mm', need: 'Need item', label: 'Label tag', lightSet: 'Status light', blockSet: 'IDE block', calloutSet: 'Callout', qrDownload: 'QR/download', qrStart: 'QR/start', logo: 'Logo/RoboCore Zambia (cream)' };
async function lookups() {
  const allVars = await figma.variables.getLocalVariablesAsync();
  for (const k of Object.keys(VNAME)) { vars[k] = allVars.find(v => v.name === VNAME[k]); if (!vars[k]) throw new Error('variable missing: ' + VNAME[k]); }
  for (const k of Object.keys(SPNAME)) spv[k] = allVars.find(v => v.name === SPNAME[k]);
  const styles = await figma.getLocalTextStylesAsync();
  for (const k of Object.keys(STNAME)) { const st = styles.find(x => x.name === STNAME[k]); if (!st) throw new Error('text style missing: ' + STNAME[k]); ST[k] = st.id; }
  const sysPage = figma.root.children.find(pg => pg.name === '00 System');
  await sysPage.loadAsync();
  const comps = sysPage.findAllWithCriteria({ types: ['COMPONENT', 'COMPONENT_SET'] }).filter(c => !(c.parent && c.parent.type === 'COMPONENT_SET'));
  for (const k of Object.keys(CNAME)) { C[k] = comps.find(c => c.name === CNAME[k]); if (!C[k]) throw new Error('component missing: ' + CNAME[k]); }
  for (const c of comps) if (c.name.indexOf('Icon/') === 0) C.icon[c.name.slice(5)] = c;
}

const paint = k => figma.variables.setBoundVariableForPaint({ type: 'SOLID', color: hex(HEX[k]) }, 'color', vars[k]);
const raw = h => ({ type: 'SOLID', color: hex(h) });
function pad(n, t, r = t, b = t, l = r) { for (const [p, v] of [['paddingTop', t], ['paddingRight', r], ['paddingBottom', b], ['paddingLeft', l]]) { if (spv[v]) n.setBoundVariable(p, spv[v]); else n[p] = v; } }
function gap(n, g) { if (spv[g]) n.setBoundVariable('itemSpacing', spv[g]); else n.itemSpacing = g; }
function AL(dir, name) { const f = figma.createFrame(); f.name = name || 'Frame'; f.layoutMode = dir; f.primaryAxisSizingMode = 'AUTO'; f.counterAxisSizingMode = 'AUTO'; f.fills = []; f.itemSpacing = 0; f.clipsContent = false; return f; }
async function txt(s, style, fill, name) { const t = figma.createText(); await t.setTextStyleIdAsync(ST[style]); t.characters = s; t.fills = [fill.charAt(0) === '#' ? raw(fill) : paint(fill)]; if (name) t.name = name; return t; }
async function wrapTxt(parent, s, style, fill, name) { const t = await txt(s, style, fill, name); t.textAutoResize = 'HEIGHT'; parent.appendChild(t); t.layoutSizingHorizontal = 'FILL'; return t; }
function setP(inst, map) {
  const props = inst.componentProperties; const out = {};
  for (const k of Object.keys(map)) {
    const key = Object.keys(props).find(p => p === k || p.split('#')[0] === k);
    if (key) out[key] = map[k]; else report.warnings.push('no property ' + k + ' on ' + inst.name);
  }
  inst.setProperties(out);
}
function variant(set, name) { const v = set.children.find(c => c.name === name); if (!v) throw new Error('variant ' + name + ' missing in ' + set.name); return v; }
function recolorStrokes(node, key, weight) { for (const v of node.findAll(n => 'strokes' in n && n.strokes.length > 0)) { v.strokes = [paint(key)]; if (weight) v.strokeWeight = weight; } }
function pageFrame(name, w, h, x, y) { const f = AL('VERTICAL', name); f.resize(w, h); f.primaryAxisSizingMode = 'FIXED'; f.counterAxisSizingMode = 'FIXED'; f.x = x; f.y = y || 0; f.fills = [paint('paper')]; f.clipsContent = true; return f; }
function spacer(parent) { const s = figma.createFrame(); s.name = 'Spacer'; s.fills = []; s.resize(10, 1); parent.appendChild(s); s.layoutSizingHorizontal = 'FILL'; s.layoutSizingVertical = 'FILL'; return s; }
function leader(parent, x1, y1, x2, y2) {
  const v = figma.createVector(); const mx = Math.min(x1, x2), my = Math.min(y1, y2);
  v.vectorPaths = [{ windingRule: 'NONE', data: 'M ' + (x1 - mx) + ' ' + (y1 - my) + ' L ' + (x2 - mx) + ' ' + (y2 - my) }];
  v.strokes = [paint('ink')]; v.strokeWeight = 0.75; v.fills = []; v.name = 'Leader'; parent.appendChild(v); v.x = mx; v.y = my;
  const d = figma.createEllipse(); d.name = 'Point'; d.resize(5, 5); d.fills = [paint('yellow')]; d.strokes = [paint('ink')]; d.strokeWeight = 1; parent.appendChild(d); d.x = x2 - 2.5; d.y = y2 - 2.5;
}
function measure(f) {
  const fb = f.absoluteBoundingBox; let maxB = 0; const thin = [];
  for (const n of f.findAll(n => n.type === 'TEXT' && n.visible)) {
    const b = n.absoluteBoundingBox; if (!b) continue;
    const bottom = b.y + b.height - fb.y; if (bottom > maxB) maxB = bottom;
    if (b.width < 6) thin.push(n.characters.slice(0, 24));
    if (b.x + b.width > fb.x + fb.width + 0.5) report.warnings.push(f.name + ': text runs past the right edge: ' + n.characters.slice(0, 30));
  }
  const sp = f.findOne(n => n.name === 'Spacer');
  return { height: f.height, maxTextBottom: Math.round(maxB), overflow: maxB > f.height - 2, spareSpace: sp ? Math.round(sp.height) : null, thinText: thin };
}

// ---------- 01 Templates ----------
async function contentArea(parent, label) {
  const a = AL('VERTICAL', 'Content'); gap(a, 12);
  a.strokes = [paint('line')]; a.strokeWeight = 1; a.dashPattern = [4, 4]; a.strokeAlign = 'INSIDE';
  a.primaryAxisAlignItems = 'CENTER'; a.counterAxisAlignItems = 'CENTER';
  parent.appendChild(a); a.layoutSizingHorizontal = 'FILL'; a.layoutSizingVertical = 'FILL';
  a.appendChild(await txt(label, 'label', 'inkSoft', 'Hint'));
  return a;
}
function footerInst(parent, right, left) { const i = C.footer.createInstance(); parent.appendChild(i); i.layoutSizingHorizontal = 'FILL'; const m = { Right: right }; if (left) m.Left = left; setP(i, m); return i; }
async function runningHead(parent, left, right) {
  const r = AL('HORIZONTAL', 'Running head'); r.primaryAxisAlignItems = 'SPACE_BETWEEN'; r.counterAxisAlignItems = 'CENTER';
  parent.appendChild(r); r.layoutSizingHorizontal = 'FILL';
  r.appendChild(await txt(left, 'label', 'inkSoft', 'Left')); r.appendChild(await txt(right, 'label', 'ink', 'Page'));
}
async function buildTemplates() {
  let x = 0;
  { const f = pageFrame('A5 card · front', 420, 595, x); gap(f, 0);
    const cv = C.cover.createInstance(); f.appendChild(cv); cv.layoutSizingHorizontal = 'FILL';
    const body = AL('VERTICAL', 'Body'); pad(body, 16, 28, 18, 28); gap(body, 12); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
    await contentArea(body, 'Content · steps, needs, pictures');
    footerInst(body, 'RC-XX-00 · Rev A · side 1 of 2'); x += 480; }
  { const f = pageFrame('A5 card · back', 420, 595, x); pad(f, 28, 28, 18, 28); gap(f, 12);
    f.appendChild(C.heading.createInstance());
    await contentArea(f, 'Content · reference, troubleshooting, safety');
    footerInst(f, 'RC-XX-00 · Rev A · side 2 of 2'); x += 480; }
  { const f = pageFrame('A5 booklet page', 420, 595, x); pad(f, 24, 28, 18, 28); gap(f, 12);
    await runningHead(f, 'RoboCore · Manual name', '2');
    f.appendChild(await txt('Chapter title', 'h1', 'ink', 'Chapter'));
    await contentArea(f, 'Content');
    footerInst(f, 'RC-XX-00 · Rev A'); x += 480; }
  { const f = pageFrame('A4 portrait page', 595, 842, x); pad(f, 28); gap(f, 16);
    await runningHead(f, 'RoboCore · Manual name', '2');
    f.appendChild(await txt('Chapter title', 'h1', 'ink', 'Chapter'));
    await contentArea(f, 'Content');
    footerInst(f, 'RC-XX-00 · Rev A'); x += 655; }
  { const f = pageFrame('A4 landscape · assembly steps', 842, 595, x); pad(f, 24, 28, 18, 28); gap(f, 12);
    await runningHead(f, 'RoboCore · Build guide', '4');
    const grid = AL('HORIZONTAL', 'Step grid'); grid.layoutWrap = 'WRAP'; gap(grid, 16); grid.counterAxisSpacing = 16;
    f.appendChild(grid); grid.layoutSizingHorizontal = 'FILL'; grid.layoutSizingVertical = 'FILL';
    for (let i = 1; i <= 4; i++) {
      const cell = AL('VERTICAL', 'Step cell ' + i); gap(cell, 8); cell.resize(385, 222); cell.primaryAxisSizingMode = 'FIXED'; cell.counterAxisSizingMode = 'FIXED';
      grid.appendChild(cell);
      const s = C.step.createInstance(); cell.appendChild(s); s.layoutSizingHorizontal = 'FILL';
      setP(s, { Number: String(i), Title: 'Step title', Body: 'One action per step. The parts for this step are listed under the picture.' });
      const pic = AL('VERTICAL', 'Picture'); pic.fills = [paint('cream')]; pic.cornerRadius = 6; pic.primaryAxisAlignItems = 'CENTER'; pic.counterAxisAlignItems = 'CENTER';
      cell.appendChild(pic); pic.layoutSizingHorizontal = 'FILL'; pic.layoutSizingVertical = 'FILL';
      pic.appendChild(await txt('Line-art picture from RoboCore_V3_Renders', 'label', 'inkSoft', 'Hint'));
      const parts = AL('HORIZONTAL', 'Parts strip'); gap(parts, 8); parts.counterAxisAlignItems = 'CENTER';
      cell.appendChild(parts); parts.layoutSizingHorizontal = 'FILL';
      parts.appendChild(await txt('Parts', 'label', 'ink', 'Parts label'));
      parts.appendChild(await txt('2 × M3 × 8   ·   1 × side frame', 'small', 'ink', 'Parts list'));
    }
    const bottom = AL('HORIZONTAL', 'Bottom'); bottom.primaryAxisAlignItems = 'SPACE_BETWEEN'; bottom.counterAxisAlignItems = 'MAX';
    f.appendChild(bottom); bottom.layoutSizingHorizontal = 'FILL';
    bottom.appendChild(C.ruler.createInstance());
    const fi = C.footer.createInstance(); bottom.appendChild(fi); fi.resize(560, fi.height); setP(fi, { Right: 'RC-AS-01 · Rev A' });
  }
}

// ---------- 02 Quick Start ----------
async function buildFront() {
  const f = pageFrame('Quick Start · front', 420, 595, 0); gap(f, 0);
  const cv = C.cover.createInstance(); f.appendChild(cv); cv.layoutSizingHorizontal = 'FILL';
  setP(cv, { Title: 'Quick start', Subtitle: 'Make your first program run on RoboCore in about 10 minutes.', Kicker: 'Start here' });
  const sp = cv.findOne(n => n.name === 'Space'); if (sp) sp.visible = false;

  const body = AL('VERTICAL', 'Body'); pad(body, 14, 28, 18, 28); gap(body, 10); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
  const needWrap = AL('VERTICAL', 'You need'); gap(needWrap, 6); body.appendChild(needWrap); needWrap.layoutSizingHorizontal = 'FILL';
  needWrap.appendChild(await txt('You need', 'label', 'inkSoft', 'Label'));
  const needRow = AL('HORIZONTAL', 'Items'); gap(needRow, 12); needRow.counterAxisAlignItems = 'MIN'; needWrap.appendChild(needRow); needRow.layoutSizingHorizontal = 'FILL';
  for (const [t, ic] of [['RoboCore V2 controller, on its own or in your robot', 'cpu'], ['A USB-C cable that carries data (some only charge)', 'cable'], ['A computer with macOS, Windows or Linux', 'laptop']]) {
    const n = C.need.createInstance(); needRow.appendChild(n); n.layoutSizingHorizontal = 'FILL'; setP(n, { Text: t, Icon: C.icon[ic].id });
  }
  const div = figma.createRectangle(); div.name = 'Divider'; div.resize(364, 1); div.fills = [paint('line')]; body.appendChild(div); div.layoutSizingHorizontal = 'FILL';

  const steps = AL('VERTICAL', 'Steps'); gap(steps, 8); body.appendChild(steps); steps.layoutSizingHorizontal = 'FILL';
  async function stepRow(n, title, text, media) {
    const r = AL('HORIZONTAL', 'Step ' + n); gap(r, 12); r.counterAxisAlignItems = 'MIN'; steps.appendChild(r); r.layoutSizingHorizontal = 'FILL';
    const s = C.step.createInstance(); r.appendChild(s); s.layoutSizingHorizontal = 'FILL'; setP(s, { Number: String(n), Title: title, Body: text });
    const m = AL('VERTICAL', 'Media'); gap(m, 4); m.resize(104, 10); m.primaryAxisSizingMode = 'AUTO'; m.paddingTop = 3; r.appendChild(m);
    if (media) await media(m);
  }
  await stepRow(1, 'Charge', 'Connect the battery, then plug in the USB-C cable. You can carry on while it charges.', async m => {
    for (const [col, nm, mean] of [['Red', 'CHG', 'charging'], ['Green', 'FULL', 'full']]) { const i = variant(C.lightSet, 'Colour=' + col).createInstance(); m.appendChild(i); setP(i, { Name: nm, Meaning: mean }); }
  });
  await stepRow(2, 'Install', 'Download the RoboCore IDE and install it: plastalbotbuilders.com/robocore/download', async m => {
    const q = C.qrDownload.createInstance(); m.appendChild(q); q.resize(54, 54);
  });
  await stepRow(3, 'Connect', 'Slide the switch to ON and plug the board into your computer. In the IDE, open Board Setup, choose RoboCore V2 and press Connect.', async m => {
    for (const t of ['Board Setup', 'RoboCore V2', 'Connect']) { const l = C.label.createInstance(); m.appendChild(l); setP(l, { Text: t }); }
  });
  // Steps 4 and 5 share one row so the block picture and the Upload button sit beside both.
  const r45 = AL('HORIZONTAL', 'Steps 4-5'); gap(r45, 12); r45.counterAxisAlignItems = 'MIN'; steps.appendChild(r45); r45.layoutSizingHorizontal = 'FILL';
  const lc = AL('VERTICAL', 'Text'); gap(lc, 8); r45.appendChild(lc); lc.layoutSizingHorizontal = 'FILL';
  const s4 = C.step.createInstance(); lc.appendChild(s4); s4.layoutSizingHorizontal = 'FILL';
  setP(s4, { Number: '4', Title: 'Open Blink', Body: 'Open Examples, then Basics, then Blink an LED. These are the blocks inside it.' });
  const s5 = C.step.createInstance(); lc.appendChild(s5); s5.layoutSizingHorizontal = 'FILL';
  setP(s5, { Number: '5', Title: 'Upload', Body: 'Press Upload. The colour light on the board blinks once a second. You just programmed RoboCore!' });
  const m45 = AL('VERTICAL', 'Media'); gap(m45, 8); m45.resize(104, 10); m45.primaryAxisSizingMode = 'AUTO'; m45.paddingTop = 3; r45.appendChild(m45);
  const prog = AL('VERTICAL', 'Blink blocks'); m45.appendChild(prog);
  const hat = variant(C.blockSet, 'Category=Events').createInstance(); prog.appendChild(hat); setP(hat, { Text: 'forever' }); hat.bottomLeftRadius = 0;
  const mid = AL('HORIZONTAL', 'Mouth'); prog.appendChild(mid);
  const spine = figma.createRectangle(); spine.name = 'Spine'; spine.resize(8, 10); spine.fills = [paint('bEvents')]; mid.appendChild(spine); spine.layoutSizingVertical = 'FILL';
  const inner = AL('VERTICAL', 'Inside'); gap(inner, 1); inner.paddingTop = 1; inner.paddingBottom = 1; mid.appendChild(inner);
  for (const [cat, t] of [['Light', 'turn LED on'], ['Control', 'wait 1 secs'], ['Light', 'turn LED off'], ['Control', 'wait 1 secs']]) { const b = variant(C.blockSet, 'Category=' + cat).createInstance(); inner.appendChild(b); setP(b, { Text: t }); }
  const foot = figma.createRectangle(); foot.name = 'Foot'; foot.resize(44, 6); foot.fills = [paint('bEvents')]; foot.bottomLeftRadius = 3; foot.bottomRightRadius = 3; prog.appendChild(foot);
  prog.rescale(0.86);
  const btn = AL('HORIZONTAL', 'Upload button'); btn.counterAxisAlignItems = 'CENTER'; gap(btn, 4); pad(btn, 4, 8); btn.fills = [paint('navy')]; btn.cornerRadius = 4; m45.appendChild(btn);
  const ai = C.icon.arrow.createInstance(); ai.resize(10, 10); recolorStrokes(ai, 'cream', 1.5); btn.appendChild(ai);
  btn.appendChild(await txt('Upload', 'block', 'cream', 'Text'));
  spacer(body);
  footerInst(body, 'RC-QS-01 · Rev A · Nov 2026 · side 1 of 2', 'RoboCore · Designed and built in Zambia');
  return f;
}

async function buildBack(boardHash) {
  const f = pageFrame('Quick Start · back', 420, 595, 480); pad(f, 26, 28, 18, 28); gap(f, 10);
  const hr = AL('HORIZONTAL', 'Header'); hr.primaryAxisAlignItems = 'SPACE_BETWEEN'; hr.counterAxisAlignItems = 'CENTER'; f.appendChild(hr); hr.layoutSizingHorizontal = 'FILL';
  const h = C.heading.createInstance(); hr.appendChild(h); setP(h, { Text: 'Your board at a glance' });
  hr.appendChild(await txt('RoboCore V2 controller · rev 2.0', 'label', 'inkSoft', 'Board name'));

  const fig = figma.createFrame(); fig.name = 'Board figure'; fig.fills = []; fig.clipsContent = false; fig.resize(364, 190); f.appendChild(fig);
  // Board top render: RoboCore/hardware/controller_v2/renders/web/robocore-controller-top.png cropped to (85,100)-(1485,1340); part centres from robocore-controller-top-parts.json
  const s = 165 / 1240, iw = 1400 * s, x0 = (364 - iw) / 2, y0 = 6;
  const img = figma.createRectangle(); img.name = 'Board (top render)'; img.resize(iw, 165); img.x = x0; img.y = y0; img.fills = [{ type: 'IMAGE', imageHash: boardHash, scaleMode: 'FILL' }]; fig.appendChild(img);
  const P = (cx, cy) => [x0 + cx * s, y0 + cy * s];
  const labels = [['Colour light', P(77, 237), 'L', 30], ['Status lights', P(70, 393), 'L', 58], ['Reset', P(578.5, 633), 'L', 90], ['Boot', P(822, 633), 'R', 82], ['User button', P(1100, 896), 'R', 112], ['On/off switch', P(1335.5, 969), 'R', 142], ['Battery plug', P(472, 1145), 'BL', 0], ['USB-C', P(700, 1140.5), 'BR', 0]];
  for (const [t, pt, side, ly] of labels) {
    const tag = C.label.createInstance(); fig.appendChild(tag); setP(tag, { Text: t });
    let ax, ay;
    if (side === 'L') { tag.x = 80 - tag.width; tag.y = ly - tag.height / 2; ax = 80; ay = ly; }
    else if (side === 'R') { tag.x = 284; tag.y = ly - tag.height / 2; ax = 284; ay = ly; }
    else if (side === 'BL') { tag.x = 132 - tag.width; tag.y = 176; ax = 132; ay = 176 + tag.height / 2; }
    else { tag.x = 202; tag.y = 176; ax = 202; ay = 176 + tag.height / 2; }
    leader(fig, ax, ay, pt[0], pt[1]);
  }

  const leg = AL('HORIZONTAL', 'Status light legend'); leg.layoutWrap = 'WRAP'; gap(leg, 12); leg.counterAxisSpacing = 4; leg.counterAxisAlignItems = 'CENTER'; f.appendChild(leg); leg.layoutSizingHorizontal = 'FILL';
  for (const [col, nm, mean] of [['Red', 'CHG', 'charging'], ['Green', 'FULL', 'full'], ['Blue', 'USB', 'USB power'], ['Green', '3V3', 'board on'], ['Red', 'MOT', 'motors on']]) { const i = variant(C.lightSet, 'Colour=' + col).createInstance(); leg.appendChild(i); setP(i, { Name: nm, Meaning: mean }); }

  const cols = AL('HORIZONTAL', 'Columns'); gap(cols, 16); cols.counterAxisAlignItems = 'MIN'; f.appendChild(cols); cols.layoutSizingHorizontal = 'FILL';
  const left = AL('VERTICAL', 'If something is wrong'); gap(left, 6); cols.appendChild(left); left.layoutSizingHorizontal = 'FILL';
  const lh = C.heading.createInstance(); left.appendChild(lh); setP(lh, { Text: "If something's wrong" });
  for (const [q, a] of [["The IDE can't find the board", 'Try another cable: charge-only cables have no data wires. Then press Connect again.'], ["Upload won't start", 'Hold BOOT, tap RESET, let go of BOOT, then press Upload again.'], ['No lights at all', 'Slide the switch to ON and charge the battery.']]) {
    const it = AL('VERTICAL', 'Item'); gap(it, 1); left.appendChild(it); it.layoutSizingHorizontal = 'FILL';
    await wrapTxt(it, q, 'bodyStrong', 'ink', 'Question'); await wrapTxt(it, a, 'small', 'ink', 'Answer');
  }
  const right = AL('VERTICAL', "What's next"); gap(right, 6); cols.appendChild(right); right.layoutSizingHorizontal = 'FILL';
  const rh = C.heading.createInstance(); right.appendChild(rh); setP(rh, { Text: "What's next" });
  const nx = AL('HORIZONTAL', 'Build guide'); gap(nx, 8); nx.counterAxisAlignItems = 'MIN'; right.appendChild(nx); nx.layoutSizingHorizontal = 'FILL';
  const qs = C.qrStart.createInstance(); nx.appendChild(qs); qs.resize(50, 50);
  const nxt = AL('VERTICAL', 'Text'); gap(nxt, 1); nx.appendChild(nxt); nxt.layoutSizingHorizontal = 'FILL';
  await wrapTxt(nxt, 'Build your robot', 'bodyStrong', 'ink', 'Title'); await wrapTxt(nxt, 'Follow the build guide: plastalbotbuilders.com/robocore/start', 'small', 'ink', 'Text');
  const ex = AL('VERTICAL', 'Examples'); gap(ex, 1); right.appendChild(ex); ex.layoutSizingHorizontal = 'FILL';
  await wrapTxt(ex, 'Try more examples', 'bodyStrong', 'ink', 'Title'); await wrapTxt(ex, 'In the IDE, open Examples and work through Basics first.', 'small', 'ink', 'Text');

  const sv = variant(C.calloutSet, 'Type=Safety').createInstance(); f.appendChild(sv); sv.layoutSizingHorizontal = 'FILL';
  setP(sv, { Title: 'Battery safety', Body: '• Charge only through the RoboCore board, with an adult nearby.\n• Never short, bend, puncture or heat the cells. Keep them dry.\n• If anything gets hot, smells or swells: unplug it and switch off at once.\n• Switch off when you finish. Small parts: keep away from young children.' });

  const help = AL('HORIZONTAL', 'Help'); help.layoutWrap = 'WRAP'; gap(help, 12); help.counterAxisSpacing = 4; help.counterAxisAlignItems = 'CENTER'; f.appendChild(help); help.layoutSizingHorizontal = 'FILL';
  help.appendChild(await txt('Help', 'label', 'ink', 'Label'));
  for (const [ic, t] of [['chat', 'WhatsApp +260 975 608103'], ['mail', 'plastalbotbuilders@gmail.com'], ['globe', 'plastalbotbuilders.com/robocore']]) {
    const g = AL('HORIZONTAL', t); gap(g, 4); g.counterAxisAlignItems = 'CENTER'; help.appendChild(g);
    const i = C.icon[ic].createInstance(); i.resize(10, 10); recolorStrokes(i, 'ink', 1.4); g.appendChild(i);
    g.appendChild(await txt(t, 'small', 'ink', 'Text'));
  }
  spacer(f);
  footerInst(f, 'RC-QS-01 · Rev A · Nov 2026 · V2 rev 2.0 · IDE 1.0.2', 'RoboCore · Designed and built in Zambia');
  return f;
}

async function buildNotes() {
  const n = AL('VERTICAL', 'Quick Start · notes (not printed)'); n.x = 960; n.y = 0; n.resize(300, 10); n.counterAxisSizingMode = 'FIXED'; pad(n, 16); gap(n, 8);
  n.fills = [raw('#FFF0F7')]; n.strokes = [raw('#D6006F')]; n.strokeWeight = 1.5; n.cornerRadius = 6;
  await wrapTxt(n, 'MOCKUP NOTE (not printed)', 'h2', '#D6006F', 'Title');
  for (const line of [
    '1. Blink on a real V2: check the colour light really blinks (bring-up says "ran; Fred to confirm").',
    '2. plastalbotbuilders.com/robocore/start does not exist yet; the box points there too.',
    '3. Step 3: confirm Board Setup → RoboCore V2 → Connect in the 1.0.2 Mac app.',
    '4. Age marking and battery wording are not decided; check the rules for selling in Zambia.',
    'Covers: RoboCore V2 controller rev 2.0, RoboCore IDE 1.0.2. Words: RoboCore_Docs/quick_start/content.md.',
    'Print: A5, both sides, 100 %. The navy band needs 3 mm bleed at the printer.'
  ]) await wrapTxt(n, line, 'small', '#5A0030', 'Line');
  return n;
}

async function main() {
  await ask('ping'); report.steps.push('server ok');
  await Promise.all([['Barlow Condensed', 'Bold'], ['Barlow', 'Medium'], ['Barlow', 'SemiBold'], ['Inter', 'Regular']].map(([family, style]) => figma.loadFontAsync({ family, style })));
  await lookups(); report.steps.push('lookups ok');
  if (figma.root.name.indexOf('Troubleshooting') >= 0) { await buildTroubleshooting(); return; }
  if (figma.root.name.indexOf('Teacher') >= 0) { await buildTeacher(); return; }
  if (figma.root.name.indexOf('Mission') >= 0) { await buildMissions(); return; }
  if (figma.root.name.indexOf('IDE manual') >= 0) { await buildIDE(); return; }
  if (figma.root.name.indexOf('Controller') >= 0) { await buildController(); return; }
  if (figma.root.name.indexOf('Build guide') >= 0 || figma.root.children.some(pg => pg.name === '02 Build guide')) { await buildGuide(); return; }

  const tplPage = figma.root.children.find(pg => pg.name === '01 Templates');
  await figma.setCurrentPageAsync(tplPage);
  if (!tplPage.findOne(n => n.name === 'A5 card · front')) { await buildTemplates(); report.steps.push('templates built'); } else report.steps.push('templates kept');

  const qsPage = figma.root.children.find(pg => pg.name === '02 Quick Start' || pg.name === '02 Box cards and kit prep');
  qsPage.name = '02 Box cards and kit prep';
  await figma.setCurrentPageAsync(qsPage);
  for (const n of qsPage.children.slice()) if (n.name.indexOf('Quick Start ·') === 0) n.remove();
  const assets = await ask('assets');
  const boardHash = figma.createImage(new Uint8Array(assets.board)).hash;
  const front = await buildFront(); const back = await buildBack(boardHash); await buildNotes();
  report.steps.push('quick start built');
  const [sfront, sback] = await buildSafety(qsPage); report.steps.push('safety leaflet built');
  report.safety = [measure(sfront), measure(sback)];
  const [kp1, kp2] = await buildKitPrep(qsPage); report.steps.push('kit prep built'); report.kitprep = [measure(kp1), measure(kp2)];
  report.front = measure(front); report.back = measure(back);
  report.ids = { front: front.id, back: back.id };

  for (const [node, name, scale] of [[front, 'qs_front.png', 2.5], [back, 'qs_back.png', 2.5], [sfront, 'sf_front.png', 2.5], [sback, 'sf_back.png', 2.5], [kp1, 'kp_page1.png', 2], [kp2, 'kp_page2.png', 2]]) { const bytes = await node.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: scale } }); await ask('file', { name, bytes }); }
  for (const [node, name] of [[front, 'RC-QS-01_front.pdf'], [back, 'RC-QS-01_back.pdf'], [sfront, 'RC-SF-01_front.pdf'], [sback, 'RC-SF-01_back.pdf'], [kp1, 'RC-KP-01_page1.pdf'], [kp2, 'RC-KP-01_page2.pdf']]) { const bytes = await node.exportAsync({ format: 'PDF' }); await ask('file', { name, bytes }); }
  figma.viewport.scrollAndZoomIntoView([front, back]);
  report.steps.push('quick start exported');

  await figma.setCurrentPageAsync(tplPage);
  if (false) for (const t of tplPage.children) { const bytes = await t.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 1 } }); await ask('file', { name: 'tpl_' + t.name.replace(/[^A-Za-z0-9]+/g, '_') + '.png', bytes }); }
  report.steps.push('templates exported');
  await figma.setCurrentPageAsync(qsPage);
}

// ======================================================================= Build guide RC-AS-01
// Runs when the file is called "... Build guide ..." or has a page "02 Build guide" (a duplicate of the docs file).
// Step pictures + arrow positions come from RoboCore_V3_Renders/tools/assembly_steps.py, copied to ../assets/assembly.
const GW = 842, GH = 595;
const pad2 = n => (n < 10 ? '0' : '') + n;
const DOC = 'RC-AS-01 · Rev A draft · Nov 2026';
const STEP_TEXT = {
  1: { bag: 'A', turn: true, title: 'Front V-wheels', body: 'Put a nut in each pocket. Push the screw through the wall, the wheel and the rib into the nut.', parts: '2 × V-wheel   ·   2 × M5×25   ·   2 × M5 nut', tools: '3 mm hex key, 8 mm spanner' },
  2: { bag: 'A', turn: true, title: 'Rear V-wheels', body: 'Drop each nut in about 16 mm from the side and slide it out along the channel. Then fit the wheel and screw.', parts: '2 × V-wheel   ·   2 × M5×25   ·   2 × M5 nut', tools: '3 mm hex key, 8 mm spanner' },
  3: { bag: 'A', title: 'Upper bridge', body: 'Lower the bridge in and screw it to both side frames.', warn: 'Fit the two lower screws now: the motors cover them later.', parts: 'Upper bridge   ·   4 × M3×10', tools: '2.0 mm hex key' },
  4: { bag: 'A', title: 'Motors', body: 'Slide each motor in, round end first, through the opening in the side. Screw it on from the wheel side.', parts: '2 × motor   ·   4 × M3×25', tools: '2.0 mm hex key' },
  5: { bag: 'B', teacher: true, title: 'Battery cradle', body: 'Fit the cell contacts and the battery lead. Put the cells in, + to +. Screw the cradle on from below.', draft: 'Contacts and lead: check on the first build', parts: 'Battery cradle   ·   3 × 18650 cell   ·   4 × M3×10', tools: '2.0 mm hex key' },
  6: { bag: 'B', turn: true, title: 'Line sensor', body: 'Screw the line sensor on, sensors facing down.', draft: 'Prototype: bought module, check the mount', parts: 'Line sensor   ·   2 × M3×10', tools: '2.0 mm hex key' },
  7: { bag: 'B', title: 'Ultrasonic sensor', body: 'Push the sensor into its pockets at the front, pins up.', draft: 'Prototype: bought HC-SR04P, how it is held: check', parts: 'Ultrasonic sensor' },
  8: { bag: 'C', title: 'Controller', body: 'Set the controller on its four supports, USB-C to the back, and screw it down.', parts: 'RoboCore V2 controller   ·   4 × M2×6', tools: 'PH0 screwdriver' },
  9: { bag: 'C', title: 'Rear deck', body: 'Screw the deck onto the ledges at the back.', parts: 'Rear deck   ·   4 × M3×10', tools: '2.0 mm hex key' },
  10: { bag: 'C', title: 'Drive wheels', body: 'Stretch a tyre onto each wheel, then press the wheels onto the motor shafts.', parts: '2 × drive wheel   ·   2 × tyre' },
  11: { bag: 'D', title: 'Jaws into the gripper', body: 'Mesh the gears so the jaws are mirror images and slide them into the head. Two screws from below, one from the top.', warn: 'The two lower screws: stop as soon as they touch.', parts: '2 × jaw   ·   gripper head   ·   3 × M3×10', tools: '2.0 mm hex key' },
  12: { bag: 'D', teacher: true, title: 'Gripper servo', body: 'Centre the servo first (page 2). Drop it onto the horn and fit its two screws.', parts: 'Servo   ·   2 × servo screw', tools: 'PH1 screwdriver' },
  13: { bag: 'D', title: 'Left lift arm', body: 'Screw from outside, nyloc nut inside. The arm must swing freely.', parts: 'Lift arm L   ·   M3×14   ·   M3 nyloc', tools: '2.0 mm hex key, 5.5 mm spanner' },
  14: { bag: 'D', teacher: true, title: 'Lift servo', body: 'Centre the servo. Lower it in a little to the left, then slide it right into the hole. Fit its two screws.', warn: 'Bend the cable aside to reach the front screw.', parts: 'Servo   ·   2 × servo screw', tools: 'PH1 screwdriver' },
  15: { bag: 'D', title: 'Right lift arm', body: 'Hold the arm level and press it onto the servo shaft from outside. Fit the small servo screw.', parts: 'Lift arm R   ·   M2.5×4 servo screw', tools: 'PH1 screwdriver' },
  16: { bag: 'D', title: 'Lift links', body: 'Screw each link to the frame: screw from outside, nyloc inside. Both must swing freely.', parts: '2 × lift link   ·   2 × M3×14   ·   2 × M3 nyloc', tools: '2.0 mm hex key, 5.5 mm spanner' },
  17: { bag: 'D', teacher: true, title: 'Gripper on the lift', body: 'Hang the gripper on the arms and links: four screws from outside, nylocs inside. Move the lift by hand: nothing may rub.', parts: 'Gripper (steps 11–12)   ·   4 × M3×14   ·   4 × M3 nyloc', tools: '2.0 mm hex key, 5.5 mm spanner' },
};
const NOARROW_ALL = ['jaw_brgL', 'jaw_brgR', 'horn', 'horn_scr', 'brg_armL', 'brg_armR', 'brg_links', 'cradle_scr'];
const NOARROW_17 = ['jawL', 'jawR', 'stub_low', 'stub_up', 'gservo', 'gtab', 'h_nut'];
const noArrow = (n, g) => NOARROW_ALL.indexOf(g) >= 0 || (n === 17 && NOARROW_17.indexOf(g) >= 0);
const IMG = {}, META = {};
async function image(path) { if (!IMG[path]) { const r = await ask('get', { path }); IMG[path] = figma.createImage(new Uint8Array(r.bytes)).hash; } return IMG[path]; }
async function imageRect(parent, path, w, h, x, y, name, natW, natH) {
  // fits the image into w×h at (x, y), keeping its shape; returns {x, y, s} of the placed image
  const hash = await image(path);
  let iw = w, ih = h;
  if (natW && natH) { const s = Math.min(w / natW, h / natH); iw = natW * s; ih = natH * s; }
  const r = figma.createRectangle(); r.name = name || path; r.resize(iw, ih); r.x = x + (w - iw) / 2; r.y = y + (h - ih) / 2;
  r.fills = [{ type: 'IMAGE', imageHash: hash, scaleMode: 'FIT' }]; parent.appendChild(r);
  return { x: r.x, y: r.y, s: natW ? iw / natW : 1 };
}
async function arrow(parent, x0, y0, x1, y1) {
  const L = Math.hypot(x1 - x0, y1 - y0); if (L < 9) return;
  const a = 0.30, b = 0.86;
  const sx = x0 + (x1 - x0) * a, sy = y0 + (y1 - y0) * a, ex = x0 + (x1 - x0) * b, ey = y0 + (y1 - y0) * b;
  const mx = Math.min(sx, ex), my = Math.min(sy, ey);
  const v = figma.createVector(); v.name = 'Arrow'; parent.appendChild(v);
  await v.setVectorNetworkAsync({ vertices: [{ x: sx - mx, y: sy - my, strokeCap: 'NONE' }, { x: ex - mx, y: ey - my, strokeCap: 'ARROW_EQUILATERAL' }], segments: [{ start: 0, end: 1 }], regions: [] });
  v.x = mx; v.y = my; v.strokes = [paint('ink')]; v.strokeWeight = 1.1; v.dashPattern = [3, 2]; v.fills = [];
}
async function tag(parent, text, fill, textFill, stroke) {
  const t = AL('HORIZONTAL', 'Tag · ' + text); t.counterAxisAlignItems = 'CENTER'; pad(t, 2, 6); t.cornerRadius = 999;
  if (stroke) { t.strokes = [paint(stroke)]; t.strokeWeight = 1; t.strokeAlign = 'INSIDE'; }
  t.fills = [fill.charAt(0) === '#' ? raw(fill) : paint(fill)]; parent.appendChild(t);
  t.appendChild(await txt(text, 'label', textFill, 'Text')); return t;
}
async function draftTag(parent, text) { return tag(parent, 'Draft · ' + text, '#D6006F', '#FFFFFF'); }
async function warnRow(parent, text) {
  const r = AL('HORIZONTAL', 'Warning'); gap(r, 6); r.counterAxisAlignItems = 'CENTER'; parent.appendChild(r); r.layoutSizingHorizontal = 'FILL';
  const i = C.icon.alert.createInstance(); i.resize(12, 12); recolorStrokes(i, 'ink', 1.6); r.appendChild(i);
  await wrapTxt(r, text, 'bodyStrong', 'ink', 'Text'); return r;
}
async function guidePage(name, idx) {
  const f = pageFrame('Guide · ' + name, GW, GH, (idx % 3) * (GW + 60), Math.floor(idx / 3) * (GH + 60)); pad(f, 22, 28, 16, 28); gap(f, 10);
  await runningHead(f, 'RoboCore · Build guide', String(idx + 1));
  return f;
}
function guideFooter(f, idx) { footerInst(f, DOC + ' · page ' + (idx + 1), 'RoboCore · Designed and built in Zambia'); }

async function stepCell(parent, n, w, picH) {
  const S = STEP_TEXT[n], m = META[n];
  const cell = AL('VERTICAL', 'Step ' + n); gap(cell, 6); cell.resize(w, 10); cell.counterAxisSizingMode = 'FIXED'; cell.primaryAxisSizingMode = 'AUTO'; parent.appendChild(cell);
  const head = AL('HORIZONTAL', 'Header'); gap(head, 8); head.counterAxisAlignItems = 'MIN'; cell.appendChild(head); head.layoutSizingHorizontal = 'FILL';
  const st = C.step.createInstance(); head.appendChild(st); st.layoutSizingHorizontal = 'FILL'; setP(st, { Number: String(n), Title: S.title, Body: S.body });
  const tags = AL('VERTICAL', 'Tags'); gap(tags, 3); tags.counterAxisAlignItems = 'MAX'; tags.paddingTop = 3; head.appendChild(tags);
  const bag = C.label.createInstance(); tags.appendChild(bag); setP(bag, { Text: 'Bag ' + S.bag });
  if (S.turn) await tag(tags, 'Turn it over', 'yellow', 'ink');
  if (S.teacher) await tag(tags, 'Teacher check', 'paper', 'ink', 'ink');
  const pic = figma.createFrame(); pic.name = 'Picture'; pic.fills = []; pic.clipsContent = false; pic.resize(w, picH); cell.appendChild(pic);
  const pl = await imageRect(pic, 'assembly/step_' + pad2(n) + '.png', w, picH, 0, 0, 'Step ' + n + ' picture', m.width, m.height);
  for (const mv of m.moves) if (!noArrow(n, mv.group)) await arrow(pic, pl.x + mv.exploded[0] * pl.s, pl.y + mv.exploded[1] * pl.s, pl.x + mv.fitted[0] * pl.s, pl.y + mv.fitted[1] * pl.s);
  if (S.draft) { const d = AL('HORIZONTAL', 'Draft'); cell.appendChild(d); await draftTag(d, S.draft); }
  if (S.warn) await warnRow(cell, S.warn);
  const ps = AL('HORIZONTAL', 'Parts'); gap(ps, 8); ps.counterAxisAlignItems = 'MIN'; cell.appendChild(ps); ps.layoutSizingHorizontal = 'FILL';
  ps.appendChild(await txt('Parts', 'label', 'inkSoft', 'Label'));
  await wrapTxt(ps, S.parts + (S.tools ? '      Tools: ' + S.tools : ''), 'small', 'ink', 'List');
  return cell;
}
async function stepsPage(name, idx, ids, w, picH) {
  const f = await guidePage(name, idx);
  const grid = AL('HORIZONTAL', 'Steps'); grid.layoutWrap = 'WRAP'; gap(grid, 16); grid.counterAxisSpacing = 12; grid.counterAxisAlignItems = 'MIN';
  f.appendChild(grid); grid.layoutSizingHorizontal = 'FILL';
  for (const n of ids) await stepCell(grid, n, w, picH);
  spacer(f); guideFooter(f, idx); return f;
}
async function list(parent, lines, style, icon) {
  for (const line of lines) {
    const r = AL('HORIZONTAL', 'Item'); gap(r, 6); r.counterAxisAlignItems = 'MIN'; parent.appendChild(r); r.layoutSizingHorizontal = 'FILL';
    if (icon) { const i = C.icon[icon].createInstance(); i.resize(11, 11); recolorStrokes(i, 'ink', 1.5); r.appendChild(i); }
    else r.appendChild(await txt('•', style || 'body', 'ink', 'Bullet'));
    await wrapTxt(r, line, style || 'body', 'ink', 'Text');
  }
}
function col(parent, name, w) { const c = AL('VERTICAL', name); gap(c, 6); c.resize(w, 10); c.counterAxisSizingMode = 'FIXED'; c.primaryAxisSizingMode = 'AUTO'; parent.appendChild(c); return c; }
async function heading(parent, text) { const h = C.heading.createInstance(); parent.appendChild(h); setP(h, { Text: text }); return h; }

// screws and nuts drawn at 1:1 (1 mm = 72/25.4 pt), side view; nuts and bearings face view
const MMPT = 72 / 25.4;
function hwDrawing(kind, d, L) {
  const g = figma.createFrame(); g.name = 'Drawing 1:1'; g.fills = []; g.clipsContent = false;
  const shape = (node) => { node.fills = [paint('cream')]; node.strokes = [paint('ink')]; node.strokeWeight = 0.6; g.appendChild(node); return node; };
  if (kind === 'button' || kind === 'pan' || kind === 'tapper') {
    const hd = (kind === 'button' ? (d === 5 ? 9.5 : 5.7) : kind === 'pan' ? 2 * d : 4) * MMPT, hh = (kind === 'button' ? 0.55 * d : 0.7 * d) * MMPT;
    const sd = d * MMPT, sl = L * MMPT;
    g.resize(hh + sl, hd);
    const h = shape(figma.createRectangle()); h.resize(hh, hd); h.x = 0; h.y = 0; h.topLeftRadius = h.bottomLeftRadius = Math.min(hh, hd / 2);
    const s = shape(figma.createRectangle()); s.resize(sl, sd); s.x = hh; s.y = (hd - sd) / 2;
    if (kind === 'tapper') s.topRightRadius = s.bottomRightRadius = sd / 2;
  } else if (kind === 'nut' || kind === 'nyloc') {
    const af = (d === 5 ? 8 : 5.5) * MMPT, D = af / Math.cos(Math.PI / 6);
    g.resize(D, D);
    const hx = shape(figma.createPolygon()); hx.pointCount = 6; hx.resize(D, D);
    const hole = figma.createEllipse(); hole.resize(d * MMPT, d * MMPT); hole.x = (D - d * MMPT) / 2; hole.y = (D - d * MMPT) / 2; hole.fills = [paint('paper')]; hole.strokes = [paint('ink')]; hole.strokeWeight = 0.6; g.appendChild(hole);
  } else if (kind === 'bearing') {
    const D = 7 * MMPT; g.resize(D, D);
    const o = shape(figma.createEllipse()); o.resize(D, D);
    const i = figma.createEllipse(); i.resize(3 * MMPT, 3 * MMPT); i.x = i.y = (D - 3 * MMPT) / 2; i.fills = [paint('paper')]; i.strokes = [paint('ink')]; i.strokeWeight = 0.6; g.appendChild(i);
  }
  return g;
}

async function buildGuide() {
  report.mode = 'build guide';
  const pg = figma.root.children.find(p => p.name === '02 Build guide') || figma.root.children.find(p => p.name === '02 Quick Start');
  pg.name = '02 Build guide';
  await figma.setCurrentPageAsync(pg);
  for (const n of pg.children.slice()) if (n.name.indexOf('Quick Start ·') === 0 || n.name.indexOf('Guide ·') === 0) n.remove();
  for (let i = 1; i <= 17; i++) META[i] = (await ask('json', { path: 'assembly/step_' + pad2(i) + '.json' })).data;
  const pages = [];

  // 1 · Cover
  { const f = pageFrame('Guide · p01 Cover', GW, GH, 0, 0);
    f.layoutMode = 'NONE';
    const band = figma.createFrame(); band.name = 'Navy band'; band.resize(330, GH); band.fills = [paint('navy')]; f.appendChild(band);
    const lg = C.logo.createInstance(); band.appendChild(lg); lg.x = 32; lg.y = 36;
    const inner = AL('VERTICAL', 'Title block'); gap(inner, 10); inner.resize(266, 10); inner.counterAxisSizingMode = 'FIXED'; band.appendChild(inner); inner.x = 32; inner.y = 190;
    await wrapTxt(inner, 'Build guide', 'display', 'cream', 'Title');
    await wrapTxt(inner, 'Build your RoboCore robot, step by step: chassis, power, controller, lift and gripper. For students, with a teacher to help.', 'body', 'cream', 'Subtitle');
    const acc = figma.createRectangle(); acc.name = 'Accent'; acc.resize(48, 4); acc.fills = [paint('yellow')]; inner.appendChild(acc);
    const meta = AL('VERTICAL', 'Document'); gap(meta, 3); meta.resize(266, 10); meta.counterAxisSizingMode = 'FIXED'; band.appendChild(meta); meta.x = 32; meta.y = GH - 96;
    await wrapTxt(meta, 'RC-AS-01 · Rev A · draft, November 2026', 'label', 'yellow', 'ID');
    await wrapTxt(meta, 'For the RoboCore V3 robot (V-wheel version) with the RoboCore V2 controller. About 2 hours.', 'small', 'cream', 'Covers');
    await wrapTxt(meta, 'Designed and built in Zambia · Plastal-Bot Builders', 'small', 'cream', 'Line');
    await imageRect(f, 'robot_iso_fl.png', 470, 420, 350, 100, 'Robot (colour render)', 1800, 1054);
    const d = AL('HORIZONTAL', 'Draft stamp'); f.appendChild(d); d.x = 560; d.y = 36; await draftTag(d, 'order from CAD, not yet test-built');
    pages.push(f); }

  // 2 · Before you start
  { const f = await guidePage('p02 Before you start', 1);
    f.appendChild(await txt('Before you start', 'h1', 'ink', 'Title'));
    const row = AL('HORIZONTAL', 'Columns'); gap(row, 24); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
    const c1 = col(row, 'Kit', 246), c2 = col(row, 'Tools and pictures', 246), c3 = col(row, 'Servo and safety', 246);
    await heading(c1, 'In your kit');
    await list(c1, ['Bag A · chassis and wheels: frame, upper bridge, 4 V-wheels, 2 motors', 'Bag B · power and sensors: battery cradle, 3 cells, line sensor, ultrasonic sensor', 'Bag C · controller and back: controller, rear deck, 2 drive wheels, 2 tyres', 'Bag D · lift and gripper: 2 arms, 2 links, gripper head, 2 jaws, 2 servos', 'Every bag has its own screws. Open one bag at a time.'], 'small');
    await heading(c1, 'Already done for you');
    await list(c1, ['Metal inserts in the motor supports', 'All 10 bearings in the arms, links and jaws', 'The servo horn on the right jaw', 'Tight holes opened, controller tested'], 'small', 'check');
    await heading(c2, 'Tools');
    await list(c2, ['2.0 mm hex key: M3 screws', '3 mm hex key: M5 screws', '5.5 mm spanner: M3 nylocs', '8 mm spanner: M5 nuts', 'Small cross screwdriver (PH0, PH1): M2 and servo screws'], 'small', 'wrench');
    await heading(c2, 'How to read the pictures');
    const leg = AL('VERTICAL', 'Legend'); gap(leg, 6); c2.appendChild(leg); leg.layoutSizingHorizontal = 'FILL';
    for (const [kind, text] of [['new', 'New in this step'], ['old', 'Already fitted'], ['arrow', 'Where it goes'], ['turn', 'Turn the robot over first'], ['teacher', 'Show your teacher before you go on']]) {
      const r = AL('HORIZONTAL', text); gap(r, 8); r.counterAxisAlignItems = 'CENTER'; leg.appendChild(r);
      if (kind === 'new') { const s = figma.createRectangle(); s.resize(26, 14); s.cornerRadius = 3; s.fills = [raw('#FBE9B7')]; s.strokes = [paint('ink')]; s.strokeWeight = 1.2; r.appendChild(s); }
      if (kind === 'old') { const s = figma.createRectangle(); s.resize(26, 14); s.cornerRadius = 3; s.fills = []; s.strokes = [raw('#A9B1BE')]; s.strokeWeight = 1; r.appendChild(s); }
      if (kind === 'arrow') { const box = figma.createFrame(); box.resize(26, 14); box.fills = []; r.appendChild(box); await arrow(box, -14, 7, 40, 7); }
      if (kind === 'turn') await tag(r, 'Turn it over', 'yellow', 'ink');
      if (kind === 'teacher') await tag(r, 'Teacher check', 'paper', 'ink', 'ink');
      r.appendChild(await txt(text, 'small', 'ink', 'Text'));
    }
    await list(c2, ['Screws go into plastic: stop as soon as they are snug.', 'Not sure of a screw? Lay it on the 1:1 drawings on page 3.'], 'small');
    await heading(c3, 'Centre a servo (Bag D)');
    await list(c3, ['Plug the servo into SERVO 1, brown wire to GND.', 'Fit the battery and switch ON.', 'In the IDE, upload the Servo centre example.', 'Wait 2 seconds, switch OFF, unplug. Don\'t turn the shaft by hand.'], 'small');
    const dd = AL('HORIZONTAL', 'Draft'); c3.appendChild(dd); await draftTag(dd, 'the IDE has no Servo centre example yet');
    const sv = variant(C.calloutSet, 'Type=Safety').createInstance(); c3.appendChild(sv); sv.layoutSizingHorizontal = 'FILL';
    setP(sv, { Title: 'Work safely', Body: '• Build with your teacher nearby.\n• Small parts: keep away from young children.\n• Switch OFF before you plug or unplug anything.\n• Cells: + to +, never short them.' });
    spacer(f); guideFooter(f, 1); pages.push(f); }

  // 3 · Parts
  { const f = await guidePage('p03 Parts', 2);
    f.appendChild(await txt('Parts', 'h1', 'ink', 'Title'));
    const row = AL('HORIZONTAL', 'Columns'); gap(row, 24); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
    const left = col(row, 'Printed and bought', 420), right = col(row, 'Screws and nuts', 342);
    await heading(left, 'Main parts');
    const grid = AL('HORIZONTAL', 'Tiles'); grid.layoutWrap = 'WRAP'; gap(grid, 8); grid.counterAxisSpacing = 8; left.appendChild(grid); grid.layoutSizingHorizontal = 'FILL';
    for (const [file, name, qty, nat] of [['frame', 'Frame', 1, [1664, 1404]], ['handle', 'Upper bridge', 1, null], ['cradle', 'Battery cradle', 1, null], ['deck', 'Rear deck', 1, null], ['lift', 'Lift and gripper (Bag D)', 1, [1664, 1509]], ['wheel', 'Drive wheel + tyre', 2, null], ['vwheel', 'V-wheel', 4, null], ['cells', '18650 cell', 3, null]]) {
      const t = AL('VERTICAL', 'Tile · ' + name); gap(t, 3); t.counterAxisAlignItems = 'CENTER'; pad(t, 6); t.resize(97, 10); t.counterAxisSizingMode = 'FIXED'; t.primaryAxisSizingMode = 'AUTO'; t.fills = [paint('cream')]; t.cornerRadius = 6; grid.appendChild(t);
      const box = figma.createFrame(); box.name = 'Image'; box.fills = []; box.resize(85, 62); t.appendChild(box);
      await imageRect(box, 'parts/part_' + file + '.png', 85, 62, 0, 0, name);
      const cap = await txt(name + (qty > 1 ? '  × ' + qty : ''), 'small', 'ink', 'Name'); cap.textAlignHorizontal = 'CENTER'; cap.textAutoResize = 'HEIGHT'; t.appendChild(cap); cap.layoutSizingHorizontal = 'FILL';
    }
    await heading(left, 'Also in the kit');
    await wrapTxt(left, 'RoboCore V2 controller · 2 gearmotors with encoders (XRP type) · 2 MG90S servos · ultrasonic sensor · line sensor · battery lead (XT30) and cell contacts · cables: 2 motor, 4 jumper wires, 1 line sensor · cable ties', 'small', 'ink', 'Bought');
    await heading(right, 'Screws and nuts at 1:1');
    const rows = AL('VERTICAL', 'Hardware'); gap(rows, 7); right.appendChild(rows); rows.layoutSizingHorizontal = 'FILL';
    for (const [kind, d, L, name, qty, bags] of [['button', 5, 25, 'M5 × 25', 4, 'A'], ['nut', 5, 0, 'M5 nut', 4, 'A'], ['button', 3, 25, 'M3 × 25', 4, 'A'], ['button', 3, 14, 'M3 × 14', 7, 'D'], ['button', 3, 10, 'M3 × 10', 17, 'A 4 · B 6 · C 4 · D 3'], ['nyloc', 3, 0, 'M3 nyloc', 7, 'D'], ['pan', 2, 6, 'M2 × 6', 4, 'C'], ['tapper', 2, 8, 'Servo screw 2 × 8', 4, 'D (servo bags)'], ['pan', 2.5, 4, 'Servo screw M2.5 × 4', 1, 'D (lift servo bag)'], ['bearing', 3, 0, 'Bearing 683ZZ (fitted)', 10, '—']]) {
      const r = AL('HORIZONTAL', name); gap(r, 10); r.counterAxisAlignItems = 'CENTER'; rows.appendChild(r); r.layoutSizingHorizontal = 'FILL';
      const holder = AL('HORIZONTAL', 'Holder'); holder.resize(110, 10); holder.primaryAxisSizingMode = 'FIXED'; holder.counterAxisSizingMode = 'AUTO'; holder.counterAxisAlignItems = 'CENTER'; r.appendChild(holder);
      holder.appendChild(hwDrawing(kind, d, L));
      const tx = AL('VERTICAL', 'Text'); gap(tx, 0); r.appendChild(tx); tx.layoutSizingHorizontal = 'FILL';
      await wrapTxt(tx, name + '   × ' + qty, 'bodyStrong', 'ink', 'Name');
      await wrapTxt(tx, 'Bag ' + bags, 'small', 'inkSoft', 'Bags');
    }
    const ru = C.ruler.createInstance(); right.appendChild(ru);
    spacer(f); guideFooter(f, 2); pages.push(f); }

  // 4–7 · steps 1–16, four per page
  pages.push(await stepsPage('p04 Steps 1-4', 3, [1, 2, 3, 4], 383, 160));
  pages.push(await stepsPage('p05 Steps 5-8', 4, [5, 6, 7, 8], 383, 160));
  pages.push(await stepsPage('p06 Steps 9-12', 5, [9, 10, 11, 12], 383, 160));
  pages.push(await stepsPage('p07 Steps 13-16', 6, [13, 14, 15, 16], 383, 160));

  // 8 · step 17 + wiring
  { const f = await guidePage('p08 Step 17 and wiring', 7);
    const row = AL('HORIZONTAL', 'Columns'); gap(row, 20); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
    await stepCell(row, 17, 440, 300);
    const w = col(row, 'Step 18 wiring', 326);
    const st = C.step.createInstance(); w.appendChild(st); st.layoutSizingHorizontal = 'FILL';
    setP(st, { Number: '18', Title: 'Plug in the cables', Body: 'Switch OFF first. Plug every cable into its socket, then tidy them with cable ties. Plug the battery in last.' });
    { const tr = AL('HORIZONTAL', 'Tags'); w.appendChild(tr); await tag(tr, 'Teacher check', 'paper', 'ink', 'ink'); }
    const fig = figma.createFrame(); fig.name = 'Board figure'; fig.fills = []; fig.clipsContent = false; fig.resize(326, 190); w.appendChild(fig);
    const s = 168 / 1240, iw = 1400 * s, x0 = (326 - iw) / 2, y0 = 4;
    const img = figma.createRectangle(); img.name = 'Board'; img.resize(iw, 168); img.x = x0; img.y = y0; img.fills = [{ type: 'IMAGE', imageHash: await image('board_top_crop.png'), scaleMode: 'FILL' }]; fig.appendChild(img);
    const P = (cx, cy) => [x0 + (cx / 2 - 85) * s, y0 + (cy / 2 - 100) * s];
    for (const [t, ref, side, ly] of [['Motor 1', P(638, 658), 'L', 30], ['Servo 1', P(506, 1356), 'L', 78], ['Ultrasonic', P(651, 2470), 'L', 150], ['Motor 2', P(2503, 658), 'R', 30], ['Servo 2', P(2634, 1356), 'R', 78], ['Line', P(2382, 2470), 'R', 150], ['Battery', P(1114, 2490), 'B', 0]]) {
      const tg = C.label.createInstance(); fig.appendChild(tg); setP(tg, { Text: t });
      let ax, ay;
      if (side === 'L') { tg.x = x0 - 6 - tg.width; tg.y = ly - tg.height / 2; ax = x0 - 6; ay = ly; }
      else if (side === 'R') { tg.x = x0 + iw + 6; tg.y = ly - tg.height / 2; ax = x0 + iw + 6; ay = ly; }
      else { tg.x = x0 + 30; tg.y = y0 + 172; ax = tg.x + tg.width / 2; ay = tg.y; }
      leader(fig, ax, ay, ref[0], ref[1]);
    }
    await list(w, ['MOTOR 1: left motor · MOTOR 2: right motor', 'SERVO 1: lift servo · SERVO 2: gripper servo (brown wire to GND)', 'ULTRASONIC: the 4 jumper wires (VCC, TRIG, ECHO, GND)', 'LINE: line sensor cable', 'XT30: battery lead, last of all'], 'small');
    await warnRow(w, 'Prototype boards (V2.0): use the reversed motor cables. V2.1 boards take the normal cables.');
    const dd = AL('HORIZONTAL', 'Draft'); w.appendChild(dd); await draftTag(dd, 'servo ports: confirm with the firmware');
    spacer(f); guideFooter(f, 7); pages.push(f); }

  // 9 · first test
  { const f = await guidePage('p09 First test', 8);
    const row = AL('HORIZONTAL', 'Columns'); gap(row, 24); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
    const l = col(row, 'Test', 380);
    const st = C.step.createInstance(); l.appendChild(st); st.layoutSizingHorizontal = 'FILL';
    setP(st, { Number: '19', Title: 'Test it', Body: 'Check each part once before you write your own programs.' });
    { const tr = AL('HORIZONTAL', 'Tags'); l.appendChild(tr); await tag(tr, 'Teacher check', 'paper', 'ink', 'ink'); }
    await list(l, ['Switch ON: the green 3V3 light comes on.', 'Plug in USB-C. In the IDE open Examples, then RoboCore V2 board test, and press Upload.', 'Follow the Serial Monitor. Every check should pass.', 'Lift the robot: both drive wheels turn forward and their counts go up.', 'The lift moves from the floor to the top without rubbing.', 'The gripper opens and closes.', 'Wave a hand in front: the distance changes. Over a black line, the line sensor sees it.'], 'small', 'check');
    const dd = AL('HORIZONTAL', 'Draft'); l.appendChild(dd); await draftTag(dd, 'board test may not cover the lift and gripper yet');
    await heading(l, 'Need help?');
    await list(l, ['WhatsApp +260 975 608103', 'plastalbotbuilders@gmail.com', 'plastalbotbuilders.com/robocore'], 'small', 'chat');
    const r = col(row, 'Done', 382); r.counterAxisAlignItems = 'CENTER';
    const box = figma.createFrame(); box.name = 'Robot'; box.fills = []; box.resize(382, 330); r.appendChild(box);
    await imageRect(box, 'robot_lineart_iso_fr.png', 382, 330, 0, 0, 'Robot line art', 1400, 1214);
    const done = await txt('Well done! Your RoboCore is ready.', 'h1', 'ink', 'Done'); r.appendChild(done);
    await wrapTxt(r, 'Next: the Quick Start card and the missions.', 'body', 'inkSoft', 'Next');
    spacer(f); guideFooter(f, 8); pages.push(f); }

  report.steps.push('guide built');
  report.pages = pages.map(p => Object.assign({ name: p.name }, measure(p)));
  for (const p of pages) {
    const png = await p.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 1.5 } });
    await ask('file', { name: 'guide_' + p.name.slice(8, 11) + '.png', bytes: png });
    const pdf = await p.exportAsync({ format: 'PDF' });
    await ask('file', { name: 'guide_' + p.name.slice(8, 11) + '.pdf', bytes: pdf });
  }
  figma.viewport.scrollAndZoomIntoView(pages);
  report.steps.push('guide exported');
}

// ======================================================================= Controller guide RC-CT-01 + pinout card
// Runs when the file name contains "Controller". Facts: RoboCore/docs/RoboCore_V2_pin_reference.md (V2.0 as built,
// V2.1 differences noted), RoboCore_V2_spec.md, RoboCore_V2_errata.md; part positions: robocore-controller-top-parts.json.
const CW = 420, CH = 595;
const CDOC = 'RC-CT-01 · Rev A · Nov 2026';
async function cPage(name, idx) {
  const f = pageFrame('Controller · ' + name, CW, CH, (idx % 4) * (CW + 40), Math.floor(idx / 4) * (CH + 60)); pad(f, 22, 28, 16, 28); gap(f, 9);
  await runningHead(f, 'RoboCore · Controller guide', String(idx + 1)); return f;
}
function cFooter(f, idx) { footerInst(f, CDOC + ' · page ' + (idx + 1), 'RoboCore · Designed and built in Zambia'); }
async function cTitle(f, text) { f.appendChild(await txt(text, 'h1', 'ink', 'Title')); }
async function para(parent, text, style, fill) { return wrapTxt(parent, text, style || 'body', fill || 'ink', 'Text'); }
async function codeBlock(parent, code) {
  const b = AL('VERTICAL', 'Code'); pad(b, 7, 9); b.fills = [paint('cream')]; b.cornerRadius = 6; parent.appendChild(b); b.layoutSizingHorizontal = 'FILL';
  const t = figma.createText(); t.fontName = { family: 'JetBrains Mono', style: 'Medium' }; t.fontSize = 6.6; t.lineHeight = { unit: 'PIXELS', value: 9 };
  t.characters = code; t.fills = [paint('ink')]; t.name = 'Code text'; t.textAutoResize = 'HEIGHT'; b.appendChild(t); t.layoutSizingHorizontal = 'FILL';
  return b;
}
async function table(parent, head, rows, widths) {
  const tb = AL('VERTICAL', 'Table'); parent.appendChild(tb); tb.layoutSizingHorizontal = 'FILL'; tb.cornerRadius = 4; tb.clipsContent = true;
  const mk = async (cells, isHead, i) => {
    const r = AL('HORIZONTAL', isHead ? 'Head' : 'Row ' + i); r.counterAxisAlignItems = 'MIN'; pad(r, isHead ? 4 : 3, 5); gap(r, 6); tb.appendChild(r); r.layoutSizingHorizontal = 'FILL';
    r.fills = isHead ? [paint('navy')] : (i % 2 ? [raw('#FBF8F0')] : []);
    for (let k = 0; k < cells.length; k++) {
      const t = await txt(cells[k], isHead ? 'label' : 'small', isHead ? 'cream' : 'ink', 'Cell'); t.textAutoResize = 'HEIGHT'; r.appendChild(t);
      if (widths[k]) { t.resize(widths[k], t.height); t.layoutSizingHorizontal = 'FIXED'; } else t.layoutSizingHorizontal = 'FILL';
    }
  };
  await mk(head, true, 0);
  for (let i = 0; i < rows.length; i++) await mk(rows[i], false, i);
  return tb;
}
async function numDot(parent, n, x, y) {
  const d = AL('HORIZONTAL', 'Dot ' + n); d.resize(12, 12); d.primaryAxisSizingMode = 'FIXED'; d.counterAxisSizingMode = 'FIXED';
  d.primaryAxisAlignItems = 'CENTER'; d.counterAxisAlignItems = 'CENTER'; d.fills = [paint('yellow')]; d.strokes = [paint('ink')]; d.strokeWeight = 0.8; d.cornerRadius = 6;
  parent.appendChild(d); d.x = x - 6; d.y = y - 6;
  d.appendChild(await txt(String(n), 'label', 'ink', 'N'));
}
// board top render: assets/board_top_crop.png = web top render (1600 px, half of the parts.json scale) cropped at (85, 100)
const BW = 1400, BH = 1240;
const bxy = (cx, cy) => [cx / 2 - 85, cy / 2 - 100];
async function boardImage(parent, w, x0, y0) {
  const s = w / BW, h = BH * s;
  const img = figma.createRectangle(); img.name = 'Board (top render)'; img.resize(w, h); img.x = x0; img.y = y0;
  img.fills = [{ type: 'IMAGE', imageHash: await image('board_top_crop.png'), scaleMode: 'FILL' }]; parent.appendChild(img);
  return (cx, cy) => { const p = bxy(cx, cy); return [x0 + p[0] * s, y0 + p[1] * s]; };
}
const PART = { motor1: [638, 658], motor2: [2503, 658], esp: [1570, 760], qwiic: [2816, 654], rgb: [324, 674], leds: [310, 986], reset: [1327, 1466],
  boot: [1814, 1466], imu: [1570, 1466], servo1: [506, 1356], servo3: [506, 1706], servo2: [2634, 1356], servo4: [2634, 1706], expA: [1022, 1334],
  expB: [2118, 1334], buzzer: [1330, 1866], user: [2370, 1992], sw: [2841, 2138], ultra: [651, 2470], xt30: [1114, 2490], usb: [1570, 2481], line: [2382, 2470] };

async function buildController() {
  report.mode = 'controller guide';
  await figma.loadFontAsync({ family: 'JetBrains Mono', style: 'Medium' });
  const pg = figma.root.children.find(p => p.name === '02 Controller guide') || figma.root.children.find(p => p.name.indexOf('02 ') === 0);
  pg.name = '02 Controller guide';
  await figma.setCurrentPageAsync(pg);
  for (const n of pg.children.slice()) if (/^(Quick Start|Guide|Controller|Pinout) ·/.test(n.name)) n.remove();
  const pages = [];
  let i = 0;

  // 1 · cover
  { const f = pageFrame('Controller · p01 Cover', CW, CH, 0, 0); gap(f, 0);
    const cv = C.cover.createInstance(); f.appendChild(cv); cv.layoutSizingHorizontal = 'FILL';
    setP(cv, { Title: 'Controller guide', Subtitle: 'Everything on the RoboCore V2 controller: power, lights, buttons, motors, servos, sensors and pins.', Kicker: 'RoboCore V2 controller' });
    const sp = cv.findOne(n => n.name === 'Space'); if (sp) sp.visible = false;
    const body = AL('VERTICAL', 'Body'); pad(body, 14, 28, 18, 28); gap(body, 10); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
    const box = figma.createFrame(); box.name = 'Hero'; box.fills = []; box.resize(364, 250); body.appendChild(box);
    await imageRect(box, 'board/robocore-controller-hero-front.png', 364, 250, 0, 0, 'Board (hero render)', 1600, 1067);
    await para(body, 'For students, teachers and makers. Covers the V2.0 boards used in the prototypes and the V2.1 boards in the kits: same pins, same code.', 'small', 'inkSoft');
    spacer(body); footerInst(body, CDOC + ' · V2.0 and V2.1', 'RoboCore · Designed and built in Zambia'); pages.push(f); i++; }

  // 2 · meet your controller
  { const f = await cPage('p02 Meet your controller', i); await cTitle(f, 'Meet your controller');
    await para(f, 'The controller is the brain of your robot. It runs your program, drives the motors and servos, reads the sensors and charges the battery.');
    await heading(f, "What's on it");
    await list(f, ['Brain: ESP32-S3, two cores at 240 MHz, 8 MB flash, 2 MB PSRAM, Wi-Fi and Bluetooth LE',
      'Motors: 2 sockets for gearmotors with encoders (DRV8411A driver, 1 A limit each)',
      'Servos: 4 ports on a 5.5 V supply',
      'Sensors: ultrasonic and 3-channel line sensor headers, a motion sensor (accelerometer + gyroscope), a Qwiic socket',
      'Sound and light: buzzer, colour (RGB) light, 5 status lights',
      'Controls: ON/OFF switch, USER, BOOT and RESET buttons',
      'Power: one Li-ion cell (1S, 3.0–4.2 V) on the XT30 plug, charged over USB-C, even when switched off',
      'Expansion: two 14-pin headers with spare pins, I²C, UART and power',
      'Size: 68 × 60 mm, 4 mounting holes'], 'small', 'check');
    await heading(f, 'V2.0 and V2.1');
    const sv = variant(C.calloutSet, 'Type=Note').createInstance(); f.appendChild(sv); sv.layoutSizingHorizontal = 'FILL';
    setP(sv, { Title: 'Same pins, same code', Body: 'The prototypes use V2.0 boards (November 2026); the kits get V2.1. On V2.1 the motor sockets take XRP motor cables straight in, the expansion pins have stronger protection, expansion B pin 12 is not connected, and the pin names are printed on the back.' });
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 3 · board tour
  { const f = await cPage('p03 Board tour', i); await cTitle(f, 'Board tour');
    const fig = figma.createFrame(); fig.name = 'Board figure'; fig.fills = []; fig.clipsContent = false; fig.resize(364, 270); f.appendChild(fig);
    const P = await boardImage(fig, 300, 32, 2);
    const items = [['usb', 'USB-C: program and charge'], ['xt30', 'Battery plug (XT30), 1S only'], ['sw', 'ON/OFF switch'], ['leds', 'Status lights'], ['rgb', 'Colour light (IO48)'],
      ['buzzer', 'Buzzer (IO47)'], ['user', 'USER button (IO42)'], ['boot', 'BOOT button (IO0)'], ['reset', 'RESET button'], ['esp', 'ESP32-S3 brain'],
      ['imu', 'Motion sensor'], ['motor1', 'MOTOR 1: left motor'], ['motor2', 'MOTOR 2: right motor'], ['servo1', 'SERVO 1 and 3'], ['servo2', 'SERVO 2 and 4'],
      ['ultra', 'ULTRASONIC header'], ['line', 'LINE sensor header'], ['expA', 'Expansion A'], ['expB', 'Expansion B'], ['qwiic', 'Qwiic socket (I²C)']];
    for (let k = 0; k < items.length; k++) { const p = P(...PART[items[k][0]]); await numDot(fig, k + 1, p[0], p[1]); }
    const leg = AL('HORIZONTAL', 'Legend'); leg.layoutWrap = 'WRAP'; gap(leg, 8); leg.counterAxisSpacing = 3; f.appendChild(leg); leg.layoutSizingHorizontal = 'FILL';
    for (let k = 0; k < items.length; k++) {
      const r = AL('HORIZONTAL', 'Item ' + (k + 1)); gap(r, 5); r.counterAxisAlignItems = 'CENTER'; r.resize(176, 10); r.primaryAxisSizingMode = 'FIXED'; r.counterAxisSizingMode = 'AUTO'; leg.appendChild(r);
      r.appendChild(await txt(String(k + 1), 'bodyStrong', 'ink', 'N'));
      await wrapTxt(r, items[k][1], 'small', 'ink', 'Text');
    }
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 4 · power
  { const f = await cPage('p04 Power', i); await cTitle(f, 'Power');
    await heading(f, 'Two ways in');
    await list(f, ['Battery: one Li-ion cell or a 1S pack (3.0–4.2 V) on the XT30 plug. Cells in parallel (1S2P, 1S3P) are fine.', 'USB-C: 5 V from a computer or charger. It runs the board and charges the battery.'], 'small');
    await heading(f, 'The ON/OFF switch');
    await para(f, 'Slide the switch toward the top edge (the ESP32 end) for ON. OFF cuts the board, the motors and the servos; charging still works when it is OFF.', 'small');
    await heading(f, 'Charging');
    await list(f, ['Plug in USB-C with the battery connected.', 'Red CHG light: charging. Green FULL light: full.', 'You can use the robot while it charges.'], 'small', 'check');
    await warnRow(f, 'Motors and servos need the battery and the switch ON. On USB alone they don\'t move.');
    await heading(f, 'Battery level');
    await codeBlock(f, '#include <RoboCore.h>\n\nfloat volts = RoboCore::batteryVolts();     // 3.0 (empty) to 4.2 (full)\nint percent = RoboCore::batteryPercent();\n// Without the library: analogReadMilliVolts(4) * 2 / 1000.0');
    await para(f, 'On USB with no cell fitted it still reads about 4 V (the charger output), so it can\'t tell whether a cell is in.', 'small', 'inkSoft');
    const sv = variant(C.calloutSet, 'Type=Safety').createInstance(); f.appendChild(sv); sv.layoutSizingHorizontal = 'FILL';
    setP(sv, { Title: 'Battery safety', Body: '• 1S only (4.2 V max). Never a 2S pack.\n• Use a pack or cells with a protection board.\n• Check + and − before you plug the XT30 in.\n• Unplug at once if anything gets hot or smells.' });
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 5 · lights and buttons
  { const f = await cPage('p05 Lights and buttons', i); await cTitle(f, 'Lights and buttons');
    await heading(f, 'Status lights');
    const leg = AL('VERTICAL', 'Status lights'); gap(leg, 4); f.appendChild(leg);
    for (const [col, nm, mean] of [['Red', 'CHG', 'charging'], ['Green', 'FULL', 'battery full'], ['Blue', 'USB', 'USB power is in'], ['Green', '3V3', 'the board is on'], ['Red', 'MOT', 'motor and servo power is on']]) { const s = variant(C.lightSet, 'Colour=' + col).createInstance(); leg.appendChild(s); setP(s, { Name: nm, Meaning: mean }); }
    await para(f, 'They are wired to the power circuits; a program can\'t change them.', 'small', 'inkSoft');
    await heading(f, 'Colour light (IO48)');
    await codeBlock(f, 'rgbLedWrite(RGB_BUILTIN, 80, 0, 0);   // red   (0–255 each)\nrgbLedWrite(RGB_BUILTIN, 0, 80, 0);   // green\nrgbLedWrite(RGB_BUILTIN, 0, 0, 0);    // off\n// digitalWrite(LED_BUILTIN, HIGH) lights it dim white');
    await heading(f, 'Buttons');
    await table(f, ['Button', 'Pin', 'What it does'], [['USER', 'IO42', 'Yours: digitalRead(42) is LOW while pressed. Library: RoboCore::userPressed()'], ['BOOT', 'IO0', 'Held while the board starts: it waits for an upload. Free to read once your program runs.'], ['RESET', '—', 'Restarts your program.']], [42, 30, 0]);
    const tip = variant(C.calloutSet, 'Type=Tip').createInstance(); f.appendChild(tip); tip.layoutSizingHorizontal = 'FILL';
    setP(tip, { Title: 'Upload won\'t start?', Body: 'Hold BOOT, tap RESET, let go of BOOT, then press Upload again.' });
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 6 · motors
  { const f = await cPage('p06 Motors', i); await cTitle(f, 'Motors and encoders');
    await para(f, 'MOTOR 1 drives the left wheel and MOTOR 2 the right. Each socket also reads the motor\'s encoder, which counts how far the wheel has turned.', 'small');
    await table(f, ['', 'Motor 1 (left)', 'Motor 2 (right)'], [['Forward (IN1)', 'IO11', 'IO13'], ['Reverse (IN2)', 'IO12', 'IO14'], ['Current (3.3 V per amp)', 'IO5', 'IO6'], ['Encoder A / B', 'IO15 / IO16', 'IO17 / IO18'], ['Driver fault (both)', 'IO21: LOW on a fault', '']], [110, 110, 0]);
    await heading(f, 'Socket pins (JST-SH, 6-pin)');
    await para(f, '1 M+   ·   2 M−   ·   3 3.3 V   ·   4 Encoder A   ·   5 Encoder B   ·   6 GND', 'small');
    await warnRow(f, 'V2.0 boards: XRP-type motors need a reversed cable (pin 1 to pin 6). V2.1 takes them straight in.');
    await warnRow(f, 'New motor model? Check its cable order first: unplugged, the motor coil reads between pins 1 and 2.');
    await heading(f, 'Drive with the RoboCore library');
    await codeBlock(f, '#include <RoboCore.h>\n\nRoboCoreMotors motors;\n\nvoid setup() { motors.begin(); }\n\nvoid loop() {\n  motors.drive(50, 50);   // left %, right % (negative = reverse)\n  delay(1000);\n  motors.stop();\n  delay(1000);\n}');
    await para(f, 'The driver stops a motor above 1 A. Motors need the battery and the switch ON.', 'small', 'inkSoft');
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 7 · servos
  { const f = await cPage('p07 Servos', i); await cTitle(f, 'Servos');
    await para(f, 'Four servo ports: SERVO 1 and 3 on the left edge, SERVO 2 and 4 on the right. They run on 5.5 V, right for MG90S and SG90 micro servos.', 'small');
    await table(f, ['Port', 'Signal', 'Library'], [['SERVO 1', 'IO38', 'servos.write(1, angle)'], ['SERVO 2', 'IO39', 'servos.write(2, angle)'], ['SERVO 3', 'IO35', 'servos.write(3, angle)'], ['SERVO 4', 'IO36', 'servos.write(4, angle)']], [60, 50, 0]);
    await heading(f, 'Plugging in');
    await para(f, 'Each port is printed IOnn · 5.5V · GND. Put the servo\'s brown or black wire on GND.', 'small');
    await codeBlock(f, '#include <RoboCore.h>\n\nRoboCoreServos servos;\n\nvoid loop() {\n  servos.write(1, 0);     // port 1 to 0 degrees\n  delay(1000);\n  servos.write(1, 180);\n  delay(1000);\n}');
    const tip = variant(C.calloutSet, 'Type=Tip').createInstance(); f.appendChild(tip); tip.layoutSizingHorizontal = 'FILL';
    setP(tip, { Title: 'Centre a servo before you fit its arm', Body: 'Write 90 degrees, wait 2 seconds, then switch off. Fit the arm or horn with the servo at that position.' });
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 8 · sensors
  { const f = await cPage('p08 Sensors', i); await cTitle(f, 'Sensors');
    await heading(f, 'Ultrasonic (header ULTRASONIC)');
    await para(f, 'Pins 3V3 · TRIG (IO40) · ECHO (IO41) · GND, the HC-SR04 order, so a straight cable works. Use a 3.3 V module (HC-SR04P, RCWL-1601).', 'small');
    await codeBlock(f, 'digitalWrite(40, HIGH); delayMicroseconds(10); digitalWrite(40, LOW);\nlong us = pulseIn(41, HIGH, 30000);   // 0 = no echo within about 5 m\nfloat cm = us / 58.0;');
    await heading(f, 'Line sensor (header LINE)');
    await para(f, 'Pins 3V3 · GND · L (IO7) · C (IO10) · R (IO2). Analog, 0–4095. Line modules differ: check yours against these labels before you plug it in.', 'small');
    await codeBlock(f, 'int left = analogRead(7), centre = analogRead(10), right = analogRead(2);');
    await heading(f, 'Motion sensor');
    await para(f, 'An LSM6DSOX accelerometer and gyroscope on I²C (SDA IO8, SCL IO9, address 0x6A, interrupt IO1). The X and Y arrows beside it show its axes.', 'small');
    await codeBlock(f, 'IMU imu;  imu.begin();\nfloat tilt = imu.tiltDeg();    // also accelX()…accelZ(), gyroX()…gyroZ()');
    await heading(f, 'Qwiic socket');
    await para(f, 'GND · 3.3 V · SDA (IO8) · SCL (IO9), the same bus as the motion sensor. 3.3 V Qwiic or STEMMA QT boards only, and nothing else at address 0x6A.', 'small');
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 9 · expansion
  { const f = await cPage('p09 Expansion headers', i); await cTitle(f, 'Expansion headers');
    await para(f, 'Two 14-pin sockets in the middle of the board. Their pin names are printed on the back. (!) marks a pin with no resistor in front of the ESP32: treat it with care.', 'small');
    await table(f, ['Pin', 'Expansion A', 'Expansion B'], [['1', '3.3 V', '3.3 V'], ['2', 'GND', 'GND'], ['3', 'Line L (IO7)', 'I²C SDA (IO8) (!)'], ['4', 'Line C (IO10)', 'I²C SCL (IO9) (!)'], ['5', 'Line R (IO2)', 'UART TX (IO43)'], ['6', 'Ultrasonic TRIG (IO40)', 'UART RX (IO44)'], ['7', 'Ultrasonic ECHO (IO41)', 'Servo 3 (IO35)'], ['8', 'Servo 1 (IO38)', 'Servo 4 (IO36)'], ['9', 'Servo 2 (IO39)', 'IO37 (free)'], ['10', 'Buzzer (IO47) (!)*', 'Motion sensor INT (IO1) (!)*'], ['11', 'RGB light data out (!)*', 'USER button (IO42) (!)*'], ['12', 'IO3 (free)', 'EN reset (!) (V2.0); not connected (V2.1)'], ['13', 'Motor power 5.5 V (!)', 'Battery after the switch (!)'], ['14', 'GND', 'GND']], [24, 140, 0]);
    await para(f, '* V2.1 adds a 1 kΩ resistor on pins 10 and 11. Other pins have 330 Ω (V2.0) or 1 kΩ (V2.1).', 'small', 'inkSoft');
    await warnRow(f, 'Keep wires off pins 12 to 14 unless you need their power. 5.5 V on a (!) pin can destroy the ESP32.');
    await heading(f, 'Free pins for your own parts');
    await list(f, ['IO37 (B9), IO3 (A12, analog; nothing pulling it at power-up)', 'IO43 / IO44 (B5, B6): a second serial port, Serial0', 'Servo, ultrasonic and line pins when nothing is plugged into that header', 'Analog only on IO1–IO20: here IO2, IO3, IO7, IO10'], 'small');
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 10 · programming
  { const f = await cPage('p10 Programming', i); await cTitle(f, 'Programming');
    await heading(f, 'RoboCore IDE');
    await list(f, ['Choose RoboCore V2 in Board Setup and press Connect.', 'Build with blocks or write C++; the blocks write the code beside them.', 'Press Upload. The code goes over the USB-C cable.'], 'small', 'check');
    await heading(f, 'Arduino IDE');
    await para(f, 'In Boards Manager install "esp32 by Espressif Systems" (3.3.x). Then in the Tools menu:', 'small');
    await table(f, ['Setting', 'Value'], [['Board', 'ESP32S3 Dev Module'], ['USB CDC On Boot', 'Enabled'], ['Flash Size', '8MB (64Mb)'], ['Partition Scheme', '8M with spiffs (3MB APP / 1.5MB SPIFFS)'], ['PSRAM', 'QSPI PSRAM']], [100, 0]);
    await para(f, 'RoboCore library: copy firmware/RoboCore from the robocore-ide repository into your Arduino libraries folder, then start with #include <RoboCore.h>.', 'small');
    await heading(f, 'arduino-cli');
    await codeBlock(f, 'esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,\n  PartitionScheme=default_8MB,PSRAM=enabled');
    await heading(f, 'Good to know');
    await list(f, ['Serial talks over the USB cable.', 'Opening the serial port restarts the board, so your first prints can be gone before the monitor opens.', 'A pin number is the ESP32 GPIO number: IO47 is pin 47. Arduino Uno numbers don\'t carry over.'], 'small');
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 11 · every pin
  { const f = await cPage('p11 Every pin', i); await cTitle(f, 'Every pin');
    await table(f, ['GPIO', 'What it does', 'Library name'], [['IO0', 'BOOT button', 'RC_PIN_BOOT_BUTTON'], ['IO1', 'Motion sensor interrupt', 'RC_PIN_IMU_INT1'], ['IO2', 'Line sensor R', 'RC_PIN_LINE_RIGHT'], ['IO3', 'Free (read at power-up)', 'RC_PIN_EXP_IO3'], ['IO4', 'Battery voltage ÷ 2', 'RC_PIN_BATTERY_SENSE'], ['IO5 / IO6', 'Motor 1 / 2 current', 'RC_PIN_MOTOR1_ISENSE …'], ['IO7', 'Line sensor L', 'RC_PIN_LINE_LEFT'], ['IO8 / IO9', 'I²C SDA / SCL', 'RC_PIN_I2C_SDA / _SCL'], ['IO10', 'Line sensor C', 'RC_PIN_LINE_CENTRE'], ['IO11 / IO12', 'Motor 1 forward / reverse', 'RC_PIN_MOTOR1_IN1 / _IN2'], ['IO13 / IO14', 'Motor 2 forward / reverse', 'RC_PIN_MOTOR2_IN1 / _IN2'], ['IO15 / IO16', 'Encoder 1 A / B', 'RC_PIN_ENC1_A / _B'], ['IO17 / IO18', 'Encoder 2 A / B', 'RC_PIN_ENC2_A / _B'], ['IO19 / IO20', 'USB', '—'], ['IO21', 'Motor driver fault', 'RC_PIN_MOTOR_NFAULT'], ['IO35 / IO36', 'Servo 3 / 4', 'RC_PIN_SERVO3 / 4'], ['IO37', 'Free', 'RC_PIN_EXP_IO37'], ['IO38 / IO39', 'Servo 1 / 2', 'RC_PIN_SERVO1 / 2'], ['IO40 / IO41', 'Ultrasonic TRIG / ECHO', 'RC_PIN_SONAR_TRIG / _ECHO'], ['IO42', 'USER button', 'RC_PIN_USER_BUTTON'], ['IO43 / IO44', 'UART TX / RX', 'RC_PIN_UART_TX / _RX'], ['IO45 / IO46', 'Not connected', '—'], ['IO47', 'Buzzer', 'RC_PIN_BUZZER'], ['IO48', 'Colour light', 'RC_PIN_RGB_LED, RGB_BUILTIN']], [56, 130, 0]);
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // 12 · help
  { const f = await cPage('p12 Help and care', i); await cTitle(f, 'If something is wrong');
    await table(f, ['Problem', 'Try this'], [['The IDE can\'t find the board', 'Use a cable that carries data. Then press Connect again.'], ['Upload won\'t start', 'Hold BOOT, tap RESET, let go of BOOT, upload again.'], ['No lights at all', 'Slide the switch to ON; charge the battery.'], ['Motors don\'t move', 'Battery in and switch ON. V2.0 boards: reversed motor cables.'], ['A motor turns one way only, or the encoder counts nothing', 'The cable is back to front: check pins 1 and 2.'], ['Servo shakes or resets the board', 'Charge the battery; fewer servos moving at once.'], ['Ultrasonic reads 0', 'Use a 3.3 V module (HC-SR04P) and the straight cable order.'], ['Line sensor reads nothing', 'Check the module\'s pin order against 3V3 · GND · L · C · R.'], ['Motion sensor not found', 'Unplug other Qwiic boards at address 0x6A.']], [130, 0]);
    await heading(f, 'Look after it');
    await list(f, ['Switch OFF before you plug or unplug anything.', 'Keep it dry and away from metal bits that could short the pins.', 'Unplug the battery when you store the robot.', 'Hold the board by its edges.'], 'small');
    await heading(f, 'Need help?');
    await list(f, ['WhatsApp +260 975 608103', 'plastalbotbuilders@gmail.com', 'plastalbotbuilders.com/robocore'], 'small', 'chat');
    spacer(f); cFooter(f, i); pages.push(f); i++; }

  // pinout card, A5 landscape, both sides
  const PW = 595, PH = 420, py = 3 * (CH + 60);
  { const f = pageFrame('Pinout · front', PW, PH, 0, py); f.layoutMode = 'NONE';
    const tt = await txt('RoboCore V2 pinout', 'h1', 'ink', 'Title'); f.appendChild(tt); tt.x = 24; tt.y = 18;
    const sub = await txt('Pin numbers are ESP32-S3 GPIOs: IO47 = pin 47', 'small', 'inkSoft', 'Sub'); f.appendChild(sub); sub.x = 24; sub.y = 42;
    const x0 = (PW - 250) / 2, y0 = 70; const P = await boardImage(f, 250, x0, y0);
    const groups = [
      ['L', 92, 'Motor 1 (left)', 'IN IO11 / IO12 · ENC IO15 / IO16', 'motor1'], ['L', 132, 'Colour light', 'IO48 (RGB_BUILTIN)', 'rgb'], ['L', 172, 'Servo 1', 'IO38 · 5.5V · GND', 'servo1'],
      ['L', 212, 'Servo 3', 'IO35 · 5.5V · GND', 'servo3'], ['L', 262, 'Ultrasonic', '3V3 · TRIG IO40 · ECHO IO41 · GND', 'ultra'],
      ['R', 92, 'Motor 2 (right)', 'IN IO13 / IO14 · ENC IO17 / IO18', 'motor2'], ['R', 132, 'Qwiic (I²C)', 'GND · 3V3 · SDA IO8 · SCL IO9', 'qwiic'], ['R', 172, 'Servo 2', 'IO39 · 5.5V · GND', 'servo2'],
      ['R', 212, 'Servo 4', 'IO36 · 5.5V · GND', 'servo4'], ['R', 240, 'USER button', 'IO42 · LOW when pressed', 'user'], ['R', 276, 'Line sensor', '3V3 · GND · L IO7 · C IO10 · R IO2', 'line']];
    for (const [side, y, name, pins, key] of groups) {
      const g = AL('VERTICAL', 'Label · ' + name); gap(g, 1); g.counterAxisAlignItems = side === 'L' ? 'MAX' : 'MIN'; f.appendChild(g);
      const lt = C.label.createInstance(); g.appendChild(lt); setP(lt, { Text: name });
      g.appendChild(await txt(pins, 'small', 'ink', 'Pins'));
      const gx = side === 'L' ? x0 - 10 - g.width : x0 + 250 + 10; g.x = gx; g.y = y - 7;
      const p = P(...PART[key]);
      leader(f, side === 'L' ? x0 - 8 : x0 + 250 + 8, y, p[0], p[1]);
    }
    const bot = AL('HORIZONTAL', 'On the board'); gap(bot, 10); bot.layoutWrap = 'WRAP'; bot.counterAxisSpacing = 3; bot.resize(PW - 48, 10); bot.primaryAxisSizingMode = 'FIXED'; bot.counterAxisSizingMode = 'AUTO'; f.appendChild(bot); bot.x = 24; bot.y = 312;
    bot.appendChild(await txt('On the board:', 'bodyStrong', 'ink', 'Head'));
    for (const t of ['Buzzer IO47', 'BOOT IO0', 'Battery ÷ 2 IO4', 'Motor current IO5 / IO6', 'Driver fault IO21', 'Motion sensor I²C 0x6A, INT IO1', 'USB IO19 / IO20 (leave alone)']) bot.appendChild(await txt(t, 'small', 'ink', 'Item'));
    const pw = AL('HORIZONTAL', 'Power'); gap(pw, 10); pw.layoutWrap = 'WRAP'; pw.counterAxisSpacing = 3; pw.resize(PW - 48, 10); pw.primaryAxisSizingMode = 'FIXED'; pw.counterAxisSizingMode = 'AUTO'; f.appendChild(pw); pw.x = 24; pw.y = 346;
    pw.appendChild(await txt('Power:', 'bodyStrong', 'ink', 'Head'));
    for (const t of ['Battery 1S Li-ion, 3.0–4.2 V (XT30)', 'USB-C 5 V: programs and charges', 'Motors and servos need battery + switch ON']) pw.appendChild(await txt(t, 'small', 'ink', 'Item'));
    const ft = C.footer.createInstance(); f.appendChild(ft); ft.resize(PW - 48, ft.height); ft.x = 24; ft.y = PH - 30; setP(ft, { Left: 'RoboCore · Designed and built in Zambia', Right: 'RC-CT-02 pinout card · Rev A · front' });
    pages.push(f); }
  { const f = pageFrame('Pinout · back', PW, PH, PW + 40, py); pad(f, 20, 24, 16, 24); gap(f, 10);
    const row = AL('HORIZONTAL', 'Columns'); gap(row, 18); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
    const l = col(row, 'Expansion', 262), r = col(row, 'Code', 263);
    await heading(l, 'Expansion headers');
    await table(l, ['Pin', 'A', 'B'], [['1', '3.3 V', '3.3 V'], ['2', 'GND', 'GND'], ['3', 'Line L IO7', 'SDA IO8 (!)'], ['4', 'Line C IO10', 'SCL IO9 (!)'], ['5', 'Line R IO2', 'TX IO43'], ['6', 'TRIG IO40', 'RX IO44'], ['7', 'ECHO IO41', 'Servo 3 IO35'], ['8', 'Servo 1 IO38', 'Servo 4 IO36'], ['9', 'Servo 2 IO39', 'IO37 free'], ['10', 'Buzzer IO47 (!)', 'IMU INT IO1 (!)'], ['11', 'RGB out (!)', 'USER IO42 (!)'], ['12', 'IO3 free', 'EN (!) / NC on V2.1'], ['13', 'VMOT 5.5 V (!)', 'Battery (switched) (!)'], ['14', 'GND', 'GND']], [20, 110, 0]);
    await para(l, '(!) = no resistor in front of the ESP32. Analog only on IO1–IO20.', 'small', 'inkSoft');
    await heading(l, 'Leave these alone');
    await para(l, 'IO19 / IO20 (USB) · IO45 / IO46 · IO8 / IO9 as plain pins (I²C bus) · IO11–IO18 and IO21 (motors)', 'small');
    await heading(r, 'Quick code');
    await codeBlock(r, '#include <RoboCore.h>\n\ntone(47, 2000, 100);                 // beep\nrgbLedWrite(RGB_BUILTIN, 0, 80, 0);  // green light\nif (RoboCore::userPressed()) { }     // USER held down\n\nRoboCoreMotors motors;  motors.begin();\nmotors.drive(50, 50);                // left %, right %\n\nRoboCoreServos servos;\nservos.write(1, 90);                 // SERVO 1 to 90°\n\nint l = analogRead(7);               // line sensor L\nfloat v = RoboCore::batteryVolts();');
    await warnRow(r, 'V2.0 boards: reversed motor cables for XRP-type motors.');
    await para(r, 'Full guide: RC-CT-01 · plastalbotbuilders.com/robocore', 'small', 'inkSoft');
    spacer(f); footerInst(f, 'RC-CT-02 pinout card · Rev A · back', 'RoboCore · Designed and built in Zambia');
    pages.push(f); }

  report.steps.push('controller guide built');
  report.pages = pages.map(p => Object.assign({ name: p.name }, measure(p)));
  for (const p of pages) {
    const tag = p.name.replace(/^(Controller|Pinout) · /, '').replace(/[^A-Za-z0-9]+/g, '_').slice(0, 24);
    const png = await p.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 1.5 } });
    await ask('file', { name: 'ctl_' + tag + '.png', bytes: png });
    const pdf = await p.exportAsync({ format: 'PDF' });
    await ask('file', { name: 'ctl_' + tag + '.pdf', bytes: pdf });
  }
  figma.viewport.scrollAndZoomIntoView(pages);
  report.steps.push('controller guide exported');
}

// ======================================================================= IDE manual RC-IDE-01
// Runs when the file name contains "IDE manual". Screenshots: ../assets/ide/*.png (RoboCore Mac app, Paper theme),
// callout positions and legends: ../assets/ide/callouts.json ({shot: {src, w, h, items: [[x, y, text], ...]}}).
const IW = 842, IH = 595;
const IDOC = 'RC-IDE-01 · Rev A draft · Nov 2026 · screens from IDE 1.0.2';
async function iPage(name, idx) {
  const f = pageFrame('IDE · ' + name, IW, IH, (idx % 3) * (IW + 60), Math.floor(idx / 3) * (IH + 60)); pad(f, 22, 28, 16, 28); gap(f, 10);
  await runningHead(f, 'RoboCore · IDE manual', String(idx + 1)); return f;
}
function iFooter(f, idx) { footerInst(f, IDOC + ' · page ' + (idx + 1), 'RoboCore · Designed and built in Zambia'); }
let CALL = {};
async function shot(parent, key, w, opts) {
  // a screenshot in a thin window frame, with numbered dots; returns the legend items
  opts = opts || {};
  const c = CALL[key]; if (!c) throw new Error('no callouts for ' + key);
  const crop = opts.crop || [0, 0, c.w, c.h];                    // x0, y0, x1, y1 in screenshot pixels
  const cw = crop[2] - crop[0], ch = crop[3] - crop[1], s = w / cw, h = ch * s;
  const box = figma.createFrame(); box.name = 'Screenshot · ' + key; box.resize(w, h); box.clipsContent = true; box.fills = [paint('paper')];
  box.strokes = [paint('line')]; box.strokeWeight = 1; box.cornerRadius = 6; parent.appendChild(box);
  const img = figma.createRectangle(); img.name = c.src; img.resize(c.w * s, c.h * s); img.x = -crop[0] * s; img.y = -crop[1] * s;
  img.fills = [{ type: 'IMAGE', imageHash: await image(c.src), scaleMode: 'FILL' }]; box.appendChild(img);
  const items = [];
  if (!opts.noDots) {
    let n = opts.start || 1;
    for (const [x, y, text] of c.items) {
      if (x < crop[0] || x > crop[2] || y < crop[1] || y > crop[3]) continue;
      await numDot(box, n, (x - crop[0]) * s, (y - crop[1]) * s); items.push([n, text]); n++;
    }
  }
  return items;
}
async function legend(parent, items, w) {
  const l = AL('VERTICAL', 'Legend'); gap(l, 5); parent.appendChild(l); if (w) { l.resize(w, 10); l.counterAxisSizingMode = 'FIXED'; l.primaryAxisSizingMode = 'AUTO'; } else l.layoutSizingHorizontal = 'FILL';
  for (const [n, text] of items) {
    const r = AL('HORIZONTAL', 'Item ' + n); gap(r, 6); r.counterAxisAlignItems = 'MIN'; l.appendChild(r); r.layoutSizingHorizontal = 'FILL';
    const d = AL('HORIZONTAL', 'Dot'); d.resize(14, 14); d.primaryAxisSizingMode = 'FIXED'; d.counterAxisSizingMode = 'FIXED'; d.primaryAxisAlignItems = 'CENTER'; d.counterAxisAlignItems = 'CENTER';
    d.fills = [paint('yellow')]; d.strokes = [paint('ink')]; d.strokeWeight = 0.8; d.cornerRadius = 7; r.appendChild(d); d.appendChild(await txt(String(n), 'label', 'ink', 'N'));
    await wrapTxt(r, text, 'small', 'ink', 'Text');
  }
  return l;
}
async function steps(parent, lines) {
  for (let k = 0; k < lines.length; k++) { const s = C.step.createInstance(); parent.appendChild(s); s.layoutSizingHorizontal = 'FILL'; setP(s, { Number: String(k + 1), Title: lines[k][0], Body: lines[k][1] }); }
}
function twoCols(f, lw, rw) {
  const row = AL('HORIZONTAL', 'Columns'); gap(row, 22); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
  return [col(row, 'Left', lw), col(row, 'Right', rw)];
}

async function buildIDE() {
  report.mode = 'IDE manual';
  await figma.loadFontAsync({ family: 'JetBrains Mono', style: 'Medium' });
  CALL = (await ask('json', { path: 'ide/callouts.json' })).data;
  const pg = figma.root.children.find(p => p.name === '02 IDE manual') || figma.root.children.find(p => p.name.indexOf('02 ') === 0);
  pg.name = '02 IDE manual';
  await figma.setCurrentPageAsync(pg);
  for (const n of pg.children.slice()) if (/^(Quick Start|Guide|Controller|Pinout|IDE) ·/.test(n.name)) n.remove();
  const pages = []; let i = 0;

  // 1 · cover
  { const f = pageFrame('IDE · p01 Cover', IW, IH, 0, 0); f.layoutMode = 'NONE';
    const band = figma.createFrame(); band.name = 'Navy band'; band.resize(300, IH); band.fills = [paint('navy')]; f.appendChild(band);
    const lg = C.logo.createInstance(); band.appendChild(lg); lg.x = 30; lg.y = 36;
    const inner = AL('VERTICAL', 'Title block'); gap(inner, 10); inner.resize(240, 10); inner.counterAxisSizingMode = 'FIXED'; band.appendChild(inner); inner.x = 30; inner.y = 190;
    await wrapTxt(inner, 'IDE manual', 'display', 'cream', 'Title');
    await wrapTxt(inner, 'Program your RoboCore with blocks or C++, upload it, and learn with Cog.', 'body', 'cream', 'Subtitle');
    const acc = figma.createRectangle(); acc.resize(48, 4); acc.fills = [paint('yellow')]; inner.appendChild(acc);
    const meta = AL('VERTICAL', 'Document'); gap(meta, 3); meta.resize(240, 10); meta.counterAxisSizingMode = 'FIXED'; band.appendChild(meta); meta.x = 30; meta.y = IH - 92;
    await wrapTxt(meta, 'RC-IDE-01 · Rev A · November 2026', 'label', 'yellow', 'ID');
    await wrapTxt(meta, 'Screens from RoboCore IDE 1.0.2 on a Mac. The IDE also runs on Windows, Linux and Android.', 'small', 'cream', 'Covers');
    await wrapTxt(meta, 'Designed and built in Zambia · Plastal-Bot Builders', 'small', 'cream', 'Line');
    const holder = figma.createFrame(); holder.name = 'Hero'; holder.fills = []; holder.resize(500, 300); f.appendChild(holder); holder.x = 322; holder.y = 140;
    await shot(holder, 'editor', 500, { noDots: true });
    { const d = AL('HORIZONTAL', 'Draft stamp'); f.appendChild(d); d.x = 540; d.y = 40; await draftTag(d, 'screens from 1.0.2: check against 1.0.12'); }
    pages.push(f); i++; }

  // helpers for the big-screenshot pages
  async function legendGrid(parent, items, itemW) {
    const g = AL('HORIZONTAL', 'Legend'); g.layoutWrap = 'WRAP'; gap(g, 10); g.counterAxisSpacing = 5; parent.appendChild(g); g.layoutSizingHorizontal = 'FILL';
    for (const [n, text] of items) {
      const r = AL('HORIZONTAL', 'Item ' + n); gap(r, 5); r.counterAxisAlignItems = 'MIN'; r.resize(itemW, 10); r.primaryAxisSizingMode = 'FIXED'; r.counterAxisSizingMode = 'AUTO'; g.appendChild(r);
      const d = AL('HORIZONTAL', 'Dot'); d.resize(13, 13); d.primaryAxisSizingMode = 'FIXED'; d.counterAxisSizingMode = 'FIXED'; d.primaryAxisAlignItems = 'CENTER'; d.counterAxisAlignItems = 'CENTER';
      d.fills = [paint('yellow')]; d.strokes = [paint('ink')]; d.strokeWeight = 0.8; d.cornerRadius = 6.5; r.appendChild(d); d.appendChild(await txt(String(n), 'label', 'ink', 'N'));
      await wrapTxt(r, text, 'small', 'ink', 'Text');
    }
    return g;
  }
  async function bigShotPage(name, title, key, shotW, extraW, extra) {
    const f = await iPage(name, i); f.appendChild(await txt(title, 'h1', 'ink', 'Title'));
    const holder = AL('HORIZONTAL', 'Shot'); holder.primaryAxisAlignItems = 'CENTER'; f.appendChild(holder); holder.layoutSizingHorizontal = 'FILL';
    const items = await shot(holder, key, shotW);
    const row = AL('HORIZONTAL', 'Below'); gap(row, 20); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
    const lw = 786 - (extraW ? extraW + 20 : 0);
    const lc = col(row, 'Legend column', lw); await legendGrid(lc, items, Math.floor((lw - 20) / 3));
    if (extraW) { const ec = col(row, 'Extra', extraW); await extra(ec); }
    spacer(f); iFooter(f, i); pages.push(f); i++;
  }

  // 2 · install
  { const f = await iPage('p02 Install', i); f.appendChild(await txt('Install the RoboCore IDE', 'h1', 'ink', 'Title'));
    const row = AL('HORIZONTAL', 'Columns'); gap(row, 18); row.counterAxisAlignItems = 'MIN'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
    const cMac = col(row, 'macOS', 190), cWin = col(row, 'Windows', 180), cLin = col(row, 'Linux and Android', 180), cQR = col(row, 'Download', 162);
    await heading(cMac, 'macOS');
    await list(cMac, ['Download the DMG for your Mac: Apple silicon (M1 or newer) or Intel.', 'Open it and drag RoboCore into Applications.', CALL._meta.macFirstOpen], 'body');
    await heading(cWin, 'Windows');
    await list(cWin, ['Download RoboCore-Setup.exe and run it.', 'If Windows protects your PC, click More info, then Run anyway.', 'Open RoboCore from the Start menu.'], 'body');
    { const d = AL('HORIZONTAL', 'Draft'); cWin.appendChild(d); await draftTag(d, 'check the wording on Windows'); }
    await heading(cLin, 'Linux');
    await list(cLin, ['Fedora and similar: install the .rpm.', 'Others: unpack the .tar.gz and run robocore.'], 'body');
    await heading(cLin, 'Android');
    await list(cLin, ['Install the .apk. Your phone asks you to allow installs from the browser first.'], 'body');
    { const d = AL('HORIZONTAL', 'Draft'); cLin.appendChild(d); await draftTag(d, 'what works on Android: check'); }
    await heading(cQR, 'Download');
    const qb = C.qrDownload.createInstance(); cQR.appendChild(qb); qb.resize(84, 84);
    await para(cQR, 'plastalbotbuilders.com/robocore/download', 'small');
    await heading(f, 'Which file do I need?');
    await table(f, ['Computer', 'File', 'Size'], [['Mac with Apple silicon (M1, M2, M3 …)', 'RoboCore-mac-apple-silicon.dmg', 'about 415 MB'], ['Mac with an Intel chip', 'RoboCore-mac-intel.dmg', 'about 430 MB'], ['Windows PC', 'RoboCore-Setup.exe', 'about 14 MB'], ['Linux (Fedora and similar)', 'RoboCore-linux-x64.rpm', 'about 10 MB'], ['Linux (others)', 'RoboCore-linux-x64.tar.gz', 'about 12 MB'], ['Android phone or tablet', 'RoboCore-android.apk', 'about 61 MB']], [260, 260, 0]);
    await para(f, 'Not sure which Mac you have? Apple menu, About This Mac: "Chip" means Apple silicon, "Processor … Intel" means Intel.', 'small', 'inkSoft');
    await heading(f, 'You also need');
    const need = AL('HORIZONTAL', 'Needs'); gap(need, 14); need.counterAxisAlignItems = 'MIN'; f.appendChild(need); need.layoutSizingHorizontal = 'FILL';
    for (const [t, ic] of [['A USB-C cable that carries data (some only charge)', 'cable'], ['The RoboCore V2 controller, or an Arduino Uno or ESP32 board', 'cpu'], [CALL._meta.offline, 'globe']]) {
      const n = C.need.createInstance(); need.appendChild(n); n.layoutSizingHorizontal = 'FILL'; setP(n, { Text: t, Icon: C.icon[ic].id });
    }
    spacer(f); iFooter(f, i); pages.push(f); i++; }

  // 3 · home
  await bigShotPage('p03 Home', 'The Home screen', 'home', 610, 0);

  // 4 · first program
  { const f = await iPage('p04 First program', i); f.appendChild(await txt('Your first program', 'h1', 'ink', 'Title'));
    const [l, r] = twoCols(f, 530, 234);
    const items = await shot(l, 'examples', 530); await legend(l, items);
    await steps(r, CALL._meta.firstSteps);
    const tip = variant(C.calloutSet, 'Type=Tip').createInstance(); r.appendChild(tip); tip.layoutSizingHorizontal = 'FILL';
    setP(tip, { Title: 'Start your own', Body: CALL._meta.newProject });
    spacer(f); iFooter(f, i); pages.push(f); i++; }

  // 5 · blocks
  await bigShotPage('p05 Blocks', 'Programming with blocks', 'editor', 630, 230, async ec => {
    await heading(ec, 'Block colours');
    const cats = AL('HORIZONTAL', 'Categories'); cats.layoutWrap = 'WRAP'; gap(cats, 4); cats.counterAxisSpacing = 4; ec.appendChild(cats); cats.layoutSizingHorizontal = 'FILL';
    for (const [name, hexc, tc] of [['Events', '#F2B01E', '#1B2A41'], ['Movement', '#2F6BBF', '#FFFFFF'], ['Motors', '#B84A26', '#FFFFFF'], ['Light & Sound', '#7A4FB5', '#FFFFFF'], ['Sensors', '#0F7680', '#FFFFFF'], ['Control', '#8A5A00', '#FFFFFF'], ['Operators', '#2F7A4C', '#FFFFFF'], ['Variables', '#B23E7A', '#FFFFFF'], ['My Blocks', '#5B6577', '#FFFFFF'], ['Pins & Serial', '#1B2A41', '#FFFFFF']]) {
      const b = AL('HORIZONTAL', name); pad(b, 3, 7); b.cornerRadius = 3; b.fills = [raw(hexc)]; cats.appendChild(b); b.appendChild(await txt(name, 'block', tc, 'Text'));
    }
    await para(ec, 'Snap blocks under "on start" (runs once) or "forever" (runs again and again).', 'small', 'inkSoft');
  });

  // 6 · code
  await bigShotPage('p06 Code', 'Writing C++', 'code', 660, 230, async ec => {
    await heading(ec, 'Handy keys');
    await table(ec, ['Keys', 'Does'], [['Ctrl+Space', 'Suggestions'], ['⌘F / Ctrl+F', 'Find'], ['⌘. / Ctrl+.', 'Quick fix for a problem'], ['⌘Z, ⌘⇧Z', 'Undo, redo']], [70, 0]);
  });

  // 7 · connect and upload
  { const f = await iPage('p07 Upload', i); f.appendChild(await txt('Connect and upload', 'h1', 'ink', 'Title'));
    const [l, r] = twoCols(f, 530, 234);
    const items = await shot(l, 'board', 530); await legend(l, items);
    await steps(r, CALL._meta.uploadSteps);
    await warnRow(r, 'Motors and servos only move with the battery in and the switch ON.');
    const tip = variant(C.calloutSet, 'Type=Tip').createInstance(); r.appendChild(tip); tip.layoutSizingHorizontal = 'FILL';
    setP(tip, { Title: 'Upload won\'t start?', Body: 'Try another cable (some only charge). Or hold BOOT, tap RESET, let go of BOOT, then press Upload again.' });
    spacer(f); iFooter(f, i); pages.push(f); i++; }

  // 8 · serial monitor
  await bigShotPage('p08 Serial', 'The Serial Monitor', 'serial', 620, 230, async ec => {
    await heading(ec, 'Print from your program');
    await codeBlock(ec, 'void setup() {\n  Serial.begin(115200);\n}\nvoid loop() {\n  Serial.println("Hello from RoboCore");\n  delay(1000);\n}');
    await para(ec, 'Set the Serial Monitor to the same speed as Serial.begin(), here 115200 baud.', 'small', 'inkSoft');
  });

  // 9 · cog
  { const f = await iPage('p09 Cog', i); f.appendChild(await txt('Cog, your learning partner', 'h1', 'ink', 'Title'));
    const [l, r] = twoCols(f, 530, 234);
    const items = await shot(l, 'cog', 530); await legend(l, items);
    await para(r, 'Cog helps you understand your program. Press Ask Cog (⌘I or Ctrl+I) and ask about an error, a block or an idea.', 'small');
    await heading(r, 'How Cog helps');
    await list(r, ['Hints first (normal): Cog explains, then gives hints one at a time. It shows a fix only after two hints.', 'Explain the answer: the problem and the fix in words.', 'Write code for me: teachers only. Off for students.', 'Cog changes your code only when you press Apply.'], 'small', 'check');
    const sv = variant(C.calloutSet, 'Type=Note').createInstance(); r.appendChild(sv); sv.layoutSizingHorizontal = 'FILL';
    setP(sv, { Title: 'Cog needs the internet', Body: 'Cog sends your question and your code to an AI helper (Claude, made by Anthropic) through the RoboCore server. Don\'t type personal details. Teachers can switch Cog off in Settings.' });
    spacer(f); iFooter(f, i); pages.push(f); i++; }

  // 10 · settings, projects, shortcuts, help
  { const f = await iPage('p10 Settings and help', i); f.appendChild(await txt('Settings, projects and help', 'h1', 'ink', 'Title'));
    const [a, b2] = twoCols(f, 500, 264);
    const items = await shot(a, 'settings', 500); await legend(a, items);
    await heading(b2, 'Shortcuts');
    await table(b2, ['Mac / PC', 'Does'], [['⌘S / Ctrl+S', 'Save'], ['⌘R / Ctrl+R', 'Verify'], ['⌘U / Ctrl+U', 'Upload'], ['⌘J / Ctrl+J', 'Serial Monitor'], ['⌘I / Ctrl+I', 'Ask Cog'], ['⌘B / Ctrl+B', 'Sidebar'], ['⌘= / ⌘−', 'Zoom blocks'], ['⌘Z / ⌘⇧Z', 'Undo / redo']], [80, 0]);
    await heading(b2, 'Your projects');
    await list(b2, CALL._meta.projects, 'small');
    await heading(b2, 'If something is wrong');
    await list(b2, ['Board not found: try a data cable, then Connect again.', 'Upload won\'t start: hold BOOT, tap RESET, let go of BOOT.', 'Red lines in your code: open Problems, or Ask Cog.', 'Nothing moves: battery in and switch ON.'], 'small');
    await heading(b2, 'Need help?');
    await list(b2, ['WhatsApp +260 975 608103', 'plastalbotbuilders@gmail.com'], 'small', 'chat');
    spacer(f); iFooter(f, i); pages.push(f); i++; }

  report.steps.push('IDE manual built');
  report.pages = pages.map(p => Object.assign({ name: p.name }, measure(p)));
  for (const p of pages) {
    const tag = p.name.replace(/^IDE · /, '').replace(/[^A-Za-z0-9]+/g, '_').slice(0, 24);
    await ask('file', { name: 'ide_' + tag + '.png', bytes: await p.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 1.5 } }) });
    await ask('file', { name: 'ide_' + tag + '.pdf', bytes: await p.exportAsync({ format: 'PDF' }) });
  }
  figma.viewport.scrollAndZoomIntoView(pages);
  report.steps.push('IDE manual exported');
}

// ======================================================================= Safety, care and warranty leaflet RC-SF-01
// Built in the Quick Start file, beside the Quick Start card (both are A5 cards for the box).
async function buildSafety(qsPage) {
  for (const n of qsPage.children.slice()) if (n.name.indexOf('Safety ·') === 0) n.remove();
  const X = 1400;
  // front
  const f = pageFrame('Safety · front', 420, 595, X, 0); gap(f, 0);
  const cv = C.cover.createInstance(); f.appendChild(cv); cv.layoutSizingHorizontal = 'FILL';
  setP(cv, { Title: 'Safety and care', Subtitle: 'RoboCore has a lithium-ion battery, small parts and moving parts. Follow these rules to keep everyone safe.', Kicker: 'Read before you build' });
  const sp = cv.findOne(n => n.name === 'Space'); if (sp) sp.visible = false;
  const body = AL('VERTICAL', 'Body'); pad(body, 12, 28, 18, 28); gap(body, 8); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
  const ch = variant(C.calloutSet, 'Type=Safety').createInstance(); body.appendChild(ch); ch.layoutSizingHorizontal = 'FILL';
  setP(ch, { Title: 'Warning: choking hazard', Body: 'Small parts. Not for children under 3 years. Build at a table and keep the screws in their bags.' });
  await heading(body, 'The battery');
  await list(body, ['Use 18650 cells of one brand and type, all charged the same. Never mix old and new cells.',
    'Put the cells in + to +, as marked in the cradle.',
    'Charge only through the RoboCore board\'s USB-C, on a hard surface, with your teacher nearby. Don\'t charge overnight.',
    'Never short, crush, pierce, heat or wet a cell. Keep loose cells away from screws, keys and coins.',
    'Only a 1S battery (4.2 V max) on the XT30 plug.',
    'A cell with a dent, torn wrap, swelling or leak: stop using it and recycle it.'], 'small');
  await heading(body, 'If the battery gets hot, smells or smokes');
  const st = AL('VERTICAL', 'Steps'); gap(st, 4); body.appendChild(st); st.layoutSizingHorizontal = 'FILL';
  for (const [n, t, b] of [['1', 'Switch OFF and unplug', 'Slide the switch to OFF and pull out the USB cable.'], ['2', 'Move away', 'Keep away from it and tell your teacher.'], ['3', 'Wait', 'Don\'t touch it until it is cold. Then recycle the cells.']]) {
    const s = C.step.createInstance(); st.appendChild(s); s.layoutSizingHorizontal = 'FILL'; setP(s, { Number: n, Title: t, Body: b });
  }
  spacer(body);
  footerInst(body, 'RC-SF-01 · Rev A draft · Nov 2026 · side 1 of 2', 'RoboCore · Designed and built in Zambia');

  // back
  const b = pageFrame('Safety · back', 420, 595, X + 480, 0); pad(b, 26, 28, 18, 28); gap(b, 8);
  await heading(b, 'Moving parts and electricity');
  await list(b, ['Keep fingers away from the wheels, lift and gripper while the robot is ON.',
    'Switch OFF before you reach inside, change a part or plug in a cable.',
    'Don\'t force the lift or gripper by hand: it can strip the servo gears.'], 'small');
  await heading(b, 'Look after your robot');
  await list(b, ['Wipe it with a dry cloth. Keep it away from water, sand and dust.',
    'Don\'t leave it in strong sun or a hot car: the printed parts can bend in strong heat.',
    'Check the screws now and then; tighten loose ones gently.',
    'Keep spare parts in the bags they came in.'], 'small', 'check');
  await heading(b, 'Storing it');
  await list(b, ['Switch OFF and unplug the battery (XT30).',
    'For a break of a month or more, store the cells about half charged, at room temperature.',
    'Check the charge every few months.'], 'small');
  await heading(b, 'Recycling');
  await list(b, ['Don\'t put batteries or electronics in household waste.',
    'Take them to an electronics or battery collection point, or bring them back to us.'], 'small');
  await heading(b, 'Wireless');
  await para(b, 'The controller uses Wi-Fi and Bluetooth. Switch the robot OFF where radios are not allowed.', 'small');
  await heading(b, 'Warranty');
  await para(b, 'Faults in materials or workmanship found within 6 months of purchase: we repair or replace the part. Not covered: damage from misuse, water, the wrong battery, or changes to the parts. Keep your receipt.', 'small');
  { const d = AL('HORIZONTAL', 'Draft'); b.appendChild(d); await draftTag(d, 'warranty terms are a proposal: Fred to decide'); }
  await heading(b, 'Help');
  const help = AL('VERTICAL', 'Help'); gap(help, 4); b.appendChild(help); help.layoutSizingHorizontal = 'FILL';
  for (const [ic, t] of [['chat', 'WhatsApp +260 975 608103'], ['mail', 'plastalbotbuilders@gmail.com'], ['globe', 'plastalbotbuilders.com/robocore']]) {
    const g = AL('HORIZONTAL', t); gap(g, 5); g.counterAxisAlignItems = 'CENTER'; help.appendChild(g);
    const ii = C.icon[ic].createInstance(); ii.resize(11, 11); recolorStrokes(ii, 'ink', 1.4); g.appendChild(ii);
    g.appendChild(await txt(t, 'small', 'ink', 'Text'));
  }
  spacer(b);
  footerInst(b, 'RC-SF-01 · Rev A draft · Nov 2026 · side 2 of 2', 'RoboCore · Designed and built in Zambia');

  // notes (not printed)
  const n = AL('VERTICAL', 'Safety · notes (not printed)'); n.x = X + 960; n.y = 0; n.resize(300, 10); n.counterAxisSizingMode = 'FIXED'; pad(n, 16); gap(n, 8);
  n.fills = [raw('#FFF0F7')]; n.strokes = [raw('#D6006F')]; n.strokeWeight = 1.5; n.cornerRadius = 6;
  await wrapTxt(n, 'MOCKUP NOTE (not printed)', 'h2', '#D6006F', 'Title');
  for (const line of [
    '1. Age marking: decide (students with a teacher). The under-3 choking warning is the usual small-parts text.',
    '2. Radio: check ZICTA type approval for selling a Wi-Fi/Bluetooth product in Zambia (the ESP32-S3 module has its own certifications; confirm what ZICTA accepts).',
    '3. Standards: check whether ZCSA (Zambia Compulsory Standards Agency) rules apply to toys or electrical goods like this.',
    '4. Warranty: length and terms are a proposal.',
    '5. Have the battery text read by someone who knows Li-ion safety rules.',
    '6. Add no CE/FCC or other marks unless the product is certified.'
  ]) await wrapTxt(n, line, 'small', '#5A0030', 'Line');
  return [f, b];
}

// ======================================================================= Mission cards RC-MS-01
// Runs when the file name contains "Mission". Block words, menus and colours come from robocore-ide/web/robocore_editors.js.
const CATC = { events: ['#F2B01E', 'ink'], movement: ['#2F6BBF', '#FFFFFF'], motors: ['#B84A26', '#FFFFFF'], light: ['#7A4FB5', '#FFFFFF'], sensors: ['#0F7680', '#FFFFFF'],
  control: ['#8A5A00', '#FFFFFF'], operators: ['#2F7A4C', '#FFFFFF'], variables: ['#B23E7A', '#FFFFFF'], pins: ['#1B2A41', '#FFFFFF'] };
const LEVELS = [{ name: 'Starter', dots: '●○○', bg: '#F2B01E', fg: 'ink', sub: 'ink' }, { name: 'Explorer', dots: '●●○', bg: '#0F7680', fg: '#FFFFFF', sub: '#FFFFFF' }, { name: 'Challenger', dots: '●●●', bg: '#1B2A41', fg: 'cream', sub: 'cream' }];
async function blockChip(parent, text, cat) {
  const [bg, fg] = CATC[cat]; const b = AL('HORIZONTAL', 'Block · ' + text); pad(b, 3, 7); b.cornerRadius = 3; b.fills = [raw(bg)]; parent.appendChild(b);
  b.appendChild(await txt(text, 'block', fg, 'Text')); return b;
}
async function cBlock(parent, head, cat, body) {
  const bg = CATC[cat][0];
  const g = AL('VERTICAL', 'C · ' + head); parent.appendChild(g);
  const h = await blockChip(g, head, cat); h.bottomLeftRadius = 0;
  const mid = AL('HORIZONTAL', 'Mouth'); g.appendChild(mid);
  const spine = figma.createRectangle(); spine.name = 'Spine'; spine.resize(8, 10); spine.fills = [raw(bg)]; mid.appendChild(spine); spine.layoutSizingVertical = 'FILL';
  const inner = AL('VERTICAL', 'Inside'); gap(inner, 1); inner.paddingTop = 1; inner.paddingBottom = 1; mid.appendChild(inner);
  for (const it of body) await stackItem(inner, it);
  const foot = figma.createRectangle(); foot.name = 'Foot'; foot.resize(36, 6); foot.fills = [raw(bg)]; foot.bottomLeftRadius = 3; foot.bottomRightRadius = 3; g.appendChild(foot);
  return g;
}
async function stackItem(parent, it) { return it.b ? cBlock(parent, it.t, it.c, it.b) : blockChip(parent, it.t, it.c); }
const B = (t, c, b) => (b ? { t, c, b } : { t, c });
const MISSIONS = [
  { lv: 0, title: 'Traffic light', goal: 'Make the colour light change like a traffic light.', learn: 'Sequences and loops',
    chips: [['forever', 'events'], ['set LED to', 'light'], ['wait', 'control']],
    stack: B('forever', 'events', [B('set LED to green', 'light'), B('wait 2 secs', 'control'), B('set LED to yellow', 'light'), B('wait 1 secs', 'control'), B('set LED to red', 'light'), B('wait 2 secs', 'control')]),
    steps: [['Build it', 'Start a new blocks project and drag in the blocks shown.'], ['Upload', 'Plug in the board and press Upload.'], ['Watch', 'Look at the colour light on the board.']],
    check: 'The light goes green, yellow, red, and starts again.', up: 'Add play beep C5 for 0.2 s when the light turns red.' },
  { lv: 0, title: 'Doorbell', goal: 'Turn the USER button into a doorbell.', learn: 'Events: things that start a program',
    chips: [['when USER button is pressed', 'events'], ['play beep', 'light'], ['turn LED', 'light'], ['wait', 'control']],
    stack: B('when USER button is pressed', 'events', [B('play beep C5 for 0.2 s', 'light'), B('turn LED on', 'light'), B('wait 1 secs', 'control'), B('turn LED off', 'light')]),
    steps: [['Build it', 'Drag in the blocks shown.'], ['Upload', 'Press Upload.'], ['Ring', 'Press the USER button on the board.']],
    check: 'Every press beeps and flashes the light.', up: 'Use play melody success instead of the beep.' },
  { lv: 0, title: 'Drive a square', goal: 'Drive the robot round a square and back to the start.', learn: 'Repeat loops and turning angles',
    chips: [['on start', 'events'], ['repeat', 'control'], ['move forward for', 'movement'], ['turn right for', 'movement']],
    stack: B('on start', 'events', [B('repeat 4 times', 'control', [B('move forward for 20 cm', 'movement'), B('turn right for 90 °', 'movement')])]),
    steps: [['Get ready', 'Clear about 1 m × 1 m of floor. Battery in, switch ON.'], ['Build and upload', 'Use the blocks shown, then unplug the USB cable.'], ['Go', 'Put the robot down and press RESET: on start runs again.']],
    check: 'The robot ends close to where it started.', up: 'Drive a triangle: repeat 3 times and turn 120°.' },
  { lv: 0, title: 'Lift and grab', goal: 'Use the lift and the gripper to pick up a bottle cap.', learn: 'Servos and angles',
    chips: [['on start', 'events'], ['set servo', 'motors'], ['wait', 'control']],
    stack: B('on start', 'events', [B('set servo 2 to 40 °', 'motors'), B('set servo 1 to 60 °', 'motors'), B('wait 1 secs', 'control'), B('set servo 2 to 100 °', 'motors'), B('wait 1 secs', 'control'), B('set servo 1 to 120 °', 'motors')]),
    steps: [['Build and upload', 'Put a bottle cap in front of the gripper. Upload the blocks shown.'], ['Tune', 'The angles are a start: change them 10° at a time until it grabs the cap. If a servo strains, change the angle back.']],
    check: 'The cap comes up off the table.', up: 'Carry the cap 30 cm forward and put it down.', draft: 'lift on SERVO 1, gripper on SERVO 2: confirm' },
  { lv: 1, title: 'Keep your distance', goal: 'Show how close things are with the colour light.', learn: 'Sensors and decisions (if / else)',
    chips: [['forever', 'events'], ['if / else', 'control'], ['is … between … and … ?', 'operators'], ['distance (cm)', 'sensors'], ['set LED to', 'light']],
    steps: [['Measure', 'In forever, read distance (cm) from the ultrasonic sensor.'], ['Red when close', 'If the distance is between 0 and 10: set LED to red.'], ['Yellow, then green', 'Else if it is between 10 and 30: yellow. Otherwise green.'], ['Test', 'Upload and move your hand slowly towards the sensor.']],
    check: 'The light turns yellow, then red, as your hand comes closer.', up: 'Beep as well when the light is red.' },
  { lv: 1, title: 'Stop before the wall', goal: 'Drive towards a wall and stop just before it.', learn: 'Waiting for a sensor',
    chips: [['on start', 'events'], ['start moving forward', 'movement'], ['wait until', 'control'], ['is obstacle closer than … cm?', 'sensors'], ['stop moving', 'movement']],
    steps: [['Build a wall', 'Put a box or a pile of books about 1 m in front of the robot.'], ['Drive', 'On start: start moving forward.'], ['Wait and stop', 'Wait until an obstacle is closer than 15 cm, then stop moving.'], ['Test', 'Unplug the cable, put the robot down and press RESET.']],
    check: 'The robot stops before it touches the wall.', up: 'Then turn right for 180° and drive back.' },
  { lv: 1, title: 'Obstacle avoider', goal: 'Drive around a room without bumping into anything.', learn: 'Decisions inside a loop',
    chips: [['forever', 'events'], ['if / else', 'control'], ['is obstacle closer than … cm?', 'sensors'], ['stop moving', 'movement'], ['turn right for', 'movement'], ['start moving forward', 'movement']],
    steps: [['Loop', 'In forever, put an if / else block.'], ['Something ahead?', 'If an obstacle is closer than 20 cm: stop moving, then turn right for 90°.'], ['Nothing ahead', 'Else: start moving forward.'], ['Test', 'Put some boxes on the floor and let it go.']],
    check: 'The robot drives around for a minute without a bump.', up: 'Turn left every second time. Hint: a variable that counts the turns.' },
  { lv: 1, title: 'Tilt alarm', goal: 'Sound an alarm when someone tilts the robot.', learn: 'The motion sensor',
    chips: [['forever', 'events'], ['if / else', 'control'], ['is the robot tilted?', 'sensors'], ['play beep', 'light'], ['set LED to', 'light']],
    steps: [['Loop', 'In forever, put an if / else block.'], ['Tilted?', 'If the robot is tilted: set LED to red and play a beep.'], ['Calm', 'Else: set LED to green.'], ['Test', 'Upload, then tilt the robot gently.']],
    check: 'Tilting sounds the alarm; flat, it goes quiet.', up: 'Print the tilt angle (°) to the Serial Monitor.' },
  { lv: 2, title: 'Line follower', goal: 'Follow a black line around a track.', learn: 'Steering with sensors',
    chips: [['set movement speed to', 'movement'], ['forever', 'events'], ['if / else', 'control'], ['is … sensor on the line?', 'sensors'], ['start moving, steering', 'movement']],
    steps: [['Make a track', 'Black tape about 2 cm wide on a light floor, with gentle curves.'], ['Go slowly', 'Set movement speed to 30 %.'], ['Steer', 'In forever: left sensor on the line, steer −40; right sensor, steer 40; otherwise steer 0.'], ['Tune', 'Change the speed and steering until it stays on the line.']],
    check: 'The robot follows the line all the way round.', up: 'Stop at a black cross line, where both sensors see black.' },
  { lv: 2, title: 'Measure it', goal: 'Use the robot to measure how far it is to a wall.', learn: 'Encoders measure distance',
    chips: [['start moving forward', 'movement'], ['wait until', 'control'], ['is obstacle closer than … cm?', 'sensors'], ['stop moving', 'movement'], ['distance moved (cm)', 'movement'], ['print', 'pins']],
    steps: [['Aim', 'Point the robot at a wall across the room.'], ['Drive', 'Start moving forward until it is 15 cm from the wall, then stop.'], ['Report', 'Print distance moved (cm).'], ['Read it', 'Plug in, open the Serial Monitor and read the answer.']],
    check: 'A tape measure agrees with your robot to within a few cm.', up: 'Add the last 15 cm and the robot\'s length to get the whole distance.' },
  { lv: 2, title: 'Count the bumps', goal: 'Count how many times something comes close.', learn: 'Variables remember numbers',
    chips: [['on start', 'events'], ['set count to', 'variables'], ['when obstacle is closer than … cm', 'events'], ['change count by', 'variables'], ['print', 'pins'], ['repeat', 'control']],
    steps: [['Make a variable', 'Make a variable called count. On start, set count to 0.'], ['Count', 'When an obstacle is closer than 10 cm: change count by 1, print count, wait 1 secs.'], ['Report', 'When USER is pressed: repeat count times, play a beep.'], ['Test', 'Wave your hand in front a few times, then press USER.']],
    check: 'It beeps once for every wave.', up: 'Make the USER button set count back to 0 after the beeps.' },
  { lv: 2, title: 'Delivery robot', goal: 'Collect a bottle cap at the end of a track and bring it back.', learn: 'Putting it all together',
    chips: [['line sensors', 'sensors'], ['distance (cm)', 'sensors'], ['set servo', 'motors'], ['move', 'movement'], ['turn', 'movement'], ['variables', 'variables']],
    steps: [['Plan', 'Write the plan in words first: follow, stop, grab, turn, follow, drop.'], ['Reuse', 'Use your programs from Line follower, Stop before the wall and Lift and grab.'], ['Build it in parts', 'Get each part working before you add the next.'], ['Show it', 'Run the whole delivery for your teacher.']],
    check: 'The cap travels from the end of the track back to the start.', up: 'Do the whole delivery in under one minute.' },
];

async function missionCard(m, idx, x, y) {
  const L = LEVELS[m.lv];
  const f = pageFrame('Mission · ' + pad2(idx) + ' ' + m.title, 420, 595, x, y); gap(f, 0);
  const band = AL('VERTICAL', 'Band'); pad(band, 18, 28, 16, 28); gap(band, 6); band.fills = [raw(L.bg)]; f.appendChild(band); band.layoutSizingHorizontal = 'FILL';
  const top = AL('HORIZONTAL', 'Top'); top.primaryAxisAlignItems = 'SPACE_BETWEEN'; top.counterAxisAlignItems = 'CENTER'; band.appendChild(top); top.layoutSizingHorizontal = 'FILL';
  top.appendChild(await txt('Mission ' + idx, 'label', L.sub, 'Number'));
  top.appendChild(await txt(L.name + '  ' + L.dots, 'label', L.sub, 'Level'));
  await wrapTxt(band, m.title, 'display', L.fg, 'Title');
  await wrapTxt(band, m.goal, 'body', L.sub, 'Goal');
  const body = AL('VERTICAL', 'Body'); pad(body, 12, 28, 16, 28); gap(body, 8); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
  const lr = AL('HORIZONTAL', 'Learn'); gap(lr, 8); lr.counterAxisAlignItems = 'CENTER'; body.appendChild(lr); lr.layoutSizingHorizontal = 'FILL';
  lr.appendChild(await txt("You'll learn", 'label', 'inkSoft', 'Label')); await wrapTxt(lr, m.learn, 'bodyStrong', 'ink', 'Text');
  body.appendChild(await txt("Blocks you'll use", 'label', 'inkSoft', 'Label'));
  const chips = AL('HORIZONTAL', 'Chips'); chips.layoutWrap = 'WRAP'; gap(chips, 4); chips.counterAxisSpacing = 4; body.appendChild(chips); chips.layoutSizingHorizontal = 'FILL';
  for (const [t, c] of m.chips) await blockChip(chips, t, c);
  if (m.stack) {
    body.appendChild(await txt('Your program', 'label', 'inkSoft', 'Label'));
    const box = AL('HORIZONTAL', 'Program'); pad(box, 8, 10); box.fills = [raw('#FBF8F0')]; box.cornerRadius = 6; body.appendChild(box); box.layoutSizingHorizontal = 'FILL';
    await stackItem(box, m.stack);
  }
  await steps(body, m.steps);
  if (m.warn) await warnRow(body, m.warn);
  if (m.draft) { const d = AL('HORIZONTAL', 'Draft'); body.appendChild(d); await draftTag(d, m.draft); }
  const ck = AL('HORIZONTAL', 'Check'); gap(ck, 6); ck.counterAxisAlignItems = 'MIN'; body.appendChild(ck); ck.layoutSizingHorizontal = 'FILL';
  const ci = C.icon.check.createInstance(); ci.resize(13, 13); recolorStrokes(ci, 'ink', 2); ck.appendChild(ci);
  await wrapTxt(ck, 'It works when: ' + m.check, 'bodyStrong', 'ink', 'Text');
  const up = variant(C.calloutSet, 'Type=Tip').createInstance(); body.appendChild(up); up.layoutSizingHorizontal = 'FILL'; setP(up, { Title: 'Level up', Body: m.up });
  spacer(body); footerInst(body, 'RC-MS-01 · Rev A draft · mission ' + idx + ' of 12', 'RoboCore · Designed and built in Zambia');
  return f;
}

async function buildMissions() {
  report.mode = 'mission cards';
  const pg = figma.root.children.find(p => p.name === '02 Mission cards') || figma.root.children.find(p => p.name.indexOf('02 ') === 0);
  pg.name = '02 Mission cards';
  await figma.setCurrentPageAsync(pg);
  for (const n of pg.children.slice()) if (/^(Quick Start|Safety|Guide|Controller|Pinout|IDE|Mission) ·/.test(n.name)) n.remove();
  const pages = [];
  // overview card
  { const f = pageFrame('Mission · 00 Overview', 420, 595, 0, 0); gap(f, 0);
    const cv = C.cover.createInstance(); f.appendChild(cv); cv.layoutSizingHorizontal = 'FILL';
    setP(cv, { Title: 'Mission cards', Subtitle: '12 missions for your RoboCore, from your first blink to a delivery robot.', Kicker: 'Learn by doing' });
    const sp = cv.findOne(n => n.name === 'Space'); if (sp) sp.visible = false;
    const body = AL('VERTICAL', 'Body'); pad(body, 12, 28, 16, 28); gap(body, 8); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
    const grid = AL('VERTICAL', 'Missions'); gap(grid, 3); body.appendChild(grid); grid.layoutSizingHorizontal = 'FILL';
    for (let k = 0; k < MISSIONS.length; k++) {
      const m = MISSIONS[k], L = LEVELS[m.lv];
      const r = AL('HORIZONTAL', 'Row ' + (k + 1)); gap(r, 8); r.counterAxisAlignItems = 'CENTER'; grid.appendChild(r); r.layoutSizingHorizontal = 'FILL';
      const box = figma.createRectangle(); box.name = 'Tick box'; box.resize(10, 10); box.cornerRadius = 2; box.fills = []; box.strokes = [paint('ink')]; box.strokeWeight = 1; r.appendChild(box);
      const nb = AL('HORIZONTAL', 'Number'); nb.resize(20, 14); nb.primaryAxisSizingMode = 'FIXED'; nb.counterAxisSizingMode = 'FIXED'; nb.primaryAxisAlignItems = 'CENTER'; nb.counterAxisAlignItems = 'CENTER'; nb.cornerRadius = 3; nb.fills = [raw(L.bg)]; r.appendChild(nb);
      nb.appendChild(await txt(String(k + 1), 'label', L.fg, 'N'));
      await wrapTxt(r, m.title, 'bodyStrong', 'ink', 'Title');
      r.appendChild(await txt(L.name, 'small', 'inkSoft', 'Level'));
    }
    await heading(body, 'You need');
    await list(body, ['Your built RoboCore with a charged battery, and the RoboCore IDE', 'Floor space, a box or books for a wall, a bottle cap, black tape for a line'], 'small');
    await heading(body, 'For teachers');
    await list(body, ['Work in pairs: one builds the program, one reads the card. Swap each mission.', 'Fast finishers try the Level up box.', 'Unplug the USB cable before the robot drives.'], 'small');
    spacer(body); footerInst(body, 'RC-MS-01 · Rev A draft · Nov 2026 · overview', 'RoboCore · Designed and built in Zambia');
    pages.push(f); }
  for (let k = 0; k < MISSIONS.length; k++) {
    const idx = k + 1; pages.push(await missionCard(MISSIONS[k], idx, (idx % 4) * 460, Math.floor(idx / 4) * 655));
  }
  report.steps.push('mission cards built');
  report.pages = pages.map(p => Object.assign({ name: p.name }, measure(p)));
  for (const p of pages) {
    const tag = p.name.replace(/^Mission · /, '').replace(/[^A-Za-z0-9]+/g, '_').slice(0, 28);
    await ask('file', { name: 'ms_' + tag + '.png', bytes: await p.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 1.5 } }) });
    await ask('file', { name: 'ms_' + tag + '.pdf', bytes: await p.exportAsync({ format: 'PDF' }) });
  }
  figma.viewport.scrollAndZoomIntoView(pages);
  report.steps.push('mission cards exported');
}

// ======================================================================= Kit preparation sheet RC-KP-01 (workshop, internal)
// Built in the Quick Start file next to the box cards. Counts match the build guide's parts page and Stage 19 (V-wheel robot).
async function fillLine(parent, label, w) {
  const g = AL('VERTICAL', 'Field · ' + label); gap(g, 2); g.resize(w, 10); g.counterAxisSizingMode = 'FIXED'; g.primaryAxisSizingMode = 'AUTO'; parent.appendChild(g);
  const line = figma.createRectangle(); line.name = 'Line'; line.resize(w, 14); line.fills = []; line.strokes = [paint('ink')]; line.strokeWeight = 0.75;
  line.strokeTopWeight = 0; line.strokeLeftWeight = 0; line.strokeRightWeight = 0; line.strokeBottomWeight = 0.75; g.appendChild(line);
  g.appendChild(await txt(label, 'label', 'inkSoft', 'Label'));
}
async function checkRow(parent, n, title, detail) {
  const r = AL('HORIZONTAL', 'Job ' + n); gap(r, 8); r.counterAxisAlignItems = 'MIN'; pad(r, 5, 6); parent.appendChild(r); r.layoutSizingHorizontal = 'FILL';
  r.strokes = [paint('line')]; r.strokeTopWeight = 0; r.strokeLeftWeight = 0; r.strokeRightWeight = 0; r.strokeBottomWeight = 0.75;
  const box = figma.createRectangle(); box.name = 'Tick box'; box.resize(11, 11); box.cornerRadius = 2; box.fills = []; box.strokes = [paint('ink')]; box.strokeWeight = 1; r.appendChild(box);
  const num = await txt(String(n), 'bodyStrong', 'ink', 'N'); num.textAutoResize = 'NONE'; num.resize(14, num.height); r.appendChild(num);
  const tc = AL('VERTICAL', 'Text'); gap(tc, 1); r.appendChild(tc); tc.layoutSizingHorizontal = 'FILL';
  await wrapTxt(tc, title, 'bodyStrong', 'ink', 'Title'); await wrapTxt(tc, detail, 'small', 'ink', 'Detail');
  const ini = AL('VERTICAL', 'Initials'); ini.resize(44, 10); ini.counterAxisSizingMode = 'FIXED'; ini.primaryAxisSizingMode = 'AUTO'; gap(ini, 1); r.appendChild(ini);
  const ln = figma.createRectangle(); ln.resize(44, 12); ln.fills = []; ln.strokes = [paint('ink')]; ln.strokeWeight = 0.75; ln.strokeTopWeight = 0; ln.strokeLeftWeight = 0; ln.strokeRightWeight = 0; ln.strokeBottomWeight = 0.75; ini.appendChild(ln);
  ini.appendChild(await txt('initials', 'label', 'inkSoft', 'L'));
}
async function bagList(parent, title, rows) {
  const b = AL('VERTICAL', 'Bag · ' + title); gap(b, 4); pad(b, 8, 10); b.fills = [paint('cream')]; b.cornerRadius = 6; parent.appendChild(b); b.layoutSizingHorizontal = 'FILL';
  b.appendChild(await txt(title, 'h2', 'ink', 'Title'));
  for (const [qty, item] of rows) {
    const r = AL('HORIZONTAL', item); gap(r, 6); r.counterAxisAlignItems = 'CENTER'; b.appendChild(r); r.layoutSizingHorizontal = 'FILL';
    const box = figma.createRectangle(); box.resize(9, 9); box.cornerRadius = 2; box.fills = [paint('paper')]; box.strokes = [paint('ink')]; box.strokeWeight = 0.8; r.appendChild(box);
    const q = await txt(qty, 'bodyStrong', 'ink', 'Qty'); q.textAutoResize = 'NONE'; q.resize(26, q.height); r.appendChild(q);
    await wrapTxt(r, item, 'small', 'ink', 'Item');
  }
}
async function buildKitPrep(page) {
  for (const n of page.children.slice()) if (n.name.indexOf('Kit prep ·') === 0) n.remove();
  const X = 2800, W = 595, H = 842;
  // page 1: the jobs
  const f = pageFrame('Kit prep · page 1', W, H, X, 0); pad(f, 26, 30, 18, 30); gap(f, 9);
  const head = AL('HORIZONTAL', 'Head'); head.primaryAxisAlignItems = 'SPACE_BETWEEN'; head.counterAxisAlignItems = 'MAX'; f.appendChild(head); head.layoutSizingHorizontal = 'FILL';
  const ht = AL('VERTICAL', 'Title'); gap(ht, 2); head.appendChild(ht);
  ht.appendChild(await txt('Workshop · not for the box', 'label', 'inkSoft', 'Kicker'));
  ht.appendChild(await txt('Kit preparation', 'h1', 'ink', 'Title'));
  head.appendChild(await txt('RoboCore V3 (V-wheel) · one sheet per kit', 'small', 'inkSoft', 'Sub'));
  const fields = AL('HORIZONTAL', 'Fields'); gap(fields, 12); f.appendChild(fields); fields.layoutSizingHorizontal = 'FILL';
  for (const [l, w] of [['Kit no.', 70], ['Board serial', 110], ['Date', 80], ['Prepared by', 110], ['Checked by', 110]]) await fillLine(fields, l, w);
  await heading(f, 'Tools and materials');
  await para(f, 'Soldering iron with an M3 insert tip · calipers · drills 2.0, 3.5 and 9.5 mm (turned by hand) · thin CA glue · multimeter · small cross screwdriver · laptop with the RoboCore IDE and a USB-C data cable', 'small');
  await heading(f, 'The jobs');
  const jobs = AL('VERTICAL', 'Jobs'); f.appendChild(jobs); jobs.layoutSizingHorizontal = 'FILL';
  const J = [
    ['Check the printed parts', 'Frame, upper bridge, battery cradle, rear deck, lift arms L and R, lift links L and R, gripper head, jaws L and R, 2 drive wheels (PETG), 2 tyres (TPU). Printed from Fusion version 156 or later. No warping, holes open, no stringing in the bearing pockets.'],
    ['Press the 4 heat-set inserts', 'M3 inserts into the 4 motor-wall pads, straight and flush. Use the insert maker\'s temperature for PETG.'],
    ['Press the 10 bearings (683ZZ)', 'Arm L 2 (shoulder and head end), arm R 1 (head end), each lift link 2, jaw L 2, jaw R 1. Light press fit; if one is loose, a drop of thin CA on the outer ring only.'],
    ['Test the right shoulder hole', 'Push arm R\'s boss into the right upright\'s hole from outside and turn it. If it binds, open the hole with the 9.5 mm drill by hand.'],
    ['Open small clearance holes', 'An M3 screw must pass the battery-cradle floor holes freely. Open any tight one with the 3.5 mm drill.'],
    ['Fit the gripper horn', 'Drill the gripper servo horn\'s holes to 2 mm, 9.0 and 13.0 mm from the centre. Screw it to jaw R with 2 self-tappers about 2 × 6 mm (never longer than 7 mm).'],
    ['Test the controller', 'Upload "RoboCore V2 board test" from the IDE. Every check must pass. Write the board serial at the top.'],
    ['Check the motor cables (V2.0 boards only)', 'Use reversed 6-pin cables. Unplugged, the motor coil (a few ohms) must read between pins 1 and 2 at the board end. Label them.'],
    ['Check the cells', '3 × 18650 of one brand, each within 0.1 V of the others. Tape or cap the ends and pack them on their own.'],
    ['Pack the bags', 'Count every bag against page 2. Add the build guide, Quick Start card, safety leaflet and mission cards.'],
  ];
  for (let k = 0; k < J.length; k++) await checkRow(jobs, k + 1, J[k][0], J[k][1]);
  { const d = AL('HORIZONTAL', 'Draft'); f.appendChild(d); await draftTag(d, 'times per job: fill in after the first kits'); }
  spacer(f); footerInst(f, 'RC-KP-01 · Rev A draft · Nov 2026 · page 1 of 2', 'RoboCore · Designed and built in Zambia');

  // page 2: what goes in each bag
  const g = pageFrame('Kit prep · page 2', W, H, X + 660, 0); pad(g, 26, 30, 18, 30); gap(g, 9);
  g.appendChild(await txt('What goes in each bag', 'h1', 'ink', 'Title'));
  await para(g, 'Counts per robot. Tick each line as it goes in. Bearings, inserts and the jaw R horn are already fitted (page 1).', 'small', 'inkSoft');
  const row = AL('HORIZONTAL', 'Columns'); gap(row, 14); row.counterAxisAlignItems = 'MIN'; g.appendChild(row); row.layoutSizingHorizontal = 'FILL';
  const c1 = col(row, 'Bags A and B', 260), c2 = col(row, 'Bags C and D', 260);
  await bagList(c1, 'Bag A · chassis and wheels', [['1', 'Frame (inserts fitted)'], ['1', 'Upper bridge with carry handle'], ['4', 'V-wheels (POM 24 mm)'], ['2', 'Gearmotors with encoders'], ['4', 'M5 × 25 button screws'], ['4', 'M5 nuts'], ['4', 'M3 × 25 button screws'], ['4', 'M3 × 10 button screws']]);
  await bagList(c1, 'Bag B · power and sensors', [['1', 'Battery cradle'], ['3', '18650 cells (packed on their own)'], ['1', 'Set of cell contacts'], ['1', 'XT30 battery lead'], ['1', 'Line sensor'], ['1', 'Ultrasonic sensor'], ['6', 'M3 × 10 button screws']]);
  await bagList(c2, 'Bag C · controller and back', [['1', 'RoboCore V2 controller (tested)'], ['1', 'Rear deck'], ['2', 'Drive wheels'], ['2', 'Tyres'], ['4', 'M2 × 6 pan screws'], ['4', 'M3 × 10 button screws']]);
  await bagList(c2, 'Bag D · lift and gripper', [['1', 'Lift arm L (bearings fitted)'], ['1', 'Lift arm R (bearing fitted)'], ['2', 'Lift links (bearings fitted)'], ['1', 'Gripper head'], ['2', 'Jaws (bearings fitted, horn on jaw R)'], ['2', 'MG90S servos, each with its screw bag'], ['7', 'M3 × 14 button screws'], ['7', 'M3 nylocs'], ['3', 'M3 × 10 button screws']]);
  await bagList(g, 'Also in the box', [['2', 'Motor cables (reversed for V2.0 boards)'], ['4', 'Jumper wires for the ultrasonic sensor'], ['1', 'Line sensor cable (JST-SH, 5-pin)'], ['10', 'Cable ties'], ['1', 'Each: build guide, Quick Start card, safety leaflet, mission cards']]);
  await para(g, 'Check: M3 × 10 = 17 (A 4 · B 6 · C 4 · D 3), M3 × 14 = 7, nylocs = 7, M3 × 25 = 4, M5 × 25 = 4, M5 nuts = 4, M2 × 6 = 4.', 'small', 'inkSoft');
  { const d = AL('HORIZONTAL', 'Draft'); g.appendChild(d); await draftTag(d, 'spare screws per kit: decide'); }
  spacer(g); footerInst(g, 'RC-KP-01 · Rev A draft · Nov 2026 · page 2 of 2', 'RoboCore · Designed and built in Zambia');
  return [f, g];
}

// ======================================================================= Teacher's guide RC-TG-01
// A5 portrait booklet (16 pages, prints as a folded A4 booklet). Runs when the file name contains "Teacher".
const TW = 420, TH = 595, TDOC = 'RC-TG-01 · Rev A draft';
async function tPage(name, idx) {
  const f = pageFrame('Teacher · ' + name, TW, TH, (idx % 8) * (TW + 40), Math.floor(idx / 8) * (TH + 60)); pad(f, 22, 28, 16, 28); gap(f, 8);
  await runningHead(f, 'RoboCore · Teacher\'s guide', String(idx + 1)); return f;
}
function tFooter(f, idx) { footerInst(f, TDOC + ' · page ' + (idx + 1), 'RoboCore · Designed and built in Zambia'); }
async function tTitle(f, t) { f.appendChild(await txt(t, 'h1', 'ink', 'Title')); }
async function draftRow(parent, t) { const d = AL('HORIZONTAL', 'Draft'); parent.appendChild(d); await draftTag(d, t); }
async function tCallout(parent, type, title, body) {
  const c = variant(C.calloutSet, 'Type=' + type).createInstance(); parent.appendChild(c); c.layoutSizingHorizontal = 'FILL'; setP(c, { Title: title, Body: body }); return c;
}
async function thumbRow(parent, path, w, h, natW, natH, text, name) {
  const row = AL('HORIZONTAL', name || 'Picture and text'); gap(row, 12); row.counterAxisAlignItems = 'CENTER'; parent.appendChild(row); row.layoutSizingHorizontal = 'FILL';
  await imageRect(row, path, w, h, 0, 0, name || path, natW, natH);
  const pic = row.children[row.children.length - 1]; pic.strokes = [paint('line')]; pic.strokeWeight = 0.75;
  const tx = AL('VERTICAL', 'Text'); row.appendChild(tx); tx.layoutSizingHorizontal = 'FILL';
  await para(tx, text, 'body'); return row;
}
const T_HINTS = ['Colours flash too fast: a wait is missing. Nothing happens: forever is missing.', 'Nothing on a press: the program wasn\'t uploaded, or they press BOOT or RESET instead of USER.', 'It drives off the table: unplug the USB cable first. Not square: floors slip, so adjust the angle.', 'A servo strains: the angle is out of range. Check the servo ports.', 'Ranges in the if / else overlap. The sensor reads 0 when nothing echoes back.', 'Soft things (cloth, foam) swallow the sound: use a box or books as the wall.', 'It gets stuck in corners: back up a little before turning.', 'Hold the robot still for a moment after it starts.', 'Too fast, or poor light. Print the line sensor values to see what it reads.', 'Wheels slip on smooth floors. Set 1 wheel turn to … cm to correct the distance.', 'One wave counts many times: wait a second after each count.', 'Too much at once: build and test one part at a time, and save a copy that works.'];
const T_TIME = ['20–30 min', '30–40 min', '40–60 min'];
const T_RUBRIC = [
  ['Building', ['Needs help with most steps', 'Follows the steps with some help', 'Builds carefully on their own', 'Spots and fixes build problems']],
  ['Programming', ['Copies the card', 'Changes a program and it still works', 'Writes a working program from the goal', 'Improves it: Level up or their own ideas']],
  ['Problem solving', ['Waits for help', 'Tries one fix', 'Tests, changes one thing, tests again', 'Explains why a fix works']],
  ['Teamwork', ['Works alone', 'Takes a role when asked', 'Shares roles and helps the team', 'Leads and includes everyone']]];
const T_LEVELS = ['Starting', 'Developing', 'Secure', 'Excellent'];

async function buildTeacher() {
  report.mode = 'teacher guide';
  await figma.loadFontAsync({ family: 'JetBrains Mono', style: 'Medium' });
  const pg = figma.root.children.find(p => p.name === '02 Teacher\'s guide') || figma.root.children.find(p => p.name.indexOf('02 ') === 0);
  pg.name = '02 Teacher\'s guide';
  await figma.setCurrentPageAsync(pg);
  for (const n of pg.children.slice()) if (/^(Quick Start|Safety|Kit prep|Guide|Controller|Pinout|IDE|Mission|Teacher) ·/.test(n.name)) n.remove();
  const pages = []; let i = 0;
  const done = (f) => { spacer(f); tFooter(f, i); pages.push(f); i++; };

  // 1 · cover
  { const f = pageFrame('Teacher · p01 Cover', TW, TH, 0, 0); gap(f, 0);
    const cv = C.cover.createInstance(); f.appendChild(cv); cv.layoutSizingHorizontal = 'FILL';
    setP(cv, { Title: 'Teacher\'s guide', Subtitle: 'How to run RoboCore with a class: course plan, sessions, kits, safety, missions and assessment.', Kicker: 'For teachers and club leaders' });
    const sp = cv.findOne(n => n.name === 'Space'); if (sp) sp.visible = false;
    const body = AL('VERTICAL', 'Body'); pad(body, 14, 28, 18, 28); gap(body, 10); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
    const box = figma.createFrame(); box.name = 'Robot'; box.fills = []; box.resize(364, 213); body.appendChild(box);
    await imageRect(box, 'robot_iso_fl.png', 364, 213, 0, 0, 'Robot (colour render)', 1800, 1054);
    await para(body, 'Students build a real robot and program it to drive, sense, lift and carry. This guide helps you plan the course, run each session, look after the kits and see what students have learned.', 'small', 'inkSoft');
    spacer(body); footerInst(body, TDOC + ' · Nov 2026', 'RoboCore · Designed and built in Zambia'); pages.push(f); i++; }

  // 2 · about
  { const f = await tPage('p02 About the course', i); await tTitle(f, 'About the course');
    await para(f, 'Students work in pairs or small teams, with you as the coach. They read the cards and try things; you check, ask questions and keep everyone safe.', 'body');
    await heading(f, 'What students learn');
    await list(f, ['Engineering: following instructions, using tools, fitting parts carefully.', 'Programming: sequences, loops, events, decisions (if / else) and variables, with blocks and then C++.', 'Sensors and control: distance, line, tilt, encoders and servos.', 'Problem solving: test, find the fault, change one thing, test again.', 'Teamwork: sharing roles, explaining a program, showing the result.'], 'body', 'check');
    await heading(f, 'Who it is for');
    await para(f, 'Students who can read the cards on their own. No programming is needed. Each team needs one kit and one computer with the RoboCore IDE.', 'body');
    await draftRow(f, 'age range and curriculum links: work out with teachers');
    await thumbRow(f, 'robot_lineart_iso_fr.png', 150, 130, 1400, 1214, 'Each team builds this robot in sessions 3 to 6, then programs it for the 12 missions.', 'Robot (line art)');
    done(f); }

  // 3 · getting ready
  { const f = await tPage('p03 Getting ready', i); await tTitle(f, 'Getting ready');
    await heading(f, 'The RoboCore documents');
    { const row = AL('HORIZONTAL', 'Document covers'); gap(row, 5); row.counterAxisAlignItems = 'MAX'; f.appendChild(row); row.layoutSizingHorizontal = 'FILL';
      for (const [file, w, nw, nh] of [['doc_qs', 42, 1050, 1488], ['doc_sf', 42, 1050, 1488], ['doc_as', 84, 1684, 1190], ['doc_ct', 42, 1050, 1488], ['doc_ide', 84, 1684, 1190], ['doc_ms', 42, 1050, 1488]]) {
        await imageRect(row, 'teacher/' + file + '.png', w, 60, 0, 0, 'Cover ' + file, nw, nh);
        const r = row.children[row.children.length - 1]; r.strokes = [paint('line')]; r.strokeWeight = 0.75;
      } }
    await table(f, ['Document', 'What it is for', 'Who'], [['Quick Start card RC-QS-01', 'First program in 10 minutes', 'Students'], ['Safety leaflet RC-SF-01', 'Battery, small parts, care', 'Everyone'], ['Build guide RC-AS-01', '19 steps to build the robot', 'Students'], ['Controller guide RC-CT-01', 'Everything on the board', 'Students'], ['IDE manual RC-IDE-01', 'Blocks, C++, upload, Cog', 'Students, you'], ['Mission cards RC-MS-01', '12 graded challenges', 'Students'], ['This guide RC-TG-01', 'Planning and running the course', 'You']], [128, 0, 62]);
    await heading(f, 'Before the first session');
    await list(f, ['Kits prepared by the workshop (kit prep sheet RC-KP-01): bearings and inserts fitted, board tested.', 'Batteries charged: plug each robot into USB-C until the green FULL light is on.', 'The RoboCore IDE on every computer (IDE manual, page 2) and a USB-C data cable for each team.', 'You have tried the Quick Start card and mission 1 yourself.'], 'body', 'check');
    done(f); }

  // 4 · course plan
  { const f = await tPage('p04 Course plan', i); await tTitle(f, 'A 12-session course');
    await para(f, 'One way to run it, for sessions of about 80 minutes (a double period). For shorter sessions, split each build session in two.', 'body', 'inkSoft');
    await table(f, ['#', 'Session', 'Use'], [
      ['1', 'Meet RoboCore, safety, kit check', 'Safety leaflet, kit list'],
      ['2', 'First program', 'Quick Start card, IDE manual'],
      ['3', 'Build: chassis and wheels', 'Build guide steps 1–4 (Bag A)'],
      ['4', 'Build: power, sensors, controller', 'Build guide steps 5–10 (Bags B, C)'],
      ['5', 'Build: lift and gripper', 'Build guide steps 11–17 (Bag D)'],
      ['6', 'Wiring and first test', 'Build guide steps 18–19'],
      ['7', 'Loops and events', 'Missions 1–2 (Starter)'],
      ['8', 'Driving and servos', 'Missions 3–4 (Starter)'],
      ['9', 'Sensors and if / else', 'Missions 5–6 (Explorer)'],
      ['10', 'Decisions in a loop', 'Missions 7–8 (Explorer)'],
      ['11', 'Lines, distance, counting', 'Missions 9–11 (Challenger)'],
      ['12', 'Final mission and showcase', 'Mission 12']], [18, 160, 0]);
    await draftRow(f, 'session length and count: adjust to your timetable');
    await tCallout(f, 'Tip', 'Teams go at different speeds', 'Fast teams take the Level up box on each card. Slower teams move on to the next mission at the same level. Everyone meets again at mission 12.');
    done(f); }

  // 5 · running a session
  { const f = await tPage('p05 Running a session', i); await tTitle(f, 'Running a session');
    await heading(f, 'Teams and roles');
    await para(f, 'Teams of 2 or 3. Give each person a role and swap roles every mission or every 20 minutes.', 'body');
    await table(f, ['Role', 'Does'], [['Builder / coder', 'Holds the parts or the mouse'], ['Reader', 'Reads the card or guide aloud, one step at a time'], ['Tester', 'Checks the parts list and the "It works when" line']], [92, 0]);
    await heading(f, 'An 80-minute session');
    await table(f, ['Minutes', 'What happens'], [['0–5', 'Kits out, batteries checked, recap of last time'], ['5–15', 'Today\'s goal and one new idea (a block, a sensor)'], ['15–65', 'Teams build or code; you move between teams'], ['65–75', 'Each team shows what worked and what they changed'], ['75–80', 'Tidy up: screws in bags, switch OFF, kits counted']], [52, 0]);
    await heading(f, 'Setting up the room');
    await list(f, ['A table for each team, with its kit and computer.', 'A test area on the floor, about 2 × 2 m, edged with tape. Robots drive there, not on tables.', 'A charging spot near your desk, where you can see it.'], 'body', 'check');
    done(f); }

  // 6 · coaching
  { const f = await tPage('p06 Coaching', i); await tTitle(f, 'Coaching, not fixing');
    await para(f, 'When a team is stuck, ask before you touch the robot. Let them find the fault: that is where most of the learning happens.', 'body');
    await heading(f, 'Good questions to ask');
    await list(f, ['What did you expect to happen? What happened instead?', 'Which block or step do you think causes that?', 'What will you change first, and how will you test it?', 'Can you explain your program to the next team?'], 'body', 'chat');
    await heading(f, 'When to step in');
    await list(f, ['Anything unsafe: a hot battery, fingers near moving parts, a robot near a table edge.', 'A part is forced or about to break.', 'A team has tried three fixes and is losing heart: give one small hint, not the answer.'], 'body');
    await tCallout(f, 'Note', 'Mistakes are part of the course', 'A robot that drives the wrong way is a chance to talk about motors, cables and code. Praise good testing as much as a working robot.');
    done(f); }

  // 7 · kits and batteries
  { const f = await tPage('p07 Kits and batteries', i); await tTitle(f, 'Kits and batteries');
    await heading(f, 'Kit routine');
    await list(f, ['Number every kit and give each team the same kit every session.', 'Sign kits out and in with the form on page 15.', 'Screws stay in their bags: only open the bag for today\'s steps.', 'Lost or broken part: write it on the form; spares come from the workshop.'], 'body', 'check');
    await heading(f, 'Battery routine');
    await list(f, ['Charge through the robot\'s USB-C on a hard, clear surface. Red CHG means charging; green FULL means done.', 'Charge before the session, or during it while you watch. Never overnight or unattended.', 'Store robots switched OFF with the battery unplugged (XT30).', 'For the holidays, leave the cells about half charged.', 'Dented, torn, swollen or hot cells: take them out of use and recycle them.'], 'body');
    await thumbRow(f, 'teacher/kitprep_p2.png', 76, 108, 1190, 1684, 'The workshop checks every kit with the kit preparation sheet (RC-KP-01). Its parts list on page 2 is the one to count against at the end of the course.', 'Kit prep sheet page 2');
    done(f); }

  // 8 · safety
  { const f = await tPage('p08 Safety', i); await tTitle(f, 'Safety in the classroom');
    await para(f, 'The safety leaflet (RC-SF-01) comes in every box. Read it with the class in session 1. These points are for you:', 'body');
    await list(f, ['Small parts: keep screws in their bags and the floor clear.', 'Students never solder or drill: the workshop does those jobs before the kit arrives.', 'Unplug the USB cable before a robot drives, so it can\'t pull a laptop off the table.', 'Fingers out of the wheels, lift and gripper while a robot is ON.', 'Switch OFF before plugging or unplugging anything.', 'Only you handle loose cells, and only to take damaged ones out of use.'], 'body', 'check');
    await tCallout(f, 'Safety', 'If a battery gets hot, smells or smokes', '• Switch OFF and unplug the USB cable.\n• Move the class away from it.\n• Don\'t touch it until it is cold, then take the cells out of use.\n• Follow your school\'s fire procedure if there is smoke or flame.');
    await tCallout(f, 'Note', 'Five rules for the wall', '1. Switch OFF before you plug or unplug anything.\n2. Screws stay in their bag until the step needs them.\n3. Keep fingers away from wheels, lift and gripper.\n4. Robots drive on the floor, never on a table.\n5. Anything hot or smelly: tell the teacher at once.');
    done(f); }

  // 9 · Cog and computers
  { const f = await tPage('p09 Computers and Cog', i); await tTitle(f, 'Computers and Cog');
    await heading(f, 'Setting up the computers');
    await list(f, ['Install the RoboCore IDE on each computer before the course (IDE manual, page 2).', 'Each team saves its projects with the team name and kit number.', 'Keep one USB-C data cable with each kit: charge-only cables won\'t upload.'], 'body', 'check');
    await heading(f, 'Cog, the IDE\'s helper');
    await para(f, 'Cog explains errors and gives hints. It sends a student\'s question and code to an AI service (Claude, made by Anthropic) through the RoboCore server, so it needs the internet.', 'body');
    await list(f, ['Tell students not to type names or personal details into Cog.', 'You can switch Cog off, or choose how much it helps, in Settings.', 'Without the internet everything else still works: blocks, C++, upload.'], 'body');
    { const box = figma.createFrame(); box.name = 'IDE screenshot'; box.fills = []; box.resize(364, 196); f.appendChild(box);
      await imageRect(box, 'ide/editor.png', 364, 196, 0, 0, 'IDE blocks editor', 2200, 1187);
      const r = box.children[0]; r.strokes = [paint('line')]; r.strokeWeight = 0.75; }
    done(f); }

  // 10–11 · mission guide
  for (const [a, b] of [[0, 6], [6, 12]]) {
    const f = await tPage('p' + String(i + 1).padStart(2, '0') + ' Mission guide ' + (a + 1) + '–' + b, i);
    await tTitle(f, a === 0 ? 'Mission guide' : 'Mission guide (continued)');
    if (a === 0) await para(f, 'What each mission teaches, how long it takes, and what usually goes wrong.', 'body', 'inkSoft');
    const rows = MISSIONS.slice(a, b).map((m, k) => [String(a + k + 1), m.title + '\n' + LEVELS[m.lv].name + ' · ' + T_TIME[m.lv] + '\n' + m.learn, T_HINTS[a + k]]);
    await table(f, ['#', 'Mission', 'Watch out for'], rows, [18, 140, 0]);
    if (a === 0) await thumbRow(f, 'teacher/mission1.png', 84, 119, 1260, 1785, 'Each card has a goal, the blocks to use, three steps, an "It works when" check and a Level up box. Print one set for each team.', 'Mission card 1');
    if (a === 6) {
      await draftRow(f, 'times are estimates: adjust after the first class');
      await heading(f, 'The showcase');
      await list(f, ['Each team runs mission 12 in the test area.', 'They explain one program in their own words.', 'They tell one problem they met and how they fixed it.', 'Invite another class or parents if you can.'], 'body', 'check');
    }
    done(f);
  }

  // 12–13 · assessment
  for (const half of [0, 1]) {
    const f = await tPage('p' + String(i + 1).padStart(2, '0') + ' Assessment ' + (half + 1), i);
    await tTitle(f, half === 0 ? 'Assessment' : 'Assessment (continued)');
    if (half === 0) await para(f, 'Watch and listen while teams work, and use the showcase at the end. Give each student one level for each skill.', 'body');
    for (const [skill, cells] of T_RUBRIC.slice(half * 2, half * 2 + 2)) {
      await heading(f, skill);
      await table(f, ['Level', 'The student…'], T_LEVELS.map((l, k) => [l, cells[k]]), [80, 0]);
    }
    if (half === 0) {
      await heading(f, 'Evidence');
      await list(f, ['The tick list on the mission overview card, one per team.', 'A photo or short video of each working mission.', 'At the showcase, each team explains one program in their own words.'], 'body');
      await draftRow(f, 'link the rubric to your school\'s marking scheme');
    }
    if (half === 1) {
      await heading(f, 'Record of levels');
      const rows = []; for (let k = 0; k < 8; k++) rows.push(['', '', '', '', '']);
      await table(f, ['Student', 'Building', 'Programming', 'Problem solving', 'Teamwork'], rows, [100, 0, 0, 0, 0]);
      for (const r of f.findAll(n => n.type === 'FRAME' && /^Row/.test(n.name))) { if (r.parent && r.parent.findChild && r.parent.findChild(c => c.name === 'Head') && r.parent.children.length === 9) r.minHeight = 18; }
    }
    done(f);
  }

  // 14 · troubleshooting
  { const f = await tPage('p14 Troubleshooting', i); await tTitle(f, 'Quick troubleshooting');
    await table(f, ['Problem', 'Try this'], [
      ['The IDE can\'t find the board', 'Use a USB-C cable that carries data, then press Connect in Board Setup.'],
      ['Upload won\'t start', 'Hold BOOT, tap RESET, let go of BOOT, then press Upload again.'],
      ['No lights at all', 'Slide the switch to ON and charge the battery.'],
      ['Motors or servos don\'t move', 'They need the battery and the switch ON; USB alone isn\'t enough.'],
      ['A motor turns one way only, or its count stays at 0', 'Its cable is back to front: V2.0 boards need the reversed cable.'],
      ['A servo shakes or the board restarts', 'Charge the battery; move fewer servos at once.'],
      ['The ultrasonic sensor reads 0', 'Use a 3.3 V sensor (HC-SR04P) and check its cable.'],
      ['The line sensor reads nothing', 'Check the pin order: 3V3 · GND · L · C · R.'],
      ['Red lines or errors in the code', 'Open Problems in the IDE, or Ask Cog.'],
      ['A part doesn\'t fit', 'Check the picture and the part name; don\'t force it. Note it on the kit form.']], [128, 0]);
    await para(f, 'More help: controller guide page 12 and IDE manual page 10.', 'body', 'inkSoft');
    await tCallout(f, 'Tip', 'Check these three first', 'Most problems are the cable, the ON/OFF switch or a flat battery.');
    await heading(f, 'Reporting a fault');
    await list(f, ['Write the kit number and the problem on the kit form.', 'Send a photo or short video on WhatsApp: +260 975 608103.'], 'body', 'chat');
    done(f); }

  // 15 · kit form
  { const f = await tPage('p15 Kit form', i); await tTitle(f, 'Kit sign-out form');
    await para(f, 'One line per kit per session. Photocopy this page as often as you need.', 'body', 'inkSoft');
    const rows = []; for (let k = 0; k < 18; k++) rows.push(['', '', '', '☐', '☐', '']);
    await table(f, ['Date', 'Kit', 'Team', 'Out: charged', 'In: all parts', 'Notes, initials'], rows, [44, 28, 60, 46, 46, 0]);
    for (const r of f.findAll(n => n.type === 'FRAME' && /^Row/.test(n.name))) { r.minHeight = 22; r.counterAxisAlignItems = 'CENTER'; }
    done(f); }

  // 16 · back page: session plan + help
  { const f = await tPage('p16 Session plan and help', i); await tTitle(f, 'Session plan');
    const rows = [['Date and class', ''], ['Session no.', ''], ['Goal for today', ''], ['New idea (block, sensor)', ''], ['Steps or missions', ''], ['What went well', ''], ['What to change next time', '']];
    await table(f, ['', 'Notes'], rows, [120, 0]);
    for (const r of f.findAll(n => n.type === 'FRAME' && /^Row/.test(n.name))) { r.minHeight = 40; }
    await heading(f, 'Need help?');
    await list(f, ['WhatsApp +260 975 608103', 'plastalbotbuilders@gmail.com', 'www.plastalbotbuilders.com/robocore'], 'body', 'chat');
    done(f); }

  report.steps.push('teacher guide built');
  report.pages = pages.map(p => Object.assign({ name: p.name }, measure(p)));
  for (const p of pages) {
    const tag = p.name.replace(/^Teacher · /, '').replace(/[^A-Za-z0-9]+/g, '_').slice(0, 26);
    await ask('file', { name: 'tg_' + tag + '.png', bytes: await p.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 2 } }) });
    await ask('file', { name: 'tg_' + tag + '.pdf', bytes: await p.exportAsync({ format: 'PDF' }) });
  }
  figma.viewport.scrollAndZoomIntoView(pages);
  report.steps.push('teacher guide exported');
}

// ======================================================================= Troubleshooting and spares RC-TS-01
// A5 portrait booklet (12 pages, prints as a folded A4 booklet). Runs when the file name contains "Troubleshooting".
// Facts: RoboCore/docs/RoboCore_V2_errata.md (E-005, E-014, E-015), RoboCore_V2_bring-up.md (lights, charging),
// robocore-ide lib/data (board test example), RoboCore_Docs/assembly/RC-AS-01_plan.md + kit prep (parts, screws).
const FW = 420, FH = 595, FDOC = 'RC-TS-01 · Rev A draft';
async function fPage(name, idx) {
  const f = pageFrame('Fix · ' + name, FW, FH, (idx % 6) * (FW + 40), Math.floor(idx / 6) * (FH + 60)); pad(f, 22, 28, 16, 28); gap(f, 8);
  await runningHead(f, 'RoboCore · Troubleshooting and spares', String(idx + 1)); return f;
}
function fFooter(f, idx) { footerInst(f, FDOC + ' · page ' + (idx + 1), 'RoboCore · Designed and built in Zambia'); }
// board top render with numbered dots, and a key beside it. items: [[PART key, number, label], ...]
async function boardDots(parent, items, w, note) {
  const row = AL('HORIZONTAL', 'Board and key'); gap(row, 14); row.counterAxisAlignItems = 'CENTER'; parent.appendChild(row); row.layoutSizingHorizontal = 'FILL';
  const h = BH * w / BW;
  const fr = figma.createFrame(); fr.name = 'Board'; fr.fills = []; fr.clipsContent = false; fr.resize(w, h); row.appendChild(fr);
  const P = await boardImage(fr, w, 0, 0);
  for (const [k, n] of items) { const p = P(...PART[k]); await numDot(fr, n, p[0], p[1]); }
  const key = AL('VERTICAL', 'Key'); gap(key, 5); row.appendChild(key); key.layoutSizingHorizontal = 'FILL';
  for (const [, n, label] of items) {
    const r = AL('HORIZONTAL', 'Key ' + n); gap(r, 6); r.counterAxisAlignItems = 'CENTER'; key.appendChild(r); r.layoutSizingHorizontal = 'FILL';
    await numDot(r, n, 0, 0); await wrapTxt(r, label, 'small', 'ink', 'Text');
  }
  if (note) await para(key, note, 'small', 'inkSoft');
  return row;
}
async function partsGrid(parent, items) {
  const g = AL('HORIZONTAL', 'Parts pictures'); g.layoutWrap = 'WRAP'; gap(g, 8); g.counterAxisSpacing = 6; parent.appendChild(g); g.layoutSizingHorizontal = 'FILL';
  for (const [file, label, nw, nh] of items) {
    const c = AL('VERTICAL', 'Part · ' + label); gap(c, 2); c.counterAxisAlignItems = 'CENTER'; g.appendChild(c);
    const box = figma.createFrame(); box.name = 'Picture'; box.fills = []; box.resize(84, 38); c.appendChild(box);
    await imageRect(box, 'parts/' + file + '.png', 84, 38, 0, 0, label, nw, nh);
    const t = await txt(label, 'label', 'ink', 'Name'); t.textAutoResize = 'HEIGHT'; t.resize(84, t.height); t.textAlignHorizontal = 'CENTER'; c.appendChild(t);
  }
  return g;
}
async function pairRow(parent, items) {
  const row = AL('HORIZONTAL', 'Pictures'); gap(row, 12); row.counterAxisAlignItems = 'CENTER'; parent.appendChild(row); row.layoutSizingHorizontal = 'FILL';
  for (const [path, w, h, nw, nh, text] of items) {
    const c = AL('HORIZONTAL', 'Picture and text'); gap(c, 8); c.counterAxisAlignItems = 'CENTER'; row.appendChild(c); c.layoutSizingHorizontal = 'FILL';
    await imageRect(c, path, w, h, 0, 0, path, nw, nh); await wrapTxt(c, text, 'small', 'ink', 'Text');
  }
  return row;
}
async function stepsList(parent, rows) {
  const st = AL('VERTICAL', 'Steps'); gap(st, 4); parent.appendChild(st); st.layoutSizingHorizontal = 'FILL';
  for (let k = 0; k < rows.length; k++) { const s = C.step.createInstance(); st.appendChild(s); s.layoutSizingHorizontal = 'FILL'; setP(s, { Number: String(k + 1), Title: rows[k][0], Body: rows[k][1] }); }
  return st;
}

async function buildTroubleshooting() {
  report.mode = 'troubleshooting and spares';
  await figma.loadFontAsync({ family: 'JetBrains Mono', style: 'Medium' });
  const pg = figma.root.children.find(p => p.name === '02 Troubleshooting') || figma.root.children.find(p => p.name.indexOf('02 ') === 0);
  pg.name = '02 Troubleshooting';
  await figma.setCurrentPageAsync(pg);
  for (const n of pg.children.slice()) if (/^(Quick Start|Safety|Kit prep|Guide|Controller|Pinout|IDE|Mission|Teacher|Fix) ·/.test(n.name)) n.remove();
  const pages = []; let i = 0;
  const done = (f) => { spacer(f); fFooter(f, i); pages.push(f); i++; };

  // 1 · cover
  { const f = pageFrame('Fix · p01 Cover', FW, FH, 0, 0); gap(f, 0);
    const cv = C.cover.createInstance(); f.appendChild(cv); cv.layoutSizingHorizontal = 'FILL';
    setP(cv, { Title: 'Troubleshooting and spares', Subtitle: 'Find a fault and fix it, look after your robot, and order spare parts.', Kicker: 'For students, teachers and the workshop' });
    const sp = cv.findOne(n => n.name === 'Space'); if (sp) sp.visible = false;
    const body = AL('VERTICAL', 'Body'); pad(body, 14, 28, 18, 28); gap(body, 10); f.appendChild(body); body.layoutSizingHorizontal = 'FILL'; body.layoutSizingVertical = 'FILL';
    const box = figma.createFrame(); box.name = 'Robot'; box.fills = []; box.resize(364, 213); body.appendChild(box);
    await imageRect(box, 'robot_iso_fl.png', 364, 213, 0, 0, 'Robot (colour render)', 1800, 1054);
    await tCallout(body, 'Tip', 'Start on page 2', 'Most problems are a cable, the ON/OFF switch or a flat battery. Check those three first.');
    await para(body, 'For the RoboCore robot (V-wheel version), the RoboCore V2 controller (REV 2.0 and REV 2.1) and the RoboCore IDE 1.0.2.', 'small', 'inkSoft');
    spacer(body); footerInst(body, FDOC + ' · Nov 2026', 'RoboCore · Designed and built in Zambia'); pages.push(f); i++; }

  // 2 · method + lights
  { const f = await fPage('p02 Find the fault', i); await tTitle(f, 'Find the fault');
    await para(f, 'Work through these steps in order. Change one thing at a time, and test again after each change.', 'body');
    await stepsList(f, [
      ['Check the three first', 'Is the switch ON? Is the battery charged? Is the USB-C cable a data cable, pushed fully in?'],
      ['Read the lights', 'The status lights show what has power (below).'],
      ['Check the cables', 'Switch OFF first. Each plug in the right socket, the right way round (pages 5 to 7).'],
      ['Run the board test', 'It checks every part of the controller and prints PASS or FAIL (page 9).'],
      ['Swap one part', 'Try the part in another robot, or a spare in this one. If the fault moves with the part, the part is faulty.'],
      ['Ask for help', 'Send the kit number, what you tried, and a photo or short video (page 12).']]);
    await heading(f, 'The status lights');
    await table(f, ['Light', 'On means', 'Off means'], [
      ['CHG · red', 'The battery is charging', 'Not charging: no USB, no battery, or already full'],
      ['FULL · green', 'The battery is full', 'Not full yet, or no battery'],
      ['USB · blue', 'USB power is in', 'Cable out, or the computer port gives no power'],
      ['3V3 · green', 'The board is on', 'Switch OFF, or a flat battery and no USB'],
      ['MOT · red', 'Motor and servo power is on', 'Switch OFF, or no battery']], [60, 112, 0]);
    await para(f, 'With no battery plugged in, CHG and FULL may flicker. That is normal.', 'small', 'inkSoft');
    done(f); }

  // 3 · power
  { const f = await fPage('p03 Power and charging', i); await tTitle(f, 'Power and charging');
    await boardDots(f, [['xt30', 1, 'Battery plug (XT30)'], ['usb', 2, 'USB-C: programs and charges'], ['sw', 3, 'ON/OFF switch'], ['leds', 4, 'Status lights']], 150);
    await table(f, ['Problem', 'Try this'], [
      ['No lights at all', 'Slide the switch to ON. Push the battery plug fully in. Plug in USB-C to charge.'],
      ['Lights on with USB, off without it', 'The battery is flat or unplugged. Charge it until FULL is green.'],
      ['CHG never comes on', 'Try another cable or USB port, and check the battery plug. If FULL is green, it is already charged.'],
      ['Motors and servos don\'t move on USB alone', 'They need the battery and the switch ON. USB only powers the board.'],
      ['The board restarts when a motor starts or a servo moves', 'The battery is low: charge it. Move fewer servos at once.'],
      ['The battery runs flat quickly', 'Charge until FULL is green. If it still runs flat, the cells may be worn: ask your teacher.']], [118, 0]);
    await tCallout(f, 'Safety', 'Hot, smelly or swollen battery', 'Switch OFF, pull out the USB cable and move away. Tell your teacher. Don\'t touch it until it is cold, then recycle the cells.');
    await draftRow(f, 'full charge time: measure on the first kits');
    done(f); }

  // 4 · connect and upload
  { const f = await fPage('p04 Connecting and uploading', i); await tTitle(f, 'Connecting and uploading');
    await boardDots(f, [['reset', 1, 'RESET'], ['boot', 2, 'BOOT'], ['user', 3, 'USER: for your programs, not for uploading'], ['usb', 4, 'USB-C']], 150);
    await table(f, ['Problem', 'Try this'], [
      ['The IDE can\'t find the board', 'Use a USB-C cable that carries data: charge-only cables have no data wires. Try another USB port, then press Connect in Board Setup.'],
      ['"No port chosen."', 'The port list closed before you picked one. Press Connect and choose the RoboCore port.'],
      ['The board appears, then disappears', 'It may be restarting. Put it in upload mode (below), then connect.'],
      ['Upload won\'t start, or "Upload failed"', 'Put it in upload mode (below), then press Upload again.'],
      ['Uploaded, but nothing happens', 'Tap RESET to start the new program. Motors and servos also need the switch ON.'],
      ['Red lines or errors in the code', 'Open Problems in the IDE, or ask Cog. Fix the first error first.'],
      ['The Serial Monitor shows nothing or odd letters', 'Set it to the speed in Serial.begin(), usually 115200.'],
      ['The port is busy', 'Close the Arduino IDE or any other serial monitor, then connect again.']], [118, 0]);
    await tCallout(f, 'Tip', 'Upload mode: BOOT, RESET, BOOT', 'Hold BOOT, tap RESET, let go of BOOT. The board waits for a new program. It fixes most upload problems and does no harm.');
    done(f); }

  // 5 · motors and wheels
  { const f = await fPage('p05 Motors and wheels', i); await tTitle(f, 'Motors and wheels');
    await boardDots(f, [['motor1', 1, 'MOTOR 1: left motor'], ['motor2', 2, 'MOTOR 2: right motor']], 150, 'REV 2.0 boards (printed on the back) need the reversed motor cables from the kit. REV 2.1 boards take straight cables.');
    await table(f, ['Problem', 'Try this'], [
      ['A motor doesn\'t turn, turns one way only, or its count stays at 0', 'On a REV 2.0 board the cable must be the reversed one. Switch OFF and check the label on the cable.'],
      ['The robot turns the wrong way', 'The motor plugs are swapped: left motor in MOTOR 1, right motor in MOTOR 2.'],
      ['It doesn\'t drive straight', 'No two motors are the same. Use the encoder blocks to drive a distance, or slow the faster side a little.'],
      ['A drive wheel wobbles or rubs', 'Push it fully onto the motor shaft. Check the tyre sits evenly all round.'],
      ['A V-wheel is stiff or loose', 'Adjust its M5 screw until the wheel spins freely with no wobble. The nut must sit in its pocket.'],
      ['Clicking or grinding', 'Switch OFF. A cable or cable tie is touching a wheel: move it.'],
      ['It slips on the floor', 'Wipe the tyres. Dusty or shiny floors slip.']], [118, 0]);
    await pairRow(f, [['parts/part_wheel.png', 44, 62, 1113, 1664, 'Drive wheel: tyre on evenly, pushed fully onto the motor shaft.'], ['parts/part_vwheel.png', 44, 62, 1200, 1664, 'V-wheel: M5 screw through, nut in its pocket, spins freely.']]);
    await warnRow(f, 'Lift the robot so the wheels are off the table before you test the motors.');
    done(f); }

  // 6 · servos
  { const f = await fPage('p06 Servos lift gripper', i); await tTitle(f, 'Servos, lift and gripper');
    await boardDots(f, [['servo1', 1, 'SERVO 1: lift'], ['servo2', 2, 'SERVO 2: gripper'], ['servo3', 3, 'SERVO 3: free'], ['servo4', 4, 'SERVO 4: free']], 150, 'Servo plug: brown wire to GND, as printed beside each header.');
    await draftRow(f, 'servo ports wait on the firmware');
    await table(f, ['Problem', 'Try this'], [
      ['A servo doesn\'t move', 'Battery in and switch ON. Check the plug way round, and the port number in your program.'],
      ['A servo buzzes or strains', 'The angle goes past where the arm can reach. Use a smaller angle.'],
      ['The lift arm slips on its servo', 'Centre the servo, refit arm R level, and tighten the small horn screw.'],
      ['The gripper closes unevenly', 'The jaw gears are a tooth out. Take the jaws out and mesh them again as mirror images (build guide, Bag D).'],
      ['A joint is stiff', 'Its nyloc nut is too tight. Loosen it until the joint swings freely.'],
      ['A joint wobbles', 'Tighten its nyloc nut a little. A bearing that falls out goes to the workshop.'],
      ['The servo turns but the arm doesn\'t, or it slips with a click', 'Its gears are stripped. Fit a spare servo.']], [118, 0]);
    await tCallout(f, 'Note', 'Don\'t force the lift or gripper by hand', 'That strips the servo gears. Move them with a program.');
    done(f); }

  // 7 · sensors
  { const f = await fPage('p07 Sensors', i); await tTitle(f, 'Sensors');
    await boardDots(f, [['ultra', 1, 'ULTRASONIC: 3V3 · TRIG · ECHO · GND'], ['line', 2, 'LINE: 3V3 · GND · L · C · R'], ['qwiic', 3, 'Qwiic (I²C)'], ['imu', 4, 'Motion sensor (on the board)']], 150);
    await tCallout(f, 'Safety', 'Check the cable order before you switch ON', 'The sensor sockets have no key, so a plug can go in the wrong way. A sensor plugged in back to front can be ruined at once. Match 3V3 and GND on the sensor to the marks on the board.');
    await table(f, ['Problem', 'Try this'], [
      ['The ultrasonic sensor reads 0', 'Nothing is in range, or the cable is wrong. It must be the 3.3 V type (HC-SR04P).'],
      ['Distances jump about', 'Soft or slanted things reflect sound badly: test with a flat box. Take a few readings and use the middle one.'],
      ['The line sensor reads nothing', 'Check the cable order. Modules differ, so the cable must match the module.'],
      ['It can\'t see the line', 'Use matt black tape on a light floor. Clean the sensor. Shiny floors and strong sun confuse it.'],
      ['Motion sensor not found', 'Unplug other Qwiic boards: one may use the same address (0x6A).'],
      ['The tilt reading drifts', 'Hold the robot still for a moment after it starts.']], [118, 0]);
    await tCallout(f, 'Note', 'HC-SR04 or HC-SR04P?', 'The HC-SR04 (no P) looks almost the same but needs 5 V. On RoboCore\'s 3.3 V socket it usually reads 0. Use the HC-SR04P from the kit.');
    done(f); }

  // 8 · build problems + who fixes what
  { const f = await fPage('p08 Build problems', i); await tTitle(f, 'Build problems');
    await table(f, ['Problem', 'Try this'], [
      ['A part doesn\'t fit', 'Check the picture and the part name: L and R parts are mirror images. Never force a part.'],
      ['A screw won\'t go in', 'Check its length on the 1:1 ruler in the build guide. Start it straight, by hand.'],
      ['A screw turns but won\'t tighten', 'The thread in the plastic is worn. Ask the workshop for a new part.'],
      ['A metal insert spins or pulls out', 'Workshop job: they set it again with a soldering iron.'],
      ['A bearing falls out', 'Workshop job: they press it back in.'],
      ['A printed part cracks', 'Stop using it and order a spare (page 11). Don\'t glue the frame, arms or links: they carry a load.'],
      ['Screws are missing', 'Count the bag against the build guide. Spares come from your teacher or the workshop.']], [118, 0]);
    await heading(f, 'Who fixes what');
    await table(f, ['Who', 'Jobs'], [
      ['Students', 'Plugs and cables, screws, wheels and tyres, programs, the board test'],
      ['Teacher', 'Batteries and cells, worn parts, the kit records, ordering spares'],
      ['Workshop', 'Inserts, bearings, drilling, soldering, board repairs, printing new parts']], [70, 0]);
    await thumbRow(f, 'robot_lineart_iso_fr.png', 150, 130, 1400, 1214, 'The build guide (RC-AS-01) shows every part and screw. Use it to check how a part should sit.', 'Robot (line art)');
    done(f); }

  // 9 · board test (teachers and workshop)
  { const f = await fPage('p09 Board test', i); await tTitle(f, 'The board test');
    await para(f, 'For teachers and the workshop. The IDE\'s board test checks every part of a RoboCore V2 controller and prints PASS, FAIL or CHECK for each one.', 'body');
    await stepsList(f, [
      ['Open it', 'In the IDE: Examples → Basics → RoboCore V2 board test.'],
      ['Upload it', 'Then open the Serial Monitor at 115200.'],
      ['Part 1 runs by itself', 'Colour light, buzzer, buttons, motion sensor, ultrasonic, line sensor, battery and the motor driver.'],
      ['Part 2 moves things', 'Lift the robot so the wheels are off the table. Switch ON, then press USER: the motors spin and the servos move.'],
      ['Write it down', 'Note every FAIL with the kit number.']]);
    await thumbRow(f, 'troubleshooting/examples_boardtest.png', 170, 89, 880, 460, 'It is the first card in Examples. It runs only on a real RoboCore V2 board.', 'IDE Examples: board test');
    await tCallout(f, 'Note', 'After a FAIL', 'Check that part\'s cable and socket, then test again. If it fails twice, fit a spare and send the faulty part to the workshop.');
    await heading(f, 'Checking a motor cable (REV 2.0 boards)');
    await para(f, 'Switch OFF and pull out the USB cable. Plug in the motor. A meter on ohms must read the motor coil (a few ohms) between pins 1 and 2 at the board end. If it reads between pins 5 and 6, the cable is not reversed.', 'small');
    done(f); }

  // 10 · care
  { const f = await fPage('p10 Look after your robot', i); await tTitle(f, 'Look after your robot');
    await table(f, ['When', 'What to do'], [
      ['After every session', 'Switch OFF. Screws back in their bags. Count the kit. Charge if needed.'],
      ['Every month', 'Tighten loose screws gently. Check each joint swings freely. Look at the tyres and wheels for wear. Brush dust off the line sensor and ultrasonic.'],
      ['Every term', 'Teacher: check the cells (no dents, swelling or torn wraps). Check cables for cuts and loose pins. Run the board test on every kit.'],
      ['Holidays and storage', 'Battery unplugged (XT30), cells about half charged, in a dry room. Check the charge every few months.']], [86, 0]);
    await heading(f, 'Keep it clean and dry');
    await list(f, ['Wipe it with a dry cloth. Keep it away from water, sand and dust.', 'Keep it out of strong sun and hot cars: printed parts can bend.', 'Hold the controller by its edges. Keep metal bits away from its pins.'], 'body', 'check');
    await heading(f, 'Parts that wear out');
    await list(f, ['Tyres and V-wheels: they wear down and pick up dirt.', 'Servo gears: forcing the arms by hand strips them.', 'Cables and jumper wires: pins work loose after many plug-ins.', 'Cells: they hold less charge after many charges.'], 'body');
    await thumbRow(f, 'parts/part_cells.png', 84, 63, 1664, 1241, 'Keep each robot\'s three cells together. Never mix old and new cells, or two brands (safety leaflet RC-SF-01).', '18650 cells');
    await tCallout(f, 'Tip', 'Keep a spares box', 'One box per class with spare screws, cables, a servo and tyres saves a lot of waiting (page 12).');
    done(f); }

  // 11 · spare parts list
  { const f = await fPage('p11 Spare parts', i); await tTitle(f, 'Spare parts');
    await para(f, 'Use these names when you order. Counts are for one robot.', 'body', 'inkSoft');
    await partsGrid(f, [['part_frame', 'Frame', 1664, 1404], ['part_handle', 'Upper bridge', 1322, 1664], ['part_cradle', 'Battery cradle', 1664, 1252], ['part_deck', 'Rear deck', 1664, 1031],
      ['part_lift', 'Lift and gripper', 1664, 1509], ['part_wheel', 'Drive wheel', 1113, 1664], ['part_vwheel', 'V-wheel', 1200, 1664], ['part_cells', '18650 cells', 1664, 1241]]);
    await table(f, ['Printed part', 'No.', 'Bag'], [
      ['Frame', '1', 'A'], ['Upper bridge with carry handle', '1', 'A'], ['Battery cradle', '1', 'B'], ['Rear deck', '1', 'C'], ['Drive wheel', '2', 'C'], ['Tyre (soft TPU)', '2', 'C'],
      ['Lift arm L, lift arm R (bearings fitted)', '1 + 1', 'D'], ['Lift link L, lift link R (bearings fitted)', '1 + 1', 'D'], ['Gripper head', '1', 'D'], ['Jaw L, jaw R (bearings fitted)', '1 + 1', 'D']], [0, 34, 26]);
    await table(f, ['Bought part', 'No.', 'Bag'], [
      ['RoboCore V2 controller', '1', 'C'], ['Gearmotor with encoder', '2', 'A'], ['MG90S servo with its screws', '2', 'D'], ['V-wheel (POM, 24 mm)', '4', 'A'], ['Ultrasonic sensor HC-SR04P', '1', 'B'],
      ['Line sensor (3-channel)', '1', 'B'], ['18650 cell', '3', 'B'], ['Cell contacts (set) and XT30 lead', '1', 'B'], ['Motor cables, sensor wires, cable ties', '1 set', 'Box']], [0, 34, 26]);
    done(f); }

  // 12 · screws, spares box, ordering, help
  { const f = await fPage('p12 Screws and ordering', i); await tTitle(f, 'Screws and ordering');
    await table(f, ['Screw or nut', 'No.', 'Screw or nut', 'No.'], [
      ['M3 × 10 button', '17', 'M5 × 25 button', '4'], ['M3 × 14 button', '7', 'M5 nut', '4'], ['M3 nyloc nut', '7', 'M2 × 6 pan', '4'], ['M3 × 25 button', '4', '683ZZ bearing (fitted)', '10']], [0, 22, 0, 22]);
    await heading(f, 'A spares box for 10 kits');
    await list(f, ['2 servos, 1 gearmotor, 4 V-wheels, 2 tyres', 'Motor cables, sensor wires and a line sensor cable', 'A set of lift links and jaws', 'Screws: about 1 in 10 extra of each size, at least 4', '3 matched cells, kept by the teacher'], 'body', 'check');
    await draftRow(f, 'spares box contents: a proposal, adjust after the first term');
    await heading(f, 'Ordering spares');
    await list(f, ['Your school and the kit number', 'The part name from page 11, and how many', 'For a broken part, a photo; for a fault, what the board test said'], 'body', 'chat');
    await para(f, 'Faults in materials or workmanship within 6 months: we repair or replace the part (safety leaflet RC-SF-01).', 'small');
    await draftRow(f, 'prices, delivery times and warranty terms: Fred to decide');
    await heading(f, 'Need help?');
    await list(f, ['WhatsApp +260 975 608103', 'plastalbotbuilders@gmail.com', 'www.plastalbotbuilders.com/robocore'], 'body', 'chat');
    done(f); }

  report.steps.push('troubleshooting built');
  report.pages = pages.map(p => Object.assign({ name: p.name }, measure(p)));
  for (const p of pages) {
    const tag = p.name.replace(/^Fix · /, '').replace(/[^A-Za-z0-9]+/g, '_').slice(0, 26);
    await ask('file', { name: 'ts_' + tag + '.png', bytes: await p.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 2 } }) });
    await ask('file', { name: 'ts_' + tag + '.pdf', bytes: await p.exportAsync({ format: 'PDF' }) });
  }
  figma.viewport.scrollAndZoomIntoView(pages);
  report.steps.push('troubleshooting exported');
}

main()
  .then(() => { report.ok = true; })
  .catch(e => { report.ok = false; report.error = String((e && e.stack) || e); })
  .then(async () => {
    report.finished = new Date().toISOString();
    try { await ask('report', { report }); } catch (e) { /* server gone */ }
    figma.closePlugin(report.ok ? 'RoboCore Docs: built' : 'RoboCore Docs: failed (see report.json)');
  });
