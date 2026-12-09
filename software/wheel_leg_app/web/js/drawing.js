// Pictures of the robot: a side view that tilts and changes height, and a map of where it has driven.
// The side view is a sketch from the main dimensions of the model, not the CAD outline.

let colours = null;

/** The page's colours, for drawing on a canvas. Read again when the phone switches light and dark. */
export function theme() {
  if (!colours) {
    const css = getComputedStyle(document.documentElement);
    const get = (name) => css.getPropertyValue(name).trim();
    colours = {
      ink: get('--ink'), muted: get('--muted'), line: get('--line'), info: get('--info'), bad: get('--bad'),
      good: get('--good'), yellow: get('--yellow'), deep: get('--yellow-deep'), stage: get('--stage'),
    };
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { colours = null; }, { once: true });
  }
  return colours;
}

/** Sizes a canvas for the screen's pixel density and clears it. Returns the context and the size in CSS pixels. */
export function fitCanvas(canvas, height) {
  const dpr = Math.min(window.devicePixelRatio || 1, 3);
  const w = canvas.clientWidth || 300;
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(height * dpr)) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(height * dpr);
    canvas.style.height = `${height}px`;
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, height);
  return { ctx, w, h: height };
}

const PLATE = '#F4F6F8', DARK = '#252E3A', TYRE = '#10151B';
const HIP = [9, 66], LINK = 45, LEG = [30, -74], SECOND = [6, 22], WHEEL = 40;
const STAND = 118;                    // how high a test stand holds the body, so the wheels clear the table at any height
// The body in its own frame, mm: x forward, z up. The tail skid is the low point at the back, where it rests.
const BODY = [[-46, 98], [46, 98], [52, 90], [52, 40], [44, 30], [-38, 30], [-46, 40]];
const SKID = [[-36, 40], [-54, 9]];
const BOARD = [[-30, 98], [36, 98], [36, 104], [-30, 104]];

/**
 * The robot from its left side, facing right.
 * pitch: deg, + = nose down. hip: deg, + = body up. turn: wheel angle in rad. travel: metres driven, moves the floor.
 * onStand: the body is held and the wheels hang free; otherwise the wheels are on the floor.
 */
export function drawSide(canvas, { pitch = 0, hip = 20, turn = 0, travel = 0, onStand = false }, height = 170) {
  const { ctx, w, h } = fitCanvas(canvas, height);
  const c = theme();
  const s = (h - 22) / 200;                       // px per mm
  const floorY = h - 12, cx = w / 2;
  const a = pitch * Math.PI / 180, hr = hip * Math.PI / 180;
  const knee = [HIP[0] - LINK * Math.cos(hr), HIP[1] - LINK * Math.sin(hr)];
  const axle = [knee[0] + LEG[0], knee[1] + LEG[1]];
  // On the floor the robot turns about its axle, 40 mm up. On the stand it turns about the point it rests on.
  const pivot = onStand ? [0, 30] : axle;
  const pivotAt = onStand ? [cx, floorY - STAND * s] : [cx, floorY - WHEEL * s];
  const at = ([x, z]) => {
    const dx = x - pivot[0], dz = z - pivot[1];
    return [pivotAt[0] + (dx * Math.cos(a) + dz * Math.sin(a)) * s, pivotAt[1] - (-dx * Math.sin(a) + dz * Math.cos(a)) * s];
  };
  const poly = (points, fill, stroke) => {
    ctx.beginPath();
    points.map(at).forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.closePath();
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.lineWidth = 1.5; ctx.lineJoin = 'round'; ctx.strokeStyle = stroke; ctx.stroke(); }
  };
  const bar = (p, q, width, colour) => {
    const [x1, y1] = at(p), [x2, y2] = at(q);
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.lineWidth = width * s; ctx.lineCap = 'round'; ctx.strokeStyle = colour; ctx.stroke();
  };
  const pin = (p, r = 3) => {
    const [x, y] = at(p);
    ctx.beginPath(); ctx.arc(x, y, r * s, 0, 7); ctx.fillStyle = c.yellow; ctx.fill();
  };

  // floor, with marks that move as it drives
  ctx.lineWidth = 1.5; ctx.strokeStyle = c.muted;
  ctx.beginPath(); ctx.moveTo(0, floorY); ctx.lineTo(w, floorY); ctx.stroke();
  ctx.lineWidth = 1; ctx.strokeStyle = c.line;
  const gap = 50 * s, shift = (((-travel * 1000 * s) % gap) + gap) % gap;
  ctx.beginPath();
  for (let x = shift - gap; x < w + gap; x += gap) { ctx.moveTo(x, floorY + 2); ctx.lineTo(x - 6, floorY + 10); }
  ctx.stroke();
  if (onStand) {
    const [px, py] = pivotAt;
    ctx.beginPath();
    ctx.moveTo(px - 22 * s, py); ctx.lineTo(px + 22 * s, py); ctx.lineTo(px + 78 * s, floorY); ctx.lineTo(px - 78 * s, floorY);
    ctx.closePath();
    ctx.fillStyle = c.line; ctx.fill();
  }

  ctx.lineWidth = 1.5; ctx.lineJoin = 'round';
  bar(SKID[0], SKID[1], 8, DARK);
  poly(BODY, PLATE, DARK);
  poly(BOARD, c.info, null);
  // the leg: two equal links keep the leg plate at one angle while it swings
  const kneeB = [knee[0] + SECOND[0], knee[1] + SECOND[1]], hipB = [HIP[0] + SECOND[0], HIP[1] + SECOND[1]];
  bar(hipB, kneeB, 7, DARK);
  bar(HIP, knee, 7, DARK);
  poly([kneeB, [knee[0] - 5, knee[1] - 4], [axle[0] - 7, axle[1]], [axle[0] + 7, axle[1]]], DARK, DARK);
  [HIP, hipB, knee, kneeB].forEach((p) => pin(p));

  // wheel: white rim, black tyre, spokes that turn
  const [wx, wy] = at(axle), R = WHEEL * s;
  ctx.beginPath(); ctx.arc(wx, wy, R, 0, 7); ctx.fillStyle = TYRE; ctx.fill();
  ctx.beginPath(); ctx.arc(wx, wy, R * 0.8, 0, 7); ctx.fillStyle = 'rgba(244, 246, 248, 0.9)'; ctx.fill();
  ctx.lineWidth = 3 * s; ctx.strokeStyle = DARK; ctx.lineCap = 'butt';
  for (let i = 0; i < 3; i++) {
    const t = turn + i * Math.PI / 3 - a;
    ctx.beginPath();
    ctx.moveTo(wx - Math.cos(t) * R * 0.72, wy - Math.sin(t) * R * 0.72);
    ctx.lineTo(wx + Math.cos(t) * R * 0.72, wy + Math.sin(t) * R * 0.72);
    ctx.stroke();
  }
  ctx.beginPath(); ctx.arc(wx, wy, 5 * s, 0, 7); ctx.fillStyle = c.yellow; ctx.fill();
}

