// RoboCore V2 board test: connects to the board (or the demo board), mirrors it on the 3D model, shows the readings
// and drives the outputs. Protocol: RoboCore_V2/docs/RoboCore_V2_twin_protocol.md (firmware v2_bringup 1.1).
import { SerialLink, WifiLink } from './link.js';
import { MockLink } from './mock.js';
import { BOARDS, DRIVE_MODE_FROM, FIRMWARE, FIRMWARE_OLDER, WIFI_MOTORS_FROM, fwNumber } from './parts.js';
import { PlugCheck } from './motors.js';

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const MOTOR_RESEND_MS = 300;       // the board stops a motor 1 s after the last command
const STALE_MS = 1000;             // no state for this long while streaming = say so
const LOW_BAT_V = 3.0;             // below this after a motor command = the USB-only collapse (errata E-014)
const ASK_AGAIN_MS = 2000;         // no state this long after connecting and the board quiet: send `stream on` again
const NO_ANSWER_MS = 7000;         // no state this long: probably another program on the board

const app = {
  link: null,
  mode: 'off',                     // off | opening | live | demo
  hello: null,
  s: null,                         // the latest state
  lastStateAt: 0,
  everStreamed: false,
  rateCount: 0,
  rate: 0,
  safetyOk: false,
  lastMotorAt: 0,
  holds: [null, null],
  servoUs: [1500, 1500, 1500, 1500],
  rgb: [0, 0, 0],
  lastBeepMs: 200,
  banners: new Map(),
  restartTimer: 0,
  lastTextAt: 0,
  answerTimer: 0,
  dirty: false,
  prevButtons: { user: 0, boot: 0 },
  enc: [{ v: 0, t: 0, rate: 0 }, { v: 0, t: 0, rate: 0 }],
  healthySince: 0,
  pending: {},                     // when each command still waiting for its ack was sent (by command name)
  rtt: null,                       // how long the board takes to answer a command, ms (smoothed)
  rttAt: 0,
};
const demo = { power: 'usb', sensors: false, motion: true, plug: 'ok' };
// A motor is unlocked only once its encoder has counted (motors.js): a back-to-front plug (errata E-015) never counts.
const plugs = new PlugCheck();

// ------------------------------------------------------------------------------------------------ 3D view
const tooltip = $('#tooltip');
let board;

async function loadBoardView() {
  const loading = $('#loading');
  const tools = $('.viewtools');
  const timeout = setTimeout(() => {
    loading.textContent = 'The 3D view is taking longer than expected. You can connect and use the readings and controls.';
  }, 8000);
  try {
    const { Board3D } = await import('./board3d.js');
    const view = new Board3D($('#view3d'), {
      onHover(h) {
        if (!h) { tooltip.hidden = true; return; }
        const rect = $('#stage').getBoundingClientRect();
        tooltip.innerHTML = `<b>${h.ref}</b> ${h.name}`;
        tooltip.style.left = `${h.x - rect.left + 14}px`;
        tooltip.style.top = `${h.y - rect.top + 14}px`;
        tooltip.hidden = false;
      },
      onPress(ref, down) {            // demo only: press USER / BOOT / RESET on the model
        if (app.mode !== 'demo') return;
        if (ref === 'SW201') { if (down) app.link.reset(); return; }
        app.link.press(ref === 'SW203' ? 'user' : 'boot', down);
      },
    });
    await view.load(new URL('../models/board.glb', import.meta.url).href);
    board = view;
    view.showTags($('#chkTags').checked);
    view.showAxes($('#chkAxes').checked);
    view.setPressable(app.mode === 'demo' ? ['SW201', 'SW202', 'SW203'] : []);
    view.setLed(app.rgb);
    if (app.s) {
      view.setOrientation(app.s.q);
      view.setButton('SW203', !!app.s.user);
      view.setButton('SW202', !!app.s.boot);
    }
    loading.hidden = true;
    tools.hidden = false;
    app.dirty = true;
  } catch (error) {
    console.error('3D view unavailable', error);
    $('#view3d').hidden = true;
    loading.textContent = 'The 3D view is unavailable in this browser. You can still connect, see readings and test outputs.';
  } finally {
    clearTimeout(timeout);
  }
}

$('#btnRecentre').onclick = () => board?.recentre();
$$('[data-view]').forEach((b) => { b.onclick = () => board?.view(b.dataset.view); });
$('#chkTags').onchange = (e) => board?.showTags(e.target.checked);
$('#chkAxes').onchange = (e) => board?.showAxes(e.target.checked);

// ------------------------------------------------------------------------------------------------ stand-ins, game
// The 3D view can show a stand-in for the board that follows the same tilt (avatars.js).
// Ring Run (game.js) is flown by tilting the board; it drives only the RGB LED and the buzzer.
let game = null;
let gameOpen = false;

async function setAvatar(name) {
  if (!board) return;
  const buttons = $$('[data-avatar]');
  const mark = (shown) => {
    buttons.forEach((b) => b.setAttribute('aria-pressed', b.dataset.avatar === shown));
    $('#chkTags').disabled = shown !== 'board';    // the part labels belong to the board
  };
  const button = buttons.find((b) => b.dataset.avatar === name);
  mark(name);
  button?.setAttribute('aria-busy', 'true');       // the robot is a model that loads the first time
  try {
    await board.setAvatar(name);
    dropBanner('avatar');
  } catch (error) {
    console.error('stand-in model unavailable', error);
    banner('avatar', 'warn', `The ${name} model could not be loaded.`,
      'Check that web/models/robot.glb is there (tools/make_robot_glb.py makes it), then choose it again.');
  } finally {
    button?.removeAttribute('aria-busy');
    mark(board.avatarName);
    showHint();
  }
}
$$('[data-avatar]').forEach((b) => { b.onclick = () => setAvatar(b.dataset.avatar); });

