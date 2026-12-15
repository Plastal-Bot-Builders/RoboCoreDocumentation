// Motor test: each motor's plug checked by hand first, then a short spin both ways, shown live.
//
// Why the hand check comes first: on V2.0 boards a motor plugged in with a straight cable has its six wires back to
// front (errata E-015), and a motor command then drives the encoder instead of the coil (about 300 mA through it,
// 7 Nov). With the plug that way the encoder gets no power, so turning the wheel by hand gives no counts. Counts that
// move by hand prove the plug is the right way round: only then are motor commands sent to that motor. main.js keeps
// the hold buttons locked on the same check (PlugCheck), so it holds whether or not this test is open.
//
// It uses only what the test sketch already sends and accepts (no protocol change):
//   in:  enc (counts, all four encoder edges: 585 a wheel turn), mot_ma, nfault, bat, t
//   out: `motor N PCT`, repeated every 0.25 s while spinning (the sketch stops a motor 1 s after the last command);
//        over USB, and over Wi-Fi from v2_bringup 1.3 (an older sketch refuses them there: main.js says so in `off`)
//
// Why the spin check steps the power up: on the real V2-01 (9 Dec, Fred) the motors ran at 100 % but at 40 % one
// crept one way only and the other stayed still. The sketch drives with PWM on one input and the other low, so the
// motor coasts between pulses, and at 20 kHz a low setting gives very little push. The check now tries 20, 40, 60,
// 80 and 100 % in turn and says which one started the wheel. The current reading was also near 0 mA with a wheel
// turning at 40 %, so current is only used to tell "blocked" from "no power" at 100 %, where it is steady.
//
// Brake or coast between pulses: v2_bringup 1.5 brakes the motor between pulses instead (slow decay, what the
// driver's datasheet recommends) and takes `decay slow|fast`. With that sketch the test shows a "Between pulses"
// choice, so the same board can be checked both ways in one sitting; each result says which drive it was measured
// with and repeats the other one's starting powers. Coast is only ever on while this test is open: opening and
// closing the test both send `decay slow`.
// The logic runs in update(dt), so it can be stepped from the browser console: rcTwin.motors.update(0.02).

export const HAND_COUNTS = 150;     // a quarter of a wheel turn by hand proves the encoder has power
const COUNTS_PER_TURN = 585;        // as WHEELS in avatars.js: the sketch counts all four edges, 1:48 gearbox
const TIP_AFTER_S = 8;              // no counts for this long: say what to check
const SPIN_LEVELS = [20, 40, 60, 80, 100];   // % power, tried in turn until the wheel turns
const RESEND_S = 0.25;
const START_S = 0.6;                // how long each power level gets to start the wheel
const START_COUNTS = 60;            // counts moved in that time that count as started (100 counts a second)
const SETTLE_S = 0.35;              // each direction is measured once the wheel has got going
const MEASURE_S = 0.9;              // and for this long
const MIN_RATE = 100;               // counts a second that count as turning
const STILL_RATE = 30;              // under this the wheel has stopped: the next direction starts from rest
const STILL_WAIT_S = 2.5;           // the longest wait for that
const MIN_MA = 40;                  // less than this = no current
const LOW_BAT_V = 3.0;              // the USB-only collapse (errata E-014)
const PHASES = [
  { dir: 0, s: 0, say: 'Waiting for the wheel to stop' },   // a wheel still turning would count as started
  { dir: 1, say: 'Forward' },
  { dir: 0, s: 0.4, say: 'Stopping' },
  { dir: -1, say: 'Back' },
  { dir: 0, s: 0.3, say: 'Stopping' },
];
const SOCKETS = ['J301', 'J302'];
const CHIPS = { none: 'Not checked', plug: 'Plug OK', spin: 'Spinning', works: 'Works', failed: 'Check failed' };
const DRIVES = { slow: 'brake', fast: 'coast' };   // what `decay slow|fast` does between pulses, in plain words

const signed = (v) => `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(Math.round(v))}`;
const rpm = (rate) => (Math.abs(rate) / COUNTS_PER_TURN) * 60;
const mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0);
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

/** Which motors have shown encoder counts since connecting. Counts that move prove the plug is the right way round. */
export class PlugCheck {
  constructor() {
    this.reset();
  }

