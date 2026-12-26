// One session with a robot, real or simulated. It starts the stream, turns each state line into readings in the
// robot's own terms (left and right wheel, forward = +; hip angles in degrees, + = body up), and sends the outputs with
// the safety habits of the board's protocol: motors run only while something keeps asking, and Stop stops everything.

import { clamp, tiltFromQuat } from './util.js';

const STREAM_RETRY_MS = 2000;   // ask for the stream again while no state has come
const GIVE_UP_MS = 7000;        // then say the robot isn't answering
const SILENT_MS = 1500;         // a live stream that stops for this long is a lost robot
const MOTOR_RESEND_MS = 300;    // the board stops a motor 1 s after the last command
const SERVO_GAP_MS = 50;        // at most 20 servo commands a second for each servo
const DRIVE_SEND_MS = 100;      // drive commands, 10 a second
const HIP_RATE = 60;            // deg/s, how fast the app moves a leg to a new angle
const CYCLE_RATE = 25;          // deg/s, about 20 mm/s of body travel, for the cycling check
const MAX_ROWS = 30000;         // 10 minutes of recording at 50 lines a second
const MAX_PATH = 1500;

export const CSV_COLUMNS = [
  't_ms', 'pitch_deg', 'roll_deg', 'gyro_x', 'gyro_y', 'gyro_z', 'acc_x', 'acc_y', 'acc_z', 'battery_v',
  'counts_left', 'counts_right', 'ma_left', 'ma_right', 'driver_fault',
  'mode', 'speed', 'turn_rate', 'hip_left', 'hip_right', 'duty_left', 'duty_right', 'ask_speed', 'ask_turn', 'ask_hip',
];

export class Robot {
  constructor(settings, { now = () => performance.now(), timer = true } = {}) {
    this.settings = settings;
    this.now = now;
    this.useTimer = timer;
    this.listeners = {};
    this.messages = [];
    this.reset();
  }

  reset() {
    this.status = 'off';            // off | connecting | starting | live
    this.link = null;
    this.kind = '';
    this.hello = null;
    this.raw = null;
    this.view = null;
    this.problem = '';
    this.armed = false;             // true once the user has agreed the robot is safe to move
    this.armedFor = '';             // what they agreed to: 'bench' (wheels in the air) or 'floor' (balancing)
    this.own = null;                // a robot that keeps its own settings (v2_bringup 1.13): its wiring, front and limits
    this.held = {};                 // side -> % while a wheel button is held
    this.heldAt = {};
    this.hipNow = { left: null, right: null };      // deg the app last sent; null = limp or unknown
    this.hipTarget = { left: null, right: null };
    this.hipSentAt = { left: 0, right: 0 };
    this.hipSent = { left: null, right: null };
    this.cycle = null;              // { lo, hi, total, done, towards }
    this.zero = { left: 0, right: 0 };
    this.history = [];              // recent [t, countsLeft, countsRight] for the wheel speeds
    this.stamps = [];               // arrival times, for the stream rate
    this.drive = { speed: 0, turn: 0, hip: 20 };
    this.driveAt = 0;
    this.wiringSent = '';           // the wiring commands last sent to a board that takes them (v2_bringup 1.6)
    this.path = [];
    this.pose = { x: 0, y: 0, heading: 0, t: null };
    this.recording = null;
    this.tickAt = null;
  }

  on(type, fn) {
    (this.listeners[type] ??= new Set()).add(fn);
    return () => this.listeners[type].delete(fn);
  }

  emit(type, detail) {
    for (const fn of this.listeners[type] ?? []) fn(detail);
  }

  say(kind, text) {
    this.messages.unshift({ time: new Date(), kind, text });
    if (this.messages.length > 200) this.messages.length = 200;
    this.emit('message', this.messages[0]);
  }

  get canDrive() {
    return !!this.hello?.caps?.includes('drive');
  }

  /** Wheels in the air: the stick turns the wheels and the height slider moves the legs, with no balancing. */
  get canBench() {
    return !!this.hello?.caps?.includes('bench');
  }

  /** The board runs the balance loop itself, so it needs this app's wiring settings. */
  get takesWiring() {
    return !!this.hello?.caps?.includes('wiring');
  }

  /** True while the board drives the motors and servos itself: the Test screen's outputs are refused then. */
  get driving() {
    return ['starting', 'balancing', 'parking', 'bench'].includes(this.view?.mode);
  }