// What the board's buttons do to the stand-in on show, as a line over the 3D view. A button's name lights while held.
const HINTS = {
  plane: [['user', 'USER', 'to speed up the propeller']],
  robot: [['user', 'USER', 'to close the gripper'], ['boot', 'BOOT', 'to raise the lift']],
};
function showHint() {
  const hint = $('#avatarHint');
  const rows = (app.mode === 'live' || app.mode === 'demo') ? HINTS[board?.shownName] || [] : [];
  hint.replaceChildren(...rows.map(([key, label, does]) => {
    const row = document.createElement('span');
    const name = document.createElement('kbd');
    name.dataset.key = key;
    name.textContent = label;
    name.classList.toggle('on', !!app.s?.[key]);
    row.append('Hold ', name, ` ${does}`);
    return row;
  }));
  hint.hidden = !rows.length;
}

// ------------------------------------------------------------------------------------------------ full screen
// The 3D view (and the game in it) on the whole screen. Where the browser has no full-screen mode for a part of a page
// (an embedded view, an iPhone), the viewer fills the window instead.
const viewer = $('.viewer');
const isFull = () => document.fullscreenElement === viewer || viewer.classList.contains('max');
function markFull() {
  const full = isFull();
  document.body.toggleAttribute('data-full', full);
  $('#btnFull').setAttribute('aria-pressed', full);
  $('#btnFull').textContent = full ? 'Exit full screen' : 'Full screen';
  // The page's own Stop button is off screen then, and the browser keeps the first Esc for leaving full screen.
  $('#btnStopFull').hidden = !full || !(app.mode === 'live' || app.mode === 'demo');
}
async function setFull(on) {
  if (on === isFull()) return;
  if (on) {
    try {
      await viewer.requestFullscreen({ navigationUI: 'hide' });
    } catch {
      viewer.classList.add('max');
    }
  } else {
    viewer.classList.remove('max');
    if (document.fullscreenElement) await document.exitFullscreen().catch(() => {});
  }
  markFull();
}
$('#btnFull').onclick = () => setFull(!isFull());
document.addEventListener('fullscreenchange', markFull);
document.addEventListener('keydown', (e) => {
  if (e.key.toLowerCase() !== 'f' || e.repeat || e.metaKey || e.ctrlKey || e.altKey) return;
  if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || document.querySelector('dialog[open]')) return;
  e.preventDefault();
  setFull(!isFull());
});

async function openGame() {
  if (gameOpen || !app.link || !app.s) return;
  closeSonar();
  closeLine();
  closeMotors();
  gameOpen = true;
  try {
    const { RingRun } = await import('./game.js');
    game ??= new RingRun($('#game'), {
      led: (rgb) => setRgb(rgb, true),
      beep: (hz, ms) => { app.lastBeepMs = ms; send(`beep ${hz} ${ms}`); },
      onExit: closeGame,
    });
  } catch (error) {
    console.error('Game unavailable', error);
    gameOpen = false;
    banner('game', 'error', 'The game could not start.', 'This browser could not load it. The board test still works.');
    return;
  }
  if (!gameOpen) return;                           // closed while it loaded
  if (!app.link) { gameOpen = false; return; }     // disconnected while it loaded
  endAllHolds();
  board?.pause(true);
  app.link.hold?.(true);                           // the demo board: no slow sway while flying
  document.body.dataset.view = 'game';
  $('#viewerTitle span').textContent = 'Ring Run';
  game.open({ demo: app.mode === 'demo' });
}

function closeGame() {
  if (!gameOpen) return;
  gameOpen = false;
  game?.close();
  app.link?.hold?.(false);
  board?.pause(false);
  document.body.removeAttribute('data-view');
  $('#viewerTitle span').textContent = '3D view';
  if (app.link) $('#btnPlay').focus();
}
$('#btnPlay').onclick = openGame;

// The Sonar test (sonar.js): the ultrasonic sensor live, with a check step by step. Like the game it drives only the
// RGB LED and the buzzer; on the demo board, dragging along its beam moves a "hand" in front of the sensor.
let sonar = null;
let sonarOpen = false;

async function openSonar() {
  if (sonarOpen || !app.link || !app.s) return;
  closeGame();
  closeLine();
  closeMotors();
  sonarOpen = true;
  try {
    const { SonarTest } = await import('./sonar.js');
    sonar ??= new SonarTest($('#sonar'), {
      led: (rgb) => setRgb(rgb, true),
      beep: (hz, ms) => { app.lastBeepMs = ms; send(`beep ${hz} ${ms}`); },
      obstacle: (cm) => app.link?.obstacle?.(cm),
      onExit: closeSonar,
    });
  } catch (error) {
    console.error('Sonar test unavailable', error);
    sonarOpen = false;
    banner('sonar', 'error', 'The sonar test could not start.', 'This browser could not load it. The board test still works.');
    return;
  }
  if (!sonarOpen) return;                          // closed while it loaded
  if (!app.link) { sonarOpen = false; return; }    // disconnected while it loaded
  endAllHolds();
  board?.pause(true);
  document.body.dataset.view = 'sonar';
  $('#viewerTitle span').textContent = 'Sonar test';
  sonar.open({ demo: app.mode === 'demo' });
  sonar.input(app.s.us_cm);
}

function closeSonar() {
  if (!sonarOpen) return;
  sonarOpen = false;
  sonar?.close();
  board?.pause(false);
  document.body.removeAttribute('data-view');
  $('#viewerTitle span').textContent = '3D view';
  if (app.link) $('#btnSonar').focus();
}
$('#btnSonar').onclick = openSonar;

// The Line test (line.js): the three-sensor line tracker on J404 live, with a check sensor by sensor. Like the Sonar
// test it drives only the RGB LED and the buzzer; on the demo board, dragging slides a black line under the module.
let lineTest = null;
let lineOpen = false;

async function openLine() {
  if (lineOpen || !app.link || !app.s) return;
  closeGame();
  closeSonar();
  closeMotors();
  lineOpen = true;
  try {
    const { LineTest } = await import('./line.js');
    lineTest ??= new LineTest($('#lineTest'), {
      led: (rgb) => setRgb(rgb, true),
      beep: (hz, ms) => { app.lastBeepMs = ms; send(`beep ${hz} ${ms}`); },
      slide: (pos) => app.link?.slide?.(pos),
      onExit: closeLine,
    });
  } catch (error) {
    console.error('Line test unavailable', error);
    lineOpen = false;
    banner('line', 'error', 'The line test could not start.', 'This browser could not load it. The board test still works.');
    return;
  }
  if (!lineOpen) return;                           // closed while it loaded
  if (!app.link) { lineOpen = false; return; }     // disconnected while it loaded
  endAllHolds();
  board?.pause(true);
  document.body.dataset.view = 'line';
  $('#viewerTitle span').textContent = 'Line test';
  lineTest.open({ demo: app.mode === 'demo' });
  lineTest.input(app.s.line_mv);
}

