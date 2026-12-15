// Line test: the three-sensor line tracker on J404 (L IO7, C IO10, R IO2), shown live and checked sensor by sensor.
//
// It uses only what the test sketch already sends and accepts (no protocol change):
//   in:  line_mv, the three readings in mV, 50 times a second (random-looking when no sensor is plugged in)
//   out: the RGB LED (green: the line is under the middle, amber: to one side) and, with Beeps on, a note a sensor
// Line modules differ. Some give a smooth voltage, some switch between two levels (a comparator with a trimmer, like
// the "Tracker Sensor" board); on some the line reads high, on others low. So nothing is assumed: the test first learns
// the floor (the three readings alike and steady), and a sensor sees the line when its reading leaves its floor level.
// The farthest a reading has gone from its floor is kept as its line level, and from then on it is judged half way.
// The logic runs in update(dt), so it can be stepped from the browser console: rcTwin.line.update(0.02).

const NAMES = ['L', 'C', 'R'];
const PINS = ['IO7', 'IO10', 'IO2'];
const CH = ['#6CB6FF', '#F2B01E', '#FF8FA3'];   // one colour a sensor, in every picture (the names are always there too)
const TONES = [1200, 1600, 2000];   // Beeps: a note a sensor, low to high from L to R
const VMAX = 3300;
const TRACE_S = 10;                 // the lanes show the last 10 s
const HOLD_FLOOR_S = 1.2;           // the floor is learned once the readings have been alike and steady this long
const HOLD_LINE_S = 0.7;            // a sensor's step passes once it alone has seen the line this long
const REFLOOR_S = 0.8;              // all three away from the floor, alike and steady this long: that is the floor now
const ALIKE_MV = 450;               // "alike": the three readings within this of each other
const STEADY_MV = 150;              // "steady": each reading moves less than this in half a second
const MARGIN_MV = 600;              // a reading this far from its floor level sees the line
const TIP_S = 10;                   // a step not passed after this long: say what to check
const CROWDED_S = 3;                // more than one sensor on the line this long: say so
const BIN_MV = 100;                 // for telling a smooth module from an on/off one: where the readings have been
const BINS = 40;
const SMOOTH_SHARE = 0.06;          // more than this share of its time between the two levels: a smooth (analog) module
const DONE = 4;                     // steps: 0 the floor, 1 to 3 the sensors L, C, R
const BEEPS_KEY = 'rc-line-beeps';

const SAY = [
  'Hold all three sensors over a plain, light floor (white paper), about 1 cm above it, and keep still.',
  'Now slide a black line under the sensor marked L only. Black tape or a thick marker line works well.',
  'Now move the line under C, the middle sensor.',
  'Now move it under R.',
];
const TIP_FLOOR = 'The three readings are not alike and steady yet. Check the wiring (below) and that the module’s ' +
  'power light is on, then hold all three sensors over the same plain paper, about 1 cm away. If one of its red ' +
  'lights differs from the other two over plain paper, turn the blue trimmer slowly until all three match.';
const TIP_CROWDED = 'More than one sensor sees it. Use a narrower line. If you have just moved from a dark surface ' +
  'to white paper, hold all three over the plain paper for a second, so that the floor is learned again.';

