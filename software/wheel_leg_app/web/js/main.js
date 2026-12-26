// The app: one robot session, four screens, and a Stop button that is always in reach.

import { $, $$, fmt } from './util.js';
import { layoutFor, LAYOUT_CLASSES } from './layout.js';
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
let askFor = 'bench';      // what the "before anything moves" question is about
let way = null;            // the Wi-Fi link in use, to get back to a robot that went out of reach: { host, key }
let retry = null;          // while trying to get back: { tries, was }

// ---------------------------------------------------------------- which way up, and how wide (js/layout.js)
let layout = null;
let typing = false;        // a text box has the keyboard, so a turned page stands upright until the typing is done
let typingIdle = 0;        // since when no text box has had the keyboard (ms), while `typing`
let fingers = 0;           // pointers that are down now

const KEYBOARD = /^(text|password|number|search|email|tel|url)$/;
const wantsKeyboard = (node) => node?.tagName === 'TEXTAREA' || (node?.tagName === 'INPUT' && KEYBOARD.test(node.type));

/** A phone (or a small tablet): a finger is the pointer and the screen's short side is a phone's. */
function fingerScreen() {
  const coarse = matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 0;
  return coarse && Math.min(screen.width, screen.height) <= 540;
}

function applyLayout() {
  const html = document.documentElement;
  const next = layoutFor({
    width: window.innerWidth, height: window.innerHeight, touch: fingerScreen(), follow: settings.followPhone || typing,
  });
  const changed = !layout || LAYOUT_CLASSES.some((k) => next[k] !== layout[k]);
  layout = next;
  for (const k of LAYOUT_CLASSES) html.classList.toggle(k, next[k]);
  // Turned, the style sheet cannot ask the window for the app's width and height (they are swapped), so it is told.
  if (next.turned) {
    html.style.setProperty('--app-w', `${next.width}px`);
    html.style.setProperty('--app-h', `${next.height}px`);
  } else {
    html.style.removeProperty('--app-w');
    html.style.removeProperty('--app-h');
  }
  if (changed) $('#main').scrollTop = 0;
  dirty = true;
}

function toast(text, kind = '') {
  const box = $('#toast');
  box.textContent = text;
  box.className = `toast ${kind}`;
  box.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { box.hidden = true; }, 3800);
}

/** True when it is safe to move things. A real robot asks once for each connection; nothing real moves in the simulator. */
function safe(kind = 'bench') {
  if (robot.status !== 'live') return false;
  if (robot.armed && (!robot.own || robot.armedFor === kind)) return true;
  if (robot.simulated) {
    robot.armed = true;
    return true;
  }
  const dialog = $('#arm');
  askFor = kind;
  $('#arm-floor').hidden = kind !== 'floor';
  $('#arm-bench').hidden = kind === 'floor';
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
  layout: () => layout,
  /** On a phone: true shows the app upright while the phone is upright; false (the usual) always sideways. */
  followPhone(follow) {
    settings.followPhone = !!follow;
    saveSettings(settings);
    applyLayout();
    tabs.robot.render();
  },
  /** Connects, and gives back '' or the reason it failed. */
  async connect(kind, host, key) {
    retry = null;
    way = null;
    try {
      await robot.connect(kind === 'sim' ? new SimLink() : new WifiLink(host, key));
      if (kind !== 'sim') way = { host, key };
      return '';
    } catch (error) {
      return error.message;
    }
  },
  /** The robot was lost and the app is trying to get back to it: { tries, was }, else null. */
  retrying: () => retry,
  /** Disconnect, on purpose. A robot that balances stays standing. */
  leave() {
    const standing = robot.own && robot.driving;
    retry = way = null;
    if (robot.status !== 'off') robot.disconnect();
    for (const n of NAMES) tabs[n].render();
    if (standing) toast('Disconnected. The robot stays standing: hold it and press USER on it to switch it off.');
  },
};

/** The robot went out of reach (or the phone slept): it stands on the spot by itself, so try to get back to it. */
async function getBack(was) {
  const mine = retry = { tries: 0, was };
  for (const n of NAMES) tabs[n].render();
  while (retry === mine && mine.tries < 40) {
    await new Promise((done) => { setTimeout(done, mine.tries ? 1200 : 400); });
    if (retry !== mine || robot.status !== 'off') return;
    mine.tries += 1;
    try {
      await robot.connect(new WifiLink(way.host, way.key), { quiet: true });
      retry = null;
      if (was.armedFor) { robot.armed = true; robot.armedFor = was.armedFor; }
      toast('Connected again.');
      return;
    } catch { /* still out of reach */ }
  }
  if (retry === mine) retry = null;
  for (const n of NAMES) tabs[n].render();
}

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
  if (retry && state !== 'live') text.textContent = 'Getting back…';
  else if (state === 'off') text.textContent = 'Not connected';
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
robot.on('lost', (was) => { if (way && was.kind === 'wifi' && was.live) getBack(was); });
robot.on('message', (m) => {
  if (m.kind === 'warn' || m.kind === 'error') toast(m.text, 'warn');
  else if (m.kind === 'robot') toast(m.text);
  tabs.log.message?.(m);
});

function frame() {
  // Typing is done when no text box has had the keyboard for a moment and no finger is down (a tap on Connect must
  // land before the page turns back under it). A box that was taken off the page fires no blur, hence the polling.
  if (typing) {
    if (fingers || wantsKeyboard(document.activeElement)) typingIdle = 0;
    else if (!typingIdle) typingIdle = performance.now();
    else if (performance.now() - typingIdle > 350) { typing = false; applyLayout(); }
  }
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
  robot.armedFor = askFor;
  $('#arm').close();
  toast(askFor === 'floor' ? 'Now press Start balancing.' : 'Ready. Press and hold a button to move.');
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
// The pictures and charts are drawn to fit their boxes, so draw again when the boxes change. While someone types,
// the layout holds still: on some phones the keyboard makes the window short, which would look like "sideways".
window.addEventListener('resize', () => { if (typing) dirty = true; else applyLayout(); });
// The keyboard comes up the way the phone is held, not the way the page is turned: stand the page upright to type.
document.addEventListener('focusin', (e) => {
  if (!layout.turned || !wantsKeyboard(e.target)) return;
  typing = true;
  typingIdle = 0;
  applyLayout();
  e.target.scrollIntoView({ block: 'center' });
});
for (const [type, step] of [['pointerdown', 1], ['pointerup', -1], ['pointercancel', -1]]) {
  document.addEventListener(type, () => { fingers = Math.max(0, fingers + step); }, true);
}

window.wheelLeg = { robot, settings, layout: () => layout };   // for looking around from the browser console
applyLayout();
header();
go(NAMES.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'robot');
requestAnimationFrame(frame);
