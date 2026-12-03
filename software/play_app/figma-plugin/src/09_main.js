// ============================================================================
// Build: one page, "08 — RoboCore Play", added next to the IDE design pages.
// Rebuild replaces only this page; every other page in the file is left as it is.
// ============================================================================

const PAGE_NAME = '08 — RoboCore Play';
async function preparePage() {
  let p = figma.root.children.find(x => x.name === PAGE_NAME);
  if (!p) { p = figma.createPage(); p.name = PAGE_NAME; }
  await p.loadAsync();
  for (const c of p.children.slice()) c.remove();
  return p;
}
async function exportForReview(items) {
  let warm = false;
  for (const [name, node, scale] of items) {
    try {
      if (!warm) { await node.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: scale } }); warm = true; }
      const bytes = await node.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: scale } });
      figma.ui.postMessage({ type: 'png', name, bytes });
      await waitForUI('ack', 20000);
    } catch (e) { warn('export ' + name + ': ' + e.message); }
  }
}
async function sendReport() {
  if (!UI_OK) return;
  figma.ui.postMessage({ type: 'report', report: REPORT });
  await waitForUI('ack', 5000);
}

async function main() {
  const T = Date.now();
  const page = await preparePage();
  await figma.setCurrentPageAsync(page);
  await setupFonts();
  await setupVariables();
  await openBridge();
  await loadImage('robot-iso.png');
  REPORT.timings.setup = Date.now() - T;

  const comps = buildComponents(page);
  REPORT.timings.components = Date.now() - T;
  const SCREENS = {};
  const COLX = 470, ROWY = 964, TOP = 1150;
  COLUMNS.forEach(([title, keys], ci) => {
    head(page, title, 44, { x: ci * COLX, y: TOP - 90, name: 'Column · ' + title });
    keys.forEach((key, ri) => {
      try {
        const f = BUILDERS[key]();
        page.appendChild(f);
        f.x = ci * COLX; f.y = TOP + ri * ROWY;
        SCREENS[key] = f;
      } catch (e) { REPORT.errors.push(key + ': ' + e.message + ' | ' + (e.stack || '').split('\n').slice(0, 4).join(' | ')); }
    });
  });
  REPORT.timings.screens = Date.now() - T;
  const width = COLUMNS.length * COLX - 80;
  buildHeader(page, width);
  comps.x = width + 200; comps.y = TOP;
  await wirePrototype(page, SCREENS);
  REPORT.timings.prototype = Date.now() - T;
  page.backgrounds = [{ type: 'SOLID', color: hexToRgb('#0B1422') }];
  REPORT.counts.frames = Object.keys(SCREENS).length;

  if (UI_OK) {
    const items = Object.entries(SCREENS).map(([k, f]) => ['play_' + k + '.png', f, 1]);
    const hdr = page.children.find(n => n.name === 'RoboCore Play · read me');
    if (hdr) items.push(['play__header.png', hdr, Math.min(1, 2600 / hdr.width)]);
    items.push(['play__components.png', comps, Math.min(1, 2600 / Math.max(comps.width, comps.height))]);
    await exportForReview(items);
  }
  REPORT.timings.total = Date.now() - T;
  await sendReport();
  if (SCREENS.connect) figma.viewport.scrollAndZoomIntoView([SCREENS.connect, SCREENS.home || SCREENS.connect]);
}

main().then(() => {
  figma.closePlugin('RoboCore Play built' + (REPORT.errors.length ? ' — ' + REPORT.errors.length + ' error(s)' : '') + ' · ' + (REPORT.counts.frames || 0) + ' screens · ' + (REPORT.counts.reactions || 0) + ' links');
}).catch(async (e) => {
  REPORT.errors.push('FATAL: ' + (e && e.message ? e.message : String(e)) + ' | ' + ((e && e.stack) || '').split('\n').slice(0, 6).join(' | '));
  try { await sendReport(); } catch (x) { /* ignore */ }
  figma.closePlugin('RoboCore Play stopped: ' + (e && e.message ? e.message : String(e)));
});
