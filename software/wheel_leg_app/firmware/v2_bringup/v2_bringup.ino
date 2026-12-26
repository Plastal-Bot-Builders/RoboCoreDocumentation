// RoboCore V2 controller: bring-up test program.
//
// Board settings (Arduino IDE or arduino-cli): ESP32S3 Dev Module, USB CDC On Boot: Enabled,
// Flash Size: 8MB, Partition Scheme: 8M with spiffs, PSRAM: QSPI PSRAM.
//   arduino-cli compile -b esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=enabled
//
// Open a serial monitor at 115200 and type "help". At start-up it runs only the checks that move
// nothing; motors and servos move only when you ask for them.
//
// For apps (the digital twin): "stream on" sends one JSON object per line, 50 times a second
// (lines starting with '{'; ignore anything else), and "rgb R G B", "beep HZ MS", "servo N US",
// "motor N PCT" set outputs without blocking. Motor commands expire after 1 s unless repeated.
// "decay slow|fast" picks what the motors do between PWM pulses (slow = brake, the default; fast = coast).
// Protocol: docs/RoboCore_V2_twin_protocol.md.
//
// This copy is the wheel-leg app's (RoboCore_WheelLeg_App/firmware). 1.6 = the Board Twin's 1.5 plus:
//  - the board serves the wheel-leg phone app at http://192.168.4.1 (app_server.h, app_page.h; as 1.4 did);
//  - the drive commands of docs/DRIVE_PROTOCOL_proposal.md: balance on|off, bench on|off, drive V W H, and the
//    robot's wiring from the app (wheels, hips, level), with the MuJoCo simulation's balance controller running on
//    the board 100 times a second (wheel_leg.h); `tune` changes its numbers while it runs.
// The Board Twin still works with it: every 1.5 command and state field is unchanged; state lines gain drive fields.
//
// Pin map checked against the U201 pads in RoboCore_V2.kicad_pcb on 2026-11-06.

#include <Arduino.h>
#include <Wire.h>
#include "esp_mac.h"
#include <LittleFS.h>
#include "twin_wifi.h"
#include "twin_ble.h"
#include "app_server.h"

constexpr int PIN_BOOT = 0;          // SW202, low when pressed
constexpr int PIN_IMU_INT1 = 1;
constexpr int PIN_IR_R = 2;          // line sensor right (ADC), J404 pin 5
constexpr int PIN_VBAT = 4;          // +BATT through 100k/100k (half the pack voltage)
constexpr int PIN_IR_L = 7;          // J404 pin 3
constexpr int PIN_SDA = 8, PIN_SCL = 9;
constexpr int PIN_IR_C = 10;         // J404 pin 4
constexpr int PIN_MOT_NFAULT = 21;   // DRV8411A, low on a fault
constexpr int PIN_US_TRIG = 40, PIN_US_ECHO = 41;  // J403
constexpr int PIN_USER = 42;         // SW203, low when pressed
constexpr int PIN_BUZZER = 47;       // gate of Q201; high = coil on, so never leave it high
constexpr int PIN_RGB = 48;          // WS2812B-2020

// Motor 1 = J301, motor 2 = J302
constexpr int PIN_MOT_IN1[2] = {11, 13};
constexpr int PIN_MOT_IN2[2] = {12, 14};
constexpr int PIN_MOT_ISENSE[2] = {5, 6};  // IPROPI: 200 uA per A into 16.5k = 3.3 V per A
constexpr int PIN_ENC_A[2] = {15, 17};
constexpr int PIN_ENC_B[2] = {16, 18};

// Servo 1..4 = J401, J402, J407, J408
constexpr int PIN_SERVO[4] = {38, 39, 35, 36};
const char* const SERVO_REF[4] = {"J401", "J402", "J407", "J408"};

constexpr uint8_t IMU_ADDR = 0x6A;   // LSM6DSOX, SA0 = GND
constexpr uint8_t IMU_ID = 0x6C;

constexpr uint32_t MOT_PWM_HZ = 20000, MOT_PWM_BITS = 10;
constexpr uint32_t SERVO_HZ = 50, SERVO_BITS = 14;

// 1.3: motor commands over Wi-Fi as well. 1.4: serves the phone app. 1.5: slow-decay motor drive, averaged motor
// current, `decay slow|fast`. 1.6: balance and drive for the wheel-leg robot (wheel_leg.h). 1.7: balances from the USER
// button without a computer (solo.h), motion sensor and balance loop 200 times a second instead of 100.
// 1.8: stands calmer (friction of the real motors), and the balancing log survives switching off.
// 1.9: no more buzzing while it stands: calm numbers when nearly upright, firm ones when knocked.
// 1.10: hold USER: it balances and then drives a set routine by itself (solo.h).
// 1.11: stands much quieter: gentler steering while it only stands, both wheels overcome friction together, softer push.
// 1.12: 1.11 was so soft that it swayed 1.5 degrees twice a second; tuned again for the 8 degrees of play the wheels have.
// 1.13: the phone app balances and drives this robot (solo.h), with the robot's own wiring and numbers.
// 1.14: shakes about half as much while a phone drives it (wheel_leg.h).
// 1.16: press USER: it balances, and then moves its legs while it balances (solo.h).
// 1.17: optional BLE controller alongside the hotspot.
constexpr const char* FW_VERSION = "v2_bringup 1.17";
constexpr uint32_t MOTOR_TIMEOUT_MS = 1000;  // app motor commands stop the motor unless repeated

int passCount = 0, failCount = 0;
bool motorAttached[2] = {false, false};
bool motorSlowDecay = true;  // between PWM pulses: true = brake (slow decay), false = coast (fast decay, as up to 1.3)
bool servoOn[4] = {false, false, false, false};
bool buzzerAttached = false;
bool imuReady = false;
bool streaming = false;
uint32_t wirelessSession = 0;
uint32_t wirelessHeartbeat = 0;

bool soloOn = false, soloHalt = false;  // solo.h: balancing from the USER button; everything was switched off

void appReply(const char* text, bool state = false) {
  if (soloOn && !wirelessSession) return;   // nobody listens, and a print without a cable can wait
  if (wirelessSession) TwinBle::route(wirelessSession, text, state);
  else Serial.println(text);
}
uint32_t motorDeadline[2] = {0, 0};  // 0 = no deadline (test commands)
uint32_t buzzerEnd = 0;              // 0 = no timed beep running

