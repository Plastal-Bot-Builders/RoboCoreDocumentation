// Sonar test: the ultrasonic sensor on J403 (TRIG IO40, ECHO IO41), shown live and checked step by step.
//
// It uses only what the test sketch already sends and accepts (no protocol change):
//   in:  us_cm, 5 readings a second (null: no echo within about 2 m, or no sensor)
//   out: the RGB LED (green, amber or red by distance) and, with Beeps on, the buzzer, like a car's parking sensor
// The logic runs in update(dt), so it can be stepped from the browser console: rcTwin.sonar.update(0.02).

const MAX_CM = 200;                 // the sketch waits 12 ms for an echo: about 2 m
const TRACE_S = 10;                 // the trace shows the last 10 s
const HOLD_S = 1.2;                 // a check step passes once the reading has stayed in its band this long
const NO_ECHO_TIP_S = 3;            // no echo for this long: say what to check
const BEAM_DEG = 15;                // an HC-SR04 hears about 15° either side of straight ahead
const FAN_DEG = 30;                 // the beam view's field, either side
const RINGS = [10, 30, 60, 100, 200];
const BEEPS_KEY = 'rc-sonar-beeps';

const STEPS = [
  { cm: 10, lo: 6, hi: 15, say: 'Hold your hand about 10 cm in front of the sensor (a hand’s width).' },
  { cm: 30, lo: 22, hi: 40, say: 'Now move it to about 30 cm (a school ruler).' },
  { cm: 60, lo: 48, hi: 80, say: 'Now about 60 cm (an arm’s length), or point the sensor at a wall.' },
];

// Distance zones: the LED, the wall in the beam view and the beeps follow them.
const ZONES = {
  near: { css: '#E5484D', led: [255, 0, 0], name: 'Very close' },
  mid: { css: '#F2B01E', led: [255, 110, 0], name: 'Close' },
  far: { css: '#30A46C', led: [0, 140, 0], name: 'Clear ahead' },
  none: { css: '#74839A', led: [0, 0, 0], name: 'No echo' },
};
const zoneOf = (cm) => (cm == null ? 'none' : cm < 15 ? 'near' : cm < 40 ? 'mid' : 'far');

const CREAM = '#F7F1E3';
const YELLOW = '#F2B01E';
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const rad = (deg) => (deg * Math.PI) / 180;
const median = (a) => {
  const s = [...a].sort((x, y) => x - y);
  return s.length ? (s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2) : null;
};
const cmText = (cm) => (cm == null ? '—' : cm < 100 ? cm.toFixed(1) : cm.toFixed(0));

function stored(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}
function store(key, value) {
  try { localStorage.setItem(key, value); } catch { /* private window: the choice lasts this visit only */ }
}

export class SonarTest {
  /**
   * el: the box the test fills. led(rgb) and beep(hz, ms) drive the board; obstacle(cm) moves the demo board's hand
   * (null on a real board); onExit() is called by "Back to board test".
   */
  constructor(el, { led = () => {}, beep = () => {}, obstacle = null, onExit = () => {} } = {}) {
    this.el = el;
    this.io = { led, beep, obstacle, onExit };
    this.active = false;
    this.demo = false;
    this.beeps = stored(BEEPS_KEY) === 'on';
    this._reset();
    this._build();
    new ResizeObserver(() => this._resize()).observe(el);
  }

  _reset() {
    this.time = 0;
    this.cm = null;                    // the latest reading
    this.samples = [];                 // { t, cm }: the trace (cm null = no echo)
    this.pings = [];                   // { t, cm }: a ring going out at each new reading
    this.noEcho = 0;                   // seconds without an echo
    this.ever = false;                 // an echo has come since opening
    this.lastBeep = -1;
    this.lastZone = null;
    this.flashUntil = 0;
    this._restartCheck();
  }

  _restartCheck() {
    this.step = 0;
    this.held = 0;
    this.stepCms = [];
    this.results = [];
  }

  // ---------------------------------------------------------------------------------------------- open, close
  open({ demo = false } = {}) {
    this.demo = demo;
    this.active = true;
    this.el.hidden = false;
    this._reset();
    this.dragHint.hidden = !demo;
    if (demo) this.io.obstacle?.(45);  // something in front of the demo sensor to start with
    this._resize();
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
    this.io.obstacle?.(null);
  }

