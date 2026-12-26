#pragma once

// 1.7: the wheel-leg robot balances on its own, without a computer or phone.
//
//   switch on, leave it lying still  -> one beep, blue: the gyro's zero is measured (again and again while it lies still)
//   press USER                       -> yellow: hold it upright; the hips take the legs to level
//   it feels its balance point       -> beep, green: balancing, only the wheels move
//   press USER again, or it falls    -> everything off, red
//
// 1.10: HOLD USER for a second at the start instead of a short press -> purple: once it stands calmly it beeps twice and drives the
// routine below by itself, then goes on balancing (green). Any press while it runs still switches everything off.
//
// 1.13: the phone app can do the same: Start balancing = a press of USER, and its stick drives. USER still stops everything. When the
// phone is lost the robot stays standing on the spot (the wheels' orders run out after 0.4 s) and the phone can come back.
//
// 1.16: a short press of USER balances and then, once it has stood calmly for 3 s, moves the legs through POSES below: down, up, a deep
// bend, a lean to each side. The phone's Start balancing only balances. (1.15 had a long hold and a check in the air: too complicated.)
//
// Also: pulling the USB cable out while an app is streaming over it now switches everything off.
// The last 3 minutes of balancing are kept, `log` prints them. 1.8: also written to flash after each run, so they are still there
// after it was switched off (until the next run).