function closeLine() {
  if (!lineOpen) return;
  lineOpen = false;
  lineTest?.close();
  board?.pause(false);
  document.body.removeAttribute('data-view');
  $('#viewerTitle span').textContent = '3D view';
  if (app.link) $('#btnLine').focus();
}
$('#btnLine').onclick = openLine;

// The Motor test (motors.js): each motor's plug checked by turning its wheel by hand, then a spin check both ways.
// The spin check sends `motor N PCT` only to a motor whose encoder has counted (the same PlugCheck as the hold buttons).
let motorTest = null;
let motorsOpen = false;

async function openMotors() {
  if (motorsOpen || !app.link || !app.s) return;
  closeGame();
  closeSonar();
  closeLine();
  motorsOpen = true;
  try {
    const { MotorTest } = await import('./motors.js');
    motorTest ??= new MotorTest($('#motors'), {
      plugs,
      motor: (m, pct) => { app.lastMotorAt = performance.now(); send(`motor ${m + 1} ${pct}`); },
      drive: (mode) => send(`decay ${mode}`),   // v2_bringup 1.5: brake (slow) or coast (fast) between pulses
      safety: (fn) => withSafety(() => { endAllHolds(); fn(); }),   // a held button and the spin check never share a motor
      turn: (m, counts) => app.link?.turn?.(m, counts),
      onChange: renderMotorNote,
      onExit: closeMotors,
    });
  } catch (error) {
    console.error('Motor test unavailable', error);
    motorsOpen = false;
    banner('motors', 'error', 'The motor test could not start.', 'This browser could not load it. The board test still works.');
    return;
  }
  if (!motorsOpen) return;                         // closed while it loaded
  if (!app.link) { motorsOpen = false; return; }   // disconnected while it loaded
  endAllHolds();
  board?.pause(true);
  document.body.dataset.view = 'motors';
  $('#viewerTitle span').textContent = 'Motor test';
  motorTest.open({ demo: app.mode === 'demo', off: motorsOff(), modes: fwNumber(app.hello?.fw) >= DRIVE_MODE_FROM });
  motorTest.input(app.s, { off: motorsOff(), rtt: freshRtt() });
}

function closeMotors() {
  if (!motorsOpen) return;
  motorsOpen = false;
  motorTest?.close();
  board?.pause(false);
  document.body.removeAttribute('data-view');
  $('#viewerTitle span').textContent = '3D view';
  if (app.link) $('#btnMotors').focus();
}
$('#btnMotors').onclick = openMotors;

const diagnostics = $$('.sections button');

function showDiagnostics(active) {
  endAllHolds();
  for (const button of diagnostics) {
    const selected = button === active;
    button.setAttribute('aria-pressed', selected);
    document.getElementById(button.getAttribute('aria-controls')).hidden = !selected;
  }
}

diagnostics.forEach((button) => { button.onclick = () => showDiagnostics(button); });

// ------------------------------------------------------------------------------------------------ connect
function setMode(mode) {
  app.mode = mode;
  document.body.dataset.mode = mode;
  const on = mode === 'live' || mode === 'demo';
  $('#btnConnect').hidden = on || mode === 'opening';
  $('#btnDemo').hidden = on || mode === 'opening';
  $('#btnWifi').hidden = on || mode === 'opening';
  $('#btnDisconnect').hidden = !on;
  $('#outputs').disabled = !on || (app.link?.kind === 'wifi' && !app.everStreamed);
  $('#demoCard').hidden = mode !== 'demo';
  $('#empty').hidden = on;
  $('#session').hidden = !on;
  $('#btnStop').hidden = !on;
  $('#btnRecentre').hidden = !on;
  $('#btnPlay').hidden = !on;
  $('#btnSonar').hidden = !on;
  $('#btnLine').hidden = !on;
  $('#btnMotors').hidden = !on;
  if (!on) { closeGame(); closeSonar(); closeLine(); closeMotors(); }
  if (on) {
    showDiagnostics(diagnostics[0]);
  } else {
    for (const button of diagnostics) {
      document.getElementById(button.getAttribute('aria-controls')).hidden = true;
    }
    $('#rate').textContent = '';
  }
  board?.setPressable(mode === 'demo' ? ['SW201', 'SW202', 'SW203'] : []);
  showHint();
  markFull();
  const pill = $('#status');
  pill.className = `pill ${mode}`;
  pill.textContent = { off: 'Not connected', opening: 'Connecting…', live: app.link?.kind === 'wifi' ? 'Wi-Fi connected' : 'USB connected', demo: 'Demo board' }[mode];
}

async function connect() {
  if (!SerialLink.supported()) return;
  let port = null;
  try {
    const known = await SerialLink.granted();
    port = known.length === 1 ? known[0] : await SerialLink.request();
  } catch (e) {
    return;                        // the user closed the chooser
  }
  let ok = await start(new SerialLink(port), 'live', true);
  if (!ok && (await SerialLink.granted()).includes(port)) {
    try {                          // a remembered board that isn't plugged in: offer the chooser
      ok = await start(new SerialLink(await SerialLink.request()), 'live');
    } catch (e) {
      /* cancelled */
    }
  }
}