const CREAM = '#F7F1E3';
const YELLOW = '#F2B01E';
const PAPER = '#EFE7D4';
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const rgbOf = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
const alpha = (hex, a) => `rgba(${rgbOf(hex).join(', ')}, ${a})`;
const mix = (from, to, k) => {
  const a = rgbOf(from), b = rgbOf(to);
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(', ')})`;
};
const mean = (a) => a.reduce((sum, v) => sum + v, 0) / a.length;
const signed = (v) => (Math.abs(v) < 0.005 ? '0.00' : `${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(2)}`);

function stored(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}
function store(key, value) {
  try { localStorage.setItem(key, value); } catch { /* private window: the choice lasts this visit only */ }
}

// The wiring, as a picture: the names match, the places do not (the module's ground is at the far end).
const WIRING = (() => {
  const board = ['3V3', 'GND', 'L', 'C', 'R'];
  const module = ['VCC', 'L', 'C', 'R', 'GND'];
  const to = [0, 2, 3, 4, 1];                                  // module pin i goes to board pin to[i]
  const ink = ['#E5484D', CH[0], CH[1], CH[2], '#AEB5C0'];
  const x = (i) => 36 + i * 57;
  const pin = (label, i, y) => `<rect x="${x(i) - 23}" y="${y}" width="46" height="22" rx="4"/>` +
    `<text x="${x(i)}" y="${y + 15}" text-anchor="middle">${label}</text>`;
  return `<svg viewBox="0 0 300 132" role="img" aria-label="Wiring: module VCC to the board’s 3V3, L to L, C to C, R to R, GND to GND">
    <text class="cap" x="13" y="11">J404 on the board</text>
    <g class="pins">${board.map((l, i) => pin(l, i, 17)).join('')}</g>
    <g class="wires">${to.map((t, i) => `<path d="M${x(i)} 93 C${x(i)} 70 ${x(t)} 62 ${x(t)} 39" stroke="${ink[i]}"/>`).join('')}</g>
    <g class="pins">${module.map((l, i) => pin(l, i, 93)).join('')}</g>
    <text class="cap" x="13" y="128">The line module (Tracker Sensor)</text>
  </svg>`;
})();

export class LineTest {
  /**
   * el: the box the test fills. led(rgb) and beep(hz, ms) drive the board; slide(pos) moves the demo board's black line
   * (pos in sensor spacings: -1 under L, 0 under C, 1 under R; null takes it away); onExit() is called by
   * "Back to board test".
   */
  constructor(el, { led = () => {}, beep = () => {}, slide = null, onExit = () => {} } = {}) {
    this.el = el;
    this.io = { led, beep, slide, onExit };
    this.active = false;
    this.demo = false;
    this.tape = null;                  // the demo's black line: where it is, in sensor spacings
    this.beeps = stored(BEEPS_KEY) === 'on';
    this._reset();
    this._build();
    new ResizeObserver(() => this._resize()).observe(el);
  }

  _reset() {
    this.time = 0;
    this.mv = [0, 0, 0];               // the latest readings
    this.got = false;                  // a reading has come since opening
    this.recent = [];                  // { t, mv }: the readings of the last half second, as they came
    this.samples = [];                 // { t, mv, on }: the lanes
    this.lastPos = 0;                  // where the line last was, for "lost"
    this.lastLed = null;
    this.flashUntil = 0;
    this.lastBeep = -1;
    this.wasOn = [false, false, false];
    this._restartCheck();
  }

  _restartCheck() {
    this.floor = null;                 // each sensor's reading over the floor, mV
    this.mark = [null, null, null];    // each sensor's reading on the line: the farthest it has gone from its floor
    this.on = [false, false, false];   // sees the line
    this.w = [0, 0, 0];                // how much of the line each sees, 0 to 1
    this.pos = null;                   // the line's place, -1 (under L) to 1 (under R); null = none seen
    this.state = 'learn';              // learn | none | centre | side | all
    this.alike = 0;                    // seconds the three readings have been alike and steady
    this.step = 0;
    this.held = 0;
    this.stepFor = 0;                  // seconds in this step
    this.crowded = 0;                  // seconds with more than one sensor on the line
    this.seenOff = [true, true, true]; // in this step, each sensor has been off the line (so "on" is a change)
    this.wrong = null;                 // the other sensor that answered in this step
    this.wrongFor = 0;
    this.wrongUntil = 0;               // the hint stays this long after that sensor lets go
    this.note = '';
    this.noteUntil = 0;
    this.result = null;
    this.hist = NAMES.map(() => new Uint32Array(BINS));
    this.stepShown = -1;
    this.tipShown = '';
  }

  // ---------------------------------------------------------------------------------------------- open, close
  open({ demo = false } = {}) {
    this.demo = demo;
    this.active = true;
    this.el.hidden = false;
    this._reset();
    this.dragHint.hidden = !demo;
    this.wiring.open = false;
    this.tape = null;
    this._resize();                    // sizes the pictures, which also says where the demo's line can wait
    if (demo && this.io.slide) {       // white paper under the demo module, its black line waiting beside sensor R
      this.tape = this._park();
      this.io.slide(this.tape);
    }
    this._hud(true);
    let last = performance.now();
    const loop = (now) => {
      if (!this.active) return;
      this.update(Math.min(0.05, (now - last) / 1000));
      last = now;
      this.render();
      this.raf = requestAnimationFrame(loop);
    };
    this.raf = requestAnimationFrame(loop);
  }

  close() {
    if (!this.active) return;
    this.active = false;
    cancelAnimationFrame(this.raf);
    this.el.hidden = true;
    this.io.led([0, 0, 0]);
    if (this.demo) this.io.slide?.(null);
    this.tape = null;
  }

  /** Stop outputs: no more beeps (the LED keeps showing where the line is). */
  mute() {
    if (!this.beeps) return;
    this.beeps = false;
    store(BEEPS_KEY, 'off');
    this._hud(true);
  }

  /** A state from the board: line_mv, the three readings L, C, R in mV. */
  input(mv) {
    if (!Array.isArray(mv) || mv.length < 3) return;
    this.mv = mv.slice(0, 3).map((v) => clamp(+v || 0, 0, 5000));
    this.got = true;
    this.recent.push({ t: this.time, mv: this.mv });
    if (this.floor) this.mv.forEach((v, i) => { this.hist[i][Math.min(BINS - 1, Math.floor(v / BIN_MV))]++; });
  }

  // ---------------------------------------------------------------------------------------------- logic
  update(dt) {
    if (!this.active) return;
    this.time += dt;
    while (this.recent.length && this.recent[0].t < this.time - 0.5) this.recent.shift();
    this._judge(dt);
    this.samples.push({ t: this.time, mv: this.mv, on: [...this.on] });
    while (this.samples.length && this.samples[0].t < this.time - TRACE_S) this.samples.shift();
    this._check(dt);
    this._outputs();
    this._hud();
  }

  /** Each sensor's reading, averaged over the last half second. */
  _means() {
    return [0, 1, 2].map((i) => mean(this.recent.map((r) => r.mv[i])));
  }

  /** The floor, which sensors see the line, and where the line is. */
  _judge(dt) {
    const mv = this.mv;
    const spread = (i) => {
      let lo = Infinity, hi = -Infinity;
      for (const r of this.recent) { lo = Math.min(lo, r.mv[i]); hi = Math.max(hi, r.mv[i]); }
      return hi - lo;
    };
    const steady = this.recent.length >= 8 && [0, 1, 2].every((i) => spread(i) < STEADY_MV);
    const alike = Math.max(...mv) - Math.min(...mv) < ALIKE_MV;
    this.alike = this.got && steady && alike ? this.alike + dt : 0;
    if (!this.floor) return;

    // All three away from the floor, alike and steady: the sensor went from one plain surface to another (off the
    // dark table onto the paper), so that is the floor now. Once the check has passed, it is a crossing line instead.
    const allAway = mv.every((v, i) => Math.abs(v - this.floor[i]) >= MARGIN_MV);
    if (this.step < DONE && allAway && this.alike >= REFLOOR_S) {
      this.floor = this._means();
      this.mark = [null, null, null];
      this.on = [false, false, false];
      this.hist.forEach((h) => h.fill(0));
      Object.assign(this, { step: 1, stepShown: -1, held: 0, stepFor: 0, crowded: 0, wrong: null, wrongFor: 0, seenOff: [true, true, true] });
      this.note = 'All three readings changed together, so that is taken as the floor now.';
      this.noteUntil = this.time + 6;
    }

    for (let i = 0; i < 3; i++) {
      const d = mv[i] - this.floor[i];
      const known = this.mark[i] != null;
      const swing = known ? Math.abs(this.mark[i] - this.floor[i]) : 0;
      const sameWay = !known || Math.sign(d) === Math.sign(this.mark[i] - this.floor[i]);
      const need = known ? swing / 2 : MARGIN_MV;          // half way, once both levels are known
      this.on[i] = sameWay && Math.abs(d) >= (this.on[i] ? need * 0.8 : need);   // a little slack, so it can't flicker
      if (this.on[i] && (!known || Math.abs(d) > swing)) this.mark[i] = mv[i];
    }
    // The floor drifts with the room's light: follow it slowly while no sensor sees the line.
    if (steady && alike && !this.on.some(Boolean)) {
      const k = Math.min(1, dt * 0.5);
      this.floor = this.floor.map((f, i) => f + (mv[i] - f) * k);
    }

    // The line's place, worked out as the RoboCore library's line.read() does: a weighted average of -1, 0 and 1.
    this.w = [0, 1, 2].map((i) => (this.mark[i] == null ? 0
      : clamp((mv[i] - this.floor[i]) / (this.mark[i] - this.floor[i]), 0, 1)));
    const sum = this.w[0] + this.w[1] + this.w[2];
    this.pos = sum < 0.25 || this.w.every((v) => v < 0.2) ? null : clamp((this.w[2] - this.w[0]) / sum, -1, 1);
    if (this.pos != null) this.lastPos = this.pos;
    this.state = this.on.every(Boolean) ? 'all' : this.pos == null ? 'none' : Math.abs(this.pos) <= 0.25 ? 'centre' : 'side';
  }

  _check(dt) {
    if (this.step >= DONE) return;
    this.stepFor += dt;
    if (this.step === 0) {
      this.held = Math.min(HOLD_FLOOR_S, this.alike);
      if (this.alike < HOLD_FLOOR_S) return;
      this.floor = this._means();
      this._next();
      return;
    }
    const k = this.step - 1;
    this.on.forEach((on, i) => { if (!on) this.seenOff[i] = true; });
    const count = this.on.filter(Boolean).length;
    this.crowded = count > 1 ? this.crowded + dt : 0;
    // Only this step's sensor, and it was off the line earlier in the step: a sensor stuck "on" can't pass.
    const alone = (i) => count === 1 && this.on[i] && this.seenOff[i];
    this.held = alone(k) ? this.held + dt : Math.max(0, this.held - 2 * dt);
    const other = [0, 1, 2].find((i) => i !== k && alone(i));
    this.wrongFor = other == null ? 0 : this.wrongFor + dt;
    if (this.wrongFor >= HOLD_LINE_S) { this.wrong = other; this.wrongUntil = this.time + 4; }
    else if (this.time > this.wrongUntil) this.wrong = null;   // the line only passed under it on its way
    if (this.held >= HOLD_LINE_S) this._next();
  }

  _next() {
    this.step++;
    Object.assign(this, { held: 0, stepFor: 0, crowded: 0, wrong: null, wrongFor: 0, seenOff: this.on.map((on) => !on) });
    this.flashUntil = this.time + 0.35;
    this.io.led([0, 255, 0]);
    this.lastLed = null;
    if (this.step < DONE) {
      this.io.beep(1800, 70);
      return;
    }
    this.result = this._verdict();
    this.io.beep(1500, 90);
    setTimeout(() => { if (this.active) this.io.beep(2200, 140); }, 140);
  }

  /** What the check found: the two levels, which way the reading goes on the line, and the kind of module. */
  _verdict() {
    const up = [0, 1, 2].map((i) => this.mark[i] > this.floor[i]);
    // A smooth module spends time between its two levels as the line slides in and out; an on/off one jumps.
    let between = 0, away = 0;
    for (let i = 0; i < 3; i++) {
      const lo = Math.min(this.floor[i], this.mark[i]), span = Math.abs(this.mark[i] - this.floor[i]);
      this.hist[i].forEach((n, bin) => {
        const k = ((bin + 0.5) * BIN_MV - lo) / span;      // 0 at the lower level, 1 at the higher
        const fromFloor = up[i] ? k : 1 - k;
        if (fromFloor > 0.3) away += n;
        if (fromFloor > 0.3 && fromFloor < 0.7) between += n;
      });
    }
    return {
      floor: Math.round(mean(this.floor) / 10) * 10,
      line: Math.round(mean(this.mark) / 10) * 10,
      way: up.every(Boolean) ? 'up' : up.some(Boolean) ? 'mixed' : 'down',
      kind: away > 0 && between / away > SMOOTH_SHARE ? 'smooth' : 'onoff',
    };
  }

  _outputs() {
    const rgb = this.state === 'centre' ? [0, 140, 0] : this.state === 'side' || this.state === 'all' ? [255, 110, 0] : [0, 0, 0];
    if (this.time >= this.flashUntil && this.state !== this.lastLed) {
      this.io.led(rgb);
      this.lastLed = this.state;
    }
    if (this.beeps) {
      this.on.forEach((on, i) => {       // a note as each sensor finds the line
        if (!on || this.wasOn[i] || this.time - this.lastBeep < 0.08) return;
        this.io.beep(TONES[i], 45);
        this.lastBeep = this.time;
      });
    }
    this.wasOn = [...this.on];
  }

  _where() {
    if (this.state === 'learn') return 'Learning the floor';
    if (this.state === 'all') return 'All three see it';
    if (this.pos == null) return 'No line';
    const p = this.pos;
    return p <= -0.75 ? 'Line under L' : p < -0.25 ? 'Between L and C' : p <= 0.25 ? 'Line under C'
      : p < 0.75 ? 'Between C and R' : 'Line under R';
  }

  _tip() {
    if (this.step >= DONE) return '';
    if (this.step === 0) return this.stepFor >= TIP_S ? TIP_FLOOR : '';
    const want = NAMES[this.step - 1];
    if (this.wrong != null) {
      const got = NAMES[this.wrong];
      return `The ${got} reading changed, not ${want}. If the line really is under the sensor marked ${want}, the ` +
        `${want} and ${got} wires are swapped at J404: see the wiring below.`;
    }
    if (this.crowded >= CROWDED_S) return TIP_CROWDED;
    if (this.stepFor < TIP_S) return '';
    return `The ${want} reading has not changed. Slide a black line about as wide as a finger under the sensor marked ` +
      `${want}, about 1 cm away. If the module’s own red light for ${want} does not change either, turn the blue ` +
      `trimmer slowly. If the light changes but the reading here does not, check the ${want} wire (below).`;
  }

  // ---------------------------------------------------------------------------------------------- the page
  _build() {
    this.el.classList.add('sonar', 'linetest');
    this.el.innerHTML = `
      <div class="sonar-stats">
        ${NAMES.map((n, i) => `<div class="game-stat line-stat" style="--ch: ${CH[i]}" data-k="s${i}">
          <small>${n} · ${PINS[i]}, mV</small><b data-k="v${i}">—</b></div>`).join('')}
        <div class="game-stat"><small>Line position, −1 (L) to +1 (R)</small><b data-k="pos">—</b></div>
        <span class="sonar-zone" data-k="zone">Learning the floor</span>
      </div>
      <div class="sonar-view">
        <canvas class="sonar-beam" aria-hidden="true"></canvas>
        <p class="sonar-drag" hidden>Demo: drag the black line under the sensors.</p>
      </div>
      <div class="sonar-side">
        <div class="sonar-trace">
          <h3>Last 10 seconds</h3>
          <canvas aria-hidden="true"></canvas>
        </div>
        <div class="sonar-check">
          <h3>Check the sensor</h3>
          <ol data-k="steps"></ol>
          <p class="sonar-say" data-k="say" aria-live="polite"></p>
          <ul class="line-facts" data-k="facts" hidden></ul>
          <div class="sonar-progress" aria-hidden="true"><i data-k="progress"></i></div>
          <p class="line-note" data-k="note" hidden></p>
          <p class="sonar-tip" data-k="tip" hidden></p>
          <details class="line-wiring">
            <summary>How to plug it in</summary>
            ${WIRING}
            <p>Match the names, not the places. On the Tracker Sensor module the pins run VCC, L, C, R, GND; on the
              board they run 3V3, GND, L, C, R, so the ground wire crosses over. Power the module from 3V3. Another
              module may differ: go by the names printed on it.</p>
          </details>
        </div>
      </div>
      <div class="game-foot sonar-foot">
        <span>Line tracker on J404 · L IO7 · C IO10 · R IO2 · 50 readings a second</span>
        <button type="button" data-act="beeps" aria-pressed="false">Beeps off</button>
        <button type="button" data-act="again">Check again</button>
        <button type="button" data-act="exit">Back to board test</button>
      </div>`;
    const k = (name) => this.el.querySelector(`[data-k=${name}]`);
    this.ui = {
      stat: [k('s0'), k('s1'), k('s2')], v: [k('v0'), k('v1'), k('v2')], pos: k('pos'), zone: k('zone'),
      steps: k('steps'), say: k('say'), facts: k('facts'), progress: k('progress'), note: k('note'), tip: k('tip'),
      beeps: this.el.querySelector('[data-act=beeps]'),
    };
    this.view = this.el.querySelector('.sonar-beam');
    this.trace = this.el.querySelector('.sonar-trace canvas');
    this.dragHint = this.el.querySelector('.sonar-drag');
    this.wiring = this.el.querySelector('.line-wiring');
    this.el.querySelector('[data-act=exit]').onclick = () => this.io.onExit();
    this.el.querySelector('[data-act=again]').onclick = () => { this._restartCheck(); this._hud(true); };
    this.ui.beeps.onclick = () => {
      this.beeps = !this.beeps;
      store(BEEPS_KEY, this.beeps ? 'on' : 'off');
      this._hud(true);
    };
    // Demo: drag on the picture to slide the demo's black line under the sensors.
    const drag = (e) => {
      if (!this.demo || !this.io.slide || !this.geo) return;
      const box = this.view.getBoundingClientRect();
      const { cx, P, w } = this.geo;
      const reach = (w / 2 - 6) / P;
      this.tape = clamp((e.clientX - box.left - cx) / P, -reach, reach);
      this.io.slide(this.tape);
    };
    let dragging = false;
    this.view.addEventListener('pointerdown', (e) => {
      if (!this.demo) return;
      dragging = true;
      try { this.view.setPointerCapture(e.pointerId); } catch { /* a pointer the browser no longer knows */ }
      drag(e);
    });
    this.view.addEventListener('pointermove', (e) => { if (dragging) drag(e); });
    for (const end of ['pointerup', 'pointercancel', 'lostpointercapture']) this.view.addEventListener(end, () => { dragging = false; });
  }

  /** Where the demo's line waits at the start: beside sensor R, seen by none, and still in the picture. */
  _park() {
    const reach = this.geo ? (this.geo.w / 2 - 6) / this.geo.P : 2.2;
    return clamp(reach - 0.3, 1.7, 2.2);
  }

  _hud(all = false) {
    const u = this.ui;
    const set = (el, text) => { if (el.textContent !== text) el.textContent = text; };
    NAMES.forEach((n, i) => {
      set(u.v[i], this.got ? String(Math.round(this.mv[i])) : '—');
      u.stat[i].dataset.on = String(this.on[i]);
    });
    set(u.pos, this.state === 'learn' ? '—' : this.pos == null ? 'none' : signed(this.pos));
    set(u.zone, this._where());
    u.zone.dataset.zone = this.state === 'centre' ? 'centre' : this.state === 'side' || this.state === 'all' ? 'side' : 'none';

    const done = this.step >= DONE;
    u.progress.style.width = done ? '100%'
      : `${Math.round((100 * this.held) / (this.step === 0 ? HOLD_FLOOR_S : HOLD_LINE_S))}%`;
    set(u.say, done ? 'The line sensor works: L, C and R each saw the line.' : SAY[this.step]);
    const note = this.time < this.noteUntil ? this.note : '';
    set(u.note, note);
    u.note.hidden = !note;
    const tip = this._tip();
    set(u.tip, tip);
    u.tip.hidden = !tip;
    if (tip && !this.tipShown && (this.step === 0 || this.wrong != null)) this.wiring.open = true;   // the wiring is the likely cause
    this.tipShown = tip;

    if (all || this.stepShown !== this.step) {
      this.stepShown = this.step;
      const mvText = (v) => `${Math.round(v / 10) * 10} mV`;
      u.steps.replaceChildren(...[0, 1, 2, 3].map((s) => {
        const li = document.createElement('li');
        li.className = s < this.step ? 'done' : s === this.step ? 'now' : '';
        if (s === 0) li.textContent = s < this.step ? `Floor learned: about ${mvText(mean(this.floor))}` : 'Learn the floor';
        else li.textContent = s < this.step ? `${NAMES[s - 1]} saw the line: ${mvText(this.mark[s - 1])}` : `${NAMES[s - 1]} sees the line`;
        return li;
      }));
      this.el.querySelector('.sonar-check').classList.toggle('passed', done);
      u.facts.hidden = !done;
      if (done) this._facts();
    }
    if (all) {
      u.beeps.textContent = this.beeps ? 'Beeps on' : 'Beeps off';
      u.beeps.setAttribute('aria-pressed', String(this.beeps));
    }
  }

  /** The verdict, as short lines under the green one. */
  _facts() {
    const r = this.result;
    const li = (...parts) => {
      const el = document.createElement('li');
      el.append(...parts);
      return el;
    };
    const code = document.createElement('code');
    code.textContent = 'line.setDarkIsHigh(false);';
    this.ui.facts.replaceChildren(
      li(`Floor about ${r.floor} mV, line about ${r.line} mV.`),
      r.way === 'up' ? li('The reading goes up on the line, as the RoboCore library expects.')
        : r.way === 'down' ? li('The reading goes down on the line. In a sketch, add ', code, ' so that the library reads it the right way round.')
          : li('The three sensors do not all change the same way: check the module.'),
      r.kind === 'onoff' ? li('The readings jump straight between two levels: an on/off module (a comparator with a trimmer), so the line position comes in steps.')
        : li('The readings change smoothly between the two levels: an analog module.'),
    );
  }

  _resize() {
    if (this.active) this.render();
  }

  /**
   * A picture's canvas, as large as it is shown. Checked at every drawing, since a picture changes size without the
   * box doing so: the lanes shrink when a tip or the wiring opens under them.
   */
  _fit(c) {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.round(Math.max(1, c.clientWidth) * dpr), h = Math.round(Math.max(1, c.clientHeight) * dpr);
    if (c.width !== w || c.height !== h) {
      c.width = w;
      c.height = h;
    }
    c.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  render() {
    this._fit(this.view);
    this._fit(this.trace);
    this._drawView();
    this._drawTrace();
  }

  /**
   * The module seen from above: an eye a sensor, filled with what it sees (paper or the line), and under the module the
   * line's place on a scale. On the demo board the paper and its black line are drawn too, since the demo knows them.
   */
  _drawView() {
    const c = this.view;
    const g = c.getContext('2d');
    const w = c.clientWidth, h = c.clientHeight;
    g.clearRect(0, 0, w, h);
    const P = clamp(Math.min((w - 24) / 4.2, (h - (this.tape != null ? 186 : 136)) / 0.56), 40, 150);   // from one sensor to the next
    const R = P * 0.28;
    // From the top down: the label, the module (eyes, names, readings), the scale. On the demo board the paper runs on
    // above the module, so its black line reads as a line on a floor; the hint at the bottom keeps its own room.
    const group = 2 * R + 134;
    const hint = this.tape != null ? 36 : 0;
    const ahead = this.tape != null ? clamp(h - group - hint - 16, 0, 1.6 * (2 * R + 56)) : 0;
    const y0 = Math.max(2, (h - hint - group - ahead) / 2);
    const eyeY = y0 + ahead + 32 + R;
    const cx = w / 2;
    const top = eyeY - R - 12, bottom = eyeY + R + 44, half = 1.7 * P;
    const X = (k) => cx + k * P;
    this.geo = { cx, P, w };
    const pill = (text, x, y) => {       // a label that reads on the navy and on the paper
      g.font = '600 12px Barlow, system-ui, sans-serif';
      const tw = g.measureText(text).width;
      const tx = clamp(x, tw / 2 + 12, w - tw / 2 - 12);
      g.fillStyle = 'rgba(27, 42, 65, 0.92)';
      g.beginPath();
      g.roundRect(tx - tw / 2 - 8, y - 10, tw + 16, 20, 5);
      g.fill();
      g.fillStyle = CREAM;
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText(text, tx, y + 1);
    };

    // The demo's paper and its black line.
    if (this.tape != null) {
      const x0 = Math.max(4, cx - 2.75 * P), x1 = Math.min(w - 4, cx + 2.75 * P);
      const y1 = Math.min(h - 2, bottom + 18);
      g.save();
      g.beginPath();
      g.roundRect(x0, y0, x1 - x0, y1 - y0, 6);
      g.fillStyle = PAPER;
      g.fill();
      g.clip();
      g.fillStyle = '#10161F';
      g.fillRect(X(this.tape) - 0.2 * P, y0, 0.4 * P, y1 - y0);
      g.restore();
    }

    // The module: a board with the corners of its top edge cut off, and its five pins.
    const cut = Math.min(18, P * 0.3);
    g.beginPath();
    g.moveTo(cx - half + cut, top);
    g.lineTo(cx + half - cut, top);
    g.lineTo(cx + half, top + cut);
    g.lineTo(cx + half, bottom);
    g.lineTo(cx - half, bottom);
    g.lineTo(cx - half, top + cut);
    g.closePath();
    g.fillStyle = this.tape != null ? 'rgba(12, 18, 27, 0.66)' : '#0F1722';
    g.fill();
    g.lineWidth = 1.5;
    g.strokeStyle = '#4A6285';
    g.stroke();
    g.fillStyle = '#AEB5C0';
    for (let j = -2; j <= 2; j++) g.fillRect(cx + j * 9 - 1.5, bottom, 3, 8);

    NAMES.forEach((name, i) => {
      const x = X(i - 1);
      const sees = !this.floor ? null : this.mark[i] == null ? +this.on[i] : this.w[i];
      g.beginPath();
      g.arc(x, eyeY, R, 0, Math.PI * 2);
      g.fillStyle = sees == null ? '#3A4A63' : mix(PAPER, '#0B0F15', sees);
      g.fill();
      g.lineWidth = this.on[i] ? 5 : 2.5;
      g.strokeStyle = CH[i];
      if (this.on[i]) { g.shadowColor = CH[i]; g.shadowBlur = 16; }
      g.stroke();
      g.shadowBlur = 0;
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      if (sees != null && R >= 17) {   // said in words too, not by colour alone
        g.font = '700 11px Barlow, system-ui, sans-serif';
        g.fillStyle = sees > 0.5 ? CREAM : '#1B2A41';
        g.fillText(this.on[i] ? 'LINE' : 'floor', x, eyeY + 1);
      }
      g.font = '700 16px "Barlow Condensed", Barlow, system-ui, sans-serif';
      g.fillStyle = CH[i];
      g.fillText(name, x, eyeY + R + 15);
      g.font = '600 12px Barlow, system-ui, sans-serif';
      g.fillStyle = 'rgba(247, 241, 227, 0.88)';
      g.fillText(this.got ? `${Math.round(this.mv[i])} mV` : '—', x, eyeY + R + 32);
    });

    // What the check step asks for.
    if (this.step === 0) {
      pill('all three over a light floor', cx, top - 10);
    } else if (this.step < DONE) {
      const x = X(this.step - 2);
      const beat = 0.5 + 0.5 * Math.sin(this.time * 5);
      g.setLineDash([5, 4]);
      g.lineWidth = 2;
      g.strokeStyle = `rgba(247, 241, 227, ${0.55 + 0.4 * beat})`;
      g.beginPath();
      g.arc(x, eyeY, R + 7 + 2 * beat, 0, Math.PI * 2);
      g.stroke();
      g.setLineDash([]);
      pill(`slide the line under ${NAMES[this.step - 1]}`, x, top - 10);
    }

    // The line's place, -1 (under L) to +1 (under R).
    const sy = bottom + 34;
    g.lineWidth = 2;
    g.strokeStyle = 'rgba(247, 241, 227, 0.35)';
    g.beginPath();
    g.moveTo(X(-1), sy);
    g.lineTo(X(1), sy);
    for (const k of [-1, 0, 1]) { g.moveTo(X(k), sy - 5); g.lineTo(X(k), sy + 5); }
    g.stroke();
    g.font = '600 11px Barlow, system-ui, sans-serif';
    g.fillStyle = 'rgba(247, 241, 227, 0.6)';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    for (const k of [-1, 0, 1]) g.fillText(k < 0 ? '−1' : k > 0 ? '+1' : '0', X(k), sy + 17);
    const diamond = (x) => {
      g.beginPath();
      g.moveTo(x, sy - 8);
      g.lineTo(x + 7, sy);
      g.lineTo(x, sy + 8);
      g.lineTo(x - 7, sy);
      g.closePath();
    };
    if (this.pos != null) {
      diamond(X(this.pos));
      g.fillStyle = YELLOW;
      g.fill();
    } else if (this.floor && Math.abs(this.lastPos) > 0.05) {   // lost: the side it was last seen on, as line.read() says
      diamond(X(Math.sign(this.lastPos)));
      g.lineWidth = 1.5;
      g.strokeStyle = YELLOW;
      g.stroke();
    }
  }

  /** A lane a sensor over the last 10 s, 0 to 3.3 V, shaded while it saw the line. */
  _drawTrace() {
    const c = this.trace;
    const g = c.getContext('2d');
    const w = c.clientWidth, h = c.clientHeight;
    g.clearRect(0, 0, w, h);
    const left = 20, right = 6, top = 2, bottom = 15, gap = 5;
    const laneH = Math.max(6, (h - top - bottom - 2 * gap) / 3);
    const x = (t) => left + clamp((t - (this.time - TRACE_S)) / TRACE_S, 0, 1) * (w - left - right);
    NAMES.forEach((name, i) => {
      const y0 = top + i * (laneH + gap);
      const y = (mv) => y0 + 1 + (1 - clamp(mv, 0, VMAX) / VMAX) * (laneH - 2);
      g.fillStyle = '#17253A';
      g.fillRect(left, y0, w - left - right, laneH);
      g.fillStyle = alpha(CH[i], 0.24);
      let since = null;
      for (const s of this.samples) {
        if (s.on[i] && since == null) since = s.t;
        if (!s.on[i] && since != null) { g.fillRect(x(since), y0, x(s.t) - x(since), laneH); since = null; }
      }
      if (since != null) g.fillRect(x(since), y0, x(this.time) - x(since), laneH);
      if (this.floor && this.mark[i] != null) {              // half way between its two levels: where it is judged
        g.setLineDash([3, 3]);
        g.lineWidth = 1;
        g.strokeStyle = 'rgba(247, 241, 227, 0.35)';
        g.beginPath();
        g.moveTo(left, y((this.floor[i] + this.mark[i]) / 2));
        g.lineTo(w - right, y((this.floor[i] + this.mark[i]) / 2));
        g.stroke();
        g.setLineDash([]);
      }
      g.strokeStyle = CH[i];
      g.lineWidth = 1.75;
      g.lineJoin = 'round';
      g.beginPath();
      this.samples.forEach((s, n) => { if (n) g.lineTo(x(s.t), y(s.mv[i])); else g.moveTo(x(s.t), y(s.mv[i])); });
      g.stroke();
      g.font = '700 12px "Barlow Condensed", Barlow, system-ui, sans-serif';
      g.fillStyle = CH[i];
      g.textAlign = 'left';
      g.textBaseline = 'middle';
      g.fillText(name, 5, y0 + laneH / 2 + 1);
    });
    g.font = '600 10px Barlow, system-ui, sans-serif';
    g.fillStyle = 'rgba(247, 241, 227, 0.6)';
    g.textBaseline = 'alphabetic';
    g.textAlign = 'left';
    g.fillText('10 s ago', left, h - 3);
    g.textAlign = 'right';
    g.fillText('now', w - right, h - 3);
  }
}
