// The session with a robot: stream start, readings in the robot's terms, safe outputs. Run: node --test tests/*.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { Robot, CSV_COLUMNS } from '../web/js/robot.js';
import { SimRobot } from '../web/js/simrobot.js';
import { DEFAULTS } from '../web/js/store.js';
import { tiltFromQuat } from '../web/js/util.js';

/** A robot session on the simulated robot, with a clock the test moves by hand. */
function rig({ settings = structuredClone(DEFAULTS), silent = false } = {}) {
  let clock = 0, seed = 11;
  const sim = new SimRobot(() => (seed = (seed * 16807) % 2147483647) / 2147483647);
  const sent = [];
  const link = {
    kind: 'sim', onLine: () => {}, onClose: () => {},
    async open() {},
    send(line) { sent.push(line); if (!silent) sim.send(line); },
    close() { this.closed = true; },
  };
  sim.onLine = (l) => link.onLine(l);
  const robot = new Robot(settings, { now: () => clock, timer: false });
  const run = (ms) => {
    for (let t = 0; t < ms; t += 20) {
      clock += 20;
      sim.step(20);
      robot.tick();
    }
  };
  return { robot, sim, link, sent, run, settings };
}

async function live(options) {
  const r = rig(options);
  await r.robot.connect(r.link);
  r.run(200);
  return r;
}

test('tilt from the quaternion: nose down is +pitch, left side up is +roll', () => {
  const q = (axis, deg) => {
    const h = deg * Math.PI / 360;
    return [Math.cos(h), ...axis.map((a) => a * Math.sin(h))];
  };
  assert.ok(Math.abs(tiltFromQuat(q([0, 1, 0], 20)).pitch - 20) < 1e-9);
  assert.ok(Math.abs(tiltFromQuat(q([0, 1, 0], -24)).pitch + 24) < 1e-9);
  assert.ok(Math.abs(tiltFromQuat(q([1, 0, 0], 15)).roll - 15) < 1e-9);
  assert.ok(Math.abs(tiltFromQuat(q([0, 0, 1], 80)).pitch) < 1e-9, 'turning on the spot is no tilt');
});

test('connecting starts the stream and goes live', async () => {
  const { robot, sent } = await live();
  assert.equal(sent[0], 'stream on');
  assert.equal(robot.status, 'live');
  assert.equal(robot.hello.fw, 'sim wheel-leg 0.1');
  assert.ok(robot.canDrive && robot.simulated);
  assert.ok(Math.abs(robot.view.hz - 50) < 3, `rate ${robot.view.hz}`);
  assert.ok(Math.abs(robot.view.pitch) < 0.5 && robot.view.mode === 'idle');
});

test('a robot that says nothing is asked again every 2 s and reported after 7 s', async () => {
  const r = rig({ silent: true });
  await r.robot.connect(r.link);
  r.run(6900);
  assert.equal(r.sent.filter((l) => l === 'stream on').length, 4);
  assert.equal(r.robot.problem, '');
  r.run(200);
  assert.match(r.robot.problem, /isn’t answering/);
  assert.equal(r.robot.status, 'starting');
});

test('a board without the drive commands is a test-only robot', async () => {
  const r = rig({ silent: true });
  await r.robot.connect(r.link);
  r.link.onLine('RoboCore V2 bring-up');                       // start-up text is ignored
  r.link.onLine('{"type":"hello","board":"RoboCore V2","fw":"v2_bringup 1.3","rate_hz":50}');
  r.link.onLine('{"type":"state","t":20,"q":[1,0,0,0],"acc":[0,0,1],"gyr":[0,0,0],"temp":30,"bat":3.9,' +
    '"enc":[5,-7],"mot_ma":[0,0],"nfault":0,"servo":[0,0,0,0]}');
  assert.equal(r.robot.status, 'live');
  assert.equal(r.robot.canDrive, false);
  assert.equal(r.robot.view.mode, 'test');
  assert.deepEqual([r.robot.view.left.counts, r.robot.view.right.counts], [5, 7], 'right is mirrored');
  assert.equal(r.robot.balance(true), false);
});

test('nothing moves until the user has agreed it is safe', async () => {
  const { robot, sent } = await live();
  assert.equal(robot.holdWheel('left', 40), false);
  assert.equal(robot.setHip('left', 10), false);
  assert.equal(robot.balance(true), false);
  assert.ok(!sent.some((l) => /^(motor|servo|balance)/.test(l)));
});