volatile int32_t encCount[2] = {0, 0};
volatile uint8_t encState[2] = {0, 0};

// ---------------------------------------------------------------- reporting

void result(bool ok, const char* name, const String& detail) {
  Serial.printf("  [%s] %-24s %s\n", ok ? "PASS" : "FAIL", name, detail.c_str());
  if (ok) passCount++; else failCount++;
}

void info(const char* name, const String& detail) {
  Serial.printf("  [info] %-24s %s\n", name, detail.c_str());
}

// True (and the input thrown away) when something was typed, so long tests can be stopped.
bool keyPressed() {
  if (!Serial.available()) return false;
  while (Serial.available()) Serial.read();
  return true;
}

// ---------------------------------------------------------------- outputs

void motorStop(int m) {
  if (motorAttached[m]) {
    ledcDetach(PIN_MOT_IN1[m]);
    ledcDetach(PIN_MOT_IN2[m]);
    motorAttached[m] = false;
  }
  pinMode(PIN_MOT_IN1[m], OUTPUT); digitalWrite(PIN_MOT_IN1[m], LOW);  // both low = coast, then sleep
  pinMode(PIN_MOT_IN2[m], OUTPUT); digitalWrite(PIN_MOT_IN2[m], LOW);
}

// duty -1..1: positive = forward (IN1), negative = reverse (IN2).
//
// Slow decay, the default since 1.5: the driven side's input stays HIGH and the other input carries the PWM, so the
// driver switches between drive and brake (DRV8411A datasheet, table 8-3: "Forward PWM, slow decay" = IN1 1, IN2 PWM;
// reverse = IN1 PWM, IN2 1). The motor is driven while the PWM input is LOW, so that input gets 1 - duty. The current
// keeps flowing between pulses, so the push follows the duty, and the current output (IPROPI) stays valid throughout.
//
// Fast decay, as up to 1.3 (`decay fast`): PWM on the driven input, the other LOW, so the motor coasts between
// pulses. On V2-01 that gave no start below about 60 % (9-10 Dec 2026), and the datasheet says the current cannot be
// sensed while coasting, which fits the low, jumpy mot_ma readings of that session.
void motorDrive(int m, float duty) {
  if (!motorAttached[m]) {
    ledcAttach(PIN_MOT_IN1[m], MOT_PWM_HZ, MOT_PWM_BITS);
    ledcAttach(PIN_MOT_IN2[m], MOT_PWM_HZ, MOT_PWM_BITS);
    motorAttached[m] = true;
  }
  const uint32_t top = (1 << MOT_PWM_BITS) - 1;  // ledcWrite(top) = constant HIGH (the core makes it "full on")
  uint32_t d = constrain(fabsf(duty), 0.0f, 1.0f) * top + 0.5f;
  uint32_t in1, in2;
  if (d == 0) in1 = in2 = 0;  // no drive: coast, as motorStop
  else if (motorSlowDecay) { in1 = duty > 0 ? top : top - d; in2 = duty > 0 ? top - d : top; }
  else { in1 = duty > 0 ? d : 0; in2 = duty > 0 ? 0 : d; }
  ledcWrite(PIN_MOT_IN1[m], in1);
  ledcWrite(PIN_MOT_IN2[m], in2);
}

// Motor current in amps (IPROPI: 200 uA/A into 16.5k = 3.3 V/A). The mean of several samples with uneven gaps, so
// they fall on different points of the 50 us PWM cycle: the sense line's filter is only 16.5 us (16.5k, 1 nF), so a
// single sample catches one point of the ripple. About 0.5 ms a reading.
constexpr int MOT_ISENSE_SAMPLES = 8;
float motorAmps(int m) {
  uint32_t mv = 0;
  for (int i = 0; i < MOT_ISENSE_SAMPLES; i++) {
    mv += analogReadMilliVolts(PIN_MOT_ISENSE[m]);
    delayMicroseconds(7 + 3 * i);
  }
  return mv / (float)MOT_ISENSE_SAMPLES / 3300.0f;
}

void servoAttach(int s) {
  if (!servoOn[s]) ledcAttach(PIN_SERVO[s], SERVO_HZ, SERVO_BITS);
  servoOn[s] = true;
}

void servoWriteUs(int s, uint32_t us) {
  ledcWrite(PIN_SERVO[s], us * ((1 << SERVO_BITS) - 1) / (1000000 / SERVO_HZ));
}

void servoDetach(int s) {
  if (servoOn[s]) ledcDetach(PIN_SERVO[s]);
  servoOn[s] = false;
  pinMode(PIN_SERVO[s], OUTPUT); digitalWrite(PIN_SERVO[s], LOW);  // no pulses: the servo goes limp
}

void buzzerTone(uint32_t hz) {
  if (!buzzerAttached) {
    ledcAttach(PIN_BUZZER, hz, 10);
    buzzerAttached = true;
  }
  ledcWriteTone(PIN_BUZZER, hz);
}

void buzzerOff() {
  if (buzzerAttached) {
    ledcDetach(PIN_BUZZER);
    buzzerAttached = false;
  }
  pinMode(PIN_BUZZER, OUTPUT); digitalWrite(PIN_BUZZER, LOW);
}

void beep(uint32_t hz, uint32_t ms) {
  buzzerTone(hz); delay(ms); buzzerOff();
}

void rgb(uint8_t r, uint8_t g, uint8_t b) { rgbLedWrite(PIN_RGB, r, g, b); }

namespace WheelLeg { inline void halt(); }  // wheel_leg.h: forget the drive mode when everything goes off

void safeOutputs() {
  WheelLeg::halt();
  soloHalt = true;
  for (int m = 0; m < 2; m++) { motorStop(m); motorDeadline[m] = 0; }
  for (int s = 0; s < 4; s++) servoDetach(s);
  buzzerOff();
  buzzerEnd = 0;
}

// ---------------------------------------------------------------- encoders

// Quadrature decoder: index = previous AB state << 2 | new AB state.
const int8_t QDEC[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};

void IRAM_ATTR encIsr(void* arg) {
  int e = (int)(intptr_t)arg;
  uint8_t s = (digitalRead(PIN_ENC_A[e]) << 1) | digitalRead(PIN_ENC_B[e]);
  encCount[e] += QDEC[(encState[e] << 2) | s];
  encState[e] = s;
}

