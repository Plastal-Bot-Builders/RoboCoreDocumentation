// The Drive screen: stand the robot up, drive it with a stick, change its height, and watch how it copes.
// It needs a robot that understands the drive commands: the simulated robot, or the real one with firmware
// v2_bringup 1.6 or later, which also has "Wheels in the air": the stick turns the wheels, with no balancing.
// A robot with settings of its own (robot.own, v2_bringup 1.13) stands with its legs level: no height, no parking.

import { el, fmt, signed, clamp, wide, pointIn } from './util.js';
import { drawPath } from './drawing.js';
import { robotPicture } from './model3d.js';
import { Strip } from './charts.js';
import { MODEL, baseHeight } from './physics.js';

const MODES = {
  idle: ['Resting', ''], starting: ['Standing up…', 'busy'], balancing: ['Balancing', 'live'],
  parking: ['Parking…', 'busy'], fallen: ['Fallen. Motors off', 'bad'], bench: ['Wheels in the air', 'live'],
};
const STEERED = new Set(['balancing', 'bench']);   // the modes in which the stick does something
const SPEEDS = [0.1, 0.2, 0.3], OWN_SPEEDS = [0.1, 0.15, 0.2];
const DEAD = 0.12;                    // the middle of the stick does nothing

export function driveTab(root, app) {
  const { robot, settings } = app;
  let p = null;
  const stick = { x: 0, y: 0 };       // -1..1: x right, y up
  const keys = new Set();

  function applyStick() {
    const shape = (v) => (Math.abs(v) < DEAD ? 0 : Math.sign(v) * (Math.abs(v) - DEAD) / (1 - DEAD));
    // Right on the stick turns right, which is a negative turn rate (left is +).
    const own = robot.own;
    robot.setDrive(shape(stick.y) * (own ? Math.min(settings.ownSpeed, own.maxSpeed) : settings.driveSpeed), -shape(stick.x) * (own?.maxTurn ?? MODEL.maxTurn));
    if (p) p.knob.style.transform = `translate(${stick.x * p.reach}px, ${-stick.y * p.reach}px)`;
  }

  function stickPad() {
    const knob = el('div', { class: 'knob' });
    const pad = el('div', { class: 'stick off', role: 'application', tabindex: 0,
      'aria-label': 'Drive stick. Up is forward, sideways turns. Arrow keys work too.' }, knob);
    const move = (e) => {
      const at = pointIn(pad, e);
      p.reach = at.w / 2 - 34;
      let x = (at.x - at.w / 2) / p.reach, y = -(at.y - at.h / 2) / p.reach;
      const far = Math.hypot(x, y);
      if (far > 1) { x /= far; y /= far; }
      stick.x = x; stick.y = y;
      applyStick();
    };
    const centre = () => {
      pad.dataset.held = '';
      stick.x = stick.y = 0;
      applyStick();
    };
    pad.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      if (!STEERED.has(robot.view?.mode)) {
        return app.toast(robot.canBench ? 'Start balancing, or lift it and press Wheels in the air.' : 'Start balancing first.');
      }
      pad.setPointerCapture?.(e.pointerId);
      pad.dataset.held = '1';
      move(e);
    });
    pad.addEventListener('pointermove', (e) => { if (pad.dataset.held) move(e); });
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) pad.addEventListener(type, centre);
    pad.addEventListener('contextmenu', (e) => e.preventDefault());
    p.knob = knob;
    p.pad = pad;
    p.reach = 50;
    return pad;
  }

  function chart(title, legend, options) {
    const canvas = el('canvas', { 'aria-label': `${title}, last 10 seconds` });
    const strip = new Strip(canvas, options);
    p.charts.push(strip);
    return [strip, el('div', { class: 'chart' },
      el('div', { class: 'legend' }, el('b', {}, title),
        el('span', {}, legend.map(([text, colour, dash]) =>
          el('span', {}, el('i', { class: dash ? 'dash' : '', style: `border-color: var(--${colour}); margin-left: 10px` }), text)))),
      canvas)];
  }

  function build() {
    p = { for: robot.link, charts: [] };
    const dot = el('span', { class: 'dot' }), word = el('span', {}, 'Resting');
    const main = el('button', { type: 'button', class: 'primary' }, 'Start balancing');
    main.addEventListener('click', () => {
      const mode = robot.view?.mode;
      if (mode === 'balancing' || mode === 'starting') robot.balance(false);
      else if (mode === 'bench') robot.bench(false);
      else if ((mode === 'idle' || mode === 'fallen') && app.safe(robot.own ? 'floor' : 'bench')) robot.balance(true);
    });
    // Wheels in the air: a first check of the real robot, held up or on a stand, before it balances.
    const air = robot.canBench ? el('button', { type: 'button' }, 'Wheels in the air') : null;
    air?.addEventListener('click', () => {
      const mode = robot.view?.mode;
      if ((mode === 'idle' || mode === 'fallen') && app.safe()) robot.bench(true);
    });
    // Upright the picture is a band across the card; in the rail layout it fills the middle of the cockpit.
    const side = robotPicture({
      label: 'The robot, seen from behind as it drives', turn: -24, tilt: 15,
      height: (box) => (wide() ? box.clientHeight || 210 : 210), shift: () => (wide() ? 0 : -0.16),
    });
    const map = el('canvas', { 'aria-label': 'Where the robot has driven, from above' });
    const value = (key, unit) => {
      const b = el('b', {}, '–');
      return [b, el('div', { class: 'tile' }, el('div', { class: 'k' }, `${key} ${unit}`), el('div', { class: 'v' }, b))];
    };
    const [speed, speedTile] = value('Speed', 'm/s'), [tilt, tiltTile] = value('Tilt', '°');
    const [height, heightTile] = value('Height', 'mm'), [effort, effortTile] = value('Motors', '%');

    const top = el('div', { class: 'seg', role: 'group', 'aria-label': 'Top speed' },
      (robot.own ? OWN_SPEEDS : SPEEDS).map((v) => {
        const key = robot.own ? 'ownSpeed' : 'driveSpeed';
        const b = el('button', { type: 'button', 'aria-pressed': String(v === settings[key]) }, v.toFixed(robot.own ? 2 : 1));
        b.addEventListener('click', () => {
          settings[key] = v;
          app.save();
          for (const other of top.children) other.setAttribute('aria-pressed', String(other === b));
        });
        return b;
      }));
    const h = settings.hips;
    const tall = el('output', { class: 'num' });
    const heightSlider = el('input', { type: 'range', min: h.min, max: h.max, step: 1, value: robot.drive.hip, 'aria-label': 'Body height' });
    const setHeight = (degrees) => {
      robot.setHeight(clamp(degrees, h.min, h.max));
      heightSlider.value = robot.drive.hip;
      tall.textContent = `${fmt(baseHeight(robot.drive.hip))} mm`;
    };
    heightSlider.addEventListener('input', () => setHeight(Number(heightSlider.value)));
    setHeight(robot.drive.hip);

    const shove = (text, force, times = 1) => el('button', { type: 'button', onclick: () => {
      if (robot.view?.mode !== 'balancing') return app.toast('Start balancing first.');
      for (let i = 0; i < times; i++) setTimeout(() => robot.send(`push ${force}`), i * 90);
    } }, text);

    const [tiltChart, tiltBox] = chart('Tilt, °', [['tilt', 'info']], { series: [{ colour: 'info' }], min: -10, max: 10 });
    const [speedChart, speedBox] = chart('Speed, m/s', [['speed', 'info'], ['asked', 'muted', true]],
      { series: [{ colour: 'info' }, { colour: 'muted', dash: true }], min: -0.35, max: 0.35, digits: 2 });
    const [effortChart, effortBox] = chart('Motors, %', [['left', 'info'], ['right', 'yellow-deep']],
      { series: [{ colour: 'info' }, { colour: 'deep' }], min: -100, max: 100, digits: 0 });

    Object.assign(p, { dot, word, main, air, side, map, speed, tilt, height, effort, effortTile, tiltChart, speedChart, effortChart });
    root.classList.add('cockpit');
    // The cards that only some robots get are null for the others: leave those out (a bare null shows as "null").
    root.replaceChildren(...[
      el('div', { class: 'card cockpit-view' },
        el('div', { class: 'row between drive-head' },
          el('span', { class: 'mode' }, dot, word, robot.simulated ? el('span', { class: 'tag sim' }, 'Simulated') : null),
          el('span', { class: 'row' }, air, main)),
        el('div', { class: 'views' },
          el('figure', { class: 'stagebox' }, side.element, el('figcaption', {}, 'Drag to look round it')),
          el('figure', { class: 'inset' }, map, el('figcaption', {}, 'From above'))),
        el('div', { class: 'tiles four' }, speedTile, tiltTile, heightTile, effortTile)),
      el('div', { class: 'card cockpit-pad' },
        el('div', { class: 'pad-row' },
          el('div', { class: 'stack drive-set' },
            el('div', { class: 'field' }, el('span', {}, 'Top speed, m/s'), top),
            robot.own ? null : el('div', { class: 'field' }, el('span', {}, 'Height'), heightSlider,
              el('div', { class: 'row between' }, tall,
                el('button', { type: 'button', class: 'quiet', onclick: () => setHeight(MODEL.standHip) }, 'Standing height')))),
          stickPad()),
        el('small', { class: 'hint' }, 'Stick up drives forward, sideways turns. Let go and the robot stops where it is.',
          el('span', { class: 'desk-only' }, ' On the keyboard: the arrow keys, or W A S D.'))),
      robot.simulated ? el('div', { class: 'card' },
        el('header', {}, el('h2', {}, 'Try to tip it'), el('span', { class: 'tag sim' }, 'Simulator only')),
        el('div', { class: 'row' }, shove('Push from behind', 1.5), shove('Push from the front', -1.5), shove('Knock it over', 5, 3))) : null,
      robot.own ? el('div', { class: 'card' },
        el('header', {}, el('h2', {}, 'How to start')),
        el('ol', { class: 'steps' },
          el('li', {}, 'Lay the robot down and leave it still until its light is blue.'),
          el('li', {}, 'Press Start balancing, then hold the robot upright. Its light is yellow.'),
          el('li', {}, 'Let go when the light turns green. Now the stick drives it.'),
          el('li', {}, 'To finish, hold the robot first, then press Stop balancing.')),
        el('small', {}, 'If the app loses the robot, it stops where it is and keeps standing. The USER button on the robot switches it off.')) : null,
      robot.canBench ? el('div', { class: 'card' },
        el('header', {}, el('h2', {}, 'First time on the real robot')),
        el('ol', { class: 'steps' },
          el('li', {}, 'Lift it so both wheels are off the table and press Wheels in the air. Stick up should turn both ' +
            'wheels forward, stick right should turn the left wheel forward and the right one back, and the height ' +
            'slider moves both legs. A wheel that goes the wrong way: fix it under Wiring on the Test screen first.'),
          el('li', {}, 'Hold-and-tilt: still in the air, press Start balancing and hold the body upright. Tip it a ' +
            'little forward: both wheels should spin forward, and back the other way. It stops itself when the wheels ' +
            'run fast for half a second, which is right in the air.'),
          el('li', {}, 'Only then on the floor: hold it upright, press Start balancing, and let go gently once it holds. ' +
            'Stop on the top bar cuts everything.'))) : null,
      el('div', { class: 'card charts' },
        el('header', {}, el('h2', {}, 'Last 10 seconds'),
          el('button', { type: 'button', class: 'quiet', onclick: () => robot.clearPath() }, 'Clear the path')),
        tiltBox, speedBox, effortBox),
    ].filter(Boolean));
  }

  function message(title, text, ...buttons) {
    p = null;
    root.classList.remove('cockpit');
    root.replaceChildren(el('div', { class: 'card' }, el('h2', {}, title), el('p', {}, text), el('div', { class: 'row' }, buttons)));
  }

  const useSim = (label, primary) => el('button', { type: 'button', class: primary ? 'primary' : '', onclick: async () => {
    if (robot.status !== 'off') robot.disconnect();
    await app.connect('sim');
  } }, label);

  function render() {
    const lost = app.retrying();
    if (lost && robot.status !== 'live') {
      message('Getting back to the robot…', lost.was.standing
        ? 'The link was lost. The robot stops where it is and keeps standing by itself. To switch it off, hold it and press USER on it.'
        : 'The link was lost. Stay near the robot and keep this phone or computer on its Wi-Fi.',
        el('button', { type: 'button', onclick: () => app.leave() }, 'Stop trying'));
    } else if (robot.status !== 'live') {
      message('Drive',
        'Stand the robot up, drive it with a stick and change its height. It works with the simulated robot, and with ' +
        'the real one once its board runs v2_bringup 1.6 or later.',
        useSim('Use the simulated robot', true),
        el('button', { type: 'button', onclick: () => app.go('robot') }, 'Connect a robot'));
    } else if (!robot.canDrive) {
      message('This robot can’t balance yet',
        `Its board runs ${robot.hello?.fw ?? 'an older v2_bringup'}, which has no balance control. ` +
        'Use the Test screen with it now. The Drive screen works with it once v2_bringup 1.6 or later is on the board.',
        el('button', { type: 'button', class: 'primary', onclick: () => app.go('test') }, 'Go to Test'),
        useSim('Switch to the simulated robot'));
    } else if (!p || p.for !== robot.link) build();
  }

  // Arrow keys and W A S D drive too, for a computer.
  const KEYS = { ArrowUp: [0, 1], w: [0, 1], ArrowDown: [0, -1], s: [0, -1], ArrowLeft: [-1, 0], a: [-1, 0], ArrowRight: [1, 0], d: [1, 0] };
  const fromKeys = () => {
    let x = 0, y = 0;
    for (const k of keys) { x += KEYS[k][0]; y += KEYS[k][1]; }
    stick.x = clamp(x, -1, 1); stick.y = clamp(y, -1, 1);
    applyStick();
  };
  document.addEventListener('keydown', (e) => {
    if (!p || root.hidden || !KEYS[e.key] || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    e.preventDefault();
    if (!STEERED.has(robot.view?.mode)) return;
    keys.add(e.key);
    fromKeys();
  });
  document.addEventListener('keyup', (e) => {
    if (keys.delete(e.key)) fromKeys();
  });
  robot.on('stop', () => { keys.clear(); stick.x = stick.y = 0; if (p) applyStick(); });

  // Every reading goes into the charts, also while the screen is slow to redraw.
  robot.on('state', (view) => {
    if (!p || view.speed == null) return;
    const t = view.t / 1000, duty = view.duty ?? [0, 0];
    p.tiltChart.push(t, [view.pitch]);
    p.speedChart.push(t, [view.speed, view.ask?.[0] ?? null]);
    p.effortChart.push(t, [duty[0] * 100, duty[1] * 100]);
  });

  const follow = { heading: 0, t: null };     // where the 3D camera is looking from, turning after the robot

  function update(view) {
    if (!p || !view || view.speed == null) return;
    const [text, kind] = MODES[view.mode] ?? [view.mode, ''];
    p.word.textContent = text;
    p.dot.className = `dot ${kind}`;
    const m = view.mode;
    const real = !robot.simulated;
    if (m === 'starting' && real) p.word.textContent = 'Hold it upright…';
    const own = !!robot.own, still = own && !view.ready && m !== 'starting' && m !== 'balancing';
    if (still) p.word.textContent = 'Lay it still first';
    else if (own && m === 'idle') p.word.textContent = 'Ready';
    p.main.textContent = m === 'balancing' ? (own ? 'Stop balancing' : 'Park') : m === 'bench' ? 'Stop the wheels' : m === 'fallen' ? 'Stand it up again'
      : m === 'idle' ? 'Start balancing' : m === 'starting' && real ? 'Cancel' : 'Wait…';
    p.main.disabled = still || m === 'parking' || (m === 'starting' && !real);
    p.main.classList.toggle('primary', !STEERED.has(m));
    if (p.air) p.air.disabled = !(m === 'idle' || m === 'fallen');
    p.pad.classList.toggle('off', !STEERED.has(m));
    if (!STEERED.has(m) && (stick.x || stick.y)) { keys.clear(); stick.x = stick.y = 0; applyStick(); }

    const perTurn = robot.wheels.countsPerTurn;
    const counts = (view.left.counts + robot.zero.left + view.right.counts + robot.zero.right) / 2;
    // The camera stays behind the robot but comes round slowly, so a turn shows before the view catches up.
    const at = robot.pose, dt = clamp((view.t - (follow.t ?? view.t)) / 1000, 0, 0.25);
    let gap = (at.heading - follow.heading) % (2 * Math.PI);
    if (gap > Math.PI) gap -= 2 * Math.PI; else if (gap < -Math.PI) gap += 2 * Math.PI;
    follow.heading = Math.abs(gap) > 2.5 ? at.heading : follow.heading + gap * (1 - Math.exp(-dt / 0.5));
    follow.t = view.t;
    const turns = 2 * Math.PI / perTurn;
    p.side.draw({
      pitch: view.pitch, hip: [view.hip[0] ?? MODEL.standHip, view.hip[1] ?? view.hip[0] ?? MODEL.standHip],
      onStand: (m === 'idle' || m === 'fallen') && Math.abs(view.pitch) < 8,
      wheel: [(view.left.counts + robot.zero.left) * turns, (view.right.counts + robot.zero.right) * turns],
      heading: at.heading - follow.heading, travel: counts / perTurn * 2 * Math.PI * MODEL.wheelRadius,
    }, [at.x * 1000, at.y * 1000, Math.PI / 2 - follow.heading]);
    drawPath(p.map, { path: robot.path, pose: robot.pose }, 92);

    const duty = view.duty ?? [0, 0], hard = Math.max(Math.abs(duty[0]), Math.abs(duty[1]));
    p.speed.textContent = signed(view.speed, 2);
    p.tilt.textContent = signed(view.pitch, 1);
    p.height.textContent = fmt(baseHeight(view.hip[0] ?? MODEL.standHip));
    p.effort.textContent = fmt(hard * 100);
    p.effortTile.classList.toggle('alert', hard > 0.95);

    for (const c of p.charts) c.draw();
  }

  return { render, update };
}
