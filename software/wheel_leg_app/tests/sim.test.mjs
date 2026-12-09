// Run with: node --test tests/
import test from 'node:test';
import assert from 'node:assert/strict';
import {
  MODEL, newBody, control, advance, bodyPitch, fallen, balanceGains, gainsAt, comHeight, balancePitch, baseHeight, tailRestPitch,
} from '../web/js/physics.js';
import { SimRobot, SIM_HELLO } from '../web/js/simrobot.js';

function run({ hip = 20, secs = 5, cmd = () => ({ speed: 0, turn: 0, hip }), push = () => 0, lean0 = 0 }) {
  const b = newBody(hip);
  b.lean = lean0;
  const out = { fell: '', maxLean: 0, maxDuty: 0, maxSpeed: 0, b };
  for (let i = 0; i < secs * 1000; i++) {
    const t = i / 1000;
    if (i % 10 === 0) control(b, cmd(t));
    advance(b, 0.001, push(t));
    out.maxLean = Math.max(out.maxLean, Math.abs(b.lean));
    out.maxDuty = Math.max(out.maxDuty, Math.abs(b.duty[0]), Math.abs(b.duty[1]));
    out.maxSpeed = Math.max(out.maxSpeed, b.speed);
    if (fallen(b)) { out.fell = fallen(b); break; }
  }
  return out;
}

test('the model follows the build log of the v3 robot', () => {
  assert.ok(Math.abs(comHeight(-40) - 0.0521) < 0.0005);
  assert.ok(Math.abs(comHeight(0) - 0.0745) < 0.0005);
  assert.ok(Math.abs(comHeight(20) - 0.0864) < 0.0005);
  assert.equal(balancePitch(0), -2.5);
  assert.equal(balancePitch(-35), (5.3 + 1.4) / 2);
  assert.equal(baseHeight(40), 141.6);
  assert.equal(baseHeight(99), 141.6);
});

test('gains are finite and push the wheels under a forward lean', () => {
  for (const h of [-40, 0, 40]) {
    const K = balanceGains(h);
    assert.ok(K.every(Number.isFinite));
    assert.ok(K[0] < 0 && K[1] < 0, 'a forward lean drives forward');
  }
  const mid = gainsAt(10), lo = gainsAt(0), hi = gainsAt(20);
  assert.ok(Math.abs(mid[0] - (lo[0] + hi[0]) / 2) < 1e-9);
});

test('it balances from a small tilt', () => {
  const r = run({ lean0: 0.03 });
  assert.equal(r.fell, '');
  assert.ok(Math.abs(r.b.lean) < 0.002 && Math.abs(r.b.speed) < 0.005);
});

test('it takes a 2 N push and comes back', () => {
  const r = run({ push: (t) => (t >= 1 && t < 1.1 ? 2 : 0), secs: 6 });
  assert.equal(r.fell, '');
  assert.ok(r.maxLean > 0.1 && r.maxLean < 0.35);
  assert.ok(Math.abs(r.b.speed) < 0.01);
});

test('a very hard push knocks it over', () => {
  const r = run({ push: (t) => (t >= 1 && t < 1.1 ? 12 : 0), secs: 4 });
  assert.notEqual(r.fell, '');
});

test('it drives at the asked speed and stops', () => {
  const r = run({ cmd: (t) => ({ speed: t < 3 ? 0.3 : 0, turn: 0, hip: 20 }), secs: 7 });
  assert.equal(r.fell, '');
  assert.ok(r.maxSpeed > 0.28 && r.maxSpeed < 0.4, `top speed ${r.maxSpeed}`);
  assert.ok(Math.abs(r.b.speed) < 0.02);
  assert.ok(r.b.x > 0.7 && r.b.x < 1.1);
});

test('it turns at the asked rate, at any height', () => {
  for (const hip of [-38, 20, 38]) {
    const r = run({ hip, cmd: () => ({ speed: 0.2, turn: -2, hip }), secs: 4 });
    assert.equal(r.fell, '', `hip ${hip}`);
    assert.ok(Math.abs(r.b.yawRate + 2) < 0.05);
    assert.ok(Math.abs(r.b.speed - 0.2) < 0.03);
  }
});

test('commands past the limits are held at the limits', () => {
  const r = run({ cmd: () => ({ speed: 5, turn: 50, hip: 90 }), secs: 5 });
  assert.equal(r.fell, '');
  assert.ok(r.b.refSpeed === MODEL.maxSpeed && r.b.refTurn === MODEL.maxTurn && r.b.refHip === MODEL.hipMax);
});

// ---------------------------------------------------------------- the simulated robot's protocol

function sim() {
  let seed = 7;
  const robot = new SimRobot(() => (seed = (seed * 16807) % 2147483647) / 2147483647);
  const lines = [];
  robot.onLine = (l) => lines.push(JSON.parse(l));
  const last = (type) => lines.filter((l) => l.type === type).at(-1);
  return { robot, lines, last };
}

test('stream on says hello and sends 50 states a second', () => {
  const { robot, lines, last } = sim();
  robot.step(500);
  assert.equal(lines.length, 0, 'nothing before stream on');
  robot.send('stream on');
  assert.deepEqual(last('hello'), SIM_HELLO);
  robot.step(1000);
  const states = lines.filter((l) => l.type === 'state');
  assert.equal(states.length, 50);
  const s = states.at(-1);
  for (const key of ['t', 'q', 'acc', 'gyr', 'temp', 'user', 'boot', 'bat', 'enc', 'mot_ma', 'nfault', 'line_mv', 'us_cm', 'servo']) {
    assert.ok(key in s, `state has ${key}`);
  }
  assert.equal(s.mode, 'idle');
  assert.ok(Math.abs(s.acc[2] - 1) < 0.02, 'level on its stand');
});

