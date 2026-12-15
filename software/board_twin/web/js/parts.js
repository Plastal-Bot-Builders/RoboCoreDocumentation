// What the parts of the RoboCore V2 controller are, for hover names and the tags on the model.
// References and values come from RoboCore_V2.kicad_pcb; the GLB names every part node by its reference.

export const PARTS = {
  U201: 'ESP32-S3 module (Wi-Fi, Bluetooth)',
  U202: 'IMU: accelerometer + gyro (LSM6DSOX)',
  U301: 'Motor driver (DRV8411A)',
  U102: 'Battery charger (MCP73871)',
  U103: '3.3 V supply (TPS63001)',
  U104: 'Motor supply boost (TPS61089)',
  U105: 'Voltage supervisor (TPS3700)',
  U101: 'USB protection (USBLC6-2)',
  D201: 'RGB LED (WS2812B)',
  D101: 'Charger LED, red',
  D102: 'Charger LED, green',
  D103: 'Charger LED, blue',
  D104: '3.3 V power LED',
  D105: 'Motor power LED',
  D106: 'Input protection diode (SMF5.0A)',
  SW101: 'Power switch',
  SW201: 'RESET button',
  SW202: 'BOOT button',
  SW203: 'USER button',
  BZ201: 'Buzzer',
  J101: 'USB-C',
  J102: 'Battery plug (XT30)',
  J201: 'Qwiic (I²C)',
  J301: 'Motor 1 (with encoder)',
  J302: 'Motor 2 (with encoder)',
  J401: 'Servo 1',
  J402: 'Servo 2',
  J407: 'Servo 3',
  J408: 'Servo 4',
  J403: 'Ultrasonic sensor',
  J404: 'Line sensor',
  J405: 'Expansion A',
  J406: 'Expansion B',
  L101: 'Inductor, 3.3 V supply',
  L102: 'Inductor, motor supply boost',
  F101: 'Fuse, 1.5 A',
};

// Tags drawn on the model. `key` is what main.js updates.
export const TAGS = [
  { key: 'user', ref: 'SW203', name: 'USER' },
  { key: 'boot', ref: 'SW202', name: 'BOOT' },
  { key: 'rgb', ref: 'D201', name: 'RGB' },
  { key: 'buzzer', ref: 'BZ201', name: 'Buzzer' },
  { key: 'servo1', ref: 'J401', name: 'S1' },
  { key: 'servo2', ref: 'J402', name: 'S2' },
  { key: 'servo3', ref: 'J407', name: 'S3' },
  { key: 'servo4', ref: 'J408', name: 'S4' },
  { key: 'motor1', ref: 'J301', name: 'M1' },
  { key: 'motor2', ref: 'J302', name: 'M2' },
  { key: 'battery', ref: 'J102', name: 'Battery' },
  { key: 'sonar', ref: 'J403', name: 'Ultrasonic' },
  { key: 'line', ref: 'J404', name: 'Line' },
];

export const SERVO_REFS = ['J401', 'J402', 'J407', 'J408'];
export const MOTOR_REFS = ['J301', 'J302'];

// Boards we know by MAC (from `hello`). Others can be named in the app; that name is kept in this browser.
export const BOARDS = {
  '10:bd:a3:6e:25:c4': 'V2-01',
};

export const FIRMWARE = 'v2_bringup 1.5';
/** Older test sketches the page works with as well (1.4 is the wheel-leg app's copy of 1.3). */
export const FIRMWARE_OLDER = ['v2_bringup 1.1', 'v2_bringup 1.2', 'v2_bringup 1.3', 'v2_bringup 1.4'];

/** The version number in a firmware name ("v2_bringup 1.3" → 1.3); 0 when there is none. */
export const fwNumber = (fw) => Number(String(fw ?? '').match(/(\d+\.\d+)\s*$/)?.[1] ?? 0);

/** From this version the test sketch takes motor commands over Wi-Fi too (E-015 fixed with reversed cables). */
export const WIFI_MOTORS_FROM = 1.3;

/**
 * From this version the test sketch brakes the motors between PWM pulses (slow decay) and takes `decay slow|fast`,
 * so the Motor test can compare that with the old coasting drive on the same board.
 */
export const DRIVE_MODE_FROM = 1.5;

// Motors: the V2.0 motor sockets number the JST SH pins from the opposite end to SparkFun's XRP motors, so a motor
// plugged in with a straight cable has its wires back to front and `motor` drives the encoder instead of the coil
// (errata E-015, 2026-11-07). From 2026-11-07 to 2026-11-21 a MOTORS_PAUSED switch here kept every motor control off.
// Now each motor unlocks on its own once its wheel, turned by hand, makes the encoder count (PlugCheck in motors.js):
// a back-to-front plug leaves the encoder without power, so it can never pass.