  /** The wheel and hip wiring in use: the robot's own when it brings it, else what the user set on the Test screen. */
  get wheels() {
    return this.own?.wheels ?? this.settings.wheels;
  }

  get hips() {
    return this.own?.hips ?? this.settings.hips;
  }

  /** Reads what a robot says about itself. Its own settings are used as long as it is connected and never saved. */
  adopt(hello) {
    if (!hello.caps?.includes('own')) { this.own = null; return; }
    const s = this.settings, [l, r] = hello.wheels, [hl, hr] = hello.hips;
    const wheel = ([motor, reversed, flipped]) => ({ motor, reversed: !!reversed, encoderFlipped: !!flipped });
    this.own = {
      wheels: { left: wheel(l), right: wheel(r), countsPerTurn: hello.cpt },
      hips: { ...s.hips, left: { ...s.hips.left, servo: hl[0], reversed: !!hl[1] }, right: { ...s.hips.right, servo: hr[0], reversed: !!hr[1] } },
      facing: hello.front === -1 ? -1 : 1,        // -1: the board sits turned round, so its front is the robot's back
      level: hello.level ?? 0, maxSpeed: hello.max?.[0] ?? 0.2, maxTurn: hello.max?.[1] ?? 1.2,
    };
  }

  get simulated() {
    return this.kind === 'sim';
  }

  // ---------------------------------------------------------------- connection

  /** quiet: another try to get back to a lost robot, so a failure is not worth a message. */
  async connect(link, { quiet = false } = {}) {
    if (this.status !== 'off') this.disconnect();
    this.problem = '';
    this.link = link;
    this.kind = link.kind;
    this.status = 'connecting';
    this.emit('change');
    link.onLine = (text) => this.line(text);
    link.onClose = (error) => this.lost(error);
    try {
      await link.open();
    } catch (error) {
      this.reset();
      this.problem = error.message;
      if (!quiet) this.say('error', error.message);
      this.emit('change');
      throw error;
    }
    this.status = 'starting';
    this.startedAt = this.askedAt = this.now();
    this.send('stream on');
    this.say('info', link.kind === 'sim' ? 'Connected to the simulated robot' : 'Connected to the robot over Wi-Fi');
    if (this.useTimer) this.timer = setInterval(() => this.tick(), 20);
    this.emit('change');
  }

  disconnect() {
    if (!this.link) return;
    this.send('stream off');          // the board turns every output off with it
    this.close();
    this.say('info', 'Disconnected');
    this.emit('change');
  }

  lost(error) {
    if (!this.link) return;
    const was = { kind: this.kind, live: this.status === 'live', armedFor: this.armed ? this.armedFor : '', standing: !!this.own && this.driving };
    this.close();
    this.say('error', error?.message || 'The link to the robot closed.');
    this.problem = error?.message || 'The link to the robot closed.';
    this.emit('lost', was);
    this.emit('change');
  }

  close() {
    clearInterval(this.timer);
    const link = this.link, recording = this.recording;
    link.onLine = () => {};
    link.onClose = () => {};
    try { link.close(); } catch { /* already gone */ }
    this.reset();
    if (recording) this.recording = { ...recording, on: false };   // keep what was recorded
  }

  send(line) {
    this.link?.send(line);
  }

  line(text) {
    if (!text || text[0] !== '{') return;       // start-up text and prompts
    let msg;
    try { msg = JSON.parse(text); } catch { return; }
    switch (msg.type) {
      case 'hello':
        this.hello = msg;
        this.adopt(msg);
        this.emit('change');
        break;
      case 'state':
        this.onState(msg);
        break;
      case 'ack':
        if (!msg.ok) this.say('warn', `The robot refused “${msg.cmd}”${msg.msg ? `: ${msg.msg}` : ''}`);
        else if (msg.msg) this.say('info', msg.msg);
        break;
      case 'error':
        this.say('error', msg.msg || 'The robot reported an error');
        break;
      case 'event': {
        const bad = ['fell', 'stopped', 'fault'].includes(msg.event);
        this.say(bad ? 'warn' : 'info', msg.msg || msg.event);
        if (bad) this.setDrive(0, 0);
        this.emit('event', msg);
        break;
      }
      default:
    }
  }