test('a motor runs while commands keep coming and stops 1 s after the last', () => {
  const { robot, last } = sim();
  robot.send('stream on');
  for (let i = 0; i < 5; i++) { robot.send('motor 1 50'); robot.step(300); }
  assert.equal(last('ack').ok, true);
  const running = last('state');
  assert.ok(running.enc[0] > 500 && running.enc[1] === 0);
  assert.ok(running.mot_ma[0] > 100);
  robot.step(1500);
  const a = last('state').enc[0];
  robot.step(500);
  assert.equal(last('state').enc[0], a, 'stopped');
  assert.equal(last('state').mot_ma[0], 0);
});

test('both encoders count up for a + command, though the right wheel is mirrored', () => {
  const { robot, last } = sim();
  robot.send('stream on');
  robot.send('motor 2 40');
  robot.step(600);
  assert.ok(last('state').enc[1] > 100);
});

test('bad commands are refused with a reason', () => {
  const { robot, last } = sim();
  robot.send('stream on');
  robot.send('servo 9 1500');
  assert.equal(last('ack').ok, false);
  robot.send('motor 1 500');
  assert.equal(last('ack').ok, false);
  robot.send('drive 0.1 0 20');
  assert.deepEqual([last('ack').cmd, last('ack').ok], ['drive', false]);
  robot.send('fly');
  assert.equal(last('ack').msg, 'unknown command');
});

test('servos move the legs, the right one mirrored', () => {
  const { robot, last } = sim();
  robot.send('stream on');
  robot.send(`servo 1 ${1500 + 30 * 11.1}`);
  robot.send(`servo 2 ${1500 - 30 * 11.1}`);
  robot.step(500);
  const s = last('state');
  assert.deepEqual(s.servo, [1, 1, 0, 0]);
  assert.ok(Math.abs(s.hip[0] - 30) < 0.2 && Math.abs(s.hip[1] - 30) < 0.2);
  robot.send('servo 1 off');
  robot.step(40);
  assert.deepEqual(last('state').servo, [0, 1, 0, 0]);
});

test('turning a wheel by hand gives one turn of counts', () => {
  const { robot, last } = sim();
  robot.send('stream on');
  robot.send('turnwheel 2');
  robot.step(2000);
  assert.ok(Math.abs(last('state').enc[1] - MODEL.counts) <= 1);
});

test('balance on, drive, park', () => {
  const { robot, lines, last } = sim();
  robot.send('stream on');
  robot.send('balance on');
  robot.step(300);
  assert.equal(last('state').mode, 'starting');
  robot.send('motor 1 50');
  assert.equal(last('ack').ok, false, 'no test commands while balancing');
  robot.step(700);
  assert.equal(last('state').mode, 'balancing');
  for (let i = 0; i < 30; i++) { robot.send('drive 0.3 0 20'); robot.step(100); }
  let s = last('state');
  assert.ok(Math.abs(s.vel - 0.3) < 0.04, `speed ${s.vel}`);
  assert.ok(s.enc[0] > 1000 && s.enc[1] < -1000, 'left counts up, mirrored right counts down');
  assert.deepEqual(s.ref, [0.3, 0, 20]);
  robot.step(1500);                         // no drive command any more: it stops by itself
  s = last('state');
  assert.ok(Math.abs(s.vel) < 0.08 && s.ref[0] === 0);
  assert.equal(s.mode, 'balancing');
  robot.send('balance off');
  robot.step(4000);
  s = last('state');
  assert.equal(s.mode, 'idle');
  assert.ok(Math.abs(s.pitch - MODEL.parkPitch) < 1, `parked at ${s.pitch}`);
  assert.ok(lines.some((l) => l.type === 'event' && l.event === 'parked'));
});

test('stop while balancing cuts everything and it drops onto its tail', () => {
  const { robot, last } = sim();
  robot.send('stream on');
  robot.send('balance on');
  robot.step(1500);
  robot.send('stop');
  robot.step(1000);
  const s = last('state');
  assert.equal(s.mode, 'idle');
  assert.deepEqual(s.duty, [0, 0]);
  // Standing tall, the skid is too high to catch it: it tips back until the skid reaches the floor.
  assert.ok(Math.abs(s.pitch - tailRestPitch(MODEL.standHip)) < 1, `resting at ${s.pitch}`);
});

test('a hard push makes it fall, and balance on stands it up again', () => {
  const { robot, lines, last } = sim();
  robot.send('stream on');
  robot.send('balance on');
  robot.step(1500);
  robot.send('push 5');
  robot.step(60);
  robot.send('push 5');
  robot.step(60);
  robot.send('push 5');
  robot.step(3000);
  assert.equal(last('state').mode, 'fallen');
  assert.ok(lines.some((l) => l.type === 'event' && l.event === 'fell'));
  robot.send('balance on');
  robot.step(2500);
  assert.equal(last('state').mode, 'balancing');
  assert.ok(Math.abs(bodyPitch(robot.body) - balancePitch(20)) < 2);
});