  reset() {
    this.base = [null, null];
    this.moved = [0, 0];             // counts away from where they were when the check started
    this.ok = [false, false];
    this.lastT = null;
  }

  /** A state from the board. Returns the motors whose plug has just been proved. */
  input(s) {
    if (!Array.isArray(s.enc)) return [];
    if (this.lastT != null && s.t < this.lastT) this.base = [null, null];   // the board restarted: counts from 0 again
    this.lastT = s.t;
    const proved = [];
    s.enc.slice(0, 2).forEach((v, i) => {
      if (!Number.isFinite(v)) return;
      if (this.base[i] == null) this.base[i] = v;
      this.moved[i] = Math.abs(v - this.base[i]);
      if (!this.ok[i] && this.moved[i] >= HAND_COUNTS) {
        this.ok[i] = true;
        proved.push(i);
      }
    });
    return proved;
  }
}

export class MotorTest {
  /**
   * el: the box the test fills. plugs: the app's PlugCheck. motor(m, pct) sends `motor m+1 pct`; safety(fn) runs fn
   * once the "wheels off the table" warning has been accepted; turn(m, counts) turns the demo board's wheel by hand
   * (null on a real board); onChange() after "Check again" resets the plug check; onExit() for "Back to board test";
   * drive(mode) sends `decay slow|fast` (only called when open() was told the sketch has it).
   */
  constructor(el, { plugs, motor = () => {}, drive = () => {}, safety = (fn) => fn(), turn = null, onChange = () => {}, onExit = () => {} } = {}) {
    this.el = el;
    this.plugs = plugs;
    this.io = { motor, drive, safety, turn, onChange, onExit };
    this.active = false;
    this.demo = false;
    this.modes = false;                // the sketch takes `decay slow|fast` (v2_bringup 1.5)
    this.mode = 'slow';                // slow = brake between pulses (the sketch's default), fast = coast
    this.off = '';                     // why motor commands can't be sent now (empty: they can)
    this.rtt = null;                   // how long the board takes to answer a command, ms
    this.s = null;
    this._reset();
    this._build();
    const sizes = new ResizeObserver(() => this._resize());   // the cards change height as tips and results come and go
    sizes.observe(el);
    this.cards.forEach((c) => sizes.observe(c.canvas));
  }

  get spinning() {
    return !!this.spin;
  }

  _reset() {
    this.time = 0;
    this.spin = null;
    this.motors = [0, 1].map(() => ({ enc: null, ma: 0, rate: 0, hist: [], shown: null, waited: 0, result: null,
      runs: { slow: null, fast: null } }));   // runs: the last measured spin check with each drive
    this.shownKeys = ['', ''];
  }

  // ---------------------------------------------------------------------------------------------- open, close
  open({ demo = false, off = '', modes = false } = {}) {
    this.demo = demo;
    this.off = off;
    this.modes = modes;
    this.mode = 'slow';
    this.modeBox.hidden = !modes;
    this.modeSelect.value = 'slow';
    if (modes) this.io.drive('slow');   // whatever went before, the test starts from the sketch's default
    this.active = true;
    this.el.hidden = false;
    this._reset();
    this.cards.forEach((c) => { c.drag.hidden = !demo; });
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
    this.abort();
    if (this.modes && this.mode !== 'slow') { this.mode = 'slow'; this.io.drive('slow'); }   // coast never outlives the test
    this.active = false;
    cancelAnimationFrame(this.raf);
    this.el.hidden = true;
  }

  /** Stop outputs, Esc, leaving the page: a spin check in progress stops at once. */
  abort() {
    const sp = this.spin;
    if (!sp) return;
    this.spin = null;
    this.io.motor(sp.m, 0);
    this.motors[sp.m].result = { verdict: 'stopped' };
    this._hud(true);
  }

  /** A state from the board; [off]: why motor commands can't be sent now (empty: they can); [rtt]: answer time, ms. */
  input(s, { off = this.off, rtt = null } = {}) {
    this.s = s;
    this.off = off;
    this.rtt = rtt;
    (s.enc || []).slice(0, 2).forEach((v, i) => { this.motors[i].enc = v; });
    (s.mot_ma || []).slice(0, 2).forEach((v, i) => { this.motors[i].ma = v; });
  }