void encoderSetup() {
  for (int e = 0; e < 2; e++) {
    pinMode(PIN_ENC_A[e], INPUT);  // 10k pull-ups on the board
    pinMode(PIN_ENC_B[e], INPUT);
    encState[e] = (digitalRead(PIN_ENC_A[e]) << 1) | digitalRead(PIN_ENC_B[e]);
    attachInterruptArg(PIN_ENC_A[e], encIsr, (void*)(intptr_t)e, CHANGE);
    attachInterruptArg(PIN_ENC_B[e], encIsr, (void*)(intptr_t)e, CHANGE);
  }
}

int32_t encRead(int e) {
  noInterrupts(); int32_t c = encCount[e]; interrupts();
  return c;
}

// ---------------------------------------------------------------- IMU (LSM6DSOX)

bool imuWrite(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(IMU_ADDR);
  Wire.write(reg); Wire.write(val);
  return Wire.endTransmission() == 0;
}

bool imuRead(uint8_t reg, uint8_t* buf, int n) {
  Wire.beginTransmission(IMU_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)IMU_ADDR, n) != n) return false;
  for (int i = 0; i < n; i++) buf[i] = Wire.read();
  return true;
}

bool imuStart() {
  imuWrite(0x10, 0x00);                     // accelerometer and gyro off before the reset
  imuWrite(0x11, 0x00);
  imuWrite(0x12, 0x01);                     // CTRL3_C: software reset; a running IMU may not acknowledge it
  uint8_t ctrl3 = 0x01;
  for (int i = 0; i < 20 && (ctrl3 & 0x01); i++) {  // the reset bit clears itself when done
    delay(5);
    if (!imuRead(0x12, &ctrl3, 1)) ctrl3 = 0x01;
  }
  if (ctrl3 & 0x01) return false;
  imuReady = imuWrite(0x12, 0x44)           // CTRL3_C: block data update, address auto-increment
          && imuWrite(0x10, 0x68)           // CTRL1_XL: 416 Hz, +-4 g
          && imuWrite(0x11, 0x6C)           // CTRL2_G: 416 Hz, 2000 dps (a board turned by hand passes 250 dps)
          && imuWrite(0x0D, 0x01);          // INT1_CTRL: accelerometer data-ready on INT1
  return imuReady;
}

// a in g, g in degrees per second, t in degrees C
bool imuData(float a[3], float g[3], float& t) {
  uint8_t b[14];
  if (!imuRead(0x20, b, 14)) return false;  // OUT_TEMP, then gyro X..Z, then accel X..Z
  auto s16 = [&](int i) { return (int16_t)(b[i] | (b[i + 1] << 8)); };  // not "word": Arduino.h defines word() as a macro
  t = 25.0f + s16(0) / 256.0f;
  for (int i = 0; i < 3; i++) {
    g[i] = s16(2 + 2 * i) * 0.070f;      // 2000 dps: 70 mdps per LSB
    a[i] = s16(8 + 2 * i) * 0.000122f;   // 4 g: 0.122 mg per LSB
  }
  return true;
}

// ---------------------------------------------------------------- checks

void checkChip() {
  uint8_t mac[6];
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  char macStr[18];
  snprintf(macStr, sizeof macStr, "%02x:%02x:%02x:%02x:%02x:%02x", mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
  info("Chip", String(ESP.getChipModel()) + " rev " + ESP.getChipRevision() + ", " + ESP.getChipCores()
               + " cores, " + ESP.getCpuFreqMHz() + " MHz");
  info("MAC (board identity)", macStr);
  uint32_t flash = ESP.getFlashChipSize();
  result(flash == 8u * 1024 * 1024, "Flash 8 MB", String(flash / (1024 * 1024)) + " MB");
  uint32_t psram = ESP.getPsramSize();
  result(psram > 1536u * 1024, "PSRAM 2 MB", String(psram / 1024) + " KB usable");
}

void checkMotorDriverIdle() {
  pinMode(PIN_MOT_NFAULT, INPUT_PULLUP);
  result(digitalRead(PIN_MOT_NFAULT) == HIGH, "Motor driver nFAULT", "high = no fault");
  float a1 = motorAmps(0), a2 = motorAmps(1);
  result(a1 < 0.05f && a2 < 0.05f, "Motor current, idle", String(a1 * 1000, 0) + " mA, " + String(a2 * 1000, 0) + " mA");
}

void checkEncoderPullups() {
  bool high = true;
  String s;
  for (int e = 0; e < 2; e++) {
    int a = digitalRead(PIN_ENC_A[e]), b = digitalRead(PIN_ENC_B[e]);
    high = high && a && b;
    s += String("M") + (e + 1) + " A" + a + " B" + b + "  ";
  }
  result(high, "Encoder pull-ups", s + "(all 1 with no motor plugged in)");
}

int scanI2c(bool print) {
  int found = 0;
  String list;
  for (uint8_t addr = 0x08; addr < 0x78; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      found++;
      char h[8]; snprintf(h, sizeof h, "0x%02X ", addr);
      list += h;
      if (addr == IMU_ADDR) list += "(IMU) ";
    }
  }
  if (print) info("I2C devices", found ? list : String("none"));
  return found;
}

void checkImu() {
  scanI2c(true);
  uint8_t who = 0;
  bool answered = imuRead(0x0F, &who, 1);
  char h[8]; snprintf(h, sizeof h, "0x%02X", who);
  result(answered && who == IMU_ID, "IMU identity (0x6C)", answered ? String("WHO_AM_I = ") + h : String("no answer at 0x6A"));
  if (!answered) return;
  if (!imuStart()) { result(false, "IMU setup", "write failed"); return; }
  delay(200);  // let the gyro settle

  float a[3], g[3], t;
  if (!imuData(a, g, t)) { result(false, "IMU data", "read failed"); return; }
  float mag = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
  result(mag > 0.85f && mag < 1.15f, "IMU accelerometer",
         String(a[0], 2) + " " + String(a[1], 2) + " " + String(a[2], 2) + " g, total " + String(mag, 2) + " g (board still)");
  float gmax = max(fabsf(g[0]), max(fabsf(g[1]), fabsf(g[2])));
  result(gmax < 10, "IMU gyro", String(g[0], 1) + " " + String(g[1], 1) + " " + String(g[2], 1) + " dps (board still)");
  info("IMU temperature", String(t, 1) + " C");

  // INT1 is latched high on new data and cleared by reading it, so count the rising edges for 0.5 s.
  pinMode(PIN_IMU_INT1, INPUT);
  int edges = 0, last = digitalRead(PIN_IMU_INT1);
  uint8_t b[6];
  for (uint32_t t0 = millis(); millis() - t0 < 500;) {
    int now = digitalRead(PIN_IMU_INT1);
    if (now && !last) edges++;
    if (now) imuRead(0x28, b, 6);
    last = now;
  }
  result(edges >= 160 && edges <= 260, "IMU INT1 -> IO1", String(edges) + " data-ready pulses in 0.5 s (expect ~208)");
}

