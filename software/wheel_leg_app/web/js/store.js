// The app's settings, kept in the browser. They describe how THIS robot is wired, because that is what the tests find
// out: which motor is the left wheel, which way each one turns, where each hip servo's centre is.

const KEY = 'rc-wheelleg-v1';

export const DEFAULTS = {
  wifiKey: '',                 // the robot hotspot's password, remembered on this phone
  wheels: {
    // reversed: the motor is mounted so that + turns the wheel backward.
    // encoderFlipped: the encoder counts DOWN when its own motor is driven with +.
    left: { motor: 1, reversed: false, encoderFlipped: false },
    right: { motor: 2, reversed: true, encoderFlipped: false },   // the right gearmotor is mounted mirrored
    countsPerTurn: 585,        // 12 CPR x 48:1, x4 decoding: to be measured on the real wheel
  },
  hips: {
    left: { servo: 1, reversed: false, centre: 1500 },
    right: { servo: 2, reversed: true, centre: 1500 },   // mirrored
    usPerDeg: 11.1,            // MG90S
    min: -38, max: 38,         // degrees; + = body up
  },
  level: { pitch: 0, roll: 0 },   // what the board reads when the robot sits level, taken off the tilt shown
  motorSpeed: 40,              // % for the wheel tests
  driveSpeed: 0.2,             // m/s at full stick, simulated robot
  ownSpeed: 0.1,               // the same for a real robot that balances (v2_bringup 1.13): slow the first time
  followPhone: false,          // false: a phone shows the app sideways however it is held. true: upright when held upright
  checks: {},                  // bench checks: id -> { result: 'pass' | 'fail', note, at }
  scale: {},                   // T1 kitchen-scale readings: 'off' and '-40'..'40' -> grams
};

function merge(base, saved) {
  if (Array.isArray(base) || typeof base !== 'object' || base === null) return saved === undefined ? base : saved;
  const out = {};
  for (const k of Object.keys(base)) out[k] = merge(base[k], saved?.[k]);
  // free-form maps keep whatever was saved
  if (saved && typeof saved === 'object') for (const k of Object.keys(saved)) if (!(k in out)) out[k] = saved[k];
  return out;
}

export function loadSettings(storage = globalThis.localStorage) {
  let saved;
  try {
    saved = JSON.parse(storage?.getItem(KEY) || 'null');
  } catch {
    saved = null;
  }
  return merge(structuredClone(DEFAULTS), saved || undefined);
}

export function saveSettings(settings, storage = globalThis.localStorage) {
  try {
    storage?.setItem(KEY, JSON.stringify(settings));
  } catch {
    /* private mode or full: the settings still work until the page closes */
  }
}
