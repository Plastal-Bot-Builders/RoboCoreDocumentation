// The Log screen: record the readings to a file, and read what the app and the robot have said.

import { el, clock, download } from './util.js';

export function logTab(root, app) {
  const { robot } = app;
  let parts = null;

  function stamp() {
    const d = robot.recording?.startedAt ?? new Date();
    const two = (n) => String(n).padStart(2, '0');
    return `${d.getFullYear()}${two(d.getMonth() + 1)}${two(d.getDate())}-${two(d.getHours())}${two(d.getMinutes())}${two(d.getSeconds())}`;
  }

  function item(m) {
    return el('li', {}, el('time', {}, clock(m.time)), el('span', { class: m.kind }, m.text));
  }

  function render() {
    const record = el('button', { type: 'button', class: 'primary' });
    const save = el('button', { type: 'button' }, 'Save as a file');
    const count = el('p', { class: 'num' });
    const list = el('ul', { class: 'messages' }, robot.messages.map(item));
    record.addEventListener('click', () => {
      if (robot.recording?.on) robot.stopRecording();
      else if (robot.status === 'live') robot.startRecording();
      else app.toast('Connect a robot first.');
    });
    save.addEventListener('click', () => download(`wheel-leg-${stamp()}.csv`, robot.csv(), 'text/csv'));
    parts = { record, save, count, list };
    root.replaceChildren(
      el('div', { class: 'card' },
        el('h2', {}, 'Record'),
        el('p', { class: 'note' },
          'Saves every reading (50 a second) to a spreadsheet file: tilt, wheel counts, motor current, battery and, ' +
          'while driving, speed and motor effort. A recording stops by itself after 10 minutes.'),
        count,
        el('div', { class: 'row' }, record, save)),
      el('div', { class: 'card' },
        el('header', {}, el('h2', {}, 'Messages'),
          el('button', { type: 'button', class: 'quiet', onclick: () => { robot.messages.length = 0; list.replaceChildren(); } }, 'Clear')),
        list),
    );
    status();
  }

  function status() {
    if (!parts) return;
    const r = robot.recording, n = r?.rows.length ?? 0;
    parts.record.textContent = r?.on ? 'Stop recording' : 'Start recording';
    parts.save.disabled = !n || r.on;
    parts.count.textContent = !r ? 'Nothing recorded yet.'
      : `${r.on ? 'Recording: ' : 'Recorded: '}${n} readings, ${(n / 50).toFixed(0)} s${r.full ? ' (full)' : ''}`;
  }

  robot.on('recording', status);

  function message(m) {
    if (!parts) return;
    parts.list.prepend(item(m));
    while (parts.list.children.length > 200) parts.list.lastChild.remove();
  }

  return { render, update: status, message };
}