  // ---------------------------------------------------------------------------------------------- logic
  update(dt) {
    if (!this.active) return;
    this.time += dt;
    this.motors.forEach((mo, i) => {
      if (mo.enc == null) return;
      mo.hist.push({ t: this.time, enc: mo.enc });
      while (mo.hist.length > 2 && mo.hist[0].t < this.time - 0.5) mo.hist.shift();
      const a = mo.hist[0];
      const b = mo.hist[mo.hist.length - 1];
      mo.rate = b.t - a.t > 0.1 ? (b.enc - a.enc) / (b.t - a.t) : 0;
      const target = (mo.enc / COUNTS_PER_TURN) * 2 * Math.PI;
      mo.shown = mo.shown == null ? target : mo.shown + (target - mo.shown) * Math.min(1, dt * 14);
      if (!this.plugs.ok[i]) mo.waited += dt;
    });
    this._spinStep(dt);
    this._hud();
  }

  /**
   * The spin check on motor i: forward then back. Each way the power steps up (40, 60, 80, 100 %) until the wheel
   * turns, then counts a second are measured at that power.
   */
  startSpin(i) {
    if (!this._canSpin(i)) return;
    this.io.safety(() => {
      if (!this.active || !this._canSpin(i)) return;
      this.motors[i].result = null;
      this.spin = { m: i, phase: 0, t: 0, lastSend: -1e9, level: 0, turning: false, from: null, mode: this.mode,
        rec: PHASES.map(() => ({ ma: [], t0: null, t1: null, e0: 0, e1: 0, pct: null })) };
      this._hud(true);
    });
  }

  _canSpin(i) {
    return !this.spin && this.plugs.ok[i] && !this.off && !!this.s && !this.s.nfault;
  }

  _spinStep(dt) {
    const sp = this.spin;
    if (!sp) return;
    const s = this.s;
    if (s && (s.nfault || s.bat < LOW_BAT_V)) { this._finish('supply'); return; }
    const mo = this.motors[sp.m];
    const ph = PHASES[sp.phase];
    const rec = sp.rec[sp.phase];
    sp.t += dt;
    let done;
    if (ph.dir) {
      const top = sp.level === SPIN_LEVELS.length - 1;
      if (this.time - sp.lastSend >= RESEND_S) {
        this.io.motor(sp.m, ph.dir * SPIN_LEVELS[sp.level]);
        sp.lastSend = this.time;
      }
      if (sp.from == null) sp.from = mo.enc;
      if (!sp.turning) {
        // Has this power started the wheel? If not, the next one up; at 100 % the current says why not.
        if (top && sp.t >= SETTLE_S) rec.ma.push(mo.ma);
        if (mo.enc != null && Math.abs(mo.enc - sp.from) >= START_COUNTS) {
          sp.turning = true;
          sp.t = 0;
          rec.ma = [];
          rec.pct = SPIN_LEVELS[sp.level];
        } else if (sp.t >= START_S) {
          if (top) done = true;
          else { sp.level++; sp.t = 0; sp.from = mo.enc; sp.lastSend = -1e9; this._hud(true); }
        }
      } else {
        if (sp.t >= SETTLE_S && mo.enc != null) {
          if (rec.t0 == null) { rec.t0 = this.time; rec.e0 = mo.enc; }
          rec.ma.push(mo.ma);
          rec.t1 = this.time;
          rec.e1 = mo.enc;
        }
        done = sp.t >= SETTLE_S + MEASURE_S;
      }
    } else {
      done = sp.t >= ph.s && (Math.abs(mo.rate) < STILL_RATE || sp.t >= STILL_WAIT_S);
    }
    if (!done) return;
    sp.phase++;
    sp.t = 0;
    sp.lastSend = -1e9;
    sp.level = 0;
    sp.turning = false;
    sp.from = null;
    if (sp.phase >= PHASES.length) { this._finish(); return; }
    if (!PHASES[sp.phase].dir) this.io.motor(sp.m, 0);
    this._hud(true);
  }