  onState(s) {
    const now = this.now();
    this.raw = s;
    this.stateAt = now;
    if (this.status !== 'live') {
      this.status = 'live';
      this.problem = '';
      this.emit('change');
    }
    const cfg = this.wheels;
    const wheel = (side) => {
      const c = cfg[side], i = c.motor - 1, sign = c.reversed !== !!c.encoderFlipped ? -1 : 1;
      return { counts: sign * (s.enc?.[i] ?? 0), ma: s.mot_ma?.[i] ?? 0 };
    };
    const left = wheel('left'), right = wheel('right');
    this.history.push([s.t, left.counts, right.counts]);
    while (this.history.length > 2 && s.t - this.history[0][0] > 250) this.history.shift();
    const first = this.history[0], span = (s.t - first[0]) / 1000;
    const rpm = (counts, was) => (span > 0 ? (counts - was) / span / cfg.countsPerTurn * 60 : 0);
    this.stamps.push(now);
    while (this.stamps.length > 1 && now - this.stamps[0] > 1000) this.stamps.shift();
    const tilt = tiltFromQuat(s.q ?? [1, 0, 0, 0]);
    if (this.own) {
      tilt.pitch = this.own.facing * (tilt.pitch - this.own.level);
      tilt.roll *= this.own.facing;
    }
    const hasDrive = typeof s.mode === 'string';
    if (hasDrive && Number.isFinite(s.vel)) this.track(s);
    const view = this.view = {
      t: s.t,
      pitch: tilt.pitch, roll: tilt.roll,
      gyr: s.gyr ?? [0, 0, 0], acc: s.acc ?? [0, 0, 1],
      bat: s.bat, temp: s.temp, fault: !!s.nfault,
      hz: this.stamps.length > 1 ? (this.stamps.length - 1) / ((now - this.stamps[0]) / 1000) : 0,
      left: { counts: left.counts - this.zero.left, rpm: rpm(left.counts, first[1]), ma: left.ma },
      right: { counts: right.counts - this.zero.right, rpm: rpm(right.counts, first[2]), ma: right.ma },
      ready: s.ready !== 0,        // false: it has not lain still yet since it was switched on
      servoOn: s.servo ?? [0, 0, 0, 0],
      mode: hasDrive ? s.mode : 'test',
      speed: s.vel ?? null, turnRate: s.yaw_rate ?? null,
      hip: s.hip ?? [this.hipNow.left, this.hipNow.right],
      duty: s.duty ?? null, ask: s.ref ?? null,
    };
    if (this.recording?.on) this.record(view);
    this.emit('state', view);
  }

  /** Where the robot has driven, worked out from its speed and turn rate. */
  track(s) {
    const p = this.pose;
    if (p.t != null) {
      const dt = clamp((s.t - p.t) / 1000, 0, 0.2);
      p.heading += (s.yaw_rate ?? 0) * dt;
      p.x += s.vel * Math.cos(p.heading) * dt;
      p.y += s.vel * Math.sin(p.heading) * dt;
      const last = this.path[this.path.length - 1];
      if (!last || Math.hypot(p.x - last[0], p.y - last[1]) > 0.01) {
        this.path.push([p.x, p.y]);
        if (this.path.length > MAX_PATH) this.path.splice(0, this.path.length - MAX_PATH);
      }
    }
    p.t = s.t;
  }

  clearPath() {
    this.path = [];
    this.pose = { x: 0, y: 0, heading: 0, t: this.pose.t };
  }

  /** Called 50 times a second while connected. */
  tick() {
    const now = this.now();
    const dt = this.tickAt == null ? 0.02 : clamp((now - this.tickAt) / 1000, 0, 0.1);
    this.tickAt = now;
    if (this.status === 'starting') {
      if (now - this.askedAt >= STREAM_RETRY_MS) {
        this.askedAt = now;
        this.send('stream on');
      }
      if (!this.problem && now - this.startedAt >= GIVE_UP_MS) {
        this.problem = 'The robot isn’t answering. Is the test program (v2_bringup) on it?';
        this.say('error', this.problem);
        this.emit('change');
      }
      return;
    }
    if (this.status !== 'live') return;
    if (now - this.stateAt > SILENT_MS) {
      this.lost(new Error('The robot stopped answering.'));
      return;
    }
    for (const side of Object.keys(this.held)) {
      if (now - this.heldAt[side] >= MOTOR_RESEND_MS) this.sendWheel(side, this.held[side]);
    }
    this.moveHips(now, dt);
    this.syncWiring();
    if ((this.view?.mode === 'balancing' || this.view?.mode === 'bench') && now - this.driveAt >= DRIVE_SEND_MS) {
      this.driveAt = now;
      const d = this.drive;
      this.send(`drive ${d.speed.toFixed(3)} ${d.turn.toFixed(3)} ${d.hip.toFixed(1)}`);
    }
  }

