// The demo board: answers the protocol of firmware/v2_bringup (RoboCore_V2/docs/RoboCore_V2_twin_protocol.md)
// so the app can be tried without hardware. It speaks in text lines, exactly like the real link.
//
// What it imitates, from the checks on board V2-01 (2026-11-07):
//  - 50 state lines a second, `hello` on `stream on`, `ack` for every output command, ok:false with a reason;
//  - motors stop 1 s after the last command; refused while the driver reports a fault;
//  - on USB power alone a motor command makes the current rise to ~300 mA, then the motor supply collapses
//    (bat ~2.2 V, nfault 1) before the wheel turns (errata E-014). With the battery the motors run.
//  - opening the port restarts the board (on a Mac, 2026-11-08): start-up text, and commands sent before the prompt
//    are lost. The real self-test takes about 3 s; the demo's takes 1.5 s.
//  - a motor plug back to front (errata E-015, `plug: 'e015'`): turning the wheel by hand gives no counts, and a motor
//    command pushes ~300 mA one way only through the encoder, with no counts either way (7 Nov).
//  - a line module over white paper with a black line (`slide()`, the Line test): by default the on/off kind (a
//    comparator, like the "Tracker Sensor" board) that reads high on the line; `lineModule` makes it the smooth
//    kind, turns the levels round or swaps two wires. Not measured on a real module yet.
// Settings (`power`, `sensors`, `motion`, `plug`) come from the demo panel and can change while it runs.

const HELLO = { type: 'hello', board: 'RoboCore V2', fw: 'v2_bringup 1.5', mac: 'de:mo:00:00:00:01', flash_mb: 8, psram_kb: 2048, rate_hz: 50 };
const BOOT_TEXT = [                  // [ms after the restart, line]
  [60, 'ESP-ROM:esp32s3-20210327'],
  [300, 'RoboCore V2 bring-up v2_bringup 1.5 (demo board)'],
  [1400, 'self-test: 9/9 passed'],
  [1440, 'type "help" for the test commands'],
  [1480, '>'],
];

const r1 = (v) => Math.round(v * 10) / 10;
const r2 = (v) => Math.round(v * 100) / 100;
const r3 = (v) => Math.round(v * 1000) / 1000;
const r4 = (v) => Math.round(v * 10000) / 10000;
const noise = (a) => (Math.random() * 2 - 1) * a;

function quatFromEuler(roll, pitch, yaw) {      // radians, Z-Y-X; returns [w, x, y, z]
  const cr = Math.cos(roll / 2), sr = Math.sin(roll / 2);
  const cp = Math.cos(pitch / 2), sp = Math.sin(pitch / 2);
  const cy = Math.cos(yaw / 2), sy = Math.sin(yaw / 2);
  return [cr * cp * cy + sr * sp * sy, sr * cp * cy - cr * sp * sy, cr * sp * cy + sr * cp * sy, cr * cp * sy - sr * sp * cy];
}

function gravityInBoard([w, x, y, z]) {        // world (0,0,1) seen in the board frame = conj(q) * z * q
  return [2 * (x * z - w * y), 2 * (y * z + w * x), w * w - x * x - y * y + z * z];
}

export class MockLink {
  constructor(settings) {
    this.settings = settings;          // { power: 'usb' | 'battery', sensors: bool, motion: bool, plug: 'ok' | 'e015' }
    this.onLine = () => {};
    this.onClose = () => {};
    this.t0 = performance.now();
    this.streaming = false;
    this.user = 0;
    this.boot = 0;
    this.servo = [0, 0, 0, 0];
    this.motor = [{ pct: 0, until: 0, ma: 0, enc: 0, since: 0 }, { pct: 0, until: 0, ma: 0, enc: 0, since: 0 }];
    // The least power that starts each wheel, forward and back. The real V2-01 needed more than 40 % (9 Dec): set
    // rcTwin.app.link.motorStart = [[60, 40], [80, 80]] in the console to try that. 0 = starts at any power.
    this.motorStart = [[0, 0], [0, 0]];
    // `decay slow|fast` (v2_bringup 1.5): kept and acknowledged. The demo wheels turn the same in both modes: what
    // the change does to a real motor has to be measured on a real board, not made up here.
    this.decay = 'slow';
    this.nfault = 0;
    this.collapse = 0;                 // 0..1, how far the USB-only motor supply has collapsed
    this.prevRpy = [0, 0, 0];
    this.booting = false;
    this.gen = 0;                      // restart count, so a restart or close cancels the start-up text still to come
    this.hand = { x: 0, y: 0, at: -1e9, roll: 0, pitch: 0, only: false };   // tilting by hand: steer() and hold()
    this.obstacleCm = null;            // something held in front of the ultrasonic sensor: obstacle()
    this.linePos = null;               // a black line on white paper under the line module: slide()
    // kind: 'digital' (on/off) | 'analog' (smooth); lineHigh: the line reads high; order: which sensor arrives on the
    // L, C and R pins ([1, 0, 2] = the L and C wires swapped at J404).
    this.lineModule = { kind: 'digital', lineHigh: true, order: [0, 1, 2] };
  }