  /** Stop outputs: no more beeps (the LED keeps showing the zone). */
  mute() {
    if (!this.beeps) return;
    this.beeps = false;
    store(BEEPS_KEY, 'off');
    this._hud(true);
  }

  /** A state from the board: us_cm, a number or null. */
  input(cm) {
    const v = cm == null || Number.isNaN(+cm) ? null : +cm;
    if (v !== this.cm && v != null) this.pings.push({ t: this.time, cm: v });   // a new reading
    this.cm = v;
  }

  // ---------------------------------------------------------------------------------------------- logic
  update(dt) {
    if (!this.active) return;
    this.time += dt;
    this.samples.push({ t: this.time, cm: this.cm });
    while (this.samples.length && this.samples[0].t < this.time - TRACE_S) this.samples.shift();
    while (this.pings.length && this.time - this.pings[0].t > 0.6) this.pings.shift();
    if (this.cm == null) this.noEcho += dt; else { this.noEcho = 0; this.ever = true; }
    this._check(dt);
    this._outputs();
    this._hud();
  }

  _check(dt) {
    const st = STEPS[this.step];
    if (!st) return;
    const inBand = this.cm != null && this.cm >= st.lo && this.cm <= st.hi;
    // Out of the band, the progress drains back rather than snapping to nothing (a reading at the band's edge).
    this.held = inBand ? this.held + dt : Math.max(0, this.held - 2 * dt);
    if (inBand) this.stepCms.push(this.cm);
    if (this.held < HOLD_S) return;
    this.results.push(median(this.stepCms));
    this.step++;
    this.held = 0;
    this.stepCms = [];
    this.flashUntil = this.time + 0.35;
    this.io.led([0, 255, 0]);
    this.lastZone = null;
    if (this.step < STEPS.length) {
      this.io.beep(1800, 70);
    } else {
      this.io.beep(1500, 90);
      setTimeout(() => { if (this.active) this.io.beep(2200, 140); }, 140);
    }
  }

  _outputs() {
    const z = zoneOf(this.cm);
    if (this.time >= this.flashUntil && z !== this.lastZone) {
      this.io.led(ZONES[z].led);
      this.lastZone = z;
    }
    if (!this.beeps || this.cm == null || this.cm >= 80) return;
    // Like a car's parking sensor: the closer, the quicker; nearly continuous under 8 cm.
    const every = this.cm < 8 ? 0.14 : 0.14 + ((this.cm - 8) / 72) * 0.76;
    if (this.time - this.lastBeep >= every) {
      this.io.beep(this.cm < 15 ? 2000 : 1600, 60);
      this.lastBeep = this.time;
    }
  }

  /** The readings of the last second: how far apart they are (the sensor's steadiness). */
  _spread() {
    const recent = this.samples.filter((s) => s.cm != null && s.t >= this.time - 1).map((s) => s.cm);
    return recent.length >= 3 ? Math.max(...recent) - Math.min(...recent) : null;
  }