test('a held wheel keeps being asked for, forward is + on both sides, and release stops it', async () => {
  const { robot, sent, run } = await live();
  robot.armed = true;
  assert.equal(robot.holdWheel('left', 40), true);
  robot.holdWheel('right', 40);
  run(1500);
  assert.ok(sent.filter((l) => l === 'motor 1 40').length >= 5, 'resent while held');
  assert.ok(sent.includes('motor 2 -40'), 'the mirrored right motor is driven backwards to go forward');
  assert.ok(robot.view.left.counts > 300 && robot.view.right.counts > 300);
  assert.ok(robot.view.left.rpm > 30 && robot.view.right.rpm > 30, `rpm ${robot.view.left.rpm}`);
  robot.releaseWheel('left');
  robot.releaseWheel('right');
  assert.deepEqual(sent.slice(-2), ['motor 1 0', 'motor 2 0']);
  run(600);
  assert.ok(Math.abs(robot.view.left.rpm) < 1);
  robot.zeroWheel('left');
  run(40);
  assert.equal(robot.view.left.counts, 0);
});

test('the wheel settings decide which motor is which', async () => {
  const settings = structuredClone(DEFAULTS);
  settings.wheels.left = { motor: 2, reversed: true, encoderFlipped: false };
  settings.wheels.right = { motor: 1, reversed: false, encoderFlipped: false };
  const { robot, sent, run } = await live({ settings });
  robot.armed = true;
  robot.holdWheel('left', 30);
  run(500);
  assert.ok(sent.includes('motor 2 -30'));
  assert.ok(robot.view.left.counts > 50, 'counts follow the command, whichever way the motor is mounted');
  settings.wheels.left.encoderFlipped = true;
  run(40);
  assert.ok(robot.view.left.counts < -50, 'an encoder wired the other way shows as counting down');
});

test('hips: the right servo is mirrored, moves are gentle, limits hold', async () => {
  const { robot, sent, sim, run } = await live();
  robot.armed = true;
  robot.setHip('left', 0);
  robot.setHip('right', 0);
  assert.deepEqual(sent.slice(-2), ['servo 1 1500', 'servo 2 1500']);
  run(400);
  robot.setHip('left', 30);
  robot.setHip('right', 30);
  run(260);
  assert.ok(robot.hipNow.left > 10 && robot.hipNow.left < 20, `about 60 deg/s: ${robot.hipNow.left}`);
  run(600);
  assert.deepEqual(sent.filter((l) => l.startsWith('servo')).slice(-2).sort(), ['servo 1 1833', 'servo 2 1167']);
  assert.ok(Math.abs(sim.hip[0] - 30) < 0.5 && Math.abs(sim.hip[1] - 30) < 0.5);
  robot.setHip('left', 90);
  assert.equal(robot.hipTarget.left, 38);
  robot.limpHip('left');
  assert.equal(sent.at(-1), 'servo 1 off');
  assert.equal(robot.hipNow.left, null);
});

test('the cycling check counts full moves and stops by itself', async () => {
  const { robot, run } = await live();
  robot.armed = true;
  const seen = [];
  robot.on('cycle', (c) => seen.push(c));
  assert.equal(robot.startCycle(2, -38, 38), true);
  run(16000);
  assert.equal(robot.cycle, null);
  assert.equal(seen.at(-1).finished, true);
  assert.equal(seen.at(-1).done, 2);
});

test('Stop sends stop and forgets everything it was doing', async () => {
  const { robot, sent, run } = await live();
  robot.armed = true;
  robot.holdWheel('left', 50);
  robot.setHip('right', 10);
  robot.startCycle(5, -20, 20);
  robot.stopAll();
  assert.equal(sent.at(-1), 'stop');
  const n = sent.length;
  run(1000);
  assert.deepEqual(sent.slice(n).filter((l) => !l.startsWith('ping')), [], 'nothing more is sent after Stop');
  assert.equal(robot.cycle, null);
});