  get kind() {
    return 'demo';
  }

  async open() {
    this.restart(0);
    this.timer = setInterval(() => this.tick(), 20);
  }

  async close() {
    clearInterval(this.timer);
    this.gen++;
    this.streaming = false;
  }

  /** Demo only: the USER and BOOT buttons, pressed on the model or with the U and B keys. */
  press(which, down) {
    this[which] = down ? 1 : 0;
  }

  /**
   * Demo only: tilts the board by hand (the arrow keys). x: -1 left edge down, +1 right edge down;
   * y: +1 antenna end up, -1 antenna end down; 0 = level. The slow sway comes back 1.5 s after letting go.
   */
  steer(x, y) {
    Object.assign(this.hand, { x, y, at: performance.now() });
  }

  /** Demo only: true = the board moves only by hand, with no slow sway (the game). */
  hold(on) {
    this.hand.only = on;
  }

  /**
   * Demo only: something held this many cm in front of the ultrasonic sensor (the Sonar test's hand); null takes it
   * away. While it is there the sensor reads it, with the real one's small jitter, whether or not "Sensors connected" is
   * ticked; past 2 m there is no echo.
   */
  obstacle(cm) {
    this.obstacleCm = cm == null ? null : Math.max(2, Math.min(400, cm));
  }

  /**
   * Demo only: white paper under the line module with a black line at pos, in sensor spacings (-1 = under L, 0 = under
   * C, 1 = under R; more than about half a spacing from a sensor, that sensor sees paper); null takes the paper away.
   * While it is there the module reads it whether or not "Sensors connected" is ticked.
   */
  slide(pos) {
    this.linePos = pos == null || !Number.isFinite(+pos) ? null : Math.max(-4, Math.min(4, +pos));
  }

  lineOverPaper() {
    const { kind, lineHigh, order } = this.lineModule;
    const seen = [-1, 0, 1].map((k) => {
      const cover = Math.max(0, Math.min(1, 1 - (Math.abs(this.linePos - k) - 0.2) / 0.35));   // 1 = only the line in view
      const dark = kind === 'digital' ? +(cover > 0.5) : cover;
      return 90 + 2990 * (lineHigh ? dark : 1 - dark) + noise(kind === 'digital' ? 6 : 18);
    });
    return order.map((from) => seen[from]);
  }

  /**
   * Demo only: turns motor m's wheel by hand by this many encoder counts (the Motor test's drag). With the plug back to
   * front the encoder has no power, so the counts stay where they are.
   */
  turn(m, counts) {
    if (this.settings.plug === 'e015' || !this.motor[m] || !Number.isFinite(counts)) return;
    this.motor[m].enc += counts;
  }

  /** Demo only: RESET restarts the program, so the stream stops and the start-up text comes again. */
  reset() {
    this.restart(340);
  }

  restart(delay) {
    const gen = ++this.gen;
    this.booting = true;
    this.streaming = false;
    this.allOff();
    this.t0 = performance.now();
    BOOT_TEXT.forEach(([ms, l], i) => setTimeout(() => {
      if (gen !== this.gen) return;
      this.emit(l);
      if (i === BOOT_TEXT.length - 1) this.booting = false;
    }, delay + ms));
  }

