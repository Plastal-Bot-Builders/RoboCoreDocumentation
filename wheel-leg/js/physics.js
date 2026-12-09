// The simulated robot's physics: a planar wheel-leg robot (two wheels, a body that balances above them, legs that
// change its height). A simplified model for trying the app, NOT the MuJoCo model the ML work trains on.
// Numbers are from RoboCore_V2/mech/balance_bot/urdf/build_log_v3.txt (v3 robot, 521 g) and rl/docs/sim_to_real.md.

export const MODEL = {
  bodyMass: 0.4589,          // kg, everything that tips (robot without its wheels)
  wheelMass: 0.062,          // kg, both wheels
  wheelInertia: 2 * 3.1965e-5, // kg m2 about the axle, both wheels
  rotorInertia: 2 * 3e-4,    // kg m2, the gearmotors' reflected rotor inertia (MuJoCo armature), both
  wheelRadius: 0.04,         // m
  track: 0.1636,             // m between the wheel centres
  yawInertia: 0.0012,        // kg m2 about the vertical, estimated
  stallTorque: 0.14,         // N m per wheel at full duty (DG01D-E)
  noLoadSpeed: 18,           // rad/s at full duty
  driverLimit: 0.20,         // N m per wheel
  g: 9.81,
  counts: 585,               // encoder counts per wheel turn (12 CPR x 48:1, x4 decoding), still to be checked
  usPerDeg: 11.1,            // MG90S pulse width per degree
  hipRate: 34.4,             // deg/s, how fast the height command ramps (0.6 rad/s)
  speedAccel: 0.5,           // m/s2, how fast the speed command ramps
  turnAccel: 5,              // rad/s2, how fast the turn command ramps
  maxSpeed: 0.3,             // m/s
  maxTurn: 2,                // rad/s
  hipMin: -38, hipMax: 38,   // deg while driving
  standHip: 20,              // deg, the standing pose
  parkPitch: -28,            // deg, resting on the tail skid with the legs down (nose up); also "past saving" backwards
  frontFallPitch: 45,        // deg, past this it is lying on its front
};

const rad = (d) => d * Math.PI / 180;
const deg = (r) => r * 180 / Math.PI;
export const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function table(points) {
  return (x) => {
    if (x <= points[0][0]) return points[0][1];
    for (let i = 1; i < points.length; i++) {
      if (x <= points[i][0]) {
        const [x0, y0] = points[i - 1], [x1, y1] = points[i];
        return y0 + (y1 - y0) * (x - x0) / (x1 - x0);
      }
    }
    return points[points.length - 1][1];
  };
}

/** Centre of mass above the axle (m) for a hip angle (deg). 52.1 mm at -40, 74.5 at 0, 86.4 at +20. */
export const comHeight = (hip) => 0.0745 + 0.0348 * Math.sin(rad(hip));

/** The body's inertia about its centre of mass (kg m2). 0.000529 at -40, 0.000743 at 0, 0.000903 at +20. */
export const bodyInertia = (hip) => {
  const s = Math.sin(rad(hip));
  return 0.000743 + 0.000421 * s + 0.000137 * s * s;
};

/** The body pitch (deg, + = nose down) at which the robot balances, for a hip angle. */
export const balancePitch = table([[-40, 5.3], [-30, 1.4], [-20, -1.1], [0, -2.5], [20, -0.8], [40, 2.9]]);

/**
 * Where the robot comes to rest when it lies back on its tail skid, and when it lies on its front (deg), for a hip
 * angle. Measured on the outline of the R5 design (tests/model3d.test.mjs checks them against the 3D model).
 * The skid only catches the robot with the legs down: standing tall, it tips back much further.
 */
export const tailRestPitch = table([[-40, -26.2], [-38, -28], [-30, -36.1], [-20, -47], [-10, -57], [0, -63.9], [10, -67.5], [20, -68.7], [30, -68.2], [40, -66.7]]);
export const frontRestPitch = table([[-40, 70.2], [-30, 67.2], [-20, 66.8], [-10, 68], [0, 70.1], [10, 72.9], [20, 76.2], [30, 79.9], [40, 83.9]]);

/** Height of the hip pivots above the floor (mm) while balancing. */
export const baseHeight = table([[-40, 84.7], [-30, 90.0], [-20, 96.9], [0, 112.2], [20, 127.6], [40, 141.6]]);

function inertias(hip) {
  const M = MODEL, l = comHeight(hip), r = M.wheelRadius;
  return {
    l,
    m11: (M.wheelMass + M.bodyMass) * r * r + M.wheelInertia + M.rotorInertia,
    m12c: M.bodyMass * r * l,           // times cos(lean), minus the rotor inertia
    m22: bodyInertia(hip) + M.bodyMass * l * l + M.rotorInertia,
  };
}