  _finish(forced = null) {
    const sp = this.spin;
    this.spin = null;
    this.io.motor(sp.m, 0);
    const rate = (r) => (r.t0 != null && r.t1 > r.t0 ? (r.e1 - r.e0) / (r.t1 - r.t0) : 0);
    const leg = (dir) => { const r = sp.rec[PHASES.findIndex((ph) => ph.dir === dir)]; return { rate: rate(r), ma: mean(r.ma), pct: r.pct }; };
    const fwd = leg(1);
    const back = leg(-1);
    let verdict = forced;
    if (!verdict) {
      const turnF = Math.abs(fwd.rate) >= MIN_RATE;
      const turnB = Math.abs(back.rate) >= MIN_RATE;
      if (turnF && turnB) verdict = Math.sign(fwd.rate) !== Math.sign(back.rate) ? 'works' : 'noreverse';
      else if (turnF || turnB) verdict = 'oneway';
      else if (Math.max(fwd.ma, back.ma) < MIN_MA) verdict = 'nopower';
      else verdict = 'stalled';
    }
    const result = { verdict, fwd, back, mode: sp.mode };
    this.motors[sp.m].result = result;
    if (!forced) this.motors[sp.m].runs[sp.mode] = result;   // a measured run, kept to set beside the other drive's
    this._hud(true);
  }

  /** Brake or coast between pulses (v2_bringup 1.5). The sketch stops both motors when the mode changes. */
  setMode(mode) {
    if (!this.modes || this.spin || !DRIVES[mode]) { this.modeSelect.value = this.mode; return; }
    this.mode = mode;
    this.modeSelect.value = mode;
    this.io.drive(mode);
    this._hud(true);
  }

  _verdictText(i, r) {
    const n = i + 1;
    const run = (x) => `${signed(x.rate)} counts/s (${rpm(x.rate).toFixed(0)} rpm) at ${x.pct} % power`;
    const low = SPIN_LEVELS[0];
    switch (r.verdict) {
      case 'works': {
        // Needing more than the lowest power to start is worth saying: a sketch that asks for less gets no movement.
        const late = [['forward', r.fwd], ['back', r.back]].filter(([, x]) => x.pct > low);
        const need = !late.length ? ''
          : late.length === 2 && r.fwd.pct === r.back.pct ? ` It didn’t start below ${r.fwd.pct} % power either way.`
          : ` It didn’t start below ${late.map(([name, x]) => `${x.pct} % power ${name}`).join(' and ')}.`;
        // With a sketch that has both drives: which one this was, and where the other one started, side by side.
        const from = (x) => (x.pct ? `from ${x.pct} %` : 'no start');
        const other = this.modes ? this.motors[i].runs[r.mode === 'fast' ? 'slow' : 'fast'] : null;
        const compare = other
          ? ` With ${DRIVES[other.mode]} drive it started forward ${from(other.fwd)}, back ${from(other.back)}.` : '';
        return `Motor ${n} works${this.modes ? ` with ${DRIVES[r.mode]} drive` : ''}. Forward: ${run(r.fwd)}. Back: ${run(r.back)}. ` +
          `Forward makes its counts go ${r.fwd.rate > 0 ? 'up' : 'down'}.${need}${compare}`;
      }
      case 'supply':
        return 'The motor supply dropped (nFAULT, or the battery input under 3 V). On USB power alone the motors can’t ' +
          'run (errata E-014): connect the battery or a bench supply to the XT30 plug, switch ON, then try again.';
      case 'nopower':
        // The switch must be ON already: the 3.3 V that runs the ESP32 comes through it. The driver's VM is VMOT, the
        // 5.5 V boost fed from +BATT; an unpowered driver can't pull nFAULT low, so "no fault" proves nothing here.
        return `The wheel didn’t turn even at 100 % power, with no current and no driver fault: nothing reached motor ${n}’s coil. Check in this order: ` +
          '1. the battery (or a bench supply) is plugged into the XT30, since the motors run from VMOT, the 5.5 V boost ' +
          `fed by the battery; 2. with the motor unplugged from ${SOCKETS[i]}, a meter between pins 1 and 2 of the ` +
          'cable’s board end reads a few ohms (the motor coil); 3. VMOT, the middle pin of a servo header, reads about 5.5 V.';
      case 'stalled':
        return `Current flowed (${Math.round(Math.max(r.fwd.ma, r.back.ma))} mA) but the counts didn’t move, even at ` +
          '100 % power. Is the wheel blocked or the gearbox jammed? Check it before trying again.';
      case 'oneway':
        return `Motor ${n} turned ${Math.abs(r.fwd.rate) >= MIN_RATE ? 'forward' : 'back'} only; the other way it ` +
          'stayed still even at 100 % power. Check its cable and the motor, then try again.';
      case 'noreverse':
        return `The counts went the same way both times, so motor ${n} didn’t reverse. Check its cable, then try again.`;
      default:
        return 'Spin check stopped. The motor is off.';
    }
  }

