#pragma once

// Wheel-leg robot: balance and drive on the board itself, for the phone app's Drive screen (v2_bringup 1.6).
//
// The phone sends what the driver wants ("drive V W H", 10 times a second). The board runs the balance loop itself,
// 100 times a second, because Wi-Fi is too slow and too uneven to balance through. Commands and state fields:
// RoboCore_WheelLeg_App/docs/DRIVE_PROTOCOL_proposal.md, plus the bench mode and the wiring commands below.
//
// The balance controller is the MuJoCo simulation's reference LQR (RoboCore/mechanical/balance_bot/urdf/view.py,
// class Driver; gains from robocore_wheel_leg_v3/balance_lqr.txt), moved here unchanged:
//   state  = [travel error (m), lean of the centre of mass over the axle (rad, + = forward),
//             forward speed - wanted speed (m/s), pitch rate (rad/s)]
//   torque = -K . state, N m for both wheels together; turning adds a difference from a yaw-rate PI loop on the gyro
//   duty   = (torque per wheel + kb * wheel speed) / kt, where kt = torque at full duty and kb = kt / no-load speed
// In the simulation it had the true state 1000 times a second. Here it has the motion sensor (Mahony filter), the
// encoders and 100 Hz, and the motor numbers (0.14 N m, 18 rad/s) are the simulation's, NOT measured on these motors.
// `tune NAME VALUE` changes any of them without new firmware; `tune` lists them.
//
// 1.7 (2026-12-24): the numbers below are now fitted to the real robot's own logs (it answers later than the simulation, its gears
// have play, its motors are weaker and faster), and `trim` lets the balance point follow where the robot really stands.
//
// 1.8 (2026-12-24): with 1.7 the robot stood by itself but rolled 14 cm back and forth every 2.4 s (Fred's video): the motors do
// not turn below about 13 % duty and only 4 % was allowed for. `dead` is now 9.5 %, brought in smoothly over `soft`, with calmer gains.
// 1.9 (2026-12-24): 1.8 stood 81+, 67 and 32 s within a few cm but buzzed at 14.5 Hz (its board log): the pitch rate term was
// too strong for the play in the gears. Now two sets of numbers: calm ones (c0..c3, cdead) while it stands nearly upright,
// 1.8's firm ones (k0..k3, dead) once it leans, blended in between (calmto, firmfrom).
//
// 1.13 (2026-12-24): driving from the phone app. The app starts and stops the same run as the USER button (solo.h) and uses this
// robot's own wiring and numbers: before, it sent its own on connecting, which would have made the wheels run away.
//
// 1.14 (2026-12-24): driving by phone worked, but it shook twice as much as when standing (its log): back and forth 14 times a second,
// because the lean that goes with driving kept the firm numbers on, and left and right 10 times a second from steering too hard. Now
// it has its own numbers while it drives (go...), and it helps each wheel along the way that wheel should turn anyway.
//
// 1.16 (2026-12-24): the legs can move while it balances: legWant, degrees from level for each hip servo, + = body up.
//
// Modes: idle (the test commands work), starting, balancing, parking, fallen, and bench: wheels in the air, the stick
// turns the wheels and the height slider moves the hips, with no balancing.

#include <Arduino.h>
#include <math.h>