  emit(obj) {
    const line = typeof obj === 'string' ? obj : JSON.stringify(obj);
    setTimeout(() => this.onLine(line), 0);
  }

  ack(cmd, ok = true, msg = '') {
    if (this.streaming) this.emit({ type: 'ack', cmd, ok, msg });
  }

  send(line) {
    if (this.booting) return;          // still starting up: the command is lost
    const text = line.trim();
    if (!this.streaming) this.emit(`> ${text}`);
    const [cmd, ...a] = text.split(/\s+/);
    const n = a.map(Number);
    const now = performance.now();
    switch (cmd) {
      case 'hello':
        this.emit(HELLO);
        break;
      case 'stream':
        if (a[0] === 'on') {
          this.streaming = true;
          this.decay = 'slow';        // as the sketch: each app session starts in the default mode
          this.still = now + 500;     // the real board measures the gyro offset for 0.5 s
          this.motionT0 = now + 500;
          this.emit(HELLO);
        } else {
          this.allOff();
          this.streaming = false;
          this.emit('stream off');
        }
        break;
      case 'rgb':
        if (a.length === 3 && n.every((v) => Number.isInteger(v) && v >= 0 && v <= 255)) this.ack('rgb');
        else this.ack('rgb', false, 'usage: rgb R G B (0-255)');
        break;
      case 'beep':
        if (n[0] >= 100 && n[0] <= 8000 && n[1] >= 1 && n[1] <= 2000) this.ack('beep');
        else this.ack('beep', false, 'usage: beep HZ MS (100-8000 Hz, 1-2000 ms)');
        break;
      case 'servo': {
        const i = n[0] - 1;
        if (!(i >= 0 && i < 4)) { this.ack('servo', false, 'servo number must be 1-4'); break; }
        if (a[1] === 'off') { this.servo[i] = 0; this.ack('servo'); break; }
        if (!(n[1] >= 500 && n[1] <= 2500)) { this.ack('servo', false, 'pulse must be 500-2500 us'); break; }
        this.servo[i] = 1;
        this.ack('servo');
        break;
      }
      case 'motor': {
        const i = n[0] - 1;
        if (!(i >= 0 && i < 2)) { this.ack('motor', false, 'motor number must be 1 or 2'); break; }
        if (!(Number.isFinite(n[1]) && n[1] >= -100 && n[1] <= 100)) { this.ack('motor', false, 'speed must be -100 to 100'); break; }
        if (this.nfault && n[1] !== 0) { this.ack('motor', false, 'motor driver fault (nFAULT): refused'); break; }
        const m = this.motor[i];
        if (m.pct === 0 && n[1] !== 0) m.since = now;
        m.pct = n[1];
        m.until = now + 1000;
        this.ack('motor');
        break;
      }
      case 'decay':
        if (a.length !== 1 || !['slow', 'fast'].includes(a[0])) { this.ack('decay', false, 'use decay slow or decay fast'); break; }
        for (const m of this.motor) m.pct = 0;      // the sketch stops both motors on a change of mode
        this.decay = a[0];
        this.ack('decay', true, a[0] === 'slow' ? 'slow: brake between pulses' : 'fast: coast between pulses');
        break;
      case 'stop':
        this.allOff();
        this.ack('stop');
        break;
      default:
        if (!this.streaming) this.emit(`unknown command: ${cmd}`);
    }
  }

  allOff() {
    this.servo = [0, 0, 0, 0];
    for (const m of this.motor) m.pct = 0;
  }