  // ---------------------------------------------------------------------------------------------- the page
  _build() {
    this.el.classList.add('motors');
    const card = (i) => `
      <section class="motor-card" aria-label="Motor ${i + 1}">
        <div class="motor-head">
          <h3>Motor ${i + 1} <small>${SOCKETS[i]}</small></h3>
          <span class="motor-chip" data-k="chip"></span>
        </div>
        <div class="motor-view">
          <canvas class="motor-wheel" aria-hidden="true"></canvas>
          <p class="motor-drag" data-k="drag" hidden>Demo: drag the wheel round to turn it by hand.</p>
        </div>
        <div class="motor-nums">
          <span>Encoder <b data-k="enc">—</b></span>
          <span>Speed <b data-k="rate">—</b></span>
          <span>Current <b data-k="ma">—</b></span>
        </div>
        <div class="motor-check">
          <ol data-k="steps"></ol>
          <div class="sonar-progress" aria-hidden="true"><i data-k="progress"></i></div>
          <p class="motor-say" data-k="say" aria-live="polite"></p>
          <p class="sonar-tip" data-k="tip" hidden>No counts yet. Still nothing after a full turn? Check that the motor
            is plugged into ${SOCKETS[i]}. On a V2.0 board a straight cable puts the plug back to front (errata E-015):
            the encoder then has no power and stays still. Fit a reversed cable. The motor stays locked until its counts
            move.</p>
          <button type="button" data-k="spin">Spin check</button>
        </div>
      </section>`;
    this.el.innerHTML = `${card(0)}${card(1)}
      <div class="game-foot motors-foot">
        <span data-k="foot">Motor 1 = J301 · Motor 2 = J302 · ${COUNTS_PER_TURN} counts a wheel turn · Spin check: power steps up from ${SPIN_LEVELS[0]} % until the wheel turns</span>
        <label class="motor-mode" data-k="mode" hidden>Between pulses
          <select data-act="mode" title="What the motor does between power pulses. Brake is the test sketch’s drive from version 1.5; coast is how it drove before.">
            <option value="slow">brake (new)</option>
            <option value="fast">coast (as before)</option>
          </select>
        </label>
        <button type="button" data-act="again">Check again</button>
        <button type="button" data-act="exit">Back to board test</button>
      </div>`;
    this.cards = [...this.el.querySelectorAll('.motor-card')].map((box, i) => {
      const k = (name) => box.querySelector(`[data-k=${name}]`);
      const c = {
        box, chip: k('chip'), enc: k('enc'), rate: k('rate'), ma: k('ma'), steps: k('steps'), progress: k('progress'),
        say: k('say'), tip: k('tip'), spin: k('spin'), drag: k('drag'), canvas: box.querySelector('canvas'),
      };
      c.spin.onclick = () => this.startSpin(i);
      this._dragWheel(c.canvas, i);
      return c;
    });
    this.foot = this.el.querySelector('[data-k=foot]');
    this.modeBox = this.el.querySelector('[data-k=mode]');
    this.modeSelect = this.el.querySelector('[data-act=mode]');
    this.modeSelect.onchange = () => this.setMode(this.modeSelect.value);
    this.footText = this.foot.textContent;
    this.el.querySelector('[data-act=exit]').onclick = () => this.io.onExit();
    this.el.querySelector('[data-act=again]').onclick = () => {
      this.abort();
      this.plugs.reset();
      this._reset();
      this.io.onChange();
      this._hud(true);
    };
  }

  /** Demo: dragging round the wheel turns the demo board's wheel by hand. */
  _dragWheel(canvas, i) {
    let last = null;
    const angle = (e) => {
      const box = canvas.getBoundingClientRect();
      return Math.atan2(e.clientY - box.top - box.height / 2, e.clientX - box.left - box.width / 2);
    };
    canvas.addEventListener('pointerdown', (e) => {
      if (!this.demo || !this.io.turn) return;
      last = angle(e);
      try { canvas.setPointerCapture(e.pointerId); } catch { /* a pointer the browser no longer knows */ }
    });
    canvas.addEventListener('pointermove', (e) => {
      if (last == null) return;
      const a = angle(e);
      this.io.turn(i, (wrap(a - last) / (2 * Math.PI)) * COUNTS_PER_TURN);   // clockwise on screen = counts up
      last = a;
    });
    for (const end of ['pointerup', 'pointercancel', 'lostpointercapture']) canvas.addEventListener(end, () => { last = null; });
  }