/**
 * The balance controller's gains for a hip angle: duty = -K . [lean (rad), lean rate (rad/s), speed error (m/s),
 * travel error (m)]. A discrete LQR at 100 Hz on the model linearised about upright.
 */
export function balanceGains(hip, dt = 0.01) {
  const M = MODEL, r = M.wheelRadius;
  const { l, m11, m12c, m22 } = inertias(hip);
  const m12 = m12c - M.rotorInertia;
  const det = m11 * m22 - m12 * m12;
  const mgl = M.bodyMass * M.g * l;
  const kb = M.stallTorque / M.noLoadSpeed;
  const aT = -(m11 + m12) / det;        // lean acceleration per N m of wheel torque
  const bT = r * (m22 + m12) / det;     // forward acceleration per N m
  // torque = 2 ks u - 2 kb (v / r - leanRate)
  const A = [
    [0, 1, 0, 0],
    [m11 * mgl / det, aT * 2 * kb, -aT * 2 * kb / r, 0],
    [-r * m12 * mgl / det, bT * 2 * kb, -bT * 2 * kb / r, 0],
    [0, 0, 1, 0],
  ];
  const B = [0, aT * 2 * M.stallTorque, bT * 2 * M.stallTorque, 0];
  const { Ad, Bd } = discretise(A, B, dt);
  const Q = [60, 1.0, 25, 40];          // lean, lean rate, speed, travel
  const R = 6;
  return dlqr(Ad, Bd, Q, R);
}

function matMul(a, b) {
  const n = a.length, m = b[0].length, k = b.length;
  const out = Array.from({ length: n }, () => new Array(m).fill(0));
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) {
    let s = 0;
    for (let x = 0; x < k; x++) s += a[i][x] * b[x][j];
    out[i][j] = s;
  }
  return out;
}

function discretise(A, B, dt) {
  const n = A.length;
  const I = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? 1 : 0)));
  // Ad = sum (A dt)^k / k!,  Bd = sum A^k dt^(k+1) / (k+1)! . B
  let term = I.map((row) => row.slice());
  const Ad = I.map((row) => row.slice());
  const S = I.map((row) => row.map((v) => v * dt));
  for (let k = 1; k <= 8; k++) {
    term = matMul(term, A).map((row) => row.map((v) => v * dt / k));
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      Ad[i][j] += term[i][j];
      S[i][j] += term[i][j] * dt / (k + 1);
    }
  }
  const Bd = S.map((row) => row.reduce((s, v, j) => s + v * B[j], 0));
  return { Ad, Bd };
}

/** Single-input discrete LQR by iterating the Riccati equation. Q is a diagonal. */
function dlqr(A, B, Q, R) {
  const n = A.length;
  let P = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? Q[i] : 0)));
  let K = new Array(n).fill(0);
  for (let it = 0; it < 4000; it++) {
    const PA = matMul(P, A);
    const PB = P.map((row) => row.reduce((s, v, j) => s + v * B[j], 0));
    const BtPB = B.reduce((s, v, i) => s + v * PB[i], 0);
    const BtPA = Array.from({ length: n }, (_, j) => B.reduce((s, v, i) => s + v * PA[i][j], 0));
    const Knew = BtPA.map((v) => v / (R + BtPB));
    const AtPA = matMul(A[0].map((_, j) => A.map((row) => row[j])), PA);
    const AtPB = Array.from({ length: n }, (_, i) => A.reduce((s, row, k) => s + row[i] * PB[k], 0));
    const Pn = AtPA.map((row, i) => row.map((v, j) => v - AtPB[i] * Knew[j] + (i === j ? Q[i] : 0)));
    let change = 0;
    for (let i = 0; i < n; i++) change = Math.max(change, Math.abs(Knew[i] - K[i]));
    P = Pn;
    K = Knew;
    if (it > 10 && change < 1e-10) break;
  }
  return K;
}

const GAIN_HIPS = [-40, -20, 0, 20, 40];
let gainTable = null;

/** Gains for any hip angle, interpolated between a few computed once. */
export function gainsAt(hip) {
  gainTable ??= GAIN_HIPS.map((h) => balanceGains(h));
  const x = clamp((hip + 40) / 20, 0, GAIN_HIPS.length - 1);
  const i = Math.min(GAIN_HIPS.length - 2, Math.floor(x)), f = x - i;
  return gainTable[i].map((k, j) => k + (gainTable[i + 1][j] - k) * f);
}