  // ---------------------------------------------------------------------------------------------- the page
  _build() {
    this.el.classList.add('sonar');
    this.el.innerHTML = `
      <div class="sonar-stats">
        <div class="game-stat sonar-big"><small>Distance</small><b data-k="dist">—</b></div>
        <div class="game-stat"><small>Steadiness, last 1 s</small><b data-k="spread">—</b></div>
        <div class="game-stat"><small>Nearest · farthest, 10 s</small><b data-k="range">—</b></div>
        <span class="sonar-zone" data-k="zone">No echo</span>
      </div>
      <div class="sonar-view">
        <canvas class="sonar-beam" aria-hidden="true"></canvas>
        <p class="sonar-drag" hidden>Demo: drag along the beam to move the hand.</p>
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
          <div class="sonar-progress" aria-hidden="true"><i data-k="progress"></i></div>
          <p class="sonar-tip" data-k="tip" hidden>No echo for a few seconds. Check that the sensor is plugged into
            J403 the right way round (VCC, TRIG, ECHO, GND) and is a 3.3&nbsp;V one (HC-SR04P or RCWL-1601: J403 gives
            3.3&nbsp;V), then point it at your hand or a wall within 2&nbsp;m.</p>
        </div>
      </div>
      <div class="game-foot sonar-foot">
        <span>Ultrasonic on J403 · TRIG IO40 · ECHO IO41 · 5 readings a second</span>
        <button type="button" data-act="beeps" aria-pressed="false">Beeps off</button>
        <button type="button" data-act="again">Check again</button>
        <button type="button" data-act="exit">Back to board test</button>
      </div>`;
    const k = (name) => this.el.querySelector(`[data-k=${name}]`);
    this.ui = {
      dist: k('dist'), spread: k('spread'), range: k('range'), zone: k('zone'), steps: k('steps'), say: k('say'),
      progress: k('progress'), tip: k('tip'), beeps: this.el.querySelector('[data-act=beeps]'),
    };
    this.beam = this.el.querySelector('.sonar-beam');
    this.trace = this.el.querySelector('.sonar-trace canvas');
    this.dragHint = this.el.querySelector('.sonar-drag');
    this.el.querySelector('[data-act=exit]').onclick = () => this.io.onExit();
    this.el.querySelector('[data-act=again]').onclick = () => { this._restartCheck(); this._hud(true); };
    this.ui.beeps.onclick = () => {
      this.beeps = !this.beeps;
      store(BEEPS_KEY, this.beeps ? 'on' : 'off');
      this._hud(true);
    };
    // Demo: drag on the beam view to put the demo board's "hand" at that distance.
    const drag = (e) => {
      if (!this.demo || !this.io.obstacle || !this.geo) return;
      const box = this.beam.getBoundingClientRect();
      const { ox, oy, R } = this.geo;
      const d = Math.hypot(e.clientX - box.left - ox, e.clientY - box.top - oy);
      this.io.obstacle(clamp(MAX_CM * (d / R) ** 2, 2, 260));
    };
    let dragging = false;
    this.beam.addEventListener('pointerdown', (e) => {
      if (!this.demo) return;
      dragging = true;
      try { this.beam.setPointerCapture(e.pointerId); } catch { /* a pointer the browser no longer knows */ }
      drag(e);
    });
    this.beam.addEventListener('pointermove', (e) => { if (dragging) drag(e); });
    for (const end of ['pointerup', 'pointercancel', 'lostpointercapture']) this.beam.addEventListener(end, () => { dragging = false; });
  }

  _hud(all = false) {
    const u = this.ui;
    const z = zoneOf(this.cm);
    u.dist.textContent = this.cm == null ? 'No echo' : `${cmText(this.cm)} cm`;
    u.dist.parentElement.style.setProperty('--zone', ZONES[z].css);
    const spread = this._spread();
    u.spread.textContent = spread == null ? '—' : spread < 1 ? 'Steady' : `±${(spread / 2).toFixed(1)} cm`;
    const seen = this.samples.filter((s) => s.cm != null).map((s) => s.cm);
    u.range.textContent = seen.length ? `${Math.min(...seen).toFixed(0)}–${Math.max(...seen).toFixed(0)} cm` : '—';
    u.zone.textContent = ZONES[z].name;
    u.zone.dataset.zone = z;
    u.tip.hidden = this.noEcho < NO_ECHO_TIP_S;
    const st = STEPS[this.step];
    u.progress.style.width = st ? `${Math.round((100 * this.held) / HOLD_S)}%` : '100%';
    const say = st
      ? st.say
      : `The ultrasonic sensor works: it read ${this.results.map((cm, i) => `${cmText(cm)} cm at the ${STEPS[i].cm} cm step`).join(', ')}.`;
    if (u.say.textContent !== say) u.say.textContent = say;
    if (all || this.stepShown !== this.step) {
      this.stepShown = this.step;
      u.steps.replaceChildren(...STEPS.map((s, i) => {
        const li = document.createElement('li');
        li.className = i < this.step ? 'done' : i === this.step ? 'now' : '';
        li.textContent = i < this.step ? `About ${s.cm} cm: read ${cmText(this.results[i])} cm` : `About ${s.cm} cm`;
        return li;
      }));
      this.el.querySelector('.sonar-check').classList.toggle('passed', !st);
    }
    if (all) {
      u.beeps.textContent = this.beeps ? 'Beeps on' : 'Beeps off';
      u.beeps.setAttribute('aria-pressed', String(this.beeps));
    }
  }

  _resize() {
    if (this.active) this.render();
  }