void showBattery() {
  float v = analogReadMilliVolts(PIN_VBAT) * 2 / 1000.0f;
  info("Battery (IO4)", String(v, 2) + " V  (3.0-4.2 V with a cell; on USB alone this is the charger output)");
}

void showRgbQuick() {
  info("RGB LED", "red, green, blue, white: look at D201");
  rgb(40, 0, 0); delay(400);
  rgb(0, 40, 0); delay(400);
  rgb(0, 0, 40); delay(400);
  rgb(30, 30, 30); delay(400);
  rgb(0, 0, 0);
}

void selfTest() {
  passCount = failCount = 0;
  safeOutputs();
  Serial.println("\n== Self-test (nothing moves) ==");
  checkChip();
  checkMotorDriverIdle();
  checkEncoderPullups();
  checkImu();
  showBattery();
  showRgbQuick();
  info("Buzzer", "two short beeps: listen");
  beep(2700, 120); delay(120); beep(2700, 120);
  Serial.printf("== %d passed, %d failed ==\n", passCount, failCount);
  Serial.println("Not checked automatically: buttons, motors, servos, ultrasonic, line sensor. Type help.");
}

// ---------------------------------------------------------------- stream for apps (digital twin)

// Orientation: Mahony filter on accelerometer + gyro. Board frame: X towards the antenna, Y towards
// the left edge (as the arrows printed by the IMU), Z out of the top face. q rotates board to world
// (world Z up; world X and Y are wherever the board pointed when streaming started: no compass).
float q0 = 1, q1 = 0, q2 = 0, q3 = 0;
float fbx = 0, fby = 0, fbz = 0;              // integral feedback
float gyroBias[3] = {0, 0, 0};
constexpr float MAHONY_KI = 0.01f;
float mahonyKp = 2.0f;                        // trust in the accelerometer; wheel_leg.h lowers it while driving

void mahony(float gx, float gy, float gz, float ax, float ay, float az, float dt) {  // gyro in rad/s
  float n = sqrtf(ax * ax + ay * ay + az * az);
  if (n > 0.0f) {
    ax /= n; ay /= n; az /= n;
    float vx = 2 * (q1 * q3 - q0 * q2), vy = 2 * (q0 * q1 + q2 * q3), vz = q0 * q0 - q1 * q1 - q2 * q2 + q3 * q3;
    float ex = ay * vz - az * vy, ey = az * vx - ax * vz, ez = ax * vy - ay * vx;
    fbx += MAHONY_KI * ex * dt; fby += MAHONY_KI * ey * dt; fbz += MAHONY_KI * ez * dt;
    gx += mahonyKp * ex + fbx; gy += mahonyKp * ey + fby; gz += mahonyKp * ez + fbz;
  }
  float a = q0, b = q1, c = q2;
  q0 += (-b * gx - c * gy - q3 * gz) * 0.5f * dt;
  q1 += (a * gx + c * gz - q3 * gy) * 0.5f * dt;
  q2 += (a * gy - b * gz + q3 * gx) * 0.5f * dt;
  q3 += (a * gz + b * gy - c * gx) * 0.5f * dt;
  n = sqrtf(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3);
  q0 /= n; q1 /= n; q2 /= n; q3 /= n;
}

#include "wheel_leg.h"

bool usbPlugged() { return HWCDC::isPlugged(); }

// The balancing log in flash: written piece by piece, read back in one (solo.h).
void keepLog(const void* piece, size_t n, bool first, bool last) {
  static File f;
  if (first) {
    if (!LittleFS.begin(true)) return;
    LittleFS.remove("/balance3.log");         // up to 1.14: other columns
    f = LittleFS.open("/balance4.log", "w");
  }
  if (f && n) f.write((const uint8_t*)piece, n);
  if (f && last) f.close();
}
size_t recallLog(void* to, size_t room) {
  if (!LittleFS.begin(true)) return 0;
  if (!LittleFS.exists("/balance4.log")) return 0;
  File f = LittleFS.open("/balance4.log", "r");
  const size_t n = f ? f.read((uint8_t*)to, room) : 0;
  f.close();
  return n;
}
#include "solo.h"

void printHello() {
  uint8_t mac[6];
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  char hello[400];
  // A phone gets this robot's own wiring as seen from its front (left wheel = motor 2, right wheel = motor 1, whose counter runs
  // backwards), and how fast its stick may drive. "own": the board keeps its settings, and its legs stay level.
  const char* caps = wirelessSession
      ? "[\"drive\",\"own\"],\"front\":-1,\"level\":3.0,\"wheels\":[[2,0,0],[1,0,1]],\"cpt\":585,\"hips\":[[2,1],[1,0]],\"max\":[0.2,1.2]"
      : "[\"drive\",\"bench\",\"wiring\"]";
  snprintf(hello, sizeof hello, "{\"type\":\"hello\",\"board\":\"RoboCore V2\",\"fw\":\"%s\",\"mac\":\"%02x:%02x:%02x:%02x:%02x:%02x\","
                "\"flash_mb\":%u,\"psram_kb\":%u,\"rate_hz\":%u,\"caps\":%s}", FW_VERSION,
                mac[0], mac[1], mac[2], mac[3], mac[4], mac[5], ESP.getFlashChipSize() / (1024 * 1024), ESP.getPsramSize() / 1024,
                (wirelessSession & TwinWifi::bleBit) ? TwinBle::rate : 50u, caps);
  appReply(hello);
}