async function start(link, mode, quiet = false) {
  if (app.link) return false;
  app.link = link;
  setMode('opening');
  link.onLine = onLine;
  link.onClose = (e) => onLinkLost(link, e);
  try {
    await link.open();
  } catch (e) {
    app.link = null;
    setMode('off');
    if (!quiet) {
      if (link.kind === 'wifi') {
        banner('open', 'error', 'Could not connect over Wi-Fi.',
          `${e.message} Join the board’s RoboCore network before retrying.`);
        $('#btnWifi').focus();
      } else {
        banner('open', 'error', 'Could not open the board’s USB port.',
          `${e.message || e}. Close any serial monitor using the board, then try again.`);
      }
    }
    return false;
  }
  Object.assign(app, { hello: null, s: null, everStreamed: false, safetyOk: false, lastStateAt: 0, lastTextAt: 0, rgb: [0, 0, 0], pending: {}, rtt: null, rttAt: 0 });
  clearBanners();
  setMode(mode);
  renderIdentity();
  $('#readingsData').hidden = true;
  $('#waitingReadings').hidden = false;
  $('#btnCopyState').disabled = true;
  $('#btnPlay').disabled = true;                   // until the first readings
  $('#btnSonar').disabled = true;
  $('#btnLine').disabled = true;
  $('#btnMotors').disabled = true;
  plugs.reset();                                   // a new connection: every motor is checked again
  renderMotorNote();
  $('#copyFeedback').textContent = '';
  $('#btnDisconnect').focus();
  board?.setLed([0, 0, 0]);
  ['battery', 'sonar', 'line'].forEach((k) => board?.setTag(k, ''));   // no readings from the last board
  link.send('hello');
  startStream();
  watchAnswer(link, performance.now());
  return true;
}

function startStream() {
  board?.resetOrientation();        // `stream on` resets the board's orientation too
  app.link.send('stream on');
  banner('still', 'info', 'Keep the board still for a moment…', 'The board measures its gyro offset when the stream starts.');
  setTimeout(() => dropBanner('still'), 900);
}

// Usually onText() starts the stream after the start-up text. If no state has come and the board is quiet (the first
// `stream on` lost with no text to show for it), ask again every 2 s. After 7 s say what is most likely wrong.
function watchAnswer(link, since) {
  clearTimeout(app.answerTimer);
  app.answerTimer = setTimeout(() => {
    if (app.link !== link || app.everStreamed) return;
    const now = performance.now();
    if (now - since < NO_ANSWER_MS) {
      if (now - app.lastTextAt > 1000) startStream();
      watchAnswer(link, since);
      return;
    }
    dropBanner('restart');
    if (link.kind === 'wifi') {
      link.close();
      onLinkLost(link, new Error('No readings arrived. Check that the Wi-Fi test firmware is installed and USB is disconnected in Board Twin.'));
      return;
    }
    banner('noanswer', 'warn', 'The board isn\'t answering.',
      `Is the v2_bringup test program on it? A board running another program, a RoboCore IDE sketch for ` +
      `example, doesn't answer. Upload the test sketch and connect again, or press RESET if it is already on the board.`);
  }, ASK_AGAIN_MS);
}

async function disconnect() {
  const link = app.link;
  if (!link) return;
  endAllHolds(false);
  setMode('opening');
  app.link = null;
  link.onClose = () => {};
  try {
    link.send('stream off');       // stops the stream and turns every output off
    await link.close();
  } catch (e) {
    /* already gone */
  }
  setMode('off');
  clearTimeout(app.restartTimer);
  clearTimeout(app.answerTimer);
  resetOutputsUi();
  renderIdentity();
  focusConnection(link);
}

function onLinkLost(link, e) {
  if (app.link !== link) return;
  endAllHolds(false);
  app.link = null;
  clearTimeout(app.restartTimer);
  clearTimeout(app.answerTimer);
  setMode('off');
  resetOutputsUi();
  renderIdentity();
  focusConnection(link);
  banner('lost', 'error', 'The board was disconnected.', link.kind === 'wifi'
    ? `${e?.message || 'The Wi-Fi link closed.'} Rejoin the board’s network and connect again.`
    : `${e?.message || 'The USB link closed.'} Check the cable and that the board is switched on, then connect again.`);
}

function focusConnection(link) {
  const connectButton = $('#btnConnect');
  if (link.kind === 'wifi') $('#btnWifi').focus();
  else if (link.kind === 'usb' && !connectButton.disabled) connectButton.focus();
  else $('#btnDemo').focus();
}

if (SerialLink.supported()) {
  navigator.serial.addEventListener('disconnect', (e) => {
    if (app.link?.port === e.target) onLinkLost(app.link, new Error('The USB cable was unplugged.'));
  });
} else {
  $('#btnConnect').disabled = true;
  $('#noSerial').hidden = false;
}

$('#btnConnect').onclick = connect;
const wifiSetup = $('#wifiSetup');
const wifiKey = $('#wifiKey');
$('#btnWifi').onclick = () => {
  wifiSetup.returnValue = '';
  wifiSetup.showModal();
};
wifiSetup.onclose = () => {
  const key = wifiKey.value;
  wifiKey.value = '';
  if (wifiSetup.returnValue === 'connect') start(new WifiLink(key), 'live');
};
$('#btnDemo').onclick = () => start(new MockLink(demo), 'demo');
$('#btnDisconnect').onclick = disconnect;
window.addEventListener('pagehide', () => app.link?.send('stream off'));

// ------------------------------------------------------------------------------------------------ messages
function onLine(line) {
  if (line[0] !== '{') { onText(line); return; }
  let m;
  try {
    m = JSON.parse(line);
  } catch (e) {
    log('bad', line);
    return;
  }
  if (m.type === 'state') onState(m);
  else if (m.type === 'hello') onHello(m);
  else if (m.type === 'ack') onAck(m);
  else if (m.type === 'error') {
    log('error', m.msg);
    banner('boarderr', 'error', 'The board reported an error.', m.msg);
  } else log('json', line);
}