  /**
   * A picture's canvas, as large as it is shown. Checked at every drawing, since a picture changes size without the
   * box doing so: the trace shrinks when the no-echo tip opens under it.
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
    this._fit(this.beam);
    this._fit(this.trace);
    this._drawBeam();
    this._drawTrace();
  }

  /** The sensor seen from above: its beam, distance rings, the target band of the check step, and what it hears. */
  _drawBeam() {
    const c = this.beam;
    const g = c.getContext('2d');
    const w = c.clientWidth, h = c.clientHeight;
    g.clearRect(0, 0, w, h);
    const ox = w / 2, oy = h - 30;
    const R = Math.max(40, Math.min(oy - 24, (w / 2 - 14) / Math.sin(rad(FAN_DEG))));
    this.geo = { ox, oy, R };
    const at = (cm) => R * Math.sqrt(clamp(cm, 0, MAX_CM) / MAX_CM);   // square root: near distances get room
    const arc = (radius, half) => g.arc(ox, oy, radius, rad(-90 - half), rad(-90 + half));

    // Field and rings.
    g.lineWidth = 1;
    g.font = '600 11px Barlow, system-ui, sans-serif';
    g.textBaseline = 'middle';
    for (const cm of RINGS) {
      g.beginPath();
      arc(at(cm), FAN_DEG);
      g.strokeStyle = 'rgba(247, 241, 227, 0.22)';
      g.stroke();
      const a = rad(-90 + FAN_DEG);
      const label = cm < MAX_CM ? `${cm} cm` : '2 m';
      g.fillStyle = 'rgba(247, 241, 227, 0.6)';
      g.fillText(label, Math.min(ox + Math.cos(a) * at(cm) + 6, w - g.measureText(label).width - 4), oy + Math.sin(a) * at(cm));
    }
    for (const side of [-1, 1]) {
      g.beginPath();
      g.moveTo(ox, oy);
      const a = rad(-90 + side * FAN_DEG);
      g.lineTo(ox + Math.cos(a) * R, oy + Math.sin(a) * R);
      g.strokeStyle = 'rgba(247, 241, 227, 0.12)';
      g.stroke();
    }

    // The beam, as far as the echo (or all the way, faint, when nothing answers).
    const reach = this.cm == null ? R : at(this.cm);
    const grad = g.createRadialGradient(ox, oy, 0, ox, oy, Math.max(1, reach));
    grad.addColorStop(0, this.cm == null ? 'rgba(242, 176, 30, 0.16)' : 'rgba(242, 176, 30, 0.42)');
    grad.addColorStop(1, this.cm == null ? 'rgba(242, 176, 30, 0.02)' : 'rgba(242, 176, 30, 0.12)');
    g.beginPath();
    g.moveTo(ox, oy);
    arc(reach, BEAM_DEG);
    g.closePath();
    g.fillStyle = grad;
    g.fill();

    // The check step's band: where to hold the hand.
    const st = STEPS[this.step];
    if (st) {
      const inBand = this.cm != null && this.cm >= st.lo && this.cm <= st.hi;
      g.beginPath();
      arc(at(st.hi), BEAM_DEG + 4);
      g.arc(ox, oy, at(st.lo), rad(-90 + BEAM_DEG + 4), rad(-90 - BEAM_DEG - 4), true);
      g.closePath();
      g.fillStyle = inBand ? 'rgba(48, 164, 108, 0.28)' : 'rgba(247, 241, 227, 0.08)';
      g.fill();
      g.setLineDash([5, 4]);
      g.strokeStyle = inBand ? '#30A46C' : 'rgba(247, 241, 227, 0.55)';
      g.stroke();
      g.setLineDash([]);
      const a = rad(-90 - BEAM_DEG - 6);
      const mid = (at(st.lo) + at(st.hi)) / 2;
      g.textAlign = 'right';
      g.fillStyle = inBand ? '#5BD69A' : CREAM;
      g.fillText(`hold here, about ${st.cm} cm`, ox + Math.cos(a) * mid - 4, oy + Math.sin(a) * mid);
      g.textAlign = 'left';
    }

    // A ring going out at each new reading.
    for (const p of this.pings) {
      const k = (this.time - p.t) / 0.6;
      g.beginPath();
      arc(at(p.cm) * Math.min(1, k * 2.2), BEAM_DEG);
      g.strokeStyle = `rgba(242, 176, 30, ${Math.max(0, 0.7 * (1 - k))})`;
      g.lineWidth = 2;
      g.stroke();
    }

    // What it hears: a wall across the beam at the distance read.
    if (this.cm != null) {
      const z = ZONES[zoneOf(this.cm)];
      const rr = at(this.cm);
      g.beginPath();
      arc(rr, BEAM_DEG + 7);
      g.lineWidth = 7;
      g.lineCap = 'round';
      g.strokeStyle = z.css;
      g.stroke();
      g.lineCap = 'butt';
      g.lineWidth = 1;
      const label = `${cmText(this.cm)} cm`;
      g.font = '700 16px "Barlow Condensed", Barlow, system-ui, sans-serif';
      const tw = g.measureText(label).width;
      const ly = Math.max(14, oy - rr - 16);
      g.fillStyle = 'rgba(27, 42, 65, 0.9)';
      g.beginPath();
      g.roundRect(ox - tw / 2 - 8, ly - 11, tw + 16, 22, 5);
      g.fill();
      g.fillStyle = CREAM;
      g.textAlign = 'center';
      g.fillText(label, ox, ly + 1);
      g.textAlign = 'left';
    } else {
      g.font = '600 13px Barlow, system-ui, sans-serif';
      g.fillStyle = 'rgba(247, 241, 227, 0.75)';
      g.textAlign = 'center';
      g.fillText(this.ever ? 'Nothing within 2 m' : 'Waiting for an echo…', ox, oy - R * 0.55);
      g.textAlign = 'left';
    }

    // The sensor: a board with its two round transducers.
    g.fillStyle = '#2F5BD3';
    g.beginPath();
    g.roundRect(ox - 27, oy - 2, 54, 22, 4);
    g.fill();
    for (const dx of [-13, 13]) {
      g.beginPath();
      g.arc(ox + dx, oy + 7, 9, 0, Math.PI * 2);
      g.fillStyle = '#C9D2DE';
      g.fill();
      g.beginPath();
      g.arc(ox + dx, oy + 7, 5, 0, Math.PI * 2);
      g.fillStyle = '#5B6573';
      g.fill();
    }
  }

