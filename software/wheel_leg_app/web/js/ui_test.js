// The Test screen: check the robot part by part before it is asked to balance.
// Health, tilt, wheels (hold to run), hips (the leg servos) and the bench checks from the leg report.

import { el, fmt, signed, batteryLevel, clamp, wide } from './util.js';
import { robotPicture } from './model3d.js';

const SIDES = ['left', 'right'];
const NAME = { left: 'Left', right: 'Right' };

// From RoboCore_V2/mech/balance_bot/leg_check/REPORT.md, section "Bench checks".
const CHECKS = [
  { id: 'T0', title: 'Free swing', tool: 'limp',
    how: 'Assemble one leg (crank, rocker, leg plate, bearings, pins) and leave the servo horn screw out. Lift the leg to the top and let go.',
    pass: 'It falls to the bottom by itself, with no tight spot.' },
  { id: 'T1', title: 'Kitchen-scale push', tool: 'scale',
    how: 'Clamp the frame at the bench edge with the wheel on a kitchen scale, links level (0°). Note the scale with the servo off. Then send the leg down and note the reading again.',
    pass: 'At 0° the scale shows at least 364 g more than with the servo off. That is twice the 182 g one leg carries when standing.' },
  { id: 'T2', title: 'Holding heat', tool: 'hold0',
    how: 'Same rig, leg at 0°, pushing about 180 g on the scale for 10 minutes. Watch the current and feel the servo case.',
    pass: 'The case is warm but can be held (under about 50 °C), the leg sags less than 1 mm and the current stays steady.' },
  { id: 'T3', title: 'Full-robot hold', tool: 'hold0',
    how: 'The whole robot on its wheels, body held upright by hand or a strap, both servos at 0° for 10 minutes.',
    pass: 'The body drops less than 2 mm. No creaks, and no buzzing from the servos.' },
  { id: 'T4', title: 'Drops', tool: 'hold20',
    how: 'With the servos holding +20°, drop the robot onto a table from 1 cm, then 2 cm, then 5 cm. Look and listen after each drop.',
    pass: 'No whitening or cracks on the leg plate, crank, rocker or horn. The leg comes back to the same angle within 2°. No clicking from the servo gears.' },
  { id: 'T5', title: 'Cycling', tool: 'cycle',
    how: 'Slow up and down moves over the whole leg travel, carrying the robot’s weight. Hold the robot upright with a strap.',
    pass: 'No new play at the pins, the lock nuts are still tight and the servos are not too hot to touch.' },
  { id: 'T6', title: 'Power off', tool: '',
    how: 'While the robot stands, switch the power off.',
    pass: 'The legs fold and the robot settles on its tail skid. Nothing touches the deck or the board.' },
];

