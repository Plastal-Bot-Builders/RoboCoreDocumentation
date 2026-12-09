// The simulated wheel-leg robot. It answers the same text lines as the real board's test program
// (firmware v2_bringup: RoboCore_V2/docs/RoboCore_V2_twin_protocol.md), and adds the proposed drive commands
// (docs/DRIVE_PROTOCOL_proposal.md) that no real board understands yet.
//
// How it is wired, so the app's settings have something to get right:
//  - motor 1 = left wheel, + turns it forward; motor 2 = right wheel, mounted mirrored, so + turns it BACKWARD;
//  - each encoder counts up when its own motor is driven with +;
//  - servo 1 = left hip (longer pulse = body up); servo 2 = right hip, mirrored (shorter pulse = body up).
// While it is not balancing it sits on a test stand with its wheels in the air.

import { MODEL, clamp, newBody, control, advance, bodyPitch, fallen, balancePitch, tailRestPitch, frontRestPitch } from './physics.js';

export const SIM_HELLO = {
  type: 'hello', board: 'RoboCore V2', fw: 'sim wheel-leg 0.1', mac: '51:6d:00:00:00:01',
  flash_mb: 8, psram_kb: 2048, rate_hz: 50, caps: ['drive', 'sim'],
};

const r1 = (v) => Math.round(v * 10) / 10;
const r3 = (v) => Math.round(v * 1000) / 1000;
const r4 = (v) => Math.round(v * 10000) / 10000;
const TWO_PI = 2 * Math.PI;
const START_MS = 700;        // a hand stands the robot up
const DRIVE_LEASE_MS = 400;  // speed and turn go to zero when no drive command comes for this long
const MOTOR_LEASE_MS = 1000; // as on the real board

function quatFromEuler(roll, pitch, yaw) {      // radians, Z-Y-X; returns [w, x, y, z]
  const cr = Math.cos(roll / 2), sr = Math.sin(roll / 2);
  const cp = Math.cos(pitch / 2), sp = Math.sin(pitch / 2);
  const cy = Math.cos(yaw / 2), sy = Math.sin(yaw / 2);
  return [cr * cp * cy + sr * sp * sy, sr * cp * cy - cr * sp * sy, cr * sp * cy + sr * cp * sy, cr * cp * sy - sr * sp * cy];
}

export class SimRobot {
  /** random: a function like Math.random, so tests can make the noise repeatable. */
  constructor(random = Math.random) {
    this.random = random;
    this.onLine = () => {};
    this.t = 0;                        // ms since it was switched on
    this.sub = 0;                      // ms not yet simulated
    this.sinceState = 0;
    this.streaming = false;
    this.mode = 'idle';                // idle | starting | balancing | parking | fallen
    this.pose = 'stand';               // while not balancing: 'stand' (test stand), 'tail' or 'front' (on the floor)
    this.pitch = 0;                    // deg, + = nose down
    this.pitchRate = 0;
    this.body = newBody();
    this.cmd = { speed: 0, turn: 0, hip: MODEL.standHip };
    this.cmdAt = -1e9;
    this.startedAt = 0;
    this.startPitch = 0;
    this.motor = [{ pct: 0, until: 0, rate: 0 }, { pct: 0, until: 0, rate: 0 }];   // rate: rad/s, + = as driven with +
    this.enc = [0, 0];                 // counts, as the board reports them
    this.servoUs = [0, 0, 0, 0];       // 0 = no pulses, the servo is limp
    this.hip = [MODEL.standHip, MODEL.standHip];   // deg, where each leg is, left and right
    this.push = { force: 0, until: 0 };
    this.spin = null;                  // a wheel being turned by hand: { m, left (rad), rate }
    this.ma = [0, 0];
    this.refusedAt = -1e9;
  }

  noise(a) {
    return (this.random() * 2 - 1) * a;
  }

  emit(obj) {
    this.onLine(typeof obj === 'string' ? obj : JSON.stringify(obj));
  }