// Text lines are the prompt, command echoes and the start-up text. Start-up text means the board restarted: RESET,
// the power switch, a brown-out, or simply opening the port (on a Mac that resets the ESP32-S3 through the USB
// Serial/JTAG lines, so the first `stream on` is lost while it boots). Start the stream again once it goes quiet.
function onText(line) {
  log('text', line);
  app.lastTextAt = performance.now();
  const restarted = (!app.everStreamed || performance.now() - app.lastStateAt > 300) && !/^>/.test(line);
  if (!restarted) return;
  if (app.everStreamed) {
    banner('restart', 'info', 'The board restarted.', 'RESET, the power switch or a power dip. Starting the stream again…');
  } else if (!app.banners.has('noanswer')) {      // a chatty other program: keep the "isn't answering" message
    banner('restart', 'info', 'The board is starting up…', 'Connecting restarts it; the stream starts after its self-test.');
  }
  clearTimeout(app.restartTimer);
  app.restartTimer = setTimeout(() => {
    if (app.link && performance.now() - app.lastStateAt > 1000) {
      app.safetyOk = false;
      resetOutputsUi();
      startStream();
    }
  }, 1200);
}

function onHello(h) {
  app.hello = h;
  renderMotorNote();                              // over Wi-Fi the firmware says whether motors may run
  log('hello', `${h.board} · ${h.fw} · ${h.mac}`);
  renderIdentity();
}

function onAck(a) {
  noteAck(a.cmd);
  if (!a.ok) {
    log('refused', `${a.cmd}: ${a.msg}`);
    banner(`ack-${a.cmd}`, 'warn', `The board refused “${a.cmd}”.`, a.msg || 'No reason given.');
    setTimeout(() => dropBanner(`ack-${a.cmd}`), 5000);
    return;
  }
  log('ack', a.cmd);
  if (a.cmd === 'beep') board?.beep(app.lastBeepMs);
}

function onState(s) {
  const now = performance.now();
  if (!app.everStreamed) {
    $('#outputs').disabled = false;
    $('#readingsData').hidden = false;
    $('#waitingReadings').hidden = true;
    $('#btnCopyState').disabled = false;
    $('#btnPlay').disabled = false;
    $('#btnSonar').disabled = false;
    $('#btnLine').disabled = false;
    $('#btnMotors').disabled = false;
  }
  app.s = s;
  app.lastStateAt = now;
  app.everStreamed = true;
  app.rateCount++;
  dropBanner('nodata');
  dropBanner('restart');
  dropBanner('noanswer');
  board?.setOrientation(s.q);
  if (gameOpen && game) {
    const [pitch, roll] = tilt(s.q);
    game.input(pitch, roll, !!s.user, !!s.boot);
  }
  if (sonarOpen && sonar) sonar.input(s.us_cm);
  if (lineOpen && lineTest) lineTest.input(s.line_mv);
  const proved = plugs.input(s);
  for (const m of proved) log('check', `Motor ${m + 1}: its encoder counted, so the plug is the right way round. Motor ${m + 1} unlocked.`);
  if (proved.length) renderMotorNote();
  if (motorsOpen && motorTest) motorTest.input(s, { off: motorsOff(), rtt: freshRtt() });

  for (const [k, ref] of [['user', 'SW203'], ['boot', 'SW202']]) {
    if (s[k] !== app.prevButtons[k]) {
      board?.setButton(ref, !!s[k]);
      $(`#avatarHint [data-key=${k}]`)?.classList.toggle('on', !!s[k]);
      if (s[k]) log('button', `${k.toUpperCase()} pressed`);
      app.prevButtons[k] = s[k];
    }
  }
  (s.servo || []).forEach((on, i) => board?.setServo(i, !!on, app.servoUs[i]));
  (s.mot_ma || []).forEach((ma, i) => {
    const active = ma > 25 || !!app.holds[i];
    board?.setMotor(i, active, active ? `${ma} mA` : '');
  });
  (s.enc || []).forEach((v, i) => {             // counts per second, over the last half second
    const e = app.enc[i];
    if (now - e.t >= 500) {
      e.rate = e.t ? Math.round((v - e.v) / ((now - e.t) / 1000)) : 0;
      e.v = v;
      e.t = now;
    }
  });
  if (s.enc) board?.setWheels(s.enc);           // the robot stand-in's wheels turn as the real ones do
  board?.setFault(!!s.nfault);
  board?.setTag('battery', `${(+s.bat).toFixed(2)} V`, s.bat < LOW_BAT_V ? 'warn' : '');
  board?.setTag('sonar', s.us_cm == null ? '' : `${(+s.us_cm).toFixed(0)} cm`);
  board?.setSonar(s.us_cm);                     // the robot stand-in's sensor beam

  // Motors and servos need the battery: on USB alone the motor supply collapses (nfault, bat < 3 V).
  const collapsed = s.bat < LOW_BAT_V && now - app.lastMotorAt < 3000;
  if (s.nfault || collapsed) {
    app.healthySince = 0;
    banner('battery', 'warn', 'Motors and servos need the battery connected.',
      'The motor supply dropped (nFAULT or battery input under 3 V). On USB power alone the motor supply can\'t keep up ' +
      '(errata E-014, still being confirmed): connect the battery or a bench supply to the XT30 plug. If a battery is ' +
      'connected, press STOP and check the motor and its wiring.');
  } else if (app.banners.has('battery')) {
    if (!app.healthySince) app.healthySince = now;
    if (now - app.healthySince > 2000) dropBanner('battery');
  }
  if (s.nfault) endAllHolds();                  // stop asking; `motor N 0` is accepted even during a fault
  app.dirty = true;
}

setInterval(() => {
  app.rate = app.rateCount;
  app.rateCount = 0;
  const restarting = app.banners.has('restart') && performance.now() - app.lastTextAt < 4000;   // self-test text
  if (app.link && app.everStreamed && !restarting && performance.now() - app.lastStateAt > STALE_MS) {
    if (app.link.kind === 'wifi') {
      const link = app.link;
      link.close();
      onLinkLost(link, new Error('The board stopped sending readings.'));
      return;
    }
    const secs = Math.round((performance.now() - app.lastStateAt) / 1000);
    banner('nodata', 'warn', `No data from the board for ${secs} s.`,
      'Is it switched ON? A press on RESET restarts it; the app starts the stream again by itself.');
  }
  app.dirty = true;
}, 1000);

// ------------------------------------------------------------------------------------------------ readings
const fmt = (v, d = 0) => (v == null || Number.isNaN(+v) ? '—' : (+v).toFixed(d));
const bar = (el, k) => { el.style.setProperty('--k', Math.max(0, Math.min(1, k)).toFixed(3)); };