test('drive: balance, follow the stick, track the path, park', async () => {
  const { robot, sent, run } = await live();
  robot.armed = true;
  assert.equal(robot.balance(true), true);
  run(1200);
  assert.equal(robot.view.mode, 'balancing');
  robot.setDrive(0.2, 0);
  run(3000);
  assert.ok(Math.abs(robot.view.speed - 0.2) < 0.03, `speed ${robot.view.speed}`);
  const drives = sent.filter((l) => l.startsWith('drive '));
  assert.ok(drives.length >= 25 && drives.length <= 45, `${drives.length} drive commands in 4.2 s`);
  assert.equal(drives.at(-1), 'drive 0.200 0.000 20.0');
  assert.ok(robot.pose.x > 0.35 && Math.abs(robot.pose.y) < 0.02, `x ${robot.pose.x}`);
  assert.ok(robot.path.length > 20);
  robot.setDrive(0, 1.5);
  run(2000);
  assert.ok(robot.pose.heading > 1.5, 'turned left');
  robot.setDrive(0, 0);
  robot.setHeight(-30);
  run(3000);
  assert.ok(Math.abs(robot.view.hip[0] + 30) < 1);
  robot.balance(false);
  run(4000);
  assert.equal(robot.view.mode, 'idle');
  assert.ok(robot.view.pitch < -20, 'resting on the tail skid');
});

test('recording gives a CSV with one row for each state line', async () => {
  const { robot, run } = await live();
  robot.startRecording();
  run(1000);
  robot.stopRecording();
  const lines = robot.csv().trim().split('\n');
  assert.equal(lines[0], CSV_COLUMNS.join(','));
  assert.equal(lines.length, 51);
  assert.equal(lines[1].split(',').length, CSV_COLUMNS.length);
});

test('a stream that stops is a lost robot, and what was recorded is kept', async () => {
  const { robot, link, run } = await live();
  robot.startRecording();
  run(400);
  robot.link.onLine = () => {};          // the robot goes quiet
  run(1700);
  assert.equal(robot.status, 'off');
  assert.match(robot.problem, /stopped answering/);
  assert.ok(link.closed);
  assert.ok(robot.recording.rows.length >= 20 && robot.recording.on === false);
});

/** A real board on v2_bringup 1.6: the test drives it by hand, one line at a time. */
async function board16({ settings = structuredClone(DEFAULTS) } = {}) {
  let clock = 0;
  const sent = [];
  const link = { kind: 'wifi', onLine: () => {}, onClose: () => {}, async open() {}, send(l) { sent.push(l); }, close() {} };
  const robot = new Robot(settings, { now: () => clock, timer: false });
  await robot.connect(link);
  const say = (msg) => link.onLine(JSON.stringify(msg));
  let mode = 'idle';
  const state = () => say({ type: 'state', t: clock, q: [1, 0, 0, 0], enc: [0, 0], mot_ma: [0, 0], servo: [0, 0, 0, 0],
    mode, pitch: 0, vel: 0, yaw_rate: 0, hip: [null, null], duty: [0, 0], ref: [0, 0, 20] });
  say({ type: 'hello', fw: 'v2_bringup 1.6', caps: ['drive', 'bench', 'wiring'] });
  const run = (ms) => { for (let t = 0; t < ms; t += 20) { clock += 20; state(); robot.tick(); } };
  run(100);
  return { robot, sent, run, say, settings, setMode: (m) => { mode = m; } };
}

test('a 1.6 board gets the wiring once, again after a change, and never while it drives', async () => {
  const { robot, sent, run, settings, setMode } = await board16();
  assert.ok(robot.canDrive && robot.canBench && robot.takesWiring && !robot.simulated);
  const wiring = sent.filter((l) => /^(wheels|hips|level) /.test(l));
  assert.deepEqual(wiring, ['wheels 1 0 0 2 1 0 585', 'hips 1 0 1500 2 1 1500 11.1', 'level 0.0']);
  run(500);
  assert.equal(sent.filter((l) => /^(wheels|hips|level) /.test(l)).length, 3, 'sent once only');
  setMode('bench');
  run(100);
  settings.wheels.left.encoderFlipped = true;
  run(200);
  assert.ok(!sent.includes('wheels 1 0 1 2 1 0 585'), 'not while the board drives');
  setMode('idle');
  run(100);
  assert.equal(sent.filter((l) => l === 'wheels 1 0 1 2 1 0 585').length, 1, 'the change goes once it is idle');
  assert.equal(sent.filter((l) => l.startsWith('hips ')).length, 1, 'only what changed');
});