  ack(cmd, ok = true, msg = '') {
    if (this.streaming) this.emit({ type: 'ack', cmd, ok, msg });
  }

  event(event, msg) {
    if (this.streaming) this.emit({ type: 'event', event, msg });
  }

  allOff() {
    for (const m of this.motor) { m.pct = 0; m.until = 0; }
    this.servoUs = [0, 0, 0, 0];
    this.spin = null;
  }

  /** One text line from the app. */
  send(line) {
    const parts = String(line).trim().split(/\s+/);
    const cmd = parts[0];
    const num = (i) => Number(parts[i]);
    switch (cmd) {
      case 'ping':
        return;
      case 'hello':
        this.emit(SIM_HELLO);
        return;
      case 'stream':
        if (parts[1] === 'on') {
          this.streaming = true;
          this.emit(SIM_HELLO);
        } else {
          this.streaming = false;
          this.stop();
        }
        return;
      case 'rgb':
      case 'beep':
        this.ack(cmd);
        return;
      case 'stop':
        this.stop();
        this.ack('stop');
        return;
      case 'servo': {
        const n = num(1);
        if (!(n >= 1 && n <= 4) || !Number.isInteger(n)) return this.ack('servo', false, 'servo 1 to 4');
        if (this.busy()) return this.ack('servo', false, 'Not while balancing');
        if (parts[2] === 'off') this.servoUs[n - 1] = 0;
        else {
          const us = num(2);
          if (!(us >= 500 && us <= 2500)) return this.ack('servo', false, 'pulse 500 to 2500');
          this.servoUs[n - 1] = us;
        }
        this.pose = 'stand';
        this.ack('servo');
        return;
      }
      case 'motor': {
        const n = num(1), pct = num(2);
        if (!(n === 1 || n === 2)) return this.ack('motor', false, 'motor 1 or 2');
        if (!(pct >= -100 && pct <= 100)) return this.ack('motor', false, 'speed -100 to 100');
        if (this.busy()) return this.ack('motor', false, 'Not while balancing');
        this.motor[n - 1].pct = pct;
        this.motor[n - 1].until = pct ? this.t + MOTOR_LEASE_MS : 0;
        this.pose = 'stand';
        this.ack('motor');
        return;
      }
      case 'balance':
        if (parts[1] === 'on') {
          if (this.busy()) return this.ack('balance', false, 'Already balancing');
          this.allOff();
          this.mode = 'starting';
          this.startedAt = this.t;
          this.startPitch = this.pitch;
          this.cmd = { speed: 0, turn: 0, hip: MODEL.standHip };
          this.ack('balance');
        } else if (parts[1] === 'off') {
          if (this.mode !== 'balancing') return this.ack('balance', false, 'Not balancing');
          this.mode = 'parking';
          this.cmd = { speed: 0, turn: 0, hip: MODEL.hipMin };
          this.ack('balance');
        } else this.ack('balance', false, 'balance on or off');
        return;
      case 'drive': {
        const v = num(1), w = num(2), h = num(3);
        if (this.mode !== 'balancing' || ![v, w, h].every(Number.isFinite)) {
          if (this.t - this.refusedAt > 1000) {          // the app repeats drive; one refusal a second is enough
            this.refusedAt = this.t;
            this.ack('drive', false, this.mode === 'balancing' ? 'drive SPEED TURN HIP' : 'Start balancing first');
          }
          return;
        }
        this.cmd = { speed: v, turn: w, hip: h };
        this.cmdAt = this.t;
        return;
      }
      case 'push': {                                    // simulator only: a shove from behind (+) or in front (-)
        const f = num(1);
        if (this.mode !== 'balancing' || !Number.isFinite(f)) return this.ack('push', false, 'Only while balancing');
        this.push = { force: clamp(f, -5, 5), until: this.t + 100 };
        this.ack('push');
        return;
      }
      case 'turnwheel': {                               // simulator only: a hand turns wheel N one full turn
        const n = num(1);
        if (!(n === 1 || n === 2) || this.busy()) return this.ack('turnwheel', false, 'On the stand, wheel 1 or 2');
        this.pose = 'stand';
        this.spin = { m: n - 1, left: TWO_PI, rate: TWO_PI / 1.5 };
        this.ack('turnwheel');
        return;
      }
      default:
        if (cmd) this.ack(cmd, false, 'unknown command');
    }
  }