  /** Distance over the last 10 s; gaps where there was no echo. */
  _drawTrace() {
    const c = this.trace;
    const g = c.getContext('2d');
    const w = c.clientWidth, h = c.clientHeight;
    g.clearRect(0, 0, w, h);
    const left = 34, right = 8, top = 8, bottom = 18;
    const seen = this.samples.filter((s) => s.cm != null).map((s) => s.cm);
    const ymax = seen.some((v) => v > 100) ? MAX_CM : 100;
    const x = (t) => left + ((t - (this.time - TRACE_S)) / TRACE_S) * (w - left - right);
    const y = (cm) => top + (1 - clamp(cm, 0, ymax) / ymax) * (h - top - bottom);
    g.font = '600 10px Barlow, system-ui, sans-serif';
    g.textBaseline = 'middle';
    for (let v = 0; v <= ymax; v += ymax / 4) {
      g.strokeStyle = 'rgba(247, 241, 227, 0.14)';
      g.beginPath();
      g.moveTo(left, y(v));
      g.lineTo(w - right, y(v));
      g.stroke();
      g.fillStyle = 'rgba(247, 241, 227, 0.6)';
      g.textAlign = 'right';
      g.fillText(`${v}`, left - 5, y(v));
    }
    g.fillText('cm', left - 5, h - 6);
    g.textAlign = 'right';
    g.fillText('now', w - right, h - 6);
    g.textAlign = 'left';
    const st = STEPS[this.step];
    if (st) {
      g.fillStyle = 'rgba(48, 164, 108, 0.18)';
      g.fillRect(left, y(st.hi), w - left - right, y(st.lo) - y(st.hi));
    }
    g.strokeStyle = YELLOW;
    g.lineWidth = 2;
    g.lineJoin = 'round';
    g.beginPath();
    let pen = false;
    for (const s of this.samples) {
      if (s.cm == null) { pen = false; continue; }
      if (pen) g.lineTo(x(s.t), y(s.cm)); else g.moveTo(x(s.t), y(s.cm));
      pen = true;
    }
    g.stroke();
    g.lineWidth = 1;
    g.fillStyle = 'rgba(116, 131, 154, 0.9)';      // no echo: a mark along the top
    for (const s of this.samples) if (s.cm == null) g.fillRect(x(s.t), top - 4, 1.5, 3);
  }
}