test('wheels in the air: needs arming, sends bench on, then the stick as drive commands; Stop the wheels ends it', async () => {
  const { robot, sent, run, setMode } = await board16();
  assert.equal(robot.bench(true), false, 'not before the user has agreed it is safe');
  robot.armed = true;
  assert.equal(robot.bench(true), true);
  assert.equal(sent.at(-1), 'bench on');
  setMode('bench');
  robot.setDrive(0.2, -1);
  robot.setHeight(10);
  run(300);
  const drives = sent.filter((l) => l.startsWith('drive '));
  assert.ok(drives.length >= 2 && drives.length <= 4, `about 10 a second, got ${drives.length}`);
  assert.equal(drives.at(-1), 'drive 0.200 -1.000 10.0');
  robot.bench(false);
  assert.equal(sent.at(-1), 'bench off');
  assert.equal(robot.drive.speed, 0);
});

test('a board event that stopped the wheels stops the stick and is a warning', async () => {
  const { robot, say } = await board16();
  robot.setDrive(0.2, 0.5);
  say({ type: 'event', event: 'stopped', msg: 'The left wheel turned against its push: wheels off.' });
  assert.equal(robot.drive.speed, 0);
  assert.equal(robot.drive.turn, 0);
  assert.equal(robot.messages[0].kind, 'warn');
  say({ type: 'ack', cmd: 'balance', ok: true, msg: 'Hold it upright: it takes over near its balance point' });
  assert.match(robot.messages[0].text, /Hold it upright/);
});

/** A robot that keeps its own settings (v2_bringup 1.13), its board turned round: the USB socket is at its front. */
async function board113() {
  const r = await board16();
  r.sent.length = 0;
  const { robot, link } = r;
  r.say({ type: 'hello', fw: 'v2_bringup 1.13', caps: ['drive', 'own'], front: -1, level: 3, wheels: [[2, 0, 0], [1, 0, 1]], cpt: 585,
    hips: [[2, 1], [1, 0]], max: [0.2, 1.2] });
  r.tell = (more) => r.say({ type: 'state', t: 9000, q: [1, 0, 0, 0], enc: [0, 0], mot_ma: [0, 0], servo: [0, 0, 0, 0], mode: 'idle', pitch: 0, vel: 0,
    yaw_rate: 0, hip: [0, 0], duty: [0, 0], ref: [0, 0, 0], ready: 1, ...more });
  return r;
}

test('a robot with its own settings never gets the app\'s, and the saved ones stay as they were', async () => {
  const { robot, sent, settings, tell } = await board113();
  const before = JSON.stringify(settings);
  for (let i = 0; i < 20; i++) { tell({}); robot.tick(); }
  robot.syncWiring();
  assert.deepEqual(sent.filter((l) => /^(wheels|hips|level|tune) /.test(l)), []);
  assert.equal(robot.canBench, false);
  assert.deepEqual([robot.wheels.left.motor, robot.wheels.right.motor, robot.own.maxSpeed, robot.own.maxTurn], [2, 1, 0.2, 1.2]);
  assert.equal(JSON.stringify(settings), before);
});

test('its front is the USB socket: tilt, wheels and hips are turned round', async () => {
  const { robot, sent, tell } = await board113();
  const half = -7 * Math.PI / 360;                        // the board reads -7 deg: 3 is level, so it leans 10 deg to its front
  tell({ q: [Math.cos(half), 0, Math.sin(half), 0], enc: [-50, 40], ready: 0 });
  assert.ok(Math.abs(robot.view.pitch - 10) < 1e-6, `pitch ${robot.view.pitch}`);
  assert.equal(robot.view.left.counts, 40);               // left = motor 2
  assert.equal(robot.view.right.counts, 50);              // right = motor 1, whose counter runs backwards
  assert.equal(robot.view.ready, false);
  robot.armed = true;
  robot.holdWheel('right', 40);
  assert.equal(sent.at(-1), 'motor 1 40');
  robot.setHip('left', 10);
  assert.equal(sent.at(-1), 'servo 2 1389');
});

test('a lost robot tells what it was doing; another robot afterwards uses the saved wiring again', async () => {
  const { robot, tell } = await board113();
  let was = null;
  robot.on('lost', (w) => { was = w; });
  robot.armed = true;
  robot.armedFor = 'floor';
  tell({ mode: 'balancing' });
  robot.lost(new Error('gone'));
  assert.deepEqual(was, { kind: 'wifi', live: true, armedFor: 'floor', standing: true });
  assert.equal(robot.own, null);
  assert.equal(robot.wheels.left.motor, 1);
});