// Starts the stream: keep the board still for the first half second while the gyro offset is measured.
void streamStart() {
  if (soloOn && wirelessSession) { printHello(); return; }   // it is balancing: the phone only joins in
  safeOutputs();
  soloOn = false; Solo::step = Solo::REST; WheelLeg::gettingReady = false;  // an app takes over
  motorSlowDecay = true;  // each app session starts in the default drive mode: no mode left over from the last one
  if (!imuReady && !imuStart()) appReply("{\"type\":\"error\",\"msg\":\"IMU not answering\"}");
  delay(100);
  float a[3], g[3], t, sum[3] = {0, 0, 0}, lo[3], hi[3], spread = 0;
  int n = 0;
  for (uint32_t t0 = millis(); millis() - t0 < 500; delay(10))
    if (imuData(a, g, t)) {
      for (int i = 0; i < 3; i++) { sum[i] += g[i]; lo[i] = n ? min(lo[i], g[i]) : g[i]; hi[i] = n ? max(hi[i], g[i]) : g[i]; }
      n++;
    }
  for (int i = 0; n && i < 3; i++) spread = max(spread, hi[i] - lo[i]);
  // In a hand it is not still: then the zero measured while it lay still (solo.h) is the better one.
  if (!Solo::zeroed || (n && spread < 1.6f)) for (int i = 0; i < 3; i++) gyroBias[i] = n ? sum[i] / n : 0;
  q0 = 1; q1 = q2 = q3 = 0; fbx = fby = fbz = 0;
  pinMode(PIN_US_TRIG, OUTPUT); digitalWrite(PIN_US_TRIG, LOW);
  pinMode(PIN_US_ECHO, INPUT_PULLDOWN);
  streaming = true;
  if (!wirelessSession) Serial.println();
  printHello();
}

void streamTick() {
  static uint32_t lastImuUs = 0, lastOutMs = 0, lastUsMs = 0;
  static float a[3] = {0, 0, 1}, g[3] = {0, 0, 0}, temp = 0, usCm = -1;
  uint32_t nowUs = micros();
  if (nowUs - lastImuUs >= 5000) {  // filter at 200 Hz (IMU output rate 416 Hz)
    float dt = lastImuUs ? (nowUs - lastImuUs) / 1e6f : 0.01f;
    if (soloOn) Solo::gapUs = max(Solo::gapUs, nowUs - lastImuUs);
    if (dt > 0.05f) dt = 0.005f;  // first step of a session: not the whole time since the last one (up to 1.6 that threw the lean off)
    lastImuUs = nowUs;
    if (imuData(a, g, temp)) {
      for (int i = 0; i < 3; i++) g[i] -= gyroBias[i];
      const float d2r = 0.0174533f;
      mahony(g[0] * d2r, g[1] * d2r, g[2] * d2r, a[0], a[1], a[2], dt);
      WheelLeg::control(g, dt);
    }
  }
  if (!WheelLeg::busy() && !soloOn && millis() - lastUsMs >= 200) {  // ultrasonic at 5 Hz; waits up to 12 ms, so not while driving
    lastUsMs = millis();
    digitalWrite(PIN_US_TRIG, HIGH); delayMicroseconds(10); digitalWrite(PIN_US_TRIG, LOW);
    unsigned long us = pulseIn(PIN_US_ECHO, HIGH, 12000);
    usCm = us ? us / 58.0f : -1;
  }
  if (millis() - lastOutMs < 20) return;  // output at 50 Hz
  lastOutMs = millis();
  if (soloOn) {
    Solo::record(g, analogReadMilliVolts(PIN_VBAT) * 2 / 1000.0f);
    if (!wirelessSession) return;
  }
  char us[12];
  if (usCm < 0) strcpy(us, "null"); else snprintf(us, sizeof us, "%.1f", usCm);
  char buf[768];
  snprintf(buf, sizeof buf,
           "{\"type\":\"state\",\"t\":%lu,\"q\":[%.4f,%.4f,%.4f,%.4f],\"acc\":[%.3f,%.3f,%.3f],\"gyr\":[%.1f,%.1f,%.1f],"
           "\"temp\":%.1f,\"user\":%d,\"boot\":%d,\"bat\":%.2f,\"enc\":[%ld,%ld],\"mot_ma\":[%.0f,%.0f],\"nfault\":%d,"
           "\"line_mv\":[%u,%u,%u],\"us_cm\":%s,\"servo\":[%d,%d,%d,%d],\"ready\":%d",
           (unsigned long)millis(), q0, q1, q2, q3, a[0], a[1], a[2], g[0], g[1], g[2], temp,
           digitalRead(PIN_USER) == LOW, digitalRead(PIN_BOOT) == LOW, analogReadMilliVolts(PIN_VBAT) * 2 / 1000.0f,
           (long)encRead(0), (long)encRead(1), motorAmps(0) * 1000, motorAmps(1) * 1000, digitalRead(PIN_MOT_NFAULT) == LOW,
           analogReadMilliVolts(PIN_IR_L), analogReadMilliVolts(PIN_IR_C), analogReadMilliVolts(PIN_IR_R), us,
           servoOn[0], servoOn[1], servoOn[2], servoOn[3], Solo::zeroed);
  size_t len = strlen(buf);
  len += WheelLeg::appendState(buf + len, sizeof buf - len - 2);
  strcpy(buf + min(len, sizeof buf - 2), "}");
  appReply(buf, true);
}

// Watchdogs for the non-blocking app commands.
void outputTick() {
  for (int m = 0; m < 2; m++)
    if (motorDeadline[m] && (int32_t)(millis() - motorDeadline[m]) > 0) { motorStop(m); motorDeadline[m] = 0; }
  if (buzzerEnd && (int32_t)(millis() - buzzerEnd) > 0) { buzzerOff(); buzzerEnd = 0; }
}

void ack(const char* cmd, bool ok, const char* msg = "") {
  char reply[160];
  snprintf(reply, sizeof reply, "{\"type\":\"ack\",\"cmd\":\"%s\",\"ok\":%s,\"msg\":\"%s\"}", cmd, ok ? "true" : "false", msg);
  appReply(reply);
}

// ---------------------------------------------------------------- interactive tests

void testRgb() {
  const char* names[] = {"red", "green", "blue", "white", "off"};
  const uint8_t c[][3] = {{60, 0, 0}, {0, 60, 0}, {0, 0, 60}, {40, 40, 40}, {0, 0, 0}};
  for (int i = 0; i < 5; i++) {
    Serial.printf("  RGB: %s\n", names[i]);
    rgb(c[i][0], c[i][1], c[i][2]);
    delay(1000);
  }
}