function tilt(q) {             // degrees: antenna end up (+), left edge up (+)
  const [w, x, y, z] = q;
  const vx = 2 * (x * z - w * y);           // world z of the board's X axis
  const vy = 2 * (y * z + w * x);           // world z of the board's Y axis
  return [Math.asin(Math.max(-1, Math.min(1, vx))) * 57.2958, Math.asin(Math.max(-1, Math.min(1, vy))) * 57.2958];
}

function renderReadings() {
  const s = app.s;
  const live = !!(app.link && s);
  const rtt = freshRtt();
  const rateEl = $('#rate');
  rateEl.textContent = live && app.rate ? `${app.rate} Hz${rtt != null ? ` · ${Math.round(rtt)} ms` : ''}` : '';
  rateEl.title = rtt != null ? 'Readings a second · how long the board takes to answer a command (there and back)' : 'Readings a second';
  if (!live) return;
  $('#bat').textContent = fmt(s.bat, 2);
  bar($('#batBar'), (s.bat - 3.0) / 1.2);
  $('#batCard').classList.toggle('warn', s.bat < LOW_BAT_V);
  const f = $('#nfault');
  f.textContent = s.nfault ? 'FAULT' : 'OK';
  f.className = `chip ${s.nfault ? 'bad' : 'good'}`;
  s.mot_ma.forEach((ma, i) => {
    $(`#ma${i + 1}`).textContent = fmt(ma);
    bar($(`#maBar${i + 1}`), ma / 900);
    $(`#enc${i + 1}`).textContent = fmt(s.enc[i]);
    $(`#encRate${i + 1}`).textContent = app.enc[i].rate ? `${app.enc[i].rate > 0 ? '+' : ''}${app.enc[i].rate}/s` : '';
  });
  $('#user').classList.toggle('on', !!s.user);
  $('#boot').classList.toggle('on', !!s.boot);
  const [pitch, roll] = tilt(s.q);
  $('#pitch').textContent = fmt(pitch, 1);
  $('#roll').textContent = fmt(roll, 1);
  $('#temp').textContent = fmt(s.temp, 1);
  $('#acc').textContent = s.acc.map((v) => fmt(v, 2)).join('  ');
  $('#accMag').textContent = fmt(Math.hypot(...s.acc), 2);
  $('#gyr').textContent = s.gyr.map((v) => fmt(v, 1)).join('  ');
  s.line_mv.forEach((mv, i) => {
    $(`#line${i}`).textContent = fmt(mv);
    bar($(`#lineBar${i}`), mv / 3300);
  });
  $('#us').textContent = s.us_cm == null ? 'no echo' : `${fmt(s.us_cm, 1)} cm`;
  $('#uptime').textContent = fmt(s.t / 1000, 0);
  board?.setTag('line', s.line_mv.map((v) => fmt(v / 1000, 1)).join(' · '));
  $$('.hold').forEach((b) => { b.disabled = !motorReady(+b.dataset.motor - 1) || !!s.nfault; });
}

function renderIdentity() {
  const h = app.hello;
  const id = $('#ident');
  if (!app.link) { id.hidden = true; return; }
  id.hidden = false;
  if (!h) { id.innerHTML = '<b>Waiting for the board…</b>'; return; }
  const mac = String(h.mac || '').toLowerCase();
  const name = BOARDS[mac] || localStorage.getItem(`rc-board-${mac}`) || (app.mode === 'demo' ? 'Demo board' : 'New board');
  const nameLabel = document.createElement('b');
  nameLabel.textContent = name;
  const firmware = document.createElement('span');
  firmware.textContent = h.fw;
  if (![...FIRMWARE_OLDER, FIRMWARE].includes(h.fw)) {
    firmware.className = 'warn-text';
    firmware.textContent += ` (expected ${FIRMWARE})`;
  }
  id.replaceChildren(nameLabel, firmware);
  if (app.mode === 'live') {
    const address = document.createElement('span');
    address.className = 'mono';
    address.textContent = h.mac;
    id.appendChild(address);
  }
  if (!BOARDS[mac] && app.mode === 'live') {
    const a = document.createElement('button');
    a.className = 'link';
    a.textContent = 'Name this board';
    a.onclick = () => {
      const v = prompt('Name for this board (e.g. V2-02):', localStorage.getItem(`rc-board-${mac}`) || '');
      if (v) { localStorage.setItem(`rc-board-${mac}`, v.trim()); renderIdentity(); }
    };
    id.appendChild(a);
  }
}

(function paint() {
  if (app.dirty) { app.dirty = false; renderReadings(); }
  requestAnimationFrame(paint);
})();

// ------------------------------------------------------------------------------------------------ banners, log
function banner(key, kind, title, text) {
  app.banners.set(key, { kind, title, text });
  renderBanners();
}
function dropBanner(key) {
  if (app.banners.delete(key)) renderBanners();
}
function clearBanners() {
  app.banners.clear();
  renderBanners();
}
function renderBanners() {
  const box = $('#banners');
  box.replaceChildren(...[...app.banners].map(([key, b]) => {
    const d = document.createElement('div');
    d.className = `banner ${b.kind}`;
    d.innerHTML = '<div><b></b><p></p></div>';
    d.querySelector('b').textContent = b.title;
    d.querySelector('p').textContent = b.text || '';
    if (b.kind !== 'info') {
      const x = document.createElement('button');
      x.className = 'x';
      x.title = 'Dismiss';
      x.textContent = '×';
      x.onclick = () => dropBanner(key);
      d.appendChild(x);
    }
    return d;
  }));
}

const logEl = $('#log');
function log(kind, text) {
  const li = document.createElement('li');
  li.className = kind;
  const t = new Date();
  li.innerHTML = `<time></time><i></i><span></span>`;
  li.querySelector('time').textContent = t.toTimeString().slice(0, 8);
  li.querySelector('i').textContent = kind;
  li.querySelector('span').textContent = text;
  logEl.prepend(li);
  while (logEl.children.length > 200) logEl.lastChild.remove();
}
$('#btnCopyState').onclick = async () => {
  if (!app.s) return;
  const feedback = $('#copyFeedback');
  try {
    await navigator.clipboard.writeText(JSON.stringify(app.s));
    feedback.textContent = 'Board state copied.';
  } catch {
    feedback.textContent = 'Could not copy the board state.';
  }
};