  tick() {
    const now = performance.now();
    const dt = 0.02;
    const s = this.settings;
    // motors: 1 s time-out, current, encoders, and the USB-only collapse
    let anyRun = false;
    for (const m of this.motor) {
      if (m.pct && now > m.until) m.pct = 0;
      if (m.pct) anyRun = true;
    }
    if (s.power === 'usb') {
      if (anyRun) {
        const runFor = Math.min(...this.motor.filter((m) => m.pct).map((m) => now - m.since));
        this.collapse = Math.min(1, Math.max(0, (runFor - 120) / 80));
      } else {
        this.collapse = Math.max(0, this.collapse - dt * 2);
      }
      if (this.collapse >= 1) this.nfault = 1;
      if (!anyRun && this.collapse === 0) this.nfault = 0;
    } else {
      this.collapse = 0;
      this.nfault = 0;
    }
    const backToFront = s.plug === 'e015';
    this.motor.forEach((m, i) => {
      const weak = m.pct && Math.abs(m.pct) < this.motorStart[i][m.pct > 0 ? 0 : 1];   // too little power to start
      let target = 0;
      if (m.pct && backToFront) target = m.pct > 0 ? 300 * (1 - this.collapse) : 0;   // through the encoder, one way
      else if (m.pct) target = s.power === 'usb' ? 300 * (1 - this.collapse) : weak ? 12 : 90 + 2.4 * Math.abs(m.pct);
      m.ma += (target - m.ma) * 0.35;
      const turning = m.pct && !weak && !backToFront && s.power === 'battery' && now - m.since > 60;   // on USB the supply dies first
      if (turning) m.enc += m.pct * 14 * dt;             // ~1400 counts/s at full speed
    });
    if (!this.streaming || now < this.still) return;

    // orientation: still, or a slow tilt so the model has something to follow
    let roll = 0, pitch = 0.2932, yaw = 0;                // the real sample line: antenna end down 16.8 deg
    const h = this.hand;
    const byHand = h.only || h.x || h.y || now - h.at < 1500;
    if (h.x || h.y) h.at = now;
    h.roll += ((byHand ? h.x * 0.45 : 0) - h.roll) * 0.14;       // towards 26 degrees, about 0.15 s
    h.pitch += ((byHand ? -h.y * 0.38 : 0) - h.pitch) * 0.14;
    if (byHand) {
      roll = h.roll;
      pitch = h.pitch;
    } else if (s.motion) {
      const t = (now - this.motionT0) / 1000;
      pitch = 0.32 * Math.sin(t * 0.55);
      roll = 0.22 * Math.sin(t * 0.37 + 0.6);
      yaw = 0.35 * Math.sin(t * 0.21);
    }
    const q = quatFromEuler(roll, pitch, yaw);
    const g = gravityInBoard(q);
    const d = [roll, pitch, yaw].map((v, i) => (v - this.prevRpy[i]) / dt * 57.2958);
    this.prevRpy = [roll, pitch, yaw];
    const bat = s.power === 'usb'
      ? 4.05 - this.collapse * 1.85
      : 3.92 - this.motor.reduce((acc, m) => acc + m.ma, 0) * 0.0004;

    let line = [520 + noise(40), 540 + noise(40), 20 + noise(15)];
    let us = null;
    if (this.linePos != null) {
      line = this.lineOverPaper();
    } else if (s.sensors) {
      const t = now / 1000;
      const pos = Math.sin(t * 0.8);                      // the line drifts under the sensor
      line = [-1, 0, 1].map((k) => 300 + 2600 * Math.exp(-(((pos - k * 0.6) / 0.35) ** 2)) + noise(20));
    }
    if (s.sensors || this.obstacleCm != null) {
      if (Math.floor(now / 200) !== this.usSlot) {          // 5 readings a second
        this.usSlot = Math.floor(now / 200);
        const held = this.obstacleCm;
        this.usCm = held == null ? r1(32 + 18 * Math.sin(now / 1000 * 0.5) + noise(0.4))
          : held > 200 ? null : r1(held + noise(0.3));
      }
      us = this.usCm;
    }
    this.emit({
      type: 'state',
      t: Math.round(now - this.t0),
      q: q.map(r4),
      acc: g.map((v) => r3(v + noise(0.004))),
      gyr: d.map((v) => r1(v + noise(0.15))),
      temp: r1(37.1 + noise(0.1)),
      user: this.user,
      boot: this.boot,
      bat: r2(bat),
      enc: this.motor.map((m) => Math.round(m.enc)),
      mot_ma: this.motor.map((m) => Math.max(0, Math.round(m.ma + (m.ma > 5 ? noise(6) : 0)))),
      nfault: this.nfault,
      line_mv: line.map((v) => Math.max(0, Math.round(v))),
      us_cm: us,
      servo: [...this.servo],
    });
  }
}