/** A robot standing upright and still on the floor. */
export function newBody(hip = MODEL.standHip) {
  return {
    lean: 0, leanRate: 0,     // rad, rad/s: the centre of mass's line from vertical, + = forward
    speed: 0,                 // m/s along the heading
    yaw: 0, yawRate: 0,       // rad, rad/s, + = turning left
    x: 0, y: 0,               // m on the floor
    hip,                      // deg, both legs
    wheel: [0, 0],            // rad turned, left and right, + = forward
    wheelRate: [0, 0],        // rad/s relative to the body
    travelErr: 0, yawErr: 0,  // the controller's integrators
    duty: [0, 0],             // what the motors get, left and right
    refSpeed: 0, refTurn: 0, refHip: hip,
  };
}

/** One 100 Hz step of the balance controller. cmd = { speed, turn, hip } as the driver asked. */
export function control(b, cmd, dt = 0.01) {
  const M = MODEL;
  const step = (now, want, rate) => now + clamp(want - now, -rate * dt, rate * dt);
  b.refSpeed = step(b.refSpeed, clamp(cmd.speed, -M.maxSpeed, M.maxSpeed), M.speedAccel);
  b.refTurn = step(b.refTurn, clamp(cmd.turn, -M.maxTurn, M.maxTurn), M.turnAccel);
  b.refHip = step(b.refHip, clamp(cmd.hip, M.hipMin, M.hipMax), M.hipRate);
  b.hip = b.refHip;           // an MG90S follows a slow ramp closely
  b.travelErr = clamp(b.travelErr + (b.speed - b.refSpeed) * dt, -0.08, 0.08);
  b.yawErr = clamp(b.yawErr + (b.refTurn - b.yawRate) * dt, -0.5, 0.5);
  const K = gainsAt(b.hip);
  const hold = b.refSpeed / M.wheelRadius / M.noLoadSpeed;   // the duty that keeps this speed with no load
  const u = hold - (K[0] * b.lean + K[1] * b.leanRate + K[2] * (b.speed - b.refSpeed) + K[3] * b.travelErr);
  const turn = clamp(0.22 * (b.refTurn - b.yawRate) + 1.6 * b.yawErr, -0.5, 0.5);
  const want = [clamp(u - turn, -1, 1), clamp(u + turn, -1, 1)];
  b.duty = [0.5 * b.duty[0] + 0.5 * want[0], 0.5 * b.duty[1] + 0.5 * want[1]];
}

/** Physics for dt seconds with the motors at b.duty. push = a forward force (N) at the centre of mass. */
export function advance(b, dt, push = 0) {
  const M = MODEL, r = M.wheelRadius, half = M.track / 2;
  const { l, m11, m12c, m22 } = inertias(b.hip);
  const kb = M.stallTorque / M.noLoadSpeed;
  const spin = b.speed / r - b.leanRate;                 // mean wheel speed relative to the body
  const diff = b.yawRate * half / r;
  const rate = [spin - diff, spin + diff];
  const torque = rate.map((w, i) => clamp(M.stallTorque * b.duty[i] - kb * w, -M.driverLimit, M.driverLimit));
  const tau = torque[0] + torque[1];
  const s = Math.sin(b.lean), c = Math.cos(b.lean);
  const m12 = m12c * c - M.rotorInertia;
  const det = m11 * m22 - m12 * m12;
  const rhs1 = tau + push * r + M.bodyMass * r * l * s * b.leanRate * b.leanRate;
  const rhs2 = -tau + push * l * c + M.bodyMass * M.g * l * s;
  const wheelAcc = (m22 * rhs1 - m12 * rhs2) / det;
  const leanAcc = (m11 * rhs2 - m12 * rhs1) / det;
  const yawI = M.yawInertia + (M.wheelInertia + M.rotorInertia) * half * half / (r * r) + M.wheelMass * half * half;
  const yawAcc = (torque[1] - torque[0]) * half / r / yawI;

  b.speed += wheelAcc * r * dt;
  b.leanRate += leanAcc * dt;
  b.lean += b.leanRate * dt;
  b.yawRate += yawAcc * dt;
  b.yaw += b.yawRate * dt;
  b.x += b.speed * Math.cos(b.yaw) * dt;
  b.y += b.speed * Math.sin(b.yaw) * dt;
  const spinNow = b.speed / r - b.leanRate, diffNow = b.yawRate * half / r;
  b.wheelRate = [spinNow - diffNow, spinNow + diffNow];
  b.wheel[0] += b.wheelRate[0] * dt;
  b.wheel[1] += b.wheelRate[1] * dt;
}

/** The body's pitch as the board's motion sensor sees it (deg, + = nose down). */
export const bodyPitch = (b) => deg(b.lean) + balancePitch(b.hip);

/** 'back' when it has come down on its tail skid, 'front' when it is past saving forwards, else ''. */
export function fallen(b) {
  const pitch = bodyPitch(b);
  if (pitch <= MODEL.parkPitch) return 'back';
  if (pitch >= MODEL.frontFallPitch) return 'front';
  return '';
}