// ------------------------------------------------------------------------------------------------ outputs
// How long the board takes to answer: from sending a command to its ack (a few ms on USB; Fred noticed the delay over
// Wi-Fi). Acks come back in order for each command name; one that never comes is dropped after 3 s.
const ACKED = new Set(['rgb', 'beep', 'servo', 'motor', 'stop']);
function noteSent(cmd) {
  const name = cmd.split(/\s+/)[0];
  if (!ACKED.has(name) || !app.everStreamed) return;
  const q = (app.pending[name] ??= []);
  q.push(performance.now());
  if (q.length > 20) q.shift();
}
function noteAck(name) {
  const q = app.pending[name];
  const now = performance.now();
  while (q?.length && now - q[0] > 3000) q.shift();
  const sent = q?.shift();
  if (sent == null) return;
  const ms = now - sent;
  app.rtt = app.rtt == null ? ms : app.rtt * 0.7 + ms * 0.3;
  app.rttAt = now;
}
/** The answer time when one was measured in the last 10 s, else null. */
const freshRtt = () => (app.rtt != null && performance.now() - app.rttAt < 10000 ? app.rtt : null);

function send(cmd) {
  if (!app.link) return;
  app.link.send(cmd);
  noteSent(cmd);
  log('sent', cmd);
}
let sendTimers = {};
function sendThrottled(key, cmd, ms = 60) {     // sliders and the colour picker fire fast
  if (sendTimers[key]?.link === app.link) { sendTimers[key].cmd = cmd; return; }
  send(cmd);
  const pending = { cmd: null, link: app.link };
  sendTimers[key] = pending;
  setTimeout(() => {
    if (sendTimers[key] !== pending) return;
    delete sendTimers[key];
    if (pending.cmd && app.link === pending.link) send(pending.cmd);
  }, ms);
}

// The safety rule: before the first motor or servo command of a session.
const dlg = $('#safety');
function withSafety(fn) {
  if (app.safetyOk) { fn(); return true; }
  const link = app.link;
  dlg.returnValue = '';
  dlg.showModal();
  dlg.onclose = () => {
    if (dlg.returnValue === 'ok' && app.link === link) { app.safetyOk = true; fn(); }
  };
  return false;
}

// RGB LED
const hex = (rgb) => `#${rgb.map((v) => v.toString(16).padStart(2, '0')).join('')}`;
function setRgb(rgb, now = false) {
  app.rgb = rgb;
  $('#rgbPick').value = hex(rgb);
  board?.setLed(rgb);
  const cmd = `rgb ${rgb.join(' ')}`;
  if (now) send(cmd); else sendThrottled('rgb', cmd);
}
$('#rgbPick').oninput = (e) => {
  const v = e.target.value;
  setRgb([1, 3, 5].map((i) => parseInt(v.slice(i, i + 2), 16)));
};
$$('[data-rgb]').forEach((b) => { b.onclick = () => setRgb(b.dataset.rgb.split(',').map(Number), true); });

// Buzzer
$('#btnBeep').onclick = () => {
  const hz = Math.max(100, Math.min(8000, Math.round(+$('#beepHz').value || 2000)));
  const ms = Math.max(1, Math.min(2000, Math.round(+$('#beepMs').value || 200)));
  app.lastBeepMs = ms;
  send(`beep ${hz} ${ms}`);
};

// Servos: sliders hold a pulse; Off lets the servo go limp.
$$('.servo').forEach((row) => {
  const i = +row.dataset.servo;
  const slider = row.querySelector('input[type=range]');
  const out = row.querySelector('output');
  const show = () => {
    const us = +slider.value;
    out.textContent = `${us} µs · ${Math.round((us - 500) / 2000 * 180)}°`;
  };
  slider.addEventListener('pointerdown', (e) => {
    if (!app.safetyOk) { e.preventDefault(); withSafety(() => {}); }
  });
  slider.addEventListener('keydown', (e) => {
    if (!app.safetyOk && e.key !== 'Tab') { e.preventDefault(); withSafety(() => {}); }
  });
  slider.oninput = () => {
    if (!app.safetyOk) { slider.value = app.servoUs[i - 1]; show(); return; }
    app.servoUs[i - 1] = +slider.value;
    show();
    sendThrottled(`servo${i}`, `servo ${i} ${slider.value}`);
  };
  slider.ondblclick = () => {
    if (!app.safetyOk) return;
    slider.value = 1500;
    slider.oninput();
  };
  row.querySelector('.centre').onclick = () => withSafety(() => { slider.value = 1500; slider.oninput(); });
  row.querySelector('.off').onclick = () => send(`servo ${i} off`);
  show();
});