namespace Solo {

enum Step : uint8_t { REST, SETTLE, LEGS, RUN };
inline Step step = REST;
inline bool zeroed = false, green = false;
inline uint32_t since = 0;

// The routine: metres forward (towards the USB socket: the board sits turned round, so that is the front) or degrees to the left.
struct Move { float metres, degrees; };
constexpr Move ROUTINE[] = {{0.30f, 0}, {-0.30f, 0}, {0, 90}, {0, -90}, {0.30f, 0}, {0, 180}, {0.30f, 0}, {0, 180}};
constexpr int MOVES = sizeof ROUTINE / sizeof ROUTINE[0];
constexpr float FRONT = WheelLeg::FRONT;
constexpr float SPEED = 0.15f, SLOWING = 0.06f;   // m/s, m/s2
constexpr float ROOM = 0.10f;                     // m, see WheelLeg::room
constexpr float TURN = 1.2f, TURN_SLOWING = 1.5f; // rad/s, rad/s2
constexpr float STICK_SPEED = 0.20f, STICK_TURN = 1.2f, STICK_ROOM = 0.10f;   // from the phone: m/s, rad/s, m
constexpr uint32_t CALM_MS = 5000, PAUSE_MS = 2000, MOVE_MAX_MS = 9000;
inline bool wanted = false;                       // hold USER: drive the routine
inline bool legs = false;                         // a short press: the legs routine instead

// The legs routine: degrees from level for servo 1 and servo 2, + = body up (10 degrees = 8 mm).
struct Pose { float a, b; };
constexpr Pose POSES[] = {{-10, -10}, {0, 0}, {10, 10}, {0, 0}, {-20, -20}, {20, 20}, {0, 0}, {8, -8}, {-8, 8}, {0, 0}};
constexpr int POSE_COUNT = sizeof POSES / sizeof POSES[0];
constexpr float POSE_RATE = 15;                   // deg/s
constexpr uint32_t POSE_HOLD_MS = 1500, POSE_CALM_MS = 3000;
constexpr float LEVER = 0.045f;                   // m, the leg links
constexpr float TIPPED = 4;                       // deg sideways more or less than the legs should give: one of them does not follow
inline float roll0 = 0;
inline bool byButton = false;                     // started with USER, not from a phone
inline uint32_t tippedSince = 0;
inline int move = -1;                             // -1 = none running
inline bool going = false;
inline uint32_t moveAt = 0;
inline float goal = 0, spot = 0;                  // where this move ends; where the robot should stand after the moves so far

struct Row { uint32_t t; int16_t pitch, rate, yaw, d1, d2, vel, level; uint16_t bat; int32_t e1, e2; int16_t rv, rw, mv; uint16_t gap; int16_t la, lb, roll; };
constexpr int ROWS = 9000;                    // 50 a second for 3 minutes
inline Row* rows = nullptr;
inline int head = 0, count = 0, runs = 0;
inline bool fromFlash = false;                // the rows in memory are from before it was switched off
inline uint32_t saveAt = 0;
inline size_t saved = 0;                      // bytes of the log written to flash so far
inline uint32_t gapUs = 0;                    // longest wait between two balance steps since the last row

// The light is sent again twice a second while it runs: in Fred's first video it stayed yellow, so one message was lost.
inline uint8_t shown[3] = {0, 0, 0};
inline uint32_t shownAt = 0, refreshUntil = 0;
inline void light(uint8_t r, uint8_t g, uint8_t b) {
  shown[0] = r; shown[1] = g; shown[2] = b;
  shownAt = millis(); refreshUntil = shownAt + 1500;
  rgb(r, g, b);
}

inline void tone(uint32_t hz, uint32_t ms) { buzzerTone(hz); buzzerEnd = millis() + ms; }

inline void finish() {
  const bool fell = WheelLeg::mode == WheelLeg::FALLEN;
  safeOutputs();
  if (fell) WheelLeg::mode = WheelLeg::FALLEN;
  step = REST;
  WheelLeg::gettingReady = false;
  saveAt = millis() + 500;                    // after the beep
  saved = 0;
  soloOn = soloHalt = false;
  streaming = wirelessSession != 0;           // a phone keeps getting readings
  light(60, 0, 0);
  tone(500, 400);
}

inline bool begin() {
  float a[3], g[3], t;
  if (!zeroed || !imuData(a, g, t)) { light(60, 0, 0); tone(500, 700); return false; }   // put it down still first
  safeOutputs();
  soloHalt = false;
  motorSlowDecay = true;
  WheelLeg::useThisRobot();
  // Start the motion filter from where gravity is now, so it does not have to swing round from "flat".
  const float roll = atan2f(a[1], a[2]), pit = atan2f(-a[0], sqrtf(a[1] * a[1] + a[2] * a[2]));
  q0 = cosf(roll / 2) * cosf(pit / 2); q1 = sinf(roll / 2) * cosf(pit / 2);
  q2 = cosf(roll / 2) * sinf(pit / 2); q3 = -sinf(roll / 2) * sinf(pit / 2);
  fbx = fby = fbz = 0;
  if (!rows) rows = (Row*)(psramFound() ? ps_malloc(ROWS * sizeof(Row)) : nullptr);
  wanted = legs = byButton = false; move = -1; going = false;
  if (fromFlash) { head = count = 0; fromFlash = false; }
  if (saveAt && saved) keepLog(nullptr, 0, false, true);
  saveAt = 0;
  WheelLeg::gettingReady = true;
  gapUs = 0;
  soloOn = streaming = true;
  green = false;
  step = SETTLE;
  since = millis();
  runs++;
  light(60, 40, 0);
  tone(2000, 100);
  return true;
}

// Lying still: keep measuring the gyro's zero. A hand holding the robot shakes more than this.
inline void zeroTick() {
  static uint32_t last = 0;
  static int n = 0;
  static float lo[3], hi[3], sum[3], before[3];
  static bool have = false;
  if (millis() - last < 10) return;
  last = millis();
  float a[3], g[3], t;
  if (!imuData(a, g, t)) { n = 0; return; }
  for (int i = 0; i < 3; i++) {
    if (!n) { lo[i] = hi[i] = g[i]; sum[i] = 0; }
    lo[i] = min(lo[i], g[i]); hi[i] = max(hi[i], g[i]); sum[i] += g[i];
  }
  if (hi[0] - lo[0] > 1.6f || hi[1] - lo[1] > 1.6f || hi[2] - lo[2] > 1.6f) { n = 0; have = false; return; }
  if (++n < 100) return;
  // Used one second late, so a hand that is just starting to lift it is never in the measurement.
  for (int i = 0; i < 3; i++) { if (have) gyroBias[i] = before[i]; before[i] = sum[i] / n; }
  n = 0;
  if (!have) { have = true; return; }
  if (!zeroed) { zeroed = true; light(0, 0, 60); tone(2700, 120); }
}

// Where the drive reference is now: the controller lets it slip when the robot cannot follow, so what is left is always right.
inline float refPlace() { return WheelLeg::xRef; }
inline float refHeading() { return WheelLeg::heading + WheelLeg::yawInt; }

inline void drive(float v, float w) {
  WheelLeg::want = {v, w, WheelLeg::HIP_STAND};
  WheelLeg::wantAt = millis();
}

inline void legsOver(uint32_t hz) {
  WheelLeg::legsLevel();
  drive(0, 0);
  wanted = legs = false; move = -1;
  WheelLeg::room = 0;
  light(0, 60, 0);
  tone(hz, 500);
}

inline void legsTick(uint32_t now) {
  using namespace WheelLeg;
  if (move < 0) {                                 // first stand calmly
    if (fabsf(lean) > 0.09f) moveAt = now;
    if (now - moveAt < POSE_CALM_MS) return;
    move = 0; going = false; moveAt = tippedSince = now;
    roll0 = rollSlow;
    room = ROOM;
    legRate = POSE_RATE;
    tone(2700, 500);
  }
  if (fabsf(lean) > 0.21f) { legsLevel(); move = -1; moveAt = now; return; }   // knocked hard: legs level, start again once it is calm
  const float should = asinf(LEVER / TRACK * (sinf(legNow[0] * DEG) - sinf(legNow[1] * DEG))) / DEG;
  if (fabsf(fabsf(roll - roll0) - fabsf(should)) < TIPPED) tippedSince = now;
  if (now - tippedSince > 400) { event("legs", "One leg does not follow: legs back to level."); legsOver(400); return; }
  if (!going) { legWant[0] = POSES[move].a; legWant[1] = POSES[move].b; going = true; }
  if (legNow[0] != legWant[0] || legNow[1] != legWant[1]) { moveAt = now; return; }
  if (now - moveAt < POSE_HOLD_MS) return;
  going = false;
  if (++move >= POSE_COUNT) legsOver(3200);
}

inline void routineTick(uint32_t now) {
  if (!wanted) return;
  if (legs) { legsTick(now); return; }
  if (move < 0) {                                 // first stand calmly
    if (fabsf(WheelLeg::lean) > 0.09f) moveAt = now;
    if (now - moveAt < CALM_MS) return;
    move = 0; going = false; moveAt = now - PAUSE_MS + 700;
    WheelLeg::room = ROOM;
    spot = refPlace();
    tone(2700, 500);
  }
  if (fabsf(WheelLeg::lean) > 0.21f) move = MOVES;   // knocked hard: forget the rest, just balance
  if (move >= MOVES) {
    drive(0, 0);
    wanted = going = false; move = -1;
    WheelLeg::room = 0;
    light(0, 60, 0);
    tone(3200, 500);
    return;
  }
  const Move& m = ROUTINE[move];
  const bool turn = m.degrees != 0;
  if (!going) {
    const float off = spot - refPlace();           // it slipped away from its spot: creep back
    drive(fabsf(off) > 0.01f ? constrain(off, -0.05f, 0.05f) : 0, 0);
    if (now - moveAt < PAUSE_MS) return;
    if (!turn) spot += FRONT * m.metres;
    goal = turn ? refHeading() + m.degrees * WheelLeg::DEG : spot;
    going = true;
    moveAt = now;
  }
  const float left = goal - (turn ? refHeading() : refPlace());
  const bool past = (turn ? m.degrees : FRONT * m.metres) * left <= 0;
  if (past || fabsf(left) < (turn ? 0.02f : 0.004f) || now - moveAt > MOVE_MAX_MS) {
    drive(0, 0);
    going = false;
    moveAt = now;
    move++;
    return;
  }
  const float s = min(turn ? TURN : SPEED, sqrtf(2 * (turn ? TURN_SLOWING : SLOWING) * fabsf(left)) + (turn ? 0.08f : 0.01f));
  if (turn) drive(0, copysignf(s, left)); else drive(copysignf(s, left), 0);
}

// The next piece of the log to flash, oldest row first. In pieces, because writing holds everything else up, a phone's link too.
inline void saveMore() {
  const size_t total = (fromFlash || !rows ? 0 : count) * sizeof(Row), whole = ROWS * sizeof(Row);
  if (saved < total) {
    const size_t at = ((head - count + ROWS) % ROWS * sizeof(Row) + saved) % whole;
    const size_t n = min(min((size_t)4096, total - saved), whole - at);
    keepLog((const char*)rows + at, n, saved == 0, saved + n == total);
    saved += n;
  }
  if (saved >= total) saveAt = 0;
}

inline void say(const char* cmd, bool ok, const char* msg = "") { WheelLeg::reply(cmd, ok, msg); }

// A command from a phone; false = not one of these. Speeds are as the driver sees them: + = towards the USB socket.
inline bool command(const String w[], int n) {
  if (!wirelessSession) return false;
  if (w[0] == "balance") {
    if (n == 2 && w[1] == "on") {
      if (soloOn) say("balance", false, "Already balancing");
      else if (!begin()) say("balance", false, "Lay the robot down and leave it still until its light turns blue, then try again.");
      else say("balance", true, "Hold it upright and let go when its light turns green.");
    } else if (n == 2 && w[1] == "off") {
      if (soloOn) { finish(); say("balance", true); } else say("balance", false, "Not balancing");
    } else say("balance", false, "balance on or balance off");
    return true;
  }
  if (w[0] == "drive" && soloOn && WheelLeg::mode == WheelLeg::BALANCING) {
    const float v = w[1].toFloat(), t = w[2].toFloat();
    if (n != 4 || !isfinite(v) || !isfinite(t)) { say("drive", false, "drive SPEED TURN HIP"); return true; }
    if (wanted) {                                  // the routine is running: the stick takes over, a resting stick does not
      if (v == 0 && t == 0) return true;
      wanted = legs = going = false; move = -1;
      WheelLeg::legsLevel();
      light(0, 60, 0);
    }
    WheelLeg::room = STICK_ROOM;
    WheelLeg::stick = true;
    WheelLeg::want = {constrain(FRONT * v, -STICK_SPEED, STICK_SPEED), constrain(t, -STICK_TURN, STICK_TURN), WheelLeg::HIP_STAND};
    WheelLeg::wantAt = millis();
    return true;
  }
  if (w[0] == "bench" || w[0] == "wheels" || w[0] == "hips" || w[0] == "level" || w[0] == "tune") {
    say(w[0].c_str(), false, "This robot keeps its own settings");
    return true;
  }
  return false;
}

// The phone is gone (out of reach, locked, page closed).
inline void alone() {
  if (!wanted) { WheelLeg::want.v = WheelLeg::want.w = 0; }
  tone(1000, 300);
}

inline void tick() {
  const uint32_t now = millis();
  static uint32_t pluggedAt = 0, changedAt = 0;
  static bool down = false;
  if (usbPlugged()) pluggedAt = now;
  if (streaming && !soloOn && !wirelessSession && now - pluggedAt > 700) { streaming = false; safeOutputs(); }

  if ((step != REST || now < refreshUntil) && now - shownAt >= 500) { shownAt = now; rgb(shown[0], shown[1], shown[2]); }

  bool pressed = false;
  const bool d = digitalRead(PIN_USER) == LOW;
  if (d != down && now - changedAt > 40) { down = d; changedAt = now; pressed = d; }

  if (step == REST) {
    if (streaming && !wirelessSession) return;  // an app on the cable has the board, and the button with it
    if (!pressed && saveAt && now >= saveAt) { saveMore(); return; }
    if (pressed) { if (begin()) byButton = true; } else if (!buzzerEnd) zeroTick();
    return;
  }
  if (pressed) WheelLeg::event("stopped", "Stopped with the button on the robot.");
  if (pressed || soloHalt || (step == RUN && !WheelLeg::busy())) { finish(); return; }
  if (!wanted && move < 0 && down && step == SETTLE && now - since > 800) { wanted = true; light(40, 0, 60); tone(1500, 250); }
  if (step == SETTLE && now - since > 1200) { WheelLeg::sendHips(WheelLeg::HIP_STAND); step = LEGS; since = now; }
  else if (step == LEGS && now - since > 700) { WheelLeg::startBalancing(); WheelLeg::gettingReady = false; step = RUN; }
  else if (step == RUN && !green && WheelLeg::mode == WheelLeg::BALANCING) { green = true; moveAt = now; if (!wanted) { light(0, 60, 0); wanted = legs = byButton; } tone(2700, 200); }
  if (step == RUN && WheelLeg::mode == WheelLeg::BALANCING) routineTick(now);
}

// 50 times a second while it runs on its own, instead of the state line.
inline void record(const float g[3], float bat) {
  if (step != RUN || WheelLeg::mode != WheelLeg::BALANCING) return;
  if (!rows) return;
  auto i16 = [](float v) { return (int16_t)constrain(v, -32000.0f, 32000.0f); };
  rows[head] = {millis(), i16((WheelLeg::pitch + WheelLeg::levelPitch) * 100), i16(g[1] * 10), i16(g[2] * 10),
                i16(WheelLeg::duty[0] * 1000), i16(WheelLeg::duty[1] * 1000), i16(WheelLeg::vx * 1000),
                i16((WheelLeg::levelPitch + WheelLeg::leanTrim / WheelLeg::DEG) * 100), (uint16_t)(bat * 1000), encRead(0), encRead(1),
                i16(WheelLeg::ref.v * 1000), i16(WheelLeg::ref.w * 1000), (int16_t)(move < 0 ? 0 : (legs ? 101 : 1) + move), (uint16_t)min(gapUs / 100, (uint32_t)65535),
                i16(WheelLeg::legNow[0] * 100), i16(WheelLeg::legNow[1] * 100), i16(WheelLeg::roll * 100)};
  gapUs = 0;
  head = (head + 1) % ROWS;
  if (count < ROWS) count++;
}

inline void dump() {
  if (!count && !runs) {
    if (!rows) rows = (Row*)(psramFound() ? ps_malloc(ROWS * sizeof(Row)) : nullptr);
    if (rows) count = recallLog(rows, ROWS * sizeof(Row)) / sizeof(Row);
    head = count % ROWS;
    fromFlash = count > 0;
  }
  Serial.printf("log,%d rows,%d runs since switch on%s\n", count, runs, fromFlash ? " (rows are from before it was switched off)" : "");
  Serial.println("time_s,step,mode,raw_pitch,pitch_rate,yaw_rate,enc1,enc2,duty1,duty2,vel,battery,level,nfault,ref_v,ref_w,move,gap_ms,leg1,leg2,roll");
  for (int i = 0; i < count; i++) {
    const Row& r = rows[(head - count + i + ROWS) % ROWS];
    Serial.printf("%.2f,solo,balancing,%.2f,%.1f,%.1f,%ld,%ld,%.3f,%.3f,%.3f,%.2f,%.2f,0,%.3f,%.3f,%d,%.1f,%.1f,%.1f,%.2f\n", r.t / 1000.0f, r.pitch / 100.0f, r.rate / 10.0f,
                  r.yaw / 10.0f, (long)r.e1, (long)r.e2, r.d1 / 1000.0f, r.d2 / 1000.0f, r.vel / 1000.0f, r.bat / 1000.0f, r.level / 100.0f, r.rv / 1000.0f, r.rw / 1000.0f, r.mv, r.gap / 10.0f, r.la / 100.0f, r.lb / 100.0f, r.roll / 100.0f);
  }
  Serial.println("log end");
}
}  // namespace Solo