void testBuzzer() {
  const uint32_t tones[] = {2000, 2700, 4000};
  for (uint32_t hz : tones) {
    Serial.printf("  Buzzer: %u Hz\n", hz);
    beep(hz, 400);
    delay(200);
  }
  Serial.println("  Buzzer: sweep 1-5 kHz (the loudest point is its best pitch)");
  for (uint32_t hz = 1000; hz <= 5000; hz += 50) { buzzerTone(hz); delay(20); }
  buzzerOff();
}

void testButtons() {
  Serial.println("  Press USER and BOOT a few times (15 s; type anything to stop). RGB: green = USER, blue = BOOT.");
  int lastU = HIGH, lastB = HIGH, presses[2] = {0, 0};
  pinMode(PIN_USER, INPUT_PULLUP);
  pinMode(PIN_BOOT, INPUT_PULLUP);
  for (uint32_t t0 = millis(); millis() - t0 < 15000 && !keyPressed();) {
    int u = digitalRead(PIN_USER), b = digitalRead(PIN_BOOT);
    if (u != lastU) { Serial.printf("  USER %s\n", u ? "released" : "pressed"); if (!u) presses[0]++; }
    if (b != lastB) { Serial.printf("  BOOT %s\n", b ? "released" : "pressed"); if (!b) presses[1]++; }
    rgb(0, u ? 0 : 40, b ? 0 : 40);
    lastU = u; lastB = b;
    delay(15);
  }
  rgb(0, 0, 0);
  passCount = failCount = 0;
  result(presses[0] > 0, "USER button (IO42)", String(presses[0]) + " presses");
  result(presses[1] > 0, "BOOT button (IO0)", String(presses[1]) + " presses");
}

// Control and output registers, one at a time and as one burst, for when the IMU reads oddly.
void dumpImuRegs() {
  uint8_t v;
  Serial.print("  single: ");
  for (uint8_t r = 0x0D; r <= 0x2D; r++) {
    if (r == 0x13) r = 0x1E;  // skip to STATUS_REG
    if (imuRead(r, &v, 1)) Serial.printf("%02X=%02X ", r, v); else Serial.printf("%02X=?? ", r);
  }
  uint8_t b[14];
  Serial.print("\n  burst 20-2D: ");
  if (imuRead(0x20, b, 14)) for (uint8_t x : b) Serial.printf("%02X ", x); else Serial.print("failed");
  Serial.println();
}

void liveImu() {
  Serial.println("  IMU for 10 s (type anything to stop). Tilt the board: the total stays near 1 g.");
  float a[3], g[3], t;
  for (uint32_t t0 = millis(); millis() - t0 < 10000 && !keyPressed(); delay(250)) {
    if (!imuData(a, g, t)) { Serial.println("  IMU read failed"); return; }
    Serial.printf("  accel %6.2f %6.2f %6.2f g   gyro %7.1f %7.1f %7.1f dps   %.1f C\n", a[0], a[1], a[2], g[0], g[1], g[2], t);
  }
}

void testMotor(int m) {
  float vbat = analogReadMilliVolts(PIN_VBAT) * 2 / 1000.0f;
  Serial.printf("  Motor %d (J30%d): wheel off the table. Half power forward 1 s, then reverse 1 s.\n", m + 1, m + 1);
  if (vbat < 3.0f) Serial.printf("  Warning: battery reads %.2f V. VMOT needs the battery (or bench supply) and the switch ON.\n", vbat);
  if (digitalRead(PIN_MOT_NFAULT) == LOW) { Serial.println("  nFAULT is low before starting: not running the motor."); return; }

  for (int dir = 1; dir >= -1; dir -= 2) {
    int32_t c0 = encRead(m);
    float peak = 0, sum = 0;
    int n = 0;
    bool fault = false;
    for (int i = 1; i <= 10; i++) { motorDrive(m, dir * 0.05f * i); delay(30); }  // ramp to 50 %
    for (uint32_t t0 = millis(); millis() - t0 < 1000;) {
      float amps = motorAmps(m);
      peak = max(peak, amps); sum += amps; n++;
      if (digitalRead(PIN_MOT_NFAULT) == LOW) fault = true;
      delay(10);
    }
    motorDrive(m, 0);
    delay(300);
    Serial.printf("  %s: current avg %.0f mA, peak %.0f mA; encoder %+ld counts%s\n", dir > 0 ? "forward" : "reverse",
                  sum / n * 1000, peak * 1000, (long)(encRead(m) - c0), fault ? "; nFAULT went LOW" : "");
  }
  motorStop(m);
  Serial.println("  Good: the wheel turns both ways, the counts change sign, nFAULT stays high.");
  Serial.println("  Counts 0 = encoder not seen. No current and no movement = no VMOT.");
}

void liveEncoders() {
  Serial.println("  Encoder counts for 15 s (type anything to stop). Turn the wheels by hand.");
  int32_t last[2] = {encRead(0), encRead(1)};
  for (uint32_t t0 = millis(); millis() - t0 < 15000 && !keyPressed(); delay(200)) {
    int32_t c[2] = {encRead(0), encRead(1)};
    if (c[0] != last[0] || c[1] != last[1]) Serial.printf("  motor 1: %ld   motor 2: %ld\n", (long)c[0], (long)c[1]);
    last[0] = c[0]; last[1] = c[1];
  }
}

void testServos(int first, int last) {
  for (int s = first; s <= last; s++) {
    Serial.printf("  Servo %d (%s, IO%d)\n", s + 1, SERVO_REF[s], PIN_SERVO[s]);
    servoAttach(s);
  }
  const uint32_t steps[] = {1500, 1000, 2000, 1500};
  for (uint32_t us : steps) {
    Serial.printf("  pulse %u us\n", us);
    for (int s = first; s <= last; s++) servoWriteUs(s, us);
    delay(800);
  }
  for (int s = first; s <= last; s++) servoDetach(s);
  Serial.println("  Good: centre, one side, the other side, centre.");
}

void testUltrasonic() {
  Serial.println("  Ultrasonic on J403, powered from its 3V3 pin. 10 readings (type anything to stop).");
  pinMode(PIN_US_TRIG, OUTPUT); digitalWrite(PIN_US_TRIG, LOW);
  pinMode(PIN_US_ECHO, INPUT_PULLDOWN);
  for (int i = 0; i < 10 && !keyPressed(); i++) {
    digitalWrite(PIN_US_TRIG, HIGH); delayMicroseconds(10); digitalWrite(PIN_US_TRIG, LOW);
    unsigned long us = pulseIn(PIN_US_ECHO, HIGH, 30000);
    if (us) Serial.printf("  %.1f cm\n", us / 58.0f);
    else Serial.println("  no echo");
    delay(200);
  }
}