// Motors: hold to run. While held the command is repeated; release sends 0. The board's 1 s time-out is the backstop.
function beginHold(m, dir, btn) {
  if (!motorReady(m) || app.holds[m] || motorTest?.spinning) return;
  const pct = () => dir * Math.round(+$(`#speed${m + 1}`).value);
  const fire = () => {
    app.lastMotorAt = performance.now();
    send(`motor ${m + 1} ${pct()}`);
  };
  fire();
  app.holds[m] = { timer: setInterval(fire, MOTOR_RESEND_MS), btn };
  btn.classList.add('held');
}
function endHold(m, sendZero = true) {
  const h = app.holds[m];
  if (!h) return;
  clearInterval(h.timer);
  h.btn.classList.remove('held');
  app.holds[m] = null;
  if (sendZero) send(`motor ${m + 1} 0`);
}
function endAllHolds(sendZero = true) {
  endHold(0, sendZero);
  endHold(1, sendZero);
}
$$('.hold').forEach((btn) => {
  const m = +btn.dataset.motor - 1;
  const dir = +btn.dataset.dir;
  btn.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    if (!motorReady(m)) return;
    if (!withSafety(() => {})) return;          // first time: the warning; press again to run
    try {
      btn.setPointerCapture(e.pointerId);      // so a release outside the button still stops the motor
    } catch (err) {
      /* no live pointer (synthetic event): pointerup on the button still ends the hold */
    }
    beginHold(m, dir, btn);
  });
  const release = () => { if (app.holds[m]?.btn === btn) endHold(m); };
  btn.addEventListener('pointerup', release);
  btn.addEventListener('pointercancel', release);
  btn.addEventListener('lostpointercapture', release);
  btn.addEventListener('keydown', (e) => {
    if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) {
      e.preventDefault();
      if (motorReady(m) && withSafety(() => {})) beginHold(m, dir, btn);
    }
  });
  btn.addEventListener('keyup', (e) => { if (e.key === 'Enter' || e.key === ' ') release(); });
  btn.addEventListener('contextmenu', (e) => e.preventDefault());
});
$$('input[id^=speed]').forEach((r) => {
  const o = $(`#${r.id}Out`);
  r.oninput = () => { o.textContent = `${r.value} %`; };
  r.oninput();
});
// A motor runs only once its plug has been proved: its encoder counted (PlugCheck). With the plug back to front
// (errata E-015, a straight cable on a V2.0 board) the encoder has no power and never counts, so the motor stays locked.
// Over Wi-Fi the test sketch takes motor commands from v2_bringup 1.3; an older one refuses them itself.
function motorsOff() {
  if (app.link?.kind !== 'wifi' || !app.hello) return '';
  if (fwNumber(app.hello.fw) >= WIFI_MOTORS_FROM) return '';
  return `Over Wi-Fi this board’s test sketch (${app.hello.fw}) keeps the motors off. Upload ${FIRMWARE} to drive ` +
    'them over Wi-Fi, or connect USB.';
}
function motorReady(m) {
  return plugs.ok[m] && !motorsOff();
}
function renderMotorNote() {
  $$('.hold').forEach((b) => { b.disabled = !motorReady(+b.dataset.motor - 1) || !!app.s?.nfault; });
  $$('.motor input[type=range]').forEach((r) => { r.disabled = !motorReady(+r.id.slice(-1) - 1); });
  const note = $('#motorNote');
  const locked = [0, 1].filter((m) => !plugs.ok[m]);
  const off = motorsOff();
  if (!off && !locked.length) { note.hidden = true; return; }
  const text = document.createElement('span');
  if (off) {
    text.textContent = `${off} `;
  } else if (locked.length === 2) {
    text.textContent = 'Each motor stays locked until its plug is checked: turn its wheel by hand and the encoder must ' +
      'count. A back-to-front plug (errata E-015) gives no counts. ';
  } else {
    const m = locked[0];
    text.textContent = `Motor ${2 - m} is checked. Motor ${m + 1} stays locked until its wheel, turned by hand, makes its encoder count. `;
  }
  const open = document.createElement('button');
  open.type = 'button';
  open.className = 'link';
  open.textContent = 'Open the Motor test';
  open.onclick = openMotors;
  note.replaceChildren(text, open);
  note.hidden = false;
}
renderMotorNote();
window.addEventListener('blur', () => { endAllHolds(); motorTest?.abort(); });
document.addEventListener('visibilitychange', () => { if (document.hidden) { endAllHolds(); motorTest?.abort(); } });

// STOP: motors, servos and the buzzer off.
function stopAll() {
  endAllHolds(false);
  motorTest?.abort();
  if (!app.link) return;
  sendTimers = {};
  send('stop');
  sonar?.mute();                                   // the Sonar test's parking beeps stop too
  lineTest?.mute();                                // and the Line test's notes
  resetOutputsUi(false);
}
$('#btnStop').onclick = stopAll;
$('#btnStopFull').onclick = stopAll;
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !dlg.open && !wifiSetup.open) {
    e.preventDefault();
    if (viewer.classList.contains('max')) setFull(false);     // the stand-in for full screen; the browser ends a real one
    closeGame();
    closeSonar();
    closeLine();
    closeMotors();
    stopAll();
  }
  if (app.mode === 'demo' && !e.repeat && (e.key === 'u' || e.key === 'b') && !/INPUT|TEXTAREA/.test(e.target.tagName)) {
    app.link.press(e.key === 'u' ? 'user' : 'boot', true);
  }
});
document.addEventListener('keyup', (e) => {
  if (app.mode === 'demo' && (e.key === 'u' || e.key === 'b')) app.link?.press(e.key === 'u' ? 'user' : 'boot', false);
});

// Demo: the arrow keys tilt the demo board, which also flies the plane in the game.
const ARROWS = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
const arrowsDown = new Set();
function steerDemo() {
  let x = 0;
  let y = 0;
  for (const key of arrowsDown) { x += ARROWS[key][0]; y += ARROWS[key][1]; }
  app.link?.steer?.(x, y);
}
document.addEventListener('keydown', (e) => {
  if (!ARROWS[e.key] || app.mode !== 'demo' || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
  e.preventDefault();
  arrowsDown.add(e.key);
  steerDemo();
});
document.addEventListener('keyup', (e) => { if (arrowsDown.delete(e.key)) steerDemo(); });
window.addEventListener('blur', () => { arrowsDown.clear(); steerDemo(); });

function resetOutputsUi(ledToo = true) {
  if (ledToo) { app.rgb = [0, 0, 0]; $('#rgbPick').value = '#000000'; board?.setLed([0, 0, 0]); }
  [0, 1, 2, 3].forEach((i) => board?.setServo(i, false));
  [0, 1].forEach((i) => board?.setMotor(i, false));
}

// ------------------------------------------------------------------------------------------------ demo panel
$$('#demoCard [name]').forEach((el) => {
  const apply = () => {
    if (el.type === 'radio') { if (el.checked) demo[el.name] = el.value; } else demo[el.name] = el.checked;
  };
  el.onchange = apply;
  apply();
});

setMode('off');
loadBoardView();
window.rcTwin = {   // for the browser console
  app, demo, plugs,
  get board() { return board; }, get game() { return game; }, get sonar() { return sonar; }, get line() { return lineTest; },
  get motors() { return motorTest; },
};