  /** Sends the wiring settings to a board that balances by itself, once, and again after they change. */
  syncWiring() {
    if (!this.takesWiring || this.driving) return;
    const { wheels: w, hips: h, level } = this.settings, bit = (v) => (v ? 1 : 0);
    const lines = [
      `wheels ${w.left.motor} ${bit(w.left.reversed)} ${bit(w.left.encoderFlipped)} ` +
        `${w.right.motor} ${bit(w.right.reversed)} ${bit(w.right.encoderFlipped)} ${w.countsPerTurn}`,
      `hips ${h.left.servo} ${bit(h.left.reversed)} ${Math.round(h.left.centre)} ` +
        `${h.right.servo} ${bit(h.right.reversed)} ${Math.round(h.right.centre)} ${h.usPerDeg}`,
      `level ${(level?.pitch ?? 0).toFixed(1)}`,
    ];
    const all = lines.join('\n');
    if (all === this.wiringSent) return;
    const before = this.wiringSent.split('\n');
    for (const line of lines) if (!before.includes(line)) this.send(line);
    this.wiringSent = all;
  }

  // ---------------------------------------------------------------- wheels (test)

  sendWheel(side, pct) {
    const c = this.wheels[side];
    this.heldAt[side] = this.now();
    this.send(`motor ${c.motor} ${Math.round(c.reversed ? -pct : pct)}`);
  }

  /** Runs a wheel while held: pct -100..100, + = forward. False if the robot isn't ready for it. */
  holdWheel(side, pct) {
    if (this.status !== 'live' || !this.armed) return false;
    this.held[side] = clamp(pct, -100, 100);
    this.sendWheel(side, this.held[side]);
    return true;
  }

  releaseWheel(side) {
    if (!(side in this.held)) return;
    delete this.held[side];
    this.sendWheel(side, 0);
  }

  zeroWheel(side) {
    if (this.view) this.zero[side] += this.view[side].counts;
  }

  // ---------------------------------------------------------------- hips (test)

  /** The pulse width for a hip angle (deg, + = body up) on this robot's servo. */
  hipPulse(side, deg) {
    const h = this.hips, c = h[side];
    return Math.round(clamp(c.centre + (c.reversed ? -1 : 1) * deg * h.usPerDeg, 500, 2500));
  }

  sendHip(side, deg, now = this.now()) {
    const us = this.hipPulse(side, deg);
    this.hipSentAt[side] = now;
    if (us === this.hipSent[side]) return;
    this.hipSent[side] = us;
    this.send(`servo ${this.hips[side].servo} ${us}`);
  }

  /** Moves a leg to an angle at a gentle speed. A limp servo jumps to it: the app can't know where the leg was. */
  setHip(side, deg) {
    if (this.status !== 'live' || !this.armed) return false;
    const h = this.settings.hips;
    const target = clamp(deg, h.min, h.max);
    this.hipTarget[side] = target;
    if (this.hipNow[side] == null) {
      this.hipNow[side] = target;
      this.sendHip(side, target);
    }
    return true;
  }

  limpHip(side) {
    this.hipTarget[side] = null;
    this.hipNow[side] = null;
    this.hipSent[side] = null;
    this.send(`servo ${this.hips[side].servo} off`);
  }

  moveHips(now, dt) {
    const rate = this.cycle ? CYCLE_RATE : HIP_RATE;
    let moving = false;
    for (const side of ['left', 'right']) {
      const target = this.hipTarget[side];
      if (target == null || this.hipNow[side] == null) continue;
      const gap = target - this.hipNow[side];
      if (Math.abs(gap) < 1e-6) continue;
      moving = true;
      this.hipNow[side] += clamp(gap, -rate * dt, rate * dt);
      if (now - this.hipSentAt[side] >= SERVO_GAP_MS || Math.abs(target - this.hipNow[side]) < 1e-6) {
        this.sendHip(side, this.hipNow[side], now);
      }
    }
    if (this.cycle && !moving) {
      const c = this.cycle;
      if (c.towards === 'hi') c.done += 1;        // one down-and-up is one move
      if (c.done >= c.total) {
        this.cycle = null;
        this.say('info', `Cycling finished: ${c.total} moves`);
      } else {
        c.towards = c.towards === 'hi' ? 'lo' : 'hi';
        this.hipTarget.left = this.hipTarget.right = c[c.towards];
      }
      this.emit('cycle', this.cycle ?? { ...c, finished: true });
    }
  }