  _hud(all = false) {
    // How long a command takes there and back: over Wi-Fi it shows the delay between pressing and the wheel moving.
    const foot = this.rtt == null ? this.footText : `${this.footText} · commands answered in ${Math.round(this.rtt)} ms`;
    if (this.foot.textContent !== foot) this.foot.textContent = foot;
    this.modeSelect.disabled = !!this.spin;
    this.motors.forEach((mo, i) => {
      const c = this.cards[i];
      const ok = this.plugs.ok[i];
      const sp = this.spin?.m === i ? this.spin : null;
      const r = mo.result;
      const failed = r && r.verdict !== 'works' && r.verdict !== 'stopped';
      c.enc.textContent = mo.enc == null ? '—' : String(mo.enc);
      c.rate.textContent = mo.enc == null ? '—' : Math.abs(mo.rate) < 5 ? 'still' : `${signed(mo.rate)}/s`;
      c.ma.textContent = `${Math.round(mo.ma)} mA`;
      const state = sp ? 'spin' : r?.verdict === 'works' ? 'works' : failed ? 'failed' : ok ? 'plug' : 'none';
      c.chip.textContent = CHIPS[state];
      c.chip.dataset.state = state;
      c.progress.style.width = `${Math.round(100 * (ok ? 1 : Math.min(1, this.plugs.moved[i] / HAND_COUNTS)))}%`;
      let say;
      if (!ok) say = 'Turn the wheel by hand, about a full turn one way. No battery needed for this step.';
      else if (sp) say = `${PHASES[sp.phase].say}${PHASES[sp.phase].dir ? ` at ${SPIN_LEVELS[sp.level]} % power` : ''}…`;
      else if (r) say = this._verdictText(i, r);
      else if (this.off) say = `Plug OK. ${this.off}`;
      else say = 'Plug OK: the encoder counts, so the motor is unlocked. Wheel off the table, battery connected, then run the spin check.';
      if (c.say.textContent !== say) c.say.textContent = say;
      c.tip.hidden = ok || mo.waited < TIP_AFTER_S || this.plugs.moved[i] >= 10;
      c.spin.disabled = !ok || !!this.off || !!this.spin || !this.s || !!this.s.nfault;
      c.spin.textContent = sp ? 'Spinning…' : r && r.verdict !== 'stopped' ? 'Spin again' : 'Spin check';
      c.spin.title = !ok ? 'Turn the wheel by hand first' : this.off ? this.off
        : this.s?.nfault ? 'The motor driver reports a fault (nFAULT)' : '';
      const key = `${ok}|${state}`;
      if (!all && this.shownKeys[i] === key) return;
      this.shownKeys[i] = key;
      const steps = [
        { text: ok ? 'Turned by hand: the plug is the right way round' : 'Turn the wheel by hand', cls: ok ? 'done' : 'now' },
        { text: 'Spin check: forward, then back', cls: state === 'works' ? 'done' : failed ? 'failed' : ok ? 'now' : '' },
      ];
      c.steps.replaceChildren(...steps.map((st) => {
        const li = document.createElement('li');
        li.className = st.cls;
        li.textContent = st.text;
        return li;
      }));
      c.box.classList.toggle('passed', state === 'works');
      c.box.classList.toggle('failed', state === 'failed');
    });
  }