export function testTab(root, app) {
  const { robot, settings } = app;
  let p = null;                       // the live parts of the screen, while a robot is connected
  let linked = true;                  // move both legs together
  const timers = {};                  // check id -> time the 10 minutes end

  // note: a short remark after the name (upright in brackets, sideways small beside it).
  const tile = (key, value, extra, note) => el('div', { class: 'tile' },
    el('div', { class: 'k' }, key, note ? el('span', { class: 'note' }, note) : null), value, extra);
  const big = (unit) => {
    const b = el('b', {}, '–');
    return [el('div', { class: 'v' }, b, unit ? el('small', {}, ` ${unit}`) : null), b];
  };

  // ------------------------------------------------------------------ health and tilt

  function healthCard() {
    const [batV, bat] = big('V'), [driverV, driver] = big(''), [rateV, rate] = big('/s'), [tempV, temp] = big('°C');
    const meter = el('i');
    p.health = { bat, driver, rate, temp, meter, meterBox: el('div', { class: 'meter' }, meter) };
    p.health.batTile = tile('Battery', batV, p.health.meterBox);
    p.health.driverTile = tile('Motor driver', driverV);
    return el('div', { class: 'card health-card' },
      el('h2', {}, 'Health'),
      el('div', { class: 'tiles auto4' }, p.health.batTile, p.health.driverTile, tile('Readings', rateV), tile('Board', tempV)));
  }

  function tiltCard() {
    const [pitchV, pitch] = big('°'), [rollV, roll] = big('°');
    // Sideways the picture stays in view beside the tests, as tall as the screen allows.
    const picture = robotPicture({
      label: 'The robot, moving as the tilt sensor and the legs do', turn: -142, tilt: 12,
      height: (box) => (wide() ? box.clientHeight || 200 : 200),
    });
    const level = el('button', { type: 'button', class: 'quiet' }, 'Set level here');
    level.addEventListener('click', () => {
      const v = robot.view;
      const zeroed = settings.level.pitch || settings.level.roll;
      settings.level = zeroed || !v ? { pitch: 0, roll: 0 } : { pitch: v.pitch, roll: v.roll };
      app.save();
    });
    // Three short pieces, so that sideways they can stand under each other beside the picture.
    const rates = [el('span', {}), el('span', {}), el('span', {})];
    const comma = () => el('span', { class: 'sep' }, ', ');
    p.tilt = { pitch, roll, picture, level, rates };
    return el('div', { class: 'card tilt-card' },
      el('header', {}, el('h2', {}, 'Tilt'), level),
      el('figure', { class: 'stagebox' }, picture.element, el('figcaption', {}, 'Drag to look round it')),
      el('div', { class: 'tiles' },
        tile('Pitch', pitchV, null, 'nose down is +'), tile('Roll', rollV, null, 'left side up is +')),
      el('small', { class: 'turning' }, el('span', {}, 'Turning: '), rates[0], comma(), rates[1], comma(), rates[2]));
  }

  // ------------------------------------------------------------------ wheels

  function holdButton(label, sides, direction) {
    const b = el('button', { type: 'button', class: 'hold' }, label);
    const start = () => {
      if (!app.safe()) return false;
      b.classList.add('held');
      for (const s of sides) robot.holdWheel(s, direction * settings.motorSpeed);
      return true;
    };
    const end = () => {
      if (!b.classList.contains('held')) return;
      b.classList.remove('held');
      for (const s of sides) robot.releaseWheel(s);
    };
    b.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      if (start()) b.setPointerCapture?.(e.pointerId);
    });
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture', 'blur']) b.addEventListener(type, end);
    b.addEventListener('contextmenu', (e) => e.preventDefault());
    b.addEventListener('keydown', (e) => {
      if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); start(); }
    });
    b.addEventListener('keyup', end);
    p.holds.push(b);
    return b;
  }

  function wheelBox(side) {
    const counts = el('b', {}, '0'), rpm = el('b', {}, '0'), ma = el('b', {}, '0');
    const hint = el('small', { class: 'bad', hidden: true },
      'The counts go down while it drives forward. Tick “Encoder counts backwards” for this wheel under Wiring.');
    const motor = el('span', { class: 'tag' });
    p.wheel[side] = { counts, rpm, ma, hint, motor };
    return el('div', { class: 'wheel' },
      el('div', { class: 'row between' }, el('h3', {}, `${NAME[side]} wheel`), motor),
      el('div', { class: 'readings' },
        el('div', {}, counts, el('span', {}, 'counts')),
        el('div', {}, rpm, el('span', {}, 'turns/min')),
        el('div', {}, ma, el('span', {}, 'mA'))),
      el('div', { class: 'row nowrap' }, holdButton('◀ Back', [side], -1), holdButton('Forward ▶', [side], 1)),
      hint);
  }

  function wiringRow(side) {
    const c = settings.wheels[side];
    const motor = el('select', { 'aria-label': `${NAME[side]} wheel motor` },
      el('option', { value: 1 }, 'Motor 1'), el('option', { value: 2 }, 'Motor 2'));
    motor.value = c.motor;
    motor.addEventListener('change', () => {
      c.motor = Number(motor.value);
      settings.wheels[side === 'left' ? 'right' : 'left'].motor = 3 - c.motor;     // two wheels, two motors
      app.save();
      rebuild();
    });
    const box = (key, text) => {
      const input = el('input', { type: 'checkbox' });
      input.checked = !!c[key];
      input.addEventListener('change', () => { c[key] = input.checked; app.save(); });
      return el('label', { class: 'check' }, input, text);
    };
    return el('div', { class: 'stack' },
      el('div', { class: 'row between' }, el('h3', {}, `${NAME[side]} wheel`), motor),
      box('reversed', 'Forward turns it backward: reverse it'),
      box('encoderFlipped', 'Encoder counts backwards'));
  }

  function wheelsCard() {
    const speedOut = el('output', { class: 'num' }, `${settings.motorSpeed} %`);
    const speed = el('input', { type: 'range', min: 10, max: 100, step: 5, value: settings.motorSpeed, 'aria-label': 'Wheel test speed' });
    speed.addEventListener('input', () => {
      settings.motorSpeed = Number(speed.value);
      speedOut.textContent = `${settings.motorSpeed} %`;
      app.save();
    });
    const turnCounts = el('b', { class: 'num' }, '0');
    const use = el('button', { type: 'button', class: 'quiet' }, 'Use this number');
    use.addEventListener('click', () => {
      const n = Math.abs(robot.view?.left.counts ?? 0);
      if (n < 50) return app.toast('Turn the left wheel one full turn first.');
      settings.wheels.countsPerTurn = n;
      app.save();
      p.perTurn.textContent = n;
      app.toast(`Saved: ${n} counts for one turn.`);
    });
    const byHand = robot.simulated ? el('button', { type: 'button', class: 'quiet' }, 'Turn it for me (simulator)') : null;
    byHand?.addEventListener('click', () => {
      robot.zeroWheel('left');
      robot.send(`turnwheel ${settings.wheels.left.motor}`);
    });
    p.turnCounts = turnCounts;
    p.perTurn = el('b', { class: 'num' }, settings.wheels.countsPerTurn);
    const set = el('fieldset', { class: 'plain' },
      el('div', { class: 'row nowrap' }, el('span', {}, 'Speed'), el('div', { class: 'grow' }, speed), speedOut),
      wheelBox('left'), wheelBox('right'),
      el('div', { class: 'row nowrap' }, holdButton('◀ Both back', SIDES, -1), holdButton('Both forward ▶', SIDES, 1)),
      el('div', { class: 'row' },
        el('button', { type: 'button', class: 'quiet', onclick: () => SIDES.forEach((s) => robot.zeroWheel(s)) }, 'Set counts to zero')),
      robot.own ? el('small', {}, 'This robot’s board knows its own wiring, so there is nothing to set here.') : null,
      robot.own ? null : el('details', {}, el('summary', {}, 'Measure the counts for one turn'),
        el('div', { class: 'stack' },
          el('ol', {},
            el('li', {}, 'Mark the left tyre and press “Set counts to zero”.'),
            el('li', {}, 'Turn the left wheel by hand exactly one full turn.'),
            el('li', {}, 'Save the number. The speed readings use it.')),
          el('p', {}, 'Left wheel now: ', turnCounts, ' counts. Saved for one turn: ', p.perTurn, '.'),
          el('div', { class: 'row' }, use, byHand))),
      robot.own ? null : el('details', {}, el('summary', {}, 'Wiring'),
        el('div', { class: 'stack' },
          el('small', {}, 'Which motor is on which side, and which way round. The app remembers this in this browser.'),
          wiringRow('left'), wiringRow('right'))));
    p.sets.push(set);
    return el('div', { class: 'card' },
      el('h2', {}, 'Wheels'),
      el('p', { class: 'note' }, 'Hold a button to run a wheel; let go to stop. “Forward” should roll the robot forward.'),
      set);
  }

  // ------------------------------------------------------------------ hips

  function moveHip(side, degrees) {
    if (!app.safe()) return false;
    for (const s of linked ? SIDES : [side]) robot.setHip(s, degrees);
    return true;
  }

  function hipRow(side) {
    const h = settings.hips;
    const slider = el('input', { type: 'range', min: h.min, max: h.max, step: 1, value: 0, 'aria-label': `${NAME[side]} hip angle` });
    const out = el('output', {}, 'limp');
    slider.addEventListener('input', () => {
      if (!moveHip(side, Number(slider.value))) slider.value = robot.hipTarget[side] ?? 0;
    });
    p.hip[side] = { slider, out };
    return el('div', { class: 'hip' }, el('span', {}, `${NAME[side]} hip`), slider, out);
  }

  function servoRow(side) {
    const c = settings.hips[side];
    const resend = () => {
      app.save();
      if (robot.hipNow[side] != null) { robot.hipSent[side] = null; robot.sendHip(side, robot.hipNow[side]); }
    };
    const channel = el('select', { 'aria-label': `${NAME[side]} hip servo socket` },
      [1, 2, 3, 4].map((n) => el('option', { value: n }, `Servo ${n}`)));
    channel.value = c.servo;
    channel.addEventListener('change', () => {
      robot.limpHip(side);
      c.servo = Number(channel.value);
      app.save();
    });
    const reversed = el('input', { type: 'checkbox' });
    reversed.checked = c.reversed;
    reversed.addEventListener('change', () => { c.reversed = reversed.checked; resend(); });
    const centre = el('input', { type: 'number', min: 1000, max: 2000, step: 5, value: c.centre, 'aria-label': `${NAME[side]} hip centre` });
    const setCentre = (v) => {
      c.centre = clamp(Math.round(v) || 1500, 1000, 2000);
      centre.value = c.centre;
      resend();
    };
    centre.addEventListener('change', () => setCentre(Number(centre.value)));
    return el('div', { class: 'stack' },
      el('div', { class: 'row between' }, el('h3', {}, `${NAME[side]} hip`), channel),
      el('label', { class: 'check' }, reversed, 'A longer pulse moves the body down: reverse it'),
      el('div', { class: 'row nowrap' }, el('span', { class: 'grow' }, 'Centre, when the links are level'),
        el('button', { type: 'button', class: 'quiet', 'aria-label': 'Centre down 5', onclick: () => setCentre(c.centre - 5) }, '−'),
        centre,
        el('button', { type: 'button', class: 'quiet', 'aria-label': 'Centre up 5', onclick: () => setCentre(c.centre + 5) }, '+')));
  }

  function hipsCard() {
    const h = settings.hips;
    const both = el('input', { type: 'checkbox' });
    both.checked = linked;
    both.addEventListener('change', () => { linked = both.checked; });
    const preset = (name, degrees) => el('button', { type: 'button', onclick: () => moveHip('left', degrees) || undefined },
      name, el('small', {}, signed(degrees, 0) + '°'));
    const perDegree = el('input', { type: 'number', min: 5, max: 20, step: 0.1, value: h.usPerDeg, 'aria-label': 'Pulse change for one degree' });
    perDegree.addEventListener('change', () => {
      h.usPerDeg = clamp(Number(perDegree.value) || 11.1, 5, 20);
      perDegree.value = h.usPerDeg;
      app.save();
    });
    const limit = (key) => {
      const input = el('input', { type: 'number', min: -40, max: 40, step: 1, value: h[key], 'aria-label': `Hip ${key} angle` });
      input.addEventListener('change', () => {
        h[key] = key === 'min' ? clamp(Number(input.value), -40, -5) : clamp(Number(input.value), 5, 40);
        app.save();
        rebuild();
      });
      return input;
    };
    const set = el('fieldset', { class: 'plain' },
      el('label', { class: 'check' }, both, 'Move both legs together'),
      hipRow('left'), hipRow('right'),
      el('div', { class: 'presets' }, preset('Low', h.min), preset('Level', 0), preset('Stand', 20), preset('High', h.max)),
      el('div', { class: 'row' },
        el('button', { type: 'button', onclick: () => SIDES.forEach((s) => robot.limpHip(s)) }, 'Make both limp')),
      el('details', {}, el('summary', {}, 'Servo set-up'),
        el('div', { class: 'stack' },
          el('small', {}, 'Set each hip so that 0° puts its two links level. Pulses are in microseconds.'),
          robot.own ? null : servoRow('left'), robot.own ? null : servoRow('right'),
          el('div', { class: 'row between' }, el('span', {}, 'Pulse change for one degree'), perDegree),
          el('div', { class: 'row between' }, el('span', {}, 'Lowest and highest angle'), el('span', { class: 'row nowrap' }, limit('min'), limit('max'))))));
    p.sets.push(set);
    return el('div', { class: 'card' },
      el('h2', {}, 'Hips'),
      el('p', { class: 'note' }, 'The two servos that raise and lower the body. Angles are those of the links: 0° is level, + lifts the body.'),
      set);
  }

  // ------------------------------------------------------------------ bench checks

  function checkTool(check) {
    const hold = (degrees) => el('button', { type: 'button', onclick: () => {
      if (app.safe()) SIDES.forEach((s) => robot.setHip(s, degrees));
    } }, `Hold both legs at ${signed(degrees, 0)}°`);
    const timer = () => {
      const out = el('b', { class: 'num' }, '10:00');
      const b = el('button', { type: 'button' }, 'Start 10 minutes');
      b.addEventListener('click', () => {
        if (timers[check.id]) delete timers[check.id];
        else timers[check.id] = Date.now() + 600000;
      });
      p.timers[check.id] = { out, b };
      return el('div', { class: 'row' }, b, out);
    };
    if (check.tool === 'limp') {
      return el('div', { class: 'row' },
        el('button', { type: 'button', onclick: () => SIDES.forEach((s) => robot.limpHip(s)) }, 'Make both legs limp'));
    }
    if (check.tool === 'hold0') {
      return el('div', { class: 'stack' }, el('div', { class: 'row' }, hold(0)), timer(),
        el('small', {}, 'Keep this screen on. If it sleeps, the robot stops holding.'));
    }
    if (check.tool === 'hold20') return el('div', { class: 'row' }, hold(20));
    if (check.tool === 'scale') {
      const sc = settings.scale;
      const result = el('p', {});
      const show = () => {
        const off = Number(sc.off), on = Number(sc.on);
        if (!Number.isFinite(off) || !Number.isFinite(on) || sc.off === '' || sc.on === '' || sc.off == null || sc.on == null) {
          result.textContent = 'Type both readings to see the result.';
          result.className = 'note';
          return;
        }
        const extra = on - off;
        result.textContent = `Extra push: ${fmt(extra)} g. ${extra >= 364 ? 'That passes (364 g or more).' : 'That is under 364 g: the servo is too weak for comfort.'}`;
        result.className = extra >= 364 ? 'good' : 'bad';
      };
      const reading = (key, label) => {
        const input = el('input', { type: 'number', inputmode: 'decimal', min: 0, max: 5000, step: 1, value: sc[key] ?? '', 'aria-label': label });
        input.addEventListener('input', () => { sc[key] = input.value; app.save(); show(); });
        return el('div', { class: 'row between' }, el('span', {}, label), el('span', { class: 'row nowrap' }, input, 'g'));
      };
      const leg = el('select', { 'aria-label': 'Leg under test' }, el('option', { value: 'left' }, 'Left leg'), el('option', { value: 'right' }, 'Right leg'));
      leg.value = sc.leg ?? 'left';
      leg.addEventListener('change', () => { sc.leg = leg.value; app.save(); });
      const step = (text, by) => el('button', { type: 'button', onclick: () => {
        if (!app.safe()) return;
        robot.setHip(leg.value, by == null ? 0 : (robot.hipTarget[leg.value] ?? 0) + by);
      } }, text);
      show();
      return el('div', { class: 'stack' },
        el('div', { class: 'row' }, leg, step('To 0°'), step('Down 10°', 10), step('Up 10°', -10),
          el('button', { type: 'button', onclick: () => robot.limpHip(leg.value) }, 'Servo off')),
        reading('off', 'Scale with the servo off'), reading('on', 'Scale while it pushes at 0°'), result);
    }
    if (check.tool === 'cycle') {
      const count = el('input', { type: 'number', min: 1, max: 1000, step: 1, value: 200, 'aria-label': 'Number of moves' });
      const out = el('b', { class: 'num' }, '');
      const b = el('button', { type: 'button' }, 'Start');
      b.addEventListener('click', () => {
        if (robot.cycle) return robot.stopCycle();
        if (app.safe()) robot.startCycle(clamp(Math.round(Number(count.value)) || 200, 1, 1000), settings.hips.min, settings.hips.max);
      });
      p.cycle = { b, out };
      return el('div', { class: 'stack' },
        el('div', { class: 'row' }, count, 'moves', b, out),
        el('small', {}, `Both legs go between ${signed(settings.hips.min, 0)}° and ${signed(settings.hips.max, 0)}°, about ` +
          `${Math.round(2 * (settings.hips.max - settings.hips.min) / 25)} s for each move down and up. ` +
          'Keep this screen on. If it sleeps, the cycling stops.'));
    }
    return null;
  }

  function checkRow(check) {
    const saved = () => settings.checks[check.id] ?? {};
    const tag = el('span', { class: 'tag' });
    const note = el('input', { type: 'text', placeholder: 'Note (what you saw)', value: saved().note ?? '', 'aria-label': `${check.id} note` });
    const paint = () => {
      const r = saved().result;
      tag.textContent = r === 'pass' ? 'Pass' : r === 'fail' ? 'Fail' : 'Not done';
      tag.className = `tag ${r ?? ''}`;
    };
    const mark = (result) => {
      settings.checks[check.id] = { ...saved(), result, note: note.value, at: new Date().toISOString() };
      if (!result) delete settings.checks[check.id];
      app.save();
      paint();
    };
    note.addEventListener('change', () => { if (saved().result) mark(saved().result); });
    paint();
    return el('details', {},
      el('summary', {}, `${check.id}  ${check.title}`, tag),
      el('div', { class: 'stack' },
        el('p', {}, el('b', {}, 'Do: '), check.how),
        el('p', {}, el('b', {}, 'Pass when: '), check.pass),
        checkTool(check),
        note,
        el('div', { class: 'row' },
          el('button', { type: 'button', onclick: () => mark('pass') }, 'Pass'),
          el('button', { type: 'button', onclick: () => mark('fail') }, 'Fail'),
          el('button', { type: 'button', class: 'link', onclick: () => { note.value = ''; mark(''); } }, 'Clear'))));
  }

  function checksCard() {
    const set = el('fieldset', { class: 'plain' }, CHECKS.map(checkRow));
    p.sets.push(set);
    return el('div', { class: 'card' },
      el('h2', {}, 'Bench checks'),
      el('p', { class: 'note' }, 'The seven leg checks from the design report, in order. T0 and T1 need only one leg and one side plate. Results stay in this browser.'),
      set);
  }

  // ------------------------------------------------------------------ the screen

  function rebuild() {
    p = { for: robot.link, holds: [], sets: [], wheel: {}, hip: {}, timers: {} };
    p.busy = el('p', { class: 'callout', hidden: true }, robot.own ? 'The robot is balancing. Stop it on the Drive screen to use these tests.' : 'The robot is balancing. Park it on the Drive screen to use these tests.');
    // Upright the cards run down the page (Health, Tilt, Wheels, Hips, Bench checks; the style sheet orders them).
    // Sideways the Tilt card with the robot stays on the left while the other cards scroll on the right.
    root.classList.add('bench');
    // The "robot is balancing" note leads the tests: upright it is first on the page, sideways it tops the right column.
    root.replaceChildren(
      el('div', { class: 'bench-side' }, tiltCard()),
      el('div', { class: 'bench-main' }, p.busy, healthCard(), wheelsCard(), hipsCard(), checksCard()));
  }

  function render() {
    if (robot.status !== 'live') {
      p = null;
      root.classList.remove('bench');
      root.replaceChildren(el('div', { class: 'card' },
        el('h2', {}, 'Test'),
        el('p', {}, 'Connect a robot to test its battery, tilt sensor, wheels and leg servos one at a time.'),
        el('div', { class: 'row' }, el('button', { class: 'primary', type: 'button', onclick: () => app.go('robot') }, 'Connect a robot'))));
    } else if (!p || p.for !== robot.link) rebuild();
  }

  robot.on('stop', () => p?.holds.forEach((b) => b.classList.remove('held')));

  function update(view) {
    if (!p || !view) return;
    const busy = ['starting', 'balancing', 'parking'].includes(view.mode);
    p.busy.hidden = !busy;
    for (const set of p.sets) set.disabled = busy;

    const h = p.health, level = batteryLevel(view.bat);
    h.bat.textContent = fmt(view.bat, 2);
    h.meter.style.width = `${Math.round(level * 100)}%`;
    h.meterBox.classList.toggle('low', view.bat < 3.5);
    h.batTile.classList.toggle('alert', view.bat < 3.4);
    h.driver.textContent = view.fault ? 'FAULT' : 'OK';
    h.driverTile.classList.toggle('alert', view.fault);
    h.rate.textContent = fmt(view.hz);
    h.temp.textContent = fmt(view.temp);

    const zero = settings.level, pitch = view.pitch - zero.pitch, roll = view.roll - zero.roll;
    p.tilt.pitch.textContent = signed(pitch, 1);
    p.tilt.roll.textContent = signed(roll, 1);
    p.tilt.level.textContent = zero.pitch || zero.roll ? 'Clear level' : 'Set level here';
    p.tilt.rates[0].textContent = `${signed(view.gyr[1], 0)}°/s nose`;
    p.tilt.rates[1].textContent = `${signed(view.gyr[0], 0)}°/s side`;
    p.tilt.rates[2].textContent = `${signed(view.gyr[2], 0)}°/s spin`;
    const resting = view.mode === 'test' || ((view.mode === 'idle' || view.mode === 'fallen') && Math.abs(view.pitch) < 8);
    const turns = 2 * Math.PI / robot.wheels.countsPerTurn;
    p.tilt.picture.draw({
      pitch, roll: resting ? roll : 0, hip: [view.hip[0] ?? 20, view.hip[1] ?? view.hip[0] ?? 20], onStand: resting,
      wheel: [(view.left.counts + robot.zero.left) * turns, (view.right.counts + robot.zero.right) * turns],
    });

    for (const side of SIDES) {
      const w = p.wheel[side], r = view[side], asked = robot.held[side] ?? 0;
      w.counts.textContent = r.counts;
      w.rpm.textContent = signed(r.rpm, 0);
      w.ma.textContent = fmt(r.ma);
      w.motor.textContent = `motor ${robot.wheels[side].motor}`;
      if (asked && Math.sign(asked) * r.rpm < -5) w.hint.hidden = false;
      else if (asked && Math.sign(asked) * r.rpm > 5) w.hint.hidden = true;
      const hip = p.hip[side], target = robot.hipTarget[side];
      hip.out.textContent = target == null ? 'limp' : `${signed(robot.hipNow[side] ?? target, 0)}°`;
      if (target != null && document.activeElement !== hip.slider) hip.slider.value = target;
    }
    p.turnCounts.textContent = Math.abs(view.left.counts);

    for (const [id, t] of Object.entries(p.timers)) {
      const left = timers[id] ? Math.max(0, timers[id] - Date.now()) : 600000;
      t.out.textContent = `${Math.floor(left / 60000)}:${String(Math.floor(left / 1000) % 60).padStart(2, '0')}`;
      t.b.textContent = timers[id] ? 'Stop the clock' : 'Start 10 minutes';
      if (timers[id] && !left) {
        delete timers[id];
        robot.send('beep 1760 500');
        app.toast(`${id}: the 10 minutes are up.`);
      }
    }
    if (p.cycle) {
      const c = robot.cycle;
      p.cycle.b.textContent = c ? 'Stop' : 'Start';
      if (c) p.cycle.out.textContent = `${c.done} of ${c.total}`;
    }
  }

  return { render, update };
}
