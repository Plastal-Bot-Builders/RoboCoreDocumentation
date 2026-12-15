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
inline WheelWiring wheels[2] = {{1, false, false}, {2, true, false}};   // [left, right], the app's defaults
inline HipWiring hips[2] = {{1, false, 1500}, {2, true, 1500}};
inline float countsPerTurn = 585, usPerDeg = 11.1f, levelPitch = 0;

// ---------------------------------------------------------------- numbers `tune` can change

struct Tune {
  float k[4] = {-0.5f, -2.30552f, -0.61372f, -0.25153f};  // view.py's K for v3
  float kt = 0.14f;       // N m per wheel at full duty (the simulation's DG01D-E stall torque)
  float w0 = 18.0f;       // rad/s at full duty with no load (simulation)
  float kyaw = 0.01f, kiyaw = 0.05f, diffMax = 0.05f;   // turning: N m per rad/s, N m per rad, cap in N m
  float xErrMax = 0.05f;  // m of travel error the controller may see
  float dead = 0.0f;      // duty added so a small push still turns a wheel (0 = off until measured)
  float benchKp = 0.03f;  // wheels in the air: duty per rad/s of speed error
  float akp = 0.5f;       // motion filter: trust in the accelerometer while driving (2 when idle)
  float leanOn = 0.2f;    // rad: balancing starts once a hand holds it this close to its balance point
};
inline Tune tune;

struct TuneKey { const char* name; float* value; float lo, hi; };
inline const TuneKey TUNE_KEYS[] = {
  {"k0", &tune.k[0], -20, 20}, {"k1", &tune.k[1], -50, 50}, {"k2", &tune.k[2], -20, 20}, {"k3", &tune.k[3], -20, 20},
  {"kt", &tune.kt, 0.01f, 2}, {"w0", &tune.w0, 1, 100}, {"kyaw", &tune.kyaw, 0, 1}, {"kiyaw", &tune.kiyaw, 0, 1},
  {"diff", &tune.diffMax, 0, 0.5f}, {"xerr", &tune.xErrMax, 0, 0.5f}, {"dead", &tune.dead, 0, 0.6f},
  {"benchkp", &tune.benchKp, 0, 1}, {"akp", &tune.akp, 0, 5}, {"leanon", &tune.leanOn, 0.02f, 0.6f},
};

// ---------------------------------------------------------------- state

struct Wish { float v, w, h; };
inline Mode mode = IDLE;
inline Wish want{0, 0, HIP_STAND}, ref{0, 0, HIP_STAND};
inline uint32_t wantAt = 0, startedAt = 0, steadySince = 0, refusedAt = 0, fastSince = 0, wrongSince[2] = {0, 0};
inline float hipNow = NAN;                    // deg the hips were last sent; NAN = limp or unknown
inline float pitch = 0, prate = 0, yawRate = 0, lean = 0, vx = 0, x = 0, xRef = 0, yawInt = 0;
inline float wheelAng[2] = {0, 0}, wheelRate[2] = {0, 0}, duty[2] = {0, 0};
inline bool haveWheels = false, haveXRef = false;

inline bool busy() { return mode == STARTING || mode == BALANCING || mode == PARKING || mode == BENCH; }

// From safeOutputs(): the outputs are already off, so only forget what was running.
inline void halt() {
  mode = IDLE;
  hipNow = NAN;
  duty[0] = duty[1] = 0;
  want = ref = {0, 0, HIP_STAND};
  yawInt = 0;
  haveXRef = false;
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

inline void driveWheel(int s, float d) {
  d = constrain(d, -1.0f, 1.0f);
  if (tune.dead > 0 && fabsf(d) > 0.01f) d = copysignf(tune.dead + (1 - tune.dead) * fabsf(d), d);
  duty[s] = d;
  const int m = wheels[s].motor - 1;
  if (d == 0) motorStop(m);
  else motorDrive(m, wheels[s].reversed ? -d : d);
  motorDeadline[m] = millis() + 150;          // if this loop ever stops, the output watchdog stops the motor
}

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
    const long us = lroundf(c.centre + (c.reversed ? -1 : 1) * deg * usPerDeg);
    servoAttach(c.servo - 1);
    servoWriteUs(c.servo - 1, constrain(us, 500L, 2500L));
  }
}

inline float ramp(float now, float to, float rate, float dt) { return now + constrain(to - now, -rate * dt, rate * dt); }

// ---------------------------------------------------------------- the loop