  busy() {
    return this.mode === 'starting' || this.mode === 'balancing' || this.mode === 'parking';
  }

  /** Everything off at once. A balancing robot drops back onto its tail skid. */
  stop() {
    this.allOff();
    if (this.busy()) {
      this.pitch = this.mode === 'starting' ? this.pitch : bodyPitch(this.body);
      this.mode = 'idle';
      this.pose = 'tail';
    }
    this.cmd = { speed: 0, turn: 0, hip: MODEL.standHip };
  }

  /** Simulates the next ms milliseconds and sends the state lines that fall due. */
  step(ms) {
    this.sub += ms;
    while (this.sub >= 1) {
      this.sub -= 1;
      this.t += 1;
      this.tick1();
      if (++this.sinceState >= 20) {
        this.sinceState = 0;
        if (this.streaming) this.emit(this.state());
      }
    }
  }

  tick1() {
    const dt = 0.001;
    if (this.mode === 'starting') {
      const k = clamp((this.t - this.startedAt) / START_MS, 0, 1);
      const ease = k * k * (3 - 2 * k);
      const target = balancePitch(MODEL.standHip);
      const before = this.pitch;
      this.pitch = this.startPitch + (target - this.startPitch) * ease;
      this.pitchRate = (this.pitch - before) / dt;
      for (let i = 0; i < 2; i++) this.hip[i] += clamp(MODEL.standHip - this.hip[i], -0.2, 0.2);
      this.coast(dt);
      if (k >= 1) {
        const yaw = this.body.yaw;
        this.body = newBody(MODEL.standHip);
        this.body.yaw = yaw;
        this.mode = 'balancing';
        this.cmdAt = this.t;
        this.event('balancing', 'Balancing');
      }
      return;
    }
    if (this.mode === 'balancing' || this.mode === 'parking') {
      const b = this.body;
      if (this.t % 10 === 0) {
        const fresh = this.t - this.cmdAt <= DRIVE_LEASE_MS;
        const cmd = this.mode === 'parking' || !fresh ? { speed: 0, turn: 0, hip: this.cmd.hip } : this.cmd;
        control(b, cmd);
      }
      advance(b, dt, this.t < this.push.until ? this.push.force : 0);
      const perRad = MODEL.counts / TWO_PI;
      this.enc[0] += b.wheelRate[0] * dt * perRad;
      this.enc[1] -= b.wheelRate[1] * dt * perRad;       // the right motor is mirrored
      this.hip = [b.hip, b.hip];
      this.pitch = bodyPitch(b);
      this.pitchRate = b.leanRate * 180 / Math.PI;
      const kb = MODEL.stallTorque / MODEL.noLoadSpeed;
      this.ma = b.duty.map((d, i) => 70 + 730 * Math.abs(MODEL.stallTorque * d - kb * b.wheelRate[i]) / MODEL.stallTorque);
      const fell = fallen(b);
      if (fell) {
        this.allOff();
        this.mode = 'fallen';
        this.pose = fell === 'back' ? 'tail' : 'front';
        this.event('fell', fell === 'back' ? 'Fell back onto the tail skid. Motors off.' : 'Fell forwards. Motors off.');
      } else if (this.mode === 'parking' && b.hip <= MODEL.hipMin + 0.5 && Math.abs(b.speed) < 0.03) {
        this.allOff();
        this.mode = 'idle';
        this.pose = 'tail';
        this.event('parked', 'Parked on the tail skid');
      }
      return;
    }
    // Idle or fallen: at rest on the stand or on the floor; the test commands drive the parts directly.
    const legs = (this.hip[0] + this.hip[1]) / 2;
    const rest = this.pose === 'tail' ? tailRestPitch(legs) : this.pose === 'front' ? frontRestPitch(legs) : 0;
    const before = this.pitch;
    this.pitch += (rest - this.pitch) * Math.min(1, dt / 0.09);
    this.pitchRate = (this.pitch - before) / dt;
    this.body.speed = 0;
    this.body.yawRate = 0;
    this.body.duty = [0, 0];
    this.coast(dt);
    const sign = [1, -1];                                // servo 2 is mirrored
    for (let i = 0; i < 2; i++) {
      if (!this.servoUs[i]) continue;
      const want = clamp(sign[i] * (this.servoUs[i] - 1500) / MODEL.usPerDeg, -42, 42);
      this.hip[i] += clamp(want - this.hip[i], -0.4, 0.4);   // about 400 deg/s
    }
  }