  /** The cycling check: both legs slowly between two angles, total times. */
  startCycle(total, lo, hi) {
    if (this.status !== 'live' || !this.armed) return false;
    const h = this.settings.hips;
    this.cycle = { lo: clamp(lo, h.min, h.max), hi: clamp(hi, h.min, h.max), total, done: 0, towards: 'lo' };
    for (const side of ['left', 'right']) this.setHip(side, this.cycle.lo);
    this.emit('cycle', this.cycle);
    return true;
  }

  stopCycle() {
    if (!this.cycle) return;
    const c = this.cycle;
    this.cycle = null;
    for (const side of ['left', 'right']) if (this.hipNow[side] != null) this.hipTarget[side] = this.hipNow[side];
    this.emit('cycle', { ...c, finished: true });
  }

  // ---------------------------------------------------------------- stop

  /** Motors, servos and the buzzer off, whatever the app thought it was doing. */
  stopAll() {
    this.held = {};
    this.cycle && this.emit('cycle', { ...this.cycle, finished: true });
    this.cycle = null;
    this.hipTarget = { left: null, right: null };
    this.hipNow = { left: null, right: null };
    this.hipSent = { left: null, right: null };
    this.drive.speed = this.drive.turn = 0;
    if (this.link) {
      this.send('stop');
      this.say('info', 'Stop: motors and servos off');
    }
    this.emit('stop');
  }

  // ---------------------------------------------------------------- drive

  balance(on) {
    if (this.status !== 'live' || !this.canDrive) return false;
    if (on && !this.armed) return false;
    if (on) {
      this.clearPath();
      this.hipTarget = { left: null, right: null };
      this.hipNow = { left: null, right: null };
      this.hipSent = { left: null, right: null };
    }
    this.drive.speed = this.drive.turn = 0;
    this.send(on ? 'balance on' : 'balance off');
    return true;
  }

  /** Wheels in the air (a real robot on 1.6 or later): the stick turns the wheels, the height slider moves the legs. */
  bench(on) {
    if (this.status !== 'live' || !this.canBench) return false;
    if (on && !this.armed) return false;
    if (on) {
      this.held = {};
      this.cycle = null;
      this.hipTarget = { left: null, right: null };
      this.hipNow = { left: null, right: null };
      this.hipSent = { left: null, right: null };
      this.syncWiring();
    }
    this.drive.speed = this.drive.turn = 0;
    this.send(on ? 'bench on' : 'bench off');
    return true;
  }

  /** speed in m/s (+ = forward), turn in rad/s (+ = left). */
  setDrive(speed, turn) {
    this.drive.speed = speed;
    this.drive.turn = turn;
  }

  setHeight(hip) {
    this.drive.hip = hip;
  }

  // ---------------------------------------------------------------- recording

  startRecording() {
    this.recording = { on: true, rows: [], startedAt: new Date(), full: false };
    this.say('info', 'Recording started');
    this.emit('recording');
  }

  stopRecording() {
    if (!this.recording?.on) return;
    this.recording.on = false;
    this.say('info', `Recording stopped: ${this.recording.rows.length} lines`);
    this.emit('recording');
  }

  record(v) {
    const r = this.recording, n = (x, d) => (x == null || !Number.isFinite(x) ? '' : Number(x.toFixed(d)));
    r.rows.push([
      v.t, n(v.pitch, 2), n(v.roll, 2), ...v.gyr.map((g) => n(g, 1)), ...v.acc.map((a) => n(a, 3)), n(v.bat, 2),
      v.left.counts, v.right.counts, n(v.left.ma, 0), n(v.right.ma, 0), v.fault ? 1 : 0,
      v.mode, n(v.speed, 3), n(v.turnRate, 3), n(v.hip[0], 1), n(v.hip[1], 1),
      n(v.duty?.[0], 3), n(v.duty?.[1], 3), n(v.ask?.[0], 3), n(v.ask?.[1], 3), n(v.ask?.[2], 1),
    ]);
    if (r.rows.length >= MAX_ROWS) {
      r.full = true;
      this.stopRecording();
    } else if (r.rows.length % 25 === 0) this.emit('recording');
  }

  csv() {
    const rows = this.recording?.rows ?? [];
    return [CSV_COLUMNS.join(','), ...rows.map((r) => r.join(','))].join('\n') + '\n';
  }
}
