// The app: one robot session, four screens, and a Stop button that is always in reach.

import { $, $$, fmt, SIDEWAYS } from './util.js';
import { loadSettings, saveSettings } from './store.js';
import { Robot } from './robot.js';
import { WifiLink, SimLink } from './link.js';
import { robotTab } from './ui_robot.js';
import { testTab } from './ui_test.js';
import { driveTab } from './ui_drive.js';
import { logTab } from './ui_log.js';

const settings = loadSettings();
const robot = new Robot(settings);
const NAMES = ['robot', 'test', 'drive', 'log'];
let active = 'robot';
let dirty = true;
let toastTimer = 0;

function toast(text, kind = '') {
  const box = $('#toast');
  box.textContent = text;
  box.className = `toast ${kind}`;
  box.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { box.hidden = true; }, 3800);
}

/** True when it is safe to move things. A real robot asks once for each connection; nothing real moves in the simulator. */
function safe() {
  if (robot.status !== 'live') return false;
  if (robot.armed) return true;
  if (robot.simulated) {
    robot.armed = true;
    return true;
  }
  const dialog = $('#arm');
  if (!dialog.open) dialog.showModal();
  return false;
}

function go(name) {
  if (!NAMES.includes(name)) return;
  if (name !== active) {
    for (const side of ['left', 'right']) robot.releaseWheel(side);
    robot.setDrive(0, 0);
  }
  active = name;
  for (const n of NAMES) {
    $(`#tab-${n}`).hidden = n !== name;
    $(`#tabbtn-${n}`).setAttribute('aria-selected', String(n === name));
  }
  $('#main').scrollTop = 0;
  try { history.replaceState(null, '', `#${name}`); } catch { /* a file: page */ }
  tabs[name].render();
  tabs[name].update(robot.view);
  dirty = true;
}

const app = {
  robot, settings, toast, safe, go,
  save: () => saveSettings(settings),
  /** Connects, and gives back '' or the reason it failed. */
  async connect(kind, host, key) {
    try {
      await robot.connect(kind === 'sim' ? new SimLink() : new WifiLink(host, key));
      return '';
    } catch (error) {
      return error.message;
    }
  },
};

const tabs = {
  robot: robotTab($('#tab-robot'), app),
  test: testTab($('#tab-test'), app),
  drive: driveTab($('#tab-drive'), app),
  log: logTab($('#tab-log'), app),
};

function header() {
  const v = robot.view, dot = $('#status-dot'), text = $('#status-text');
  const state = robot.status;
  dot.className = `dot ${state === 'live' ? (v?.fault ? 'bad' : 'live') : state === 'off' ? (robot.problem ? 'bad' : '') : 'busy'}`;
  if (state === 'off') text.textContent = 'Not connected';
  else if (state !== 'live') text.textContent = 'Connecting…';
  else text.textContent = `${robot.simulated ? 'Simulated' : 'Robot'} · ${fmt(v?.bat, 2)} V`;
  $('#stop').hidden = state === 'off';
}

robot.on('change', () => {
  header();
  for (const n of NAMES) tabs[n].render();
  dirty = true;
});
robot.on('state', () => { dirty = true; });
robot.on('message', (m) => {
  if (m.kind === 'warn' || m.kind === 'error') toast(m.text, 'warn');
  else if (m.kind === 'robot') toast(m.text);
  tabs.log.message?.(m);
});

function frame() {
  if (dirty) {
    dirty = false;
    header();
    tabs[active].update(robot.view);
  }
  requestAnimationFrame(frame);
}

$('#stop').addEventListener('click', () => {
  robot.stopAll();
  toast('Stopped. Motors and servos are off.');
});
$('#status').addEventListener('click', () => go('robot'));
for (const button of $$('.tabs button')) button.addEventListener('click', () => go(button.dataset.tab));
$('#arm-no').addEventListener('click', () => $('#arm').close());
$('#arm-yes').addEventListener('click', () => {
  robot.armed = true;
  $('#arm').close();
  toast('Ready. Press and hold a button to move.');
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && robot.status === 'live' && !$('#arm').open) robot.stopAll();
});
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) return;
  for (const side of ['left', 'right']) robot.releaseWheel(side);
  robot.setDrive(0, 0);
});
window.addEventListener('pagehide', () => robot.disconnect());
// The pictures and charts are drawn to fit their boxes, so draw again when the boxes change.
window.addEventListener('resize', () => { dirty = true; });
matchMedia(SIDEWAYS).addEventListener('change', () => { $('#main').scrollTop = 0; dirty = true; });

window.wheelLeg = { robot, settings };           // for looking around from the browser console
header();
go(NAMES.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'robot');
requestAnimationFrame(frame);