void testLine() {
  Serial.println("  Line sensor on J404. 20 readings in mV (type anything to stop).");
  Serial.println("  Slide white paper, then black tape, under it: the numbers should change a lot.");
  for (int i = 0; i < 20 && !keyPressed(); i++) {
    Serial.printf("  L %4u   C %4u   R %4u\n", analogReadMilliVolts(PIN_IR_L), analogReadMilliVolts(PIN_IR_C), analogReadMilliVolts(PIN_IR_R));
    delay(250);
  }
}

void help() {
  Serial.println(
    "\nCommands:\n"
    "  test        run the self-test again (nothing moves)\n"
    "  rgb         RGB LED colours, slowly\n"
    "  buzz        buzzer tones and a sweep\n"
    "  buttons     press USER and BOOT\n"
    "  imu         live accelerometer and gyro\n"
    "  scan        list I2C devices (IMU, Qwiic)\n"
    "  imuregs     raw IMU registers (for debugging)\n"
    "  bat         battery voltage\n"
    "  motor 1|2   run one motor both ways at half power (needs battery + switch ON)\n"
    "  enc         live encoder counts, turn the wheels by hand\n"
    "  servo 1-4   move one servo: centre, 1000 us, 2000 us, centre\n"
    "  servo all   all four servos together\n"
    "  us          ultrasonic distance\n"
    "  line        line sensor readings\n"
    "  stop        motors, servos and buzzer off\n"
    "\nFor apps (answers are JSON lines starting with '{'):\n"
    "  wifi            show the board hotspot name and password\n"
    "  stream on|off   50 JSON state lines a second (keep the board still for 0.5 s at the start)\n"
    "  hello           board, firmware and MAC as JSON\n"
    "  rgb R G B       set the RGB LED, 0-255 each\n"
    "  beep HZ MS      tone without waiting\n"
    "  servo N US      hold servo N at a pulse of 500-2500 us; servo N off\n"
    "  motor N PCT     drive motor N at -100..100 %; stops after 1 s unless repeated\n"
    "  decay slow|fast motors between PWM pulses: slow = brake (default), fast = coast (as up to 1.3); stops both\n"
    "\nWheel-leg robot (wheel_leg.h; the phone app sends these):\n"
    "  balance on|off  stand up and balance (hold it upright) / park on the tail skid\n"
    "  bench on|off    wheels in the air: drive turns the wheels and moves the hips, no balancing\n"
    "  drive V W H     speed m/s, turn rad/s (+ left), hip deg (+ body up); send 10 a second\n"
    "  wheels LM LREV LFLIP RM RREV RFLIP COUNTS   hips LS LREV LCENTRE RS RREV RCENTRE USPERDEG   level PITCH\n"
    "  tune [NAME VALUE]  list or change the balance numbers\n"
    "  USER button     balance on its own, no computer (solo.h); log = print the last 3 minutes of it");
}

// Splits "servo 2 1500" into words; returns how many.
int splitWords(const String& s, String w[], int maxWords) {
  int n = 0, i = 0, len = s.length();
  while (n < maxWords) {
    while (i < len && s[i] == ' ') i++;
    if (i >= len) break;
    int j = s.indexOf(' ', i);
    if (j < 0) j = len;
    w[n++] = s.substring(i, j);
    i = j;
  }
  return n;
}