// 100 times a second from streamTick(), right after the motion filter. g = gyro in deg/s with its offset taken off.
inline void control(const float g[3], float dt) {
  dt = constrain(dt, 0.002f, 0.05f);
  const uint32_t now = millis();
  mahonyKp = busy() ? tune.akp : 2.0f;

  // How the robot sits: body pitch (+ = nose down), pitch rate, turn rate (+ = left). Board: X forward, Y left, Z up.
  const float r20 = 2 * (q1 * q3 - q0 * q2), r21 = 2 * (q2 * q3 + q0 * q1), r22 = q0 * q0 - q1 * q1 - q2 * q2 + q3 * q3;
  pitch = asinf(constrain(-r20, -1.0f, 1.0f)) / DEG - levelPitch;
  prate = g[1] * DEG;
  yawRate = (r20 * g[0] + r21 * g[1] + r22 * g[2]) * DEG;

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
  lean = (pitch - balancePitch(isnan(hipNow) ? HIP_STAND : hipNow)) * DEG;  // the body is rigid about the axle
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
        yawInt = 0;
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
    const bool parking = mode == PARKING;
    ref.v = ramp(ref.v, parking ? 0 : vWant, ACCEL, dt);
    ref.w = ramp(ref.w, parking ? 0 : wWant, YAW_ACCEL, dt);
    ref.h = ramp(ref.h, parking ? HIP_MIN : constrain(want.h, HIP_MIN, HIP_MAX), HIP_RATE, dt);
    sendHips(ref.h);

    if (!haveXRef) { xRef = x; haveXRef = true; }
    xRef += ref.v * dt;
    const float ex = constrain(x - xRef, -tune.xErrMax, tune.xErrMax);
    xRef = x - ex;
    const float u = -(tune.k[0] * ex + tune.k[1] * lean + tune.k[2] * (vx - ref.v) + tune.k[3] * prate);
    const float eYaw = ref.w - yawRate;
    const float lim = tune.kiyaw > 1e-6f ? 0.5f * tune.diffMax / tune.kiyaw : 0;
    yawInt = constrain(yawInt + eYaw * dt, -lim, lim);
    const float diff = constrain(tune.kyaw * eYaw + tune.kiyaw * yawInt, -tune.diffMax, tune.diffMax);
    const float tau[2] = {constrain(0.5f * u - diff, -tune.kt, tune.kt),    // left
                          constrain(0.5f * u + diff, -tune.kt, tune.kt)};   // right: right forward = turn left
    const float kb = tune.kt / tune.w0;
    for (int s = 0; s < 2; s++) driveWheel(s, (tau[s] + kb * wheelRate[s]) / tune.kt);

    if (pitch <= PARK_PITCH || pitch >= FRONT_PITCH) {
      const bool back = pitch <= PARK_PITCH;
      safeOutputs();
      mode = FALLEN;
      event("fell", back ? "Fell back onto the tail skid. Motors off." : "Fell forwards. Motors off.");
      return;
    }
    if (fabsf(wheelRate[0]) > RUNAWAY || fabsf(wheelRate[1]) > RUNAWAY) { if (!fastSince) fastSince = now; }
    else fastSince = 0;
    if (fastSince && now - fastSince > 500) {
      safeOutputs();
      event("stopped", "The wheels ran faster than 0.6 m/s for half a second: everything off. Check the Wiring settings.");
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
  char hip[24];
  if (isnan(hipNow)) strcpy(hip, "[null,null]");
  else snprintf(hip, sizeof hip, "[%.1f,%.1f]", hipNow, hipNow);
  return snprintf(out, room, ",\"mode\":\"%s\",\"pitch\":%.1f,\"vel\":%.3f,\"yaw_rate\":%.3f,\"hip\":%s,"
                  "\"duty\":[%.3f,%.3f],\"ref\":[%.3f,%.3f,%.1f]",
                  MODE_NAME[mode], pitch, speed, turn, hip, duty[0], duty[1], ref.v, ref.w, ref.h);
}

inline void showTune() {
  char line[420];
  int n = snprintf(line, sizeof line, "{\"type\":\"tune\"");
  for (const TuneKey& k : TUNE_KEYS) n += snprintf(line + n, sizeof line - n, ",\"%s\":%.5g", k.name, *k.value);
  snprintf(line + n, sizeof line - n, ",\"counts\":%.1f,\"usdeg\":%.2f,\"level\":%.1f}", countsPerTurn, usPerDeg, levelPitch);
  appReply(line);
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
        stopWheels();
        if (isnan(hipNow)) hipNow = HIP_MIN;        // a limp robot most likely rests on its tail skid, legs down
        mode = STARTING;
        startedAt = now;
        steadySince = 0;
        want = ref = {0, 0, HIP_STAND};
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
      showTune();
      return true;
    }
    reply("tune", false, "unknown name: send tune for the list");
    return true;
  }
  return false;
}
}  // namespace WheelLeg