  _resize() {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    for (const { canvas: cv } of this.cards) {
      const w = Math.max(1, cv.clientWidth);
      const h = Math.max(1, cv.clientHeight);
      cv.width = Math.round(w * dpr);
      cv.height = Math.round(h * dpr);
      cv.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    if (this.active) this.render();
  }

  render() {
    this.cards.forEach((c, i) => this._drawWheel(c.canvas, this.motors[i], i));
  }

  /** The wheel seen side on, turning with the encoder; the ring round it fills as the hand check goes. */
  _drawWheel(cv, mo, i) {
    const g = cv.getContext('2d');
    const w = cv.clientWidth;
    const h = cv.clientHeight;
    g.clearRect(0, 0, w, h);
    const R = Math.max(12, Math.min(w, h) * 0.34);
    const cx = w / 2;
    const cy = h / 2;
    const ang = mo.shown || 0;
    const ok = this.plugs.ok[i];
    const TAU = 2 * Math.PI;

    // the hand-check ring: yellow as it fills, green once the plug is proved
    g.lineWidth = 5;
    g.lineCap = 'round';
    g.strokeStyle = '#2C405E';
    g.beginPath(); g.arc(cx, cy, R + 8, 0, TAU); g.stroke();
    const k = ok ? 1 : Math.min(1, this.plugs.moved[i] / HAND_COUNTS);
    if (k > 0) {
      g.strokeStyle = ok ? '#30A46C' : '#F2B01E';
      g.beginPath(); g.arc(cx, cy, R + 8, -Math.PI / 2, -Math.PI / 2 + k * TAU); g.stroke();
    }

    // tyre, tread, rim, spokes, hub
    g.fillStyle = '#0E1726';
    g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
    g.strokeStyle = '#2C405E';
    g.lineWidth = 2;
    for (let n = 0; n < 24; n++) {
      const a = ang + (n / 24) * TAU;
      g.beginPath();
      g.moveTo(cx + Math.cos(a) * R * 0.97, cy + Math.sin(a) * R * 0.97);
      g.lineTo(cx + Math.cos(a) * R * 0.82, cy + Math.sin(a) * R * 0.82);
      g.stroke();
    }
    g.fillStyle = '#AEB5C0';
    g.beginPath(); g.arc(cx, cy, R * 0.74, 0, TAU); g.fill();
    g.fillStyle = '#22344F';
    g.beginPath(); g.arc(cx, cy, R * 0.66, 0, TAU); g.fill();
    g.strokeStyle = '#F2B01E';
    g.lineWidth = Math.max(3, R * 0.11);
    for (let n = 0; n < 5; n++) {
      const a = ang + (n / 5) * TAU;
      g.beginPath();
      g.moveTo(cx + Math.cos(a) * R * 0.14, cy + Math.sin(a) * R * 0.14);
      g.lineTo(cx + Math.cos(a) * R * 0.62, cy + Math.sin(a) * R * 0.62);
      g.stroke();
    }
    g.fillStyle = '#F7F1E3';
    g.beginPath(); g.arc(cx, cy, R * 0.16, 0, TAU); g.fill();
    g.beginPath(); g.arc(cx + Math.cos(ang) * R * 0.9, cy + Math.sin(ang) * R * 0.9, Math.max(2.5, R * 0.05), 0, TAU); g.fill();

    // which way it is turning: an arrow over the top
    if (Math.abs(mo.rate) > 20) {
      const dir = Math.sign(mo.rate);                 // counts up = clockwise on screen
      const r = R + 20;
      const a0 = -Math.PI / 2 - dir * 0.55;
      const a1 = -Math.PI / 2 + dir * 0.55;
      g.strokeStyle = '#5BD69A';
      g.fillStyle = '#5BD69A';
      g.lineWidth = 3;
      g.beginPath(); g.arc(cx, cy, r, Math.min(a0, a1), Math.max(a0, a1)); g.stroke();
      const px = cx + Math.cos(a1) * r;
      const py = cy + Math.sin(a1) * r;
      const tx = -Math.sin(a1) * dir;                 // the way of travel along the arc
      const ty = Math.cos(a1) * dir;
      const nx = Math.cos(a1);
      const ny = Math.sin(a1);
      g.beginPath();
      g.moveTo(px + tx * 9, py + ty * 9);
      g.lineTo(px - tx * 3 + nx * 6, py - ty * 3 + ny * 6);
      g.lineTo(px - tx * 3 - nx * 6, py - ty * 3 - ny * 6);
      g.closePath();
      g.fill();
    }

    g.fillStyle = '#C9D2DE';
    g.font = '600 12px Barlow, system-ui, sans-serif';
    g.textAlign = 'left';
    g.textBaseline = 'top';
    g.fillText(SOCKETS[i], 10, 8);
    if (Math.abs(mo.rate) > 20) {
      g.textAlign = 'right';
      g.fillText(`${rpm(mo.rate).toFixed(0)} rpm`, w - 10, 8);
    }
  }
}