void handle(String cmd) {
  cmd.trim();
  cmd.toLowerCase();
  if (cmd.isEmpty()) return;
  String w[8];
  int n = splitWords(cmd, w, 8);
  if (!streaming && !wirelessSession) Serial.printf("\n> %s\n", cmd.c_str());

  // For apps: set an output and return at once, answering with a JSON ack.
  if (wirelessSession && cmd == "ping") return;
  if (wirelessSession && !streaming && cmd != "hello" && cmd != "stream on" && cmd != "stream off" && cmd != "stop") {
    ack("command", false, "start the stream first");
    return;
  }
  if (w[0] == "stream" && (!wirelessSession || cmd == "stream on" || cmd == "stream off")) {
    if (n == 1 || w[1] == "on") streamStart();
    else if (soloOn && wirelessSession) {}      // the phone is leaving: the robot stays standing (USER or stop switches it off)
    else {
      streaming = false;
      safeOutputs();
      if (wirelessSession) rgb(0, 0, 0);
      else Serial.println("  Stream off; all outputs off.");
    }
  }
  else if (cmd == "hello") printHello();
  else if (w[0] == "rgb" && n == 4) { rgb(w[1].toInt(), w[2].toInt(), w[3].toInt()); ack("rgb", true); }
  else if (w[0] == "beep" && n == 3) {
    buzzerTone(constrain(w[1].toInt(), 100, 8000));
    buzzerEnd = millis() + constrain(w[2].toInt(), 1, 2000);
    ack("beep", true);
  }
  else if (w[0] == "servo" && n == 3) {
    int s = w[1].toInt() - 1;
    if (WheelLeg::busy() || soloOn) ack("servo", false, "Not while driving");
    else if (s < 0 || s > 3) ack("servo", false, "use servo 1-4");
    else if (w[2] == "off") { servoDetach(s); ack("servo", true); }
    else { servoAttach(s); servoWriteUs(s, constrain(w[2].toInt(), 500, 2500)); ack("servo", true); }
  }
  else if (w[0] == "motor" && n == 3) {
    int m = w[1].toInt() - 1;
    int pct = constrain(w[2].toInt(), -100, 100);
    if (WheelLeg::busy() || soloOn) ack("motor", false, "Not while driving");
    else if (m < 0 || m > 1) ack("motor", false, "use motor 1 or 2");
    else if (digitalRead(PIN_MOT_NFAULT) == LOW) ack("motor", false, "nFAULT low");
    // Over Wi-Fi too since 1.3 (E-015 fixed with reversed cables, 2026-11-21). The 1 s time-out below and the end of
    // the wireless session (no heartbeat for 1.5 s) both stop the motors.
    else if (pct == 0) { motorStop(m); motorDeadline[m] = 0; ack("motor", true); }
    else { motorDrive(m, pct / 100.0f); motorDeadline[m] = millis() + MOTOR_TIMEOUT_MS; ack("motor", true); }
  }
  else if (w[0] == "decay" && n == 2) {
    if (WheelLeg::busy() || soloOn) ack("decay", false, "Not while driving");
    else if (w[1] != "slow" && w[1] != "fast") ack("decay", false, "use decay slow or decay fast");
    else {
      // Both motors stop first, so a running motor never changes mode half-way; the next motor command uses the new one.
      for (int m = 0; m < 2; m++) { motorStop(m); motorDeadline[m] = 0; }
      motorSlowDecay = w[1] == "slow";
      ack("decay", true, motorSlowDecay ? "slow: brake between pulses" : "fast: coast between pulses");
    }
  }

  else if (cmd == "stop") { safeOutputs(); if (streaming) ack("stop", true); else if (!wirelessSession) Serial.println("  All outputs off."); }
  else if (Solo::command(w, n)) {}
  else if (WheelLeg::command(w, n)) {}
  else if (wirelessSession) ack("command", false, "unsupported wireless command");
  // The tests below take seconds and block the loop: never while the wheel-leg loop drives the motors.
  else if (WheelLeg::busy()) Serial.println("  Not while driving: send stop first.");

  // For people: tests that print as they go.
  else if (cmd == "help" || cmd == "?") help();
  else if (cmd == "log") { if (streaming) ack("log", false, "stream off first"); else Solo::dump(); }
  else if (cmd == "test") selfTest();
  else if (cmd == "wifi") {
    if (TwinWifi::server) Serial.printf("  Network: %s\n  Password: %s\n", TwinWifi::ssid, TwinWifi::password);
    if (AppServer::server) Serial.println("  Phone app: join that network, then open http://192.168.4.1");
    else Serial.println("  Wi-Fi hotspot unavailable.");
  }
  else if (cmd == "rgb") testRgb();
  else if (cmd == "buzz") testBuzzer();
  else if (cmd == "buttons") testButtons();
  else if (cmd == "imu") liveImu();
  else if (cmd == "scan") scanI2c(true);
  else if (cmd == "imuregs") dumpImuRegs();
  else if (cmd == "bat") showBattery();
  else if (cmd == "enc") liveEncoders();
  else if (cmd == "us") testUltrasonic();
  else if (cmd == "line") testLine();
  else if (cmd.startsWith("motor")) {
    int m = cmd.substring(5).toInt();
    if (m == 1 || m == 2) testMotor(m - 1); else Serial.println("  Use: motor 1 or motor 2");
  } else if (cmd.startsWith("servo")) {
    String arg = cmd.substring(5);
    arg.trim();
    int s = arg.toInt();
    if (arg == "all") testServos(0, 3);
    else if (s >= 1 && s <= 4) testServos(s - 1, s - 1);
    else Serial.println("  Use: servo 1, 2, 3, 4 or all");
  } else Serial.println("  Unknown command. Type help.");
}

// ---------------------------------------------------------------- main

void setup() {
  pinMode(PIN_BUZZER, OUTPUT); digitalWrite(PIN_BUZZER, LOW);  // coil off before anything else
  safeOutputs();
  Serial.begin(115200);
  for (uint32_t t0 = millis(); !Serial && millis() - t0 < 4000;) delay(10);
  delay(300);

  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  pinMode(PIN_USER, INPUT_PULLUP);
  pinMode(PIN_BOOT, INPUT_PULLUP);
  encoderSetup();

  Serial.println("\nRoboCore V2 controller: bring-up test");
  selfTest();
  if (TwinWifi::begin()) {
    Serial.println("  Type wifi to see the board hotspot name and password.");
    Serial.println(TwinBle::begin() ? "  Bluetooth LE ready." : "  Bluetooth LE unavailable. Use Wi-Fi.");
    if (AppServer::begin()) Serial.println("  Phone app: join the hotspot, then open http://192.168.4.1");
    else Serial.println("  Phone app page unavailable.");
  } else Serial.println("  Wi-Fi hotspot unavailable.");
  if (!imuReady) imuStart();
  Serial.print("\n> ");
}

void wirelessTick() {
  const uint32_t connected = TwinWifi::session.load();
  static uint32_t expiredSession = 0;
  if (wirelessSession && (wirelessSession != connected || millis() - wirelessHeartbeat >= TwinWifi::leaseMs)) {
    expiredSession = wirelessSession;
    if (expiredSession & TwinWifi::bleBit) TwinBle::expire(expiredSession);
    else TwinWifi::endSession(expiredSession);
    wirelessSession = 0;
    if (soloOn) Solo::alone();                  // it stays standing: switching off would drop it
    else {
      streaming = false;
      safeOutputs();
      rgb(0, 0, 0);
    }
  }
  if (!TwinWifi::commands) return;
  TwinWifi::Command command;
  while (xQueueReceive(TwinWifi::commands, &command, 0) == pdTRUE) {
    if (command.session != TwinWifi::session.load() || command.session == expiredSession ||
        millis() - command.receivedAt >= TwinWifi::leaseMs) continue;
    if ((command.session & TwinWifi::bleBit) && millis() - command.receivedAt > 250 &&
        strcmp(command.text, "stop") != 0) continue;
    if (!wirelessSession) {
      // USB keeps ownership while its stream is active.
      if (streaming && !soloOn) {
        TwinBle::route(command.session, "{\"type\":\"error\",\"msg\":\"Disconnect USB in Board Twin first, or reset the board.\"}");
        continue;
      }
      wirelessSession = command.session;
      if (!soloOn) safeOutputs();
    }
    if (wirelessSession != command.session) continue;
    wirelessHeartbeat = command.receivedAt;
    handle(command.text);
    // Return to the loop after each command so output timers cannot be starved.
    break;
  }
}

void loop() {
  wirelessTick();
  static String line;
  for (int remaining = 160; remaining > 0 && Serial.available(); --remaining) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (line.length()) {  // CR+LF line endings give an empty second line
        if (!wirelessSession) handle(line);
        else if (line == "stop") { safeOutputs(); rgb(0, 0, 0); }
        // Ignore other serial commands while the wireless controller owns the board.
        line = "";
        if (!streaming && !wirelessSession) Serial.print("\n> ");  // a prompt would run into the next JSON line
      }
    } else if (line.length() < 80) {
      line += c;
    }
  }
  outputTick();
  Solo::tick();
  if (streaming) streamTick();
}