namespace WheelLeg {

enum Mode : uint8_t { IDLE, STARTING, BALANCING, PARKING, FALLEN, BENCH };
inline const char* const MODE_NAME[] = {"idle", "starting", "balancing", "parking", "fallen", "bench"};

// ---------------------------------------------------------------- the robot (v3 model, as the simulations)

constexpr float R_W = 0.040f;                 // wheel radius, m
constexpr float TRACK = 0.1636f;              // between the wheel centres, m
constexpr float HIP_MIN = -38, HIP_MAX = 38, HIP_STAND = 20;   // deg, + = body up
constexpr float HIP_RATE = 34.4f;             // deg/s (0.6 rad/s, as view.py)
constexpr float ACCEL = 0.5f, YAW_ACCEL = 5.0f;   // m/s2, rad/s2: how fast the wishes ramp
constexpr float STICK_ACCEL = 0.15f, STICK_LEAN = 0.08f;   // m/s2, rad: a stick is moved suddenly. With 0.3 m/s at 0.5 m/s2 every pretend robot
                                              // fell; with these (and 0.2 m/s) none of 210 did in 20 s of rough driving each, pushed or not
constexpr float V_MAX = 0.3f, W_MAX = 2.0f;   // m/s, rad/s
constexpr float PARK_PITCH = -28, FRONT_PITCH = 45;   // deg: down on the tail skid, past saving forwards
constexpr float RUNAWAY = 15;                 // rad/s at the wheel (0.6 m/s): never needed while balancing
constexpr uint32_t DRIVE_LEASE_MS = 400;      // no drive command for this long: speed and turn go to zero
constexpr uint32_t START_WAIT_MS = 20000;     // balance on: a hand has this long to hold it upright
constexpr float DEG = 0.01745329f;

// Body pitch (deg, + = nose down) at which the centre of mass is over the axle, for a hip angle (v3 build log).
inline float balancePitch(float hip) {
  static const float H[] = {-40, -30, -20, 0, 20, 40}, P[] = {5.3f, 1.4f, -1.1f, -2.5f, -0.8f, 2.9f};
  if (hip <= H[0]) return P[0];
  for (int i = 1; i < 6; i++)
    if (hip <= H[i]) return P[i - 1] + (P[i] - P[i - 1]) * (hip - H[i - 1]) / (H[i] - H[i - 1]);
  return P[5];
}

// ---------------------------------------------------------------- wiring (the app sends its settings)

struct WheelWiring { int motor; bool reversed; bool encFlipped; };  // reversed: + turns the wheel backward
struct HipWiring { int servo; bool reversed; int centre; };         // reversed: a longer pulse lowers the body
// 1.7: as measured on Fred's robot (board turned round: USB socket to the front). Pulse 1500 on both hips = legs level.
constexpr WheelWiring WHEELS[2] = {{1, true, true}, {2, true, false}};
constexpr HipWiring HIPS[2] = {{1, false, 1440}, {2, true, 1560}};
constexpr float LEVEL = 3.0f;
constexpr float FRONT = -1;                   // the board's X points to the back: the USB socket is at the robot's front
inline WheelWiring wheels[2] = {WHEELS[0], WHEELS[1]};                  // [left, right]
inline HipWiring hips[2] = {HIPS[0], HIPS[1]};
inline float countsPerTurn = 585, usPerDeg = 3, levelPitch = LEVEL;

// ---------------------------------------------------------------- numbers `tune` can change

constexpr float K0 = -0.36f, K1 = -0.703f, K2 = -0.393f, K3 = -0.0438f, DEAD = 0.14f, SOFT = 0.08f, XERR = 0.038f;
constexpr float C0 = -0.279f, C1 = -0.352f, C2 = -0.326f, C3 = -0.0224f, CDEAD = 0.15f;   // nearly upright
constexpr float G0 = -0.244f, G1 = -0.501f, G2 = -0.327f, G3 = -0.023f, GDEAD = 0.112f, GSOFT = 0.053f;   // the same while it drives
constexpr float TRIM_MAX = 0.087f;            // rad: the balance point may move this far (5 deg)

struct Tune {
  float k[4] = {K0, K1, K2, K3};   // simulation: -0.5, -2.30552, -0.61372, -0.25153 (shook at 8 Hz on the robot)
  float kt = 0.10f;       // N m per wheel at full duty (measured; the simulation used 0.14)
  float w0 = 26.1f;       // rad/s at full duty with no load (measured; simulation 18)
  float kyaw = 0.015f, kiyaw = 0.15f, diffMax = 0.06f;   // turning: N m per rad/s, N m per rad, cap in N m
  float xErrMax = XERR;  // m of travel error the controller may see
  float dead = DEAD;      // duty added so a small push still turns a wheel (0 = off until measured)
  float soft = SOFT;      // duty over which `dead` comes in; 0 = a sudden step, which rattles the gears
  float benchKp = 0.03f;  // wheels in the air: duty per rad/s of speed error
  float akp = 0.5f;       // motion filter: trust in the accelerometer while driving (2 when idle)
  float calm[4] = {C0, C1, C2, C3}, calmDead = CDEAD;
  float calmTo = 0.0183f, firmFrom = 0.101f;             // rad of lean: calm below the first, firm above the second
  float hold = 2.949f;      // s: after a knock it takes this long to go from firm back to calm
  float trim = 0.30f;    // a second: how fast the balance point follows where the robot really stands (0 = off)
  // Only while a phone's stick drives it (the routine in solo.h keeps the numbers it was tested with):
  float go[4] = {G0, G1, G2, G3}, goDead = GDEAD, goSoft = GSOFT;
  float goCalmTo = 0.0486f, goFirmFrom = 0.111f, goHold = 0.42f;   // driving needs some lean, so firm only later and for less long
  float goKyaw = 0.0085f, goKiyaw = 0.025f;              // gentler steering
  float goWay = 0.162f;   // how much of the friction is overcome the way the wheel should turn, not the way the push points (0..1)
  float goSpeed = 0.151f; // how much of the duty for the wished speed is given straight away
  float ease = 1.02f;     // a second: how fast it goes back to the standing numbers after a drive
  // Only while it stands (1.10 used the turning numbers all the time and wiggled left and right 10 times a second):
  float restKyaw = 0.0078f, restKiyaw = 0.05f;           // gentler steering
  float slip = 0.238f;     // how much of the motors' own braking is made up for (all of it feeds the buzz)
  float pair = 0.256f;     // calm: 1 = friction is overcome for both wheels together, 0 = each wheel for itself
  float leanOn = 0.1f;    // rad: balancing starts once a hand holds it this close to its balance point
};
inline Tune tune;

struct TuneKey { const char* name; float* value; float lo, hi; };
inline const TuneKey TUNE_KEYS[] = {
  {"k0", &tune.k[0], -20, 20}, {"k1", &tune.k[1], -50, 50}, {"k2", &tune.k[2], -20, 20}, {"k3", &tune.k[3], -20, 20},
  {"kt", &tune.kt, 0.01f, 2}, {"w0", &tune.w0, 1, 100}, {"kyaw", &tune.kyaw, 0, 1}, {"kiyaw", &tune.kiyaw, 0, 1},
  {"diff", &tune.diffMax, 0, 0.5f}, {"xerr", &tune.xErrMax, 0, 0.5f}, {"dead", &tune.dead, 0, 0.6f},
  {"benchkp", &tune.benchKp, 0, 1}, {"akp", &tune.akp, 0, 5}, {"leanon", &tune.leanOn, 0.02f, 0.6f},
  {"trim", &tune.trim, 0, 1}, {"soft", &tune.soft, 0, 0.2f},
  {"restkyaw", &tune.restKyaw, 0, 1}, {"restkiyaw", &tune.restKiyaw, 0, 1}, {"slip", &tune.slip, 0, 1.5f}, {"hold", &tune.hold, 0, 10}, {"pair", &tune.pair, 0, 1},
  {"c0", &tune.calm[0], -20, 20}, {"c1", &tune.calm[1], -50, 50}, {"c2", &tune.calm[2], -20, 20}, {"c3", &tune.calm[3], -20, 20},
  {"g0", &tune.go[0], -20, 20}, {"g1", &tune.go[1], -50, 50}, {"g2", &tune.go[2], -20, 20}, {"g3", &tune.go[3], -20, 20},
  {"gdead", &tune.goDead, 0, 0.6f}, {"gsoft", &tune.goSoft, 0.001f, 0.2f}, {"gcalmto", &tune.goCalmTo, 0, 1}, {"gfirmfrom", &tune.goFirmFrom, 0, 1},
  {"ghold", &tune.goHold, 0, 10}, {"gkyaw", &tune.goKyaw, 0, 1}, {"gkiyaw", &tune.goKiyaw, 0, 1}, {"gway", &tune.goWay, 0, 1}, {"gspeed", &tune.goSpeed, 0, 2}, {"ease", &tune.ease, 0.1f, 20},
  {"cdead", &tune.calmDead, 0, 0.6f}, {"calmto", &tune.calmTo, 0, 1}, {"firmfrom", &tune.firmFrom, 0, 1},
};

// ---------------------------------------------------------------- state

struct Wish { float v, w, h; };
inline Mode mode = IDLE;
inline Wish want{0, 0, HIP_STAND}, ref{0, 0, HIP_STAND};
inline uint32_t wantAt = 0, startedAt = 0, steadySince = 0, refusedAt = 0, fastSince = 0, wrongSince[2] = {0, 0};
inline float hipNow = NAN;                    // deg the hips were last sent; NAN = limp or unknown
inline float pitch = 0, prate = 0, yawRate = 0, lean = 0, vx = 0, x = 0, xRef = 0, yawInt = 0;
inline float wheelAng[2] = {0, 0}, wheelRate[2] = {0, 0}, duty[2] = {0, 0};
inline bool stick = false;                     // a phone's stick drives: speed up and brake gently
inline bool gettingReady = false;              // solo.h: beep, legs to level; the hold-it-upright step comes next
inline float room = 0;                         // m: extra travel error allowed while it drives a routine, so it aims for a fixed spot
inline float heading = 0;                      // rad turned to the left since the balance loop started
inline float leanTrim = 0, moving = 0;        // rad; 0..1: how much of the last second the wheels or body moved
inline bool haveWheels = false, haveXRef = false;
inline float resting = 1, firmNow = 0, going = 0;   // resting: 1 = only standing, 0 = turning; firmNow: 0 = calm, 1 = firm numbers; going: 1 = driving

// ---------------------------------------------------------------- legs (1.16)

inline float ramp(float now, float to, float rate, float dt) { return now + constrain(to - now, -rate * dt, rate * dt); }

constexpr float LEG_US = 11.1f, LEG_MAX = 25;    // pulse per degree (MG90S); the links allow about 40 degrees each way
constexpr float LEG_SOFT = 0.12f;                // s: starts and stops softly
inline float legWant[2] = {0, 0}, legRamp[2] = {0, 0}, legNow[2] = {0, 0};   // [servo 1, servo 2], degrees from level
inline float legRate = 15;                       // deg/s
inline float roll = 0, rollSlow = 0;             // deg the body tips sideways, as the motion sensor sees it; averaged over a second

inline void legsLevel() { legWant[0] = legWant[1] = 0; legRate = 15; }

// Raising or lowering the body also moves its weight a little over the axle: deg the balance point is away from the one with level legs.
inline float legShift() {
  return FRONT * (0.5f * (balancePitch(legNow[0]) + balancePitch(legNow[1])) - balancePitch(0));
}

// Back to the numbers above, whatever an app set before.
inline void useThisRobot() {
  for (int s = 0; s < 2; s++) { wheels[s] = WHEELS[s]; hips[s] = HIPS[s]; }
  countsPerTurn = 585; usPerDeg = 3; levelPitch = LEVEL;
  tune = Tune{};
  haveWheels = false;
}

inline bool busy() { return mode == STARTING || mode == BALANCING || mode == PARKING || mode == BENCH; }

// From safeOutputs(): the outputs are already off, so only forget what was running.
inline void halt() {
  mode = IDLE;
  hipNow = NAN;
  duty[0] = duty[1] = 0;
  want = ref = {0, 0, HIP_STAND};
  yawInt = room = 0;
  for (int i = 0; i < 2; i++) legWant[i] = legRamp[i] = legNow[i] = 0;
  legRate = 15;
  stick = false;
  haveXRef = false;
  resting = 1;
  firmNow = going = 0;
  steadySince = fastSince = wrongSince[0] = wrongSince[1] = 0;
}

inline void reply(const char* cmd, bool ok, const char* msg = "") {
  char line[200];
  snprintf(line, sizeof line, "{\"type\":\"ack\",\"cmd\":\"%s\",\"ok\":%s,\"msg\":\"%s\"}", cmd, ok ? "true" : "false", msg);
  appReply(line);
}

inline void event(const char* name, const char* msg) {
  char line[220];
  snprintf(line, sizeof line, "{\"type\":\"event\",\"event\":\"%s\",\"msg\":\"%s\"}", name, msg);
  appReply(line);
}

// ---------------------------------------------------------------- outputs

// Wheel angle in rad, + = rolling forward (the same sign rule as the app's robot.js).
inline float wheelAngle(int s) {
  const WheelWiring& c = wheels[s];
  return (c.reversed != c.encFlipped ? -1.0f : 1.0f) * encRead(c.motor - 1) * 6.2831853f / countsPerTurn;
}

inline float deadNow = CDEAD;
inline float softNow = SOFT;
// way: which way, and how surely, the motor's friction has to be overcome. along (-1..1): that share of it goes the way the wheel should turn
inline void driveWheel(int s, float d, float way, float along = 0) {
  d = constrain(d, -1.0f, 1.0f);
  if (deadNow > 0 && softNow > 0) d = (1 - deadNow) * d + deadNow * ((1 - fabsf(along)) * constrain(way / softNow, -1.0f, 1.0f) + along);
  else if (deadNow > 0 && fabsf(d) > 0.01f) d = copysignf(deadNow + (1 - deadNow) * fabsf(d), d);
  duty[s] = d;
  const int m = wheels[s].motor - 1;
  if (d == 0) motorStop(m);
  else motorDrive(m, wheels[s].reversed ? -d : d);
  motorDeadline[m] = millis() + 150;          // if this loop ever stops, the output watchdog stops the motor
}

inline void driveWheel(int s, float d) { driveWheel(s, d, d); }

inline void stopWheels() {
  for (int s = 0; s < 2; s++) {
    motorStop(wheels[s].motor - 1);
    motorDeadline[wheels[s].motor - 1] = 0;
    duty[s] = 0;
  }
}

inline void sendHips(float deg) {
  hipNow = deg;
  for (int s = 0; s < 2; s++) {
    const HipWiring& c = hips[s];
    const long us = lroundf(c.centre + (c.reversed ? -1 : 1) * (deg * usPerDeg + legNow[c.servo == 2] * LEG_US));
    servoAttach(c.servo - 1);
    servoWriteUs(c.servo - 1, constrain(us, 500L, 2500L));
  }
}


// ---------------------------------------------------------------- the loop

// 100 times a second from streamTick(), right after the motion filter. g = gyro in deg/s with its offset taken off.
inline void control(const float g[3], float dt) {
  dt = constrain(dt, 0.002f, 0.05f);
  const uint32_t now = millis();
  mahonyKp = busy() ? tune.akp : 2.0f;

  // How the robot sits: body pitch (+ = nose down), pitch rate, turn rate (+ = left). Board: X forward, Y left, Z up.
  const float r20 = 2 * (q1 * q3 - q0 * q2), r21 = 2 * (q2 * q3 + q0 * q1), r22 = q0 * q0 - q1 * q1 - q2 * q2 + q3 * q3;
  pitch = asinf(constrain(-r20, -1.0f, 1.0f)) / DEG - levelPitch;
  roll = asinf(constrain(r21, -1.0f, 1.0f)) / DEG;
  rollSlow += (roll - rollSlow) * dt;
  prate = g[1] * DEG;
  yawRate = (r20 * g[0] + r21 * g[1] + r22 * g[2]) * DEG;

  // Legs: towards where they should be, starting and stopping softly.
  if (!isnan(hipNow) && (legWant[0] != legNow[0] || legWant[1] != legNow[1])) {
    for (int i = 0; i < 2; i++) {
      legRamp[i] = ramp(legRamp[i], constrain(legWant[i], -LEG_MAX, LEG_MAX), legRate, dt);
      legNow[i] += (legRamp[i] - legNow[i]) * dt / (LEG_SOFT + dt);
      if (fabsf(legWant[i] - legNow[i]) < 0.02f) legNow[i] = legWant[i];
    }
    sendHips(hipNow);
  }

  // Wheels: angle and a lightly filtered speed (one encoder count in 10 ms is about 1 rad/s).
  const float a = dt / (0.03f + dt);
  for (int s = 0; s < 2; s++) {
    const float ang = wheelAngle(s);
    const float raw = haveWheels ? (ang - wheelAng[s]) / dt : 0;
    wheelAng[s] = ang;
    wheelRate[s] += (raw - wheelRate[s]) * a;
  }
  haveWheels = true;
  vx = R_W * (prate + 0.5f * (wheelRate[0] + wheelRate[1]));            // the wheel's absolute turn = pitch + relative
  x = R_W * (pitch * DEG + 0.5f * (wheelAng[0] + wheelAng[1]));
  lean = (pitch - balancePitch(isnan(hipNow) ? HIP_STAND : hipNow) - legShift()) * DEG;  // the body is rigid about the axle
  heading += yawRate * dt;
  if (!busy()) return;

  if (digitalRead(PIN_MOT_NFAULT) == LOW) {
    safeOutputs();
    event("fault", "Motor driver fault (nFAULT): everything off.");
    return;
  }
  const bool fresh = now - wantAt <= DRIVE_LEASE_MS;
  const float vWant = fresh ? constrain(want.v, -V_MAX, V_MAX) : 0, wWant = fresh ? constrain(want.w, -W_MAX, W_MAX) : 0;

  if (mode == STARTING) {
    stopWheels();
    sendHips(ramp(hipNow, HIP_STAND, HIP_RATE, dt));
    if (fabsf(lean) < tune.leanOn && fabsf(hipNow - HIP_STAND) < 0.5f) {
      if (!steadySince) steadySince = now;
      if (now - steadySince >= 250) {
        mode = BALANCING;
        want = ref = {0, 0, HIP_STAND};
        wantAt = now;
        haveXRef = false;
        yawInt = leanTrim = moving = 0;
        fastSince = 0;
        event("balancing", "Balancing");
      }
    } else steadySince = 0;
    if (mode == STARTING && now - startedAt > START_WAIT_MS) {
      mode = IDLE;                                            // the hips keep holding
      event("stopped", "It was not held upright within 20 s, so balancing was called off.");
    }
    return;
  }

  if (mode == BALANCING || mode == PARKING) {
    // Standing free on the spot, the average lean IS the balance point. Held dead still in a hand it is not, so then it waits.
    if (tune.trim > 0 && mode == BALANCING && ref.v == 0 && ref.w == 0) {
      moving += ((fabsf(prate) > 0.03f || fabsf(wheelRate[0] + wheelRate[1]) > 0.6f ? 1.0f : 0.0f) - moving) * dt;
      if (moving > 0.3f) leanTrim = constrain(leanTrim + constrain(lean - leanTrim, -0.035f, 0.035f) * tune.trim * dt, -TRIM_MAX, TRIM_MAX);
    }
    lean -= leanTrim;
    const bool parking = mode == PARKING;
    float push = 0;                                           // rad: the lean that goes with speeding up or braking
    if (stick) {                                              // and less of it the more the body already leans
      const float a = STICK_ACCEL * constrain(1.5f - fabsf(lean) / STICK_LEAN, 0.0f, 1.0f), to = vWant - ref.v;
      if (fabsf(to) > a * dt + 1e-5f) push = copysignf(a, to) / 9.81f;
      ref.v = ramp(ref.v, vWant, a, dt);
    } else ref.v = ramp(ref.v, parking ? 0 : vWant, ACCEL, dt);
    ref.w = ramp(ref.w, parking ? 0 : wWant, YAW_ACCEL, dt);
    ref.h = ramp(ref.h, parking ? HIP_MIN : constrain(want.h, HIP_MIN, HIP_MAX), HIP_RATE, dt);
    sendHips(ref.h);

    if (!haveXRef) { xRef = x; haveXRef = true; }
    xRef += ref.v * dt;
    const float ex = constrain(x - xRef, -tune.xErrMax - room, tune.xErrMax + room);
    xRef = x - ex;
    // Nearly upright: the calm numbers, or the play in the gears makes it buzz. Knocked or leaning: the firm ones.
    // While it drives, its own numbers, and more lean before it is firm: that much lean belongs to driving.
    const bool go = stick && (ref.v != 0 || ref.w != 0 || vWant != 0 || wWant != 0);
    going = ramp(going, go ? 1 : 0, go ? 10 : tune.ease, dt);
    auto mix = [](float stands, float drives) { return stands + going * (drives - stands); };
    const float calmTo = mix(tune.calmTo, tune.goCalmTo), firmFrom = mix(tune.firmFrom, tune.goFirmFrom), hold = mix(tune.hold, tune.goHold);
    firmNow = max(firmNow - dt / max(hold, 0.001f), constrain((fabsf(lean - push) - calmTo) / max(firmFrom - calmTo, 0.001f), 0.0f, 1.0f));
    const float firm = firmNow;
    float k[4];
    for (int i = 0; i < 4; i++) { const float calm = mix(tune.calm[i], tune.go[i]); k[i] = calm + firm * (tune.k[i] - calm); }
    const float calmDead = mix(tune.calmDead, tune.goDead);
    deadNow = calmDead + firm * (tune.dead - calmDead);
    softNow = mix(tune.soft, tune.goSoft);
    const float u = -(k[0] * ex + k[1] * (lean - push) + k[2] * (vx - ref.v) + k[3] * prate);
    resting = ramp(resting, ref.w == 0 && wWant == 0 && fabsf(yawRate) < 0.5f ? 1 : 0, ref.w != 0 || wWant != 0 ? 20 : 1.5f, dt);
    const float turnKyaw = mix(tune.kyaw, tune.goKyaw), turnKiyaw = mix(tune.kiyaw, tune.goKiyaw);
    const float kyaw = turnKyaw + resting * (tune.restKyaw - turnKyaw), kiyaw = turnKiyaw + resting * (tune.restKiyaw - turnKiyaw);
    const float eYaw = ref.w - yawRate;
    const float lim = 0.5f * tune.diffMax / max(turnKiyaw, 1e-4f);
    yawInt = constrain(yawInt + eYaw * dt, -lim, lim);
    const float diff = constrain(kyaw * eYaw + kiyaw * yawInt, -tune.diffMax, tune.diffMax);
    const float tau[2] = {constrain(0.5f * u - diff, -tune.kt, tune.kt),    // left
                          constrain(0.5f * u + diff, -tune.kt, tune.kt)};   // right: right forward = turn left
    const float kb = tune.kt / tune.w0 * tune.slip, both = tune.pair * resting * (1 - firm);
    const float d[2] = {(tau[0] + kb * wheelRate[0]) / tune.kt, (tau[1] + kb * wheelRate[1]) / tune.kt};
    for (int s = 0; s < 2; s++) {
      const float turns = (ref.v + (s ? 1 : -1) * ref.w * TRACK / 2) / R_W;   // rad/s this wheel should turn
      driveWheel(s, d[s] + going * tune.goSpeed * turns / tune.w0, both * 0.5f * (d[0] + d[1]) + (1 - both) * d[s],
                 going * tune.goWay * constrain(turns / 1.5f, -1.0f, 1.0f));
    }

    if (pitch <= PARK_PITCH || pitch >= FRONT_PITCH) {
      safeOutputs();
      mode = FALLEN;
      event("fell", "It fell over. Motors and servos are off.");
      return;
    }
    if (fabsf(wheelRate[0]) > RUNAWAY || fabsf(wheelRate[1]) > RUNAWAY) { if (!fastSince) fastSince = now; }
    else fastSince = 0;
    if (fastSince && now - fastSince > 500) {
      safeOutputs();
      event("stopped", "The wheels ran faster than 0.6 m/s for half a second: everything off.");
      return;
    }
    if (parking && ref.h <= HIP_MIN + 0.5f && fabsf(vx) < 0.03f) {
      stopWheels();
      mode = IDLE;                                            // legs stay down, so the tail skid catches it
      event("parked", "Parked on the tail skid");
    }
    return;
  }

  if (mode == BENCH) {
    deadNow = tune.dead;
    softNow = tune.soft;
    ref.v = ramp(ref.v, vWant, ACCEL, dt);
    ref.w = ramp(ref.w, wWant, YAW_ACCEL, dt);
    ref.h = ramp(ref.h, constrain(want.h, HIP_MIN, HIP_MAX), HIP_RATE, dt);
    sendHips(ref.h);
    const float target[2] = {(ref.v - ref.w * TRACK / 2) / R_W, (ref.v + ref.w * TRACK / 2) / R_W};
    for (int s = 0; s < 2; s++) {
      if (fabsf(target[s]) < 0.05f) { driveWheel(s, 0); wrongSince[s] = 0; continue; }
      driveWheel(s, target[s] / tune.w0 + tune.benchKp * (target[s] - wheelRate[s]));
      // A wheel that turns hard against its push: its encoder direction setting is wrong, and the loop would run away.
      const bool wrong = fabsf(duty[s]) > 0.2f && wheelRate[s] * duty[s] < 0 && fabsf(wheelRate[s]) > 2;
      if (!wrong) wrongSince[s] = 0;
      else if (!wrongSince[s]) wrongSince[s] = now;
      if (wrongSince[s] && now - wrongSince[s] > 300) {
        safeOutputs();
        event("stopped", s ? "The right wheel turned against its push: wheels off. Check its encoder setting under Wiring."
                           : "The left wheel turned against its push: wheels off. Check its encoder setting under Wiring.");
        return;
      }
    }
  }
}

// ---------------------------------------------------------------- state fields and commands

// The drive fields of each state line, appended before its closing brace.
inline int appendState(char* out, size_t room) {
  const bool floor = mode == BALANCING || mode == PARKING;
  // On the floor: the robot's speed. Wheels in the air: what the wheels would make it do. Otherwise it is not moving.
  const float speed = floor ? vx : mode == BENCH ? R_W * 0.5f * (wheelRate[0] + wheelRate[1]) : 0;
  const float turn = floor ? yawRate : mode == BENCH ? R_W * (wheelRate[1] - wheelRate[0]) / TRACK : 0;
  // A phone gets everything as seen from the robot's real front, the USB socket. Apps on the cable get the board's own directions.
  const float f = wirelessSession ? FRONT : 1;
  const int l = f < 0;
  char hip[24];
  if (isnan(hipNow)) strcpy(hip, "[null,null]");
  else if (wirelessSession) strcpy(hip, "[0,0]");             // this robot stands with its legs level
  else snprintf(hip, sizeof hip, "[%.1f,%.1f]", hipNow, hipNow);
  return snprintf(out, room, ",\"mode\":\"%s\",\"pitch\":%.1f,\"vel\":%.3f,\"yaw_rate\":%.3f,\"hip\":%s,"
                  "\"duty\":[%.3f,%.3f],\"ref\":[%.3f,%.3f,%.1f]",
                  mode == IDLE && gettingReady ? "starting" : MODE_NAME[mode], f * pitch, f * speed, turn, hip, f * duty[l], f * duty[1 - l], f * ref.v, ref.w, wirelessSession ? 0 : ref.h);
}

inline void showTune() {
  char line[1300];
  int n = snprintf(line, sizeof line, "{\"type\":\"tune\"");
  for (const TuneKey& k : TUNE_KEYS) n += snprintf(line + n, sizeof line - n, ",\"%s\":%.5g", k.name, *k.value);
  snprintf(line + n, sizeof line - n, ",\"counts\":%.1f,\"usdeg\":%.2f,\"level\":%.1f}", countsPerTurn, usPerDeg, levelPitch);
  appReply(line);
}

// balance on, and the USER button (solo.h).
inline void startBalancing() {
  stopWheels();
  if (isnan(hipNow)) hipNow = HIP_MIN;        // a limp robot most likely rests on its tail skid, legs down
  mode = STARTING;
  startedAt = millis();
  steadySince = 0;
  want = ref = {0, 0, HIP_STAND};
}

// True when the command was one of these (balance, bench, drive, wheels, hips, level, tune).
inline bool command(const String w[], int n) {
  const uint32_t now = millis();
  const bool driving = mode == STARTING || mode == BALANCING || mode == PARKING;
  if (w[0] == "balance") {
    if (n == 2 && w[1] == "on") {
      if (driving) reply("balance", false, "Already balancing");
      else if (!streaming) reply("balance", false, "Start the stream first");
      else {
        startBalancing();
        reply("balance", true, "Hold it upright: it takes over near its balance point");
      }
    } else if (n == 2 && w[1] == "off") {
      if (mode == BALANCING) { mode = PARKING; reply("balance", true); }
      else if (mode == STARTING) { stopWheels(); mode = IDLE; reply("balance", true); }
      else reply("balance", false, "Not balancing");
    } else reply("balance", false, "balance on or balance off");
    return true;
  }
  if (w[0] == "bench") {
    if (n == 2 && w[1] == "on") {
      if (driving) reply("bench", false, "Park it first");
      else if (!streaming) reply("bench", false, "Start the stream first");
      else {
        const float h = isnan(hipNow) ? HIP_STAND : hipNow;
        mode = BENCH;
        want = ref = {0, 0, h};
        wantAt = now;
        wrongSince[0] = wrongSince[1] = 0;
        reply("bench", true);
      }
    } else if (n == 2 && w[1] == "off") {
      if (mode != BENCH) reply("bench", false, "Not in bench mode");
      else { stopWheels(); mode = IDLE; reply("bench", true); }
    } else reply("bench", false, "bench on or bench off");
    return true;
  }
  if (w[0] == "drive") {
    // Ten a second: a good one gets no answer, a refusal at most one a second.
    const char* why = n != 4 ? "drive SPEED TURN HIP" : (mode == BALANCING || mode == BENCH) ? nullptr
                    : "Start balancing (or Wheels in the air) first";
    if (why) {
      if (now - refusedAt > 1000) { refusedAt = now; reply("drive", false, why); }
      return true;
    }
    want = {w[1].toFloat(), w[2].toFloat(), w[3].toFloat()};
    wantAt = now;
    return true;
  }
  if (w[0] == "wheels") {
    const int lm = w[1].toInt(), rm = w[4].toInt();
    const float cpt = w[7].toFloat();
    if (n != 8) reply("wheels", false, "wheels LM LREV LFLIP RM RREV RFLIP COUNTS");
    else if (busy()) reply("wheels", false, "Not while driving");
    else if (!((lm == 1 && rm == 2) || (lm == 2 && rm == 1)) || !(cpt >= 50 && cpt <= 20000))
      reply("wheels", false, "motors 1 and 2, counts 50 to 20000");
    else {
      wheels[0] = {lm, w[2] == "1", w[3] == "1"};
      wheels[1] = {rm, w[5] == "1", w[6] == "1"};
      countsPerTurn = cpt;
      haveWheels = false;
      reply("wheels", true);
    }
    return true;
  }
  if (w[0] == "hips") {
    const int ls = w[1].toInt(), rs = w[4].toInt(), lc = w[3].toInt(), rc = w[6].toInt();
    const float upd = w[7].toFloat();
    if (n != 8) reply("hips", false, "hips LS LREV LCENTRE RS RREV RCENTRE USPERDEG");
    else if (busy()) reply("hips", false, "Not while driving");
    else if (ls < 1 || ls > 4 || rs < 1 || rs > 4 || ls == rs || lc < 1000 || lc > 2000 || rc < 1000 || rc > 2000 ||
             !(upd >= 3 && upd <= 30)) reply("hips", false, "servos 1 to 4, centres 1000 to 2000");
    else {
      hips[0] = {ls, w[2] == "1", lc};
      hips[1] = {rs, w[5] == "1", rc};
      usPerDeg = upd;
      reply("hips", true);
    }
    return true;
  }
  if (w[0] == "level") {
    const float p = w[1].toFloat();
    if (n != 2 || !(p >= -45 && p <= 45)) reply("level", false, "level PITCH, -45 to 45");
    else { levelPitch = p; reply("level", true); }
    return true;
  }
  if (w[0] == "tune") {
    if (n == 1) { showTune(); return true; }
    if (n != 3) { reply("tune", false, "tune NAME VALUE"); return true; }
    for (const TuneKey& k : TUNE_KEYS) {
      if (w[1] != k.name) continue;
      const float v = w[2].toFloat();
      if (!(v >= k.lo && v <= k.hi)) { reply("tune", false, "value out of range"); return true; }
      *k.value = v;
      // An app that knows only one set of numbers (before 1.9) sets both.
      for (int j = 0; j < 4; j++) if (k.value == &tune.k[j]) tune.calm[j] = tune.go[j] = v;
      if (k.value == &tune.dead) tune.calmDead = tune.goDead = v;
      if (k.value == &tune.soft) tune.goSoft = v;
      showTune();
      return true;
    }
    reply("tune", false, "unknown name: send tune for the list");
    return true;
  }
  return false;
}
}  // namespace WheelLeg
