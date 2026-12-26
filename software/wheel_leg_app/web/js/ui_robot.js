// The Robot screen: connect to a robot over its own Wi-Fi, or start the simulated one.

import { el, fmt } from './util.js';
import { defaultHost, wifiBlocked } from './link.js';

export function robotTab(root, app) {
  const { robot, settings } = app;
  let live = {};
  const typed = { host: defaultHost(), key: settings.wifiKey, remember: !!settings.wifiKey };   // kept while the page is open

  function connectCard() {
    const device = app.layout()?.desk ? 'computer' : 'phone';      // the words follow what the app runs on
    const blocked = wifiBlocked();
    if (blocked) {
      return el('div', { class: 'card' }, el('h2', {}, 'Connect over Wi-Fi'), el('p', { class: 'callout' }, blocked));
    }
    const key = el('input', {
      type: 'password', inputmode: 'numeric', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', value: typed.key,
      'aria-label': 'Robot Wi-Fi password',
    });
    const host = el('input', { type: 'text', autocapitalize: 'off', spellcheck: 'false', value: typed.host, 'aria-label': 'Robot address' });
    const remember = el('input', { type: 'checkbox' });
    remember.checked = typed.remember;
    const form = el('form', { class: 'stack' },
      el('label', { class: 'field' }, el('span', {}, `Robot Wi-Fi password (the same one the ${device} used to join)`), key),
      el('label', { class: 'check' }, remember, `Remember it on this ${device}`),
      el('div', { class: 'row' }, el('button', { class: 'primary', type: 'submit' }, 'Connect')),
      el('details', {}, el('summary', {}, 'Robot address'),
        el('div', { class: 'stack' }, host, el('small', {}, 'Leave this alone unless the robot is on another network.'))),
    );
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      Object.assign(typed, { host: host.value.trim() || defaultHost(), key: key.value, remember: remember.checked });
      settings.wifiKey = typed.remember ? typed.key : '';
      app.save();
      app.connect('wifi', typed.host, typed.key);      // a failure comes back as robot.problem, shown above this card
    });
    return el('div', { class: 'card' },
      el('h2', {}, 'Connect over Wi-Fi'),
      el('ol', {},
        el('li', {}, 'Switch the robot on. Its board must be running the test program (v2_bringup 1.3 or newer). Keep the robot still while it connects.'),
        el('li', {}, `In this ${device}’s Wi-Fi settings, join the network `, el('b', {}, 'RoboCore-XXXX'), '.'),
        el('li', {}, `If the ${device} says the network has no internet, choose to stay connected.`),
      ),
      form,
      el('small', {}, 'To see the network name and password, plug the board into a computer and type wifi in the serial monitor.'),
    );
  }

  function simCard() {
    return el('div', { class: 'card' },
      el('header', {}, el('h2', {}, 'No robot at hand?'), el('span', { class: 'tag sim' }, 'Simulated')),
      el('p', {}, 'Try every screen with a simulated wheel-leg robot that runs inside this page. Nothing real moves.'),
      el('div', { class: 'row' },
        el('button', { type: 'button', onclick: () => app.connect('sim') }, 'Use the simulated robot')),
    );
  }

  function waitingCard() {
    return el('div', { class: 'card' },
      el('h2', {}, robot.problem ? 'No answer' : 'Connecting…'),
      el('p', { class: robot.problem ? 'bad' : '' }, robot.problem || 'Waiting for the robot’s first readings.'),
      el('div', { class: 'row' }, el('button', { type: 'button', onclick: () => robot.disconnect() }, 'Cancel')),
    );
  }

  function liveCard() {
    const hello = robot.hello ?? {};
    live = { rate: el('dd', { class: 'num' }), bat: el('dd', { class: 'num' }), temp: el('dd', { class: 'num' }) };
    return el('div', { class: 'card' },
      el('header', {}, el('h2', {}, 'Connected'),
        el('span', { class: `tag ${robot.simulated ? 'sim' : ''}` }, robot.simulated ? 'Simulated' : 'Wi-Fi')),
      el('dl', { class: 'facts' },
        el('dt', {}, 'Board'), el('dd', {}, hello.board ?? '–'),
        el('dt', {}, 'Program'), el('dd', {}, hello.fw ?? '–'),
        el('dt', {}, 'Address'), el('dd', { class: 'num' }, hello.mac ?? '–'),
        el('dt', {}, 'Readings'), live.rate,
        el('dt', {}, 'Battery'), live.bat,
        el('dt', {}, 'Board temperature'), live.temp,
      ),
      robot.canDrive ? null : el('p', { class: 'callout' },
        'This board runs the test program, so everything on the Test screen works. It can’t balance yet: the Drive ' +
        'screen needs the balance program, which is the next step.'),
      el('div', { class: 'row' },
        el('button', { class: 'primary', type: 'button', onclick: () => app.go(robot.own ? 'drive' : 'test') }, robot.own ? 'Go to Drive' : 'Go to Test'),
        robot.canDrive ? el('button', { type: 'button', onclick: () => app.go(robot.own ? 'test' : 'drive') }, robot.own ? 'Go to Test' : 'Go to Drive') : null,
        el('span', { class: 'grow' }),
        el('button', { type: 'button', onclick: () => app.leave() }, 'Disconnect')),
    );
  }

  function extrasCard() {
    const light = (name, rgb) => el('button', { type: 'button', onclick: () => robot.send(`rgb ${rgb}`) }, name);
    return el('div', { class: 'card' },
      el('h2', {}, 'Is it listening?'),
      el('p', { class: 'note' }, 'A quick check that commands reach the board. Nothing moves.'),
      el('div', { class: 'row' },
        el('button', { type: 'button', onclick: () => robot.send('beep 1760 150') }, 'Beep'),
        light('Yellow light', '242 176 30'), light('Blue light', '0 60 255'), light('Light off', '0 0 0')),
    );
  }

  /** On a phone: which way the app is drawn. The usual is sideways, whichever way the phone is held. */
  function screenCard() {
    if (!app.layout()?.phone) return null;
    const follow = !!settings.followPhone;
    const pick = (value, text) => el('button', {
      type: 'button', 'aria-pressed': String(follow === value), onclick: () => app.followPhone(value),
    }, text);
    return el('div', { class: 'card' },
      el('h2', {}, 'Screen'),
      el('div', { class: 'seg', role: 'group', 'aria-label': 'Which way the app is drawn' },
        pick(false, 'Always sideways'), pick(true, 'Follow the phone')),
      el('small', {}, follow
        ? 'The app stands upright while the phone is upright, and goes sideways when the phone turns it.'
        : 'Hold the phone on its side, with its top to the left. It works with the phone’s rotation locked too.'));
  }

  function render() {
    live = {};
    const screen = screenCard();
    const cards = robot.status === 'off'
      ? [...(robot.problem ? [el('p', { class: 'callout bad', role: 'alert' }, robot.problem)] : []), connectCard(), simCard()]
      : robot.status === 'live' ? [liveCard(), extrasCard()] : [waitingCard()];
    root.replaceChildren(...cards, ...(screen ? [screen] : []));
  }

  function update(view) {
    if (!view || !live.rate) return;
    live.rate.textContent = `${fmt(view.hz)} a second`;
    live.bat.textContent = `${fmt(view.bat, 2)} V`;
    live.temp.textContent = `${fmt(view.temp)} °C`;
  }

  return { render, update };
}