  /** The wheels on the stand: driven by the test commands, turned by hand, or running down. */
  coast(dt) {
    const perRad = MODEL.counts / TWO_PI;
    for (let i = 0; i < 2; i++) {
      const m = this.motor[i];
      if (m.until && this.t >= m.until) { m.pct = 0; m.until = 0; }
      const want = (this.mode === 'starting' ? 0 : m.pct / 100) * MODEL.noLoadSpeed;
      const lag = want - m.rate;
      m.rate += lag * Math.min(1, dt / 0.08);
      let turned = m.rate * dt;
      if (this.spin && this.spin.m === i) {
        const a = Math.min(this.spin.left, this.spin.rate * dt);
        turned += a;
        this.spin.left -= a;
        if (this.spin.left <= 0) this.spin = null;
      }
      this.enc[i] += turned * perRad;
      this.ma[i] = m.pct ? 60 + 2.2 * Math.abs(m.pct) + 500 * Math.abs(lag) / MODEL.noLoadSpeed : 0;
    }
  }

  state() {
    const b = this.body;
    const balancing = this.mode === 'balancing' || this.mode === 'parking';
    const pitch = (this.pitch + this.noise(0.05)) * Math.PI / 180;
    const [w, x, y, z] = quatFromEuler(this.noise(0.001), pitch, b.yaw);
    const up = [2 * (x * z - w * y), 2 * (y * z + w * x), w * w - x * x - y * y + z * z];
    const current = this.ma[0] + this.ma[1];
    return {
      type: 'state',
      t: Math.round(this.t),
      q: [r4(w), r4(x), r4(y), r4(z)],
      acc: up.map((v) => r3(v + this.noise(0.004))),
      gyr: [r1(this.noise(0.15)), r1(this.pitchRate + this.noise(0.15)), r1(b.yawRate * 180 / Math.PI + this.noise(0.15))],
      temp: 36.5,
      user: 0, boot: 0,
      bat: Math.round((3.95 - 0.00025 * current + this.noise(0.004)) * 100) / 100,
      enc: [Math.round(this.enc[0]), Math.round(this.enc[1])],
      mot_ma: [Math.round(this.ma[0]), Math.round(this.ma[1])],
      nfault: 0,
      line_mv: [20, 22, 19],
      us_cm: null,
      servo: balancing || this.mode === 'starting' ? [1, 1, 0, 0] : this.servoUs.map((us) => (us ? 1 : 0)),
      // The proposed drive fields (a real board sends none of these yet):
      mode: this.mode,
      pitch: r1(this.pitch),
      vel: r3(b.speed),
      yaw_rate: r3(b.yawRate),
      hip: [r1(this.hip[0]), r1(this.hip[1])],
      duty: [r3(b.duty[0]), r3(b.duty[1])],
      ref: [r3(b.refSpeed), r3(b.refTurn), r1(balancing ? b.refHip : this.cmd.hip)],
    };
  }
}