/** Where the robot has driven, seen from above. It starts at the ring, facing up the screen. */
export function drawPath(canvas, { path = [], pose = { x: 0, y: 0, heading: 0 } }, height = 170) {
  const { ctx, w, h } = fitCanvas(canvas, height);
  const c = theme();
  let minX = Math.min(0, pose.x), maxX = Math.max(0, pose.x), minY = Math.min(0, pose.y), maxY = Math.max(0, pose.y);
  for (const [x, y] of path) {
    if (x < minX) minX = x; else if (x > maxX) maxX = x;
    if (y < minY) minY = y; else if (y > maxY) maxY = y;
  }
  const span = Math.max(1, (maxX - minX) * 1.25 + 0.3, (maxY - minY) * 1.25 * (h / w) + 0.3);   // metres up the screen
  const s = h / span, mx = (minX + maxX) / 2, my = (minY + maxY) / 2;
  const at = (x, y) => [w / 2 - (y - my) * s, h / 2 - (x - mx) * s];   // forward is up, left is left
  const grid = span > 4 ? 1 : 0.5;
  ctx.lineWidth = 1; ctx.strokeStyle = c.line;
  ctx.beginPath();
  for (let gx = Math.floor((mx - span / 2) / grid) * grid; gx <= mx + span / 2; gx += grid) {
    const y = at(gx, 0)[1]; ctx.moveTo(0, y); ctx.lineTo(w, y);
  }
  const wide = span * w / h;
  for (let gy = Math.floor((my - wide / 2) / grid) * grid; gy <= my + wide / 2; gy += grid) {
    const x = at(0, gy)[0]; ctx.moveTo(x, 0); ctx.lineTo(x, h);
  }
  ctx.stroke();
  const [sx, sy] = at(0, 0);
  ctx.beginPath(); ctx.arc(sx, sy, 5, 0, 7); ctx.strokeStyle = c.muted; ctx.lineWidth = 1.5; ctx.stroke();
  if (path.length > 1) {
    ctx.beginPath();
    path.forEach(([x, y], i) => { const [px, py] = at(x, y); if (i) ctx.lineTo(px, py); else ctx.moveTo(px, py); });
    ctx.lineTo(...at(pose.x, pose.y));
    ctx.lineWidth = 2.5; ctx.lineJoin = 'round'; ctx.strokeStyle = c.info; ctx.stroke();
  }
  const [rx, ry] = at(pose.x, pose.y), t = pose.heading;
  const tip = (forward, left) => [rx - (Math.sin(t) * forward + Math.cos(t) * left), ry - (Math.cos(t) * forward - Math.sin(t) * left)];
  ctx.beginPath();
  ctx.moveTo(...tip(11, 0)); ctx.lineTo(...tip(-7, 7)); ctx.lineTo(...tip(-3, 0)); ctx.lineTo(...tip(-7, -7));
  ctx.closePath(); ctx.fillStyle = c.yellow; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = c.ink; ctx.stroke();
  ctx.fillStyle = c.muted; ctx.font = '11px system-ui, sans-serif'; ctx.textAlign = 'right';
  ctx.fillText(w < 130 ? `${grid} m` : `squares ${grid} m`, w - 7, h - 7);
}
