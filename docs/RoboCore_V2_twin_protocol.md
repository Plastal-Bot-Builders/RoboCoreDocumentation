# RoboCore V2 controller: serial protocol for the digital twin

How an app talks to the V2 controller running the bring-up test program (`firmware/v2_bringup`, version `v2_bringup 1.1`, 2026-11-07). The app shows the board on screen and mirrors it live: tilt the real board and the model tilts; press USER and the button on the model goes down; set the LED or a servo from the app and the real board follows.

**Status: checked on board V2-01 on 2026-11-07, on USB.**
- 50 state lines a second (every 20 ms, none late); 171 lines in 3.5 s, all valid JSON with every field.
- `q` agreed with the accelerometer: the board lay tilted about 17° with the antenna end down; pitch from `q` was 16.8° and `acc` read −0.29, −0.01, 0.97 g.
- `rgb`, `beep`, `servo N US` and `servo N off` each returned `ack`, and the `servo` field followed. A bad servo number returned `ok:false`.
- **Motor sockets reversed for XRP motors (errata E-015, 2026-11-07):** an XRP motor plugged straight into J301/J302 gets its wires back to front, so `motor` commands drive the encoder instead of the coil. **Keep the app's motor controls disabled until the PCB chat confirms a reversed cable is in use.**
- **`motor` on USB alone (2026-11-07, measured with the reversed plugs, so under review):** the command is accepted and the current rises, but the motor supply collapses: `bat` drops to about 2.2 V and `nfault` goes to 1 before the wheel turns. Motors need a battery or bench supply on the XT30 (errata E-014). **The app should say so whenever `nfault` is 1, or when a motor is commanded and `bat` falls below 3 V.** Motor runs, encoder counts and the 1 s timeout are still to be confirmed with proper power.
- **Not yet tried on hardware:** the ultrasonic and line readings with real sensors, and orientation while the board moves.

A real state line from V2-01, usable as mock data:
```json
{"type":"state","t":33494,"q":[0.9892,-0.007,0.1463,0.0001],"acc":[-0.292,-0.013,0.971],"gyr":[0.0,0.2,0.1],"temp":37.1,"user":0,"boot":0,"bat":4.05,"enc":[0,0],"mot_ma":[0,0],"nfault":0,"line_mv":[524,542,20],"us_cm":null,"servo":[0,0,0,0]}
```
Before `stream on` the board also prints a prompt and an echo of the command (`>`, `> stream on`); they don't start with `{`, so the app ignores them.

## Connection
- **USB-C, the ESP32-S3's native USB** (USB-Serial/JTAG). USB VID **0x303A**, PID **0x1001**. macOS: `/dev/cu.usbmodem*`. Windows: a COM port. Linux: `/dev/ttyACM*`.
- **Baud rate:** 115200. It's ignored on native USB, but set it anyway.
- **Opening the port restarts the board** (checked on a Mac, 2026-11-08). The USB Serial/JTAG's DTR/RTS lines drive the ESP32-S3's reset, and the port's own open toggles them, even when the app then sets both false. The board then prints the ROM banner and its self-test (about 3 s) before it reads commands, so **a `stream on` sent straight after opening is lost**. Send `stream on` again once the start-up text has gone quiet for about a second, or if no `state` line arrives within 2 s. After opening, set DTR and RTS false so the board isn't held in reset.
- **Lines** end in `\n`. **Every line for the app starts with `{` and is one JSON object.** Ignore every other line: the self-test text at start-up, prompts, and output from the human test commands.
- **The board's switch must be ON** for the ESP32 to run, even on USB.

## Commands (app to board)
Send one command per line, ending in `\n`; lower case.

| Command | Does | Reply |
|---|---|---|
| `stream on` | Starts the state stream at 50 Hz and resets orientation. **The board must be still for the first 0.5 s** while the gyro offset is measured. | `hello`, then `state` lines |
| `stream off` | Stops the stream and turns every output off. | a text line |
| `hello` | Identifies the board. | `hello` |
| `rgb R G B` | Sets the RGB LED (D201), 0–255 each. | `ack` |
| `beep HZ MS` | Plays a tone, 100–8000 Hz, for 1–2000 ms, without waiting. The best pitch is still to be measured. | `ack` |
| `servo N US` | Holds servo N (1–4) at a pulse of 500–2500 µs (1500 = centre). | `ack` |
| `servo N off` | Stops the pulses, so the servo goes limp. | `ack` |
| `motor N PCT` | Drives motor N (1–2) at −100 to 100 %. **It stops 1 s after the last command, so resend every 300–500 ms to keep it running.** `0` stops at once. Refused while the driver reports a fault. | `ack` (`ok:false` with a reason if refused) |
| `stop` | Turns off motors, servos and the buzzer. | `ack` while streaming |

The human test commands (`test`, `rgb`, `buzz`, `buttons`, `imu`, `motor 1`, `servo 1`, `us`, `line`…) still work, but they block for seconds and print text. Don't use them from the app while streaming.

## Messages (board to app)

`hello`:
```json
{"type":"hello","board":"RoboCore V2","fw":"v2_bringup 1.1","mac":"10:bd:a3:6e:25:c4","flash_mb":8,"psram_kb":2048,"rate_hz":50}
```
The MAC identifies the board: `10:bd:a3:6e:25:c4` is V2-01.

`state`, 50 times a second:
```json
{"type":"state","t":123456,"q":[0.9998,0.0102,-0.0051,0.0004],"acc":[0.012,0.020,1.010],"gyr":[0.6,-0.6,-0.3],
 "temp":38.7,"user":0,"boot":0,"bat":4.05,"enc":[0,0],"mot_ma":[0,0],"nfault":0,
 "line_mv":[512,498,530],"us_cm":null,"servo":[0,0,0,0]}
```

| Field | Meaning |
|---|---|
| `t` | ms since the board started |
| `q` | Orientation quaternion `[w, x, y, z]`, rotating the board frame into the world frame (see Axes) |
| `acc` | Accelerometer in g, board frame (±4 g range). Flat on a table: about `[0, 0, 1]` |
| `gyr` | Gyro in degrees per second, board frame, offset removed (±2000 dps range) |
| `temp` | IMU chip temperature, °C. It runs warmer than the room, around 38 °C on USB |
| `user`, `boot` | 1 while the USER (SW203) or BOOT (SW202) button is held |
| `bat` | Battery-input voltage in V. On USB with no battery this is the charger's output, about 4.05 V |
| `enc` | Encoder counts for motor 1 and 2; they change sign with direction |
| `mot_ma` | Motor current in mA (the driver's current sense; readable to about 900 mA) |
| `nfault` | 1 when the motor driver reports a fault (over-current, over-temperature, under-voltage) |
| `line_mv` | Line sensor L, C, R in mV. Random-looking when no sensor is plugged in |
| `us_cm` | Ultrasonic distance in cm, updated 5 times a second; `null` when there's no echo or no sensor |
| `servo` | 1 for each servo that is receiving pulses |

`ack`: `{"type":"ack","cmd":"servo","ok":true,"msg":""}`. `error`: `{"type":"error","msg":"IMU not answering"}`.

**What the board can't report:**
- The charger LEDs D101–D103: their signals go only to the LEDs.
- The power LEDs D104 (3V3) and D105 (motor power): they're on whenever the board runs with the switch ON.
- The RESET button: a reset shows as the stream stopping and the start-up text appearing again.
- The RGB colour and servo positions: the app sets them, so it already knows.

## Axes
- **Board frame**, as the arrows printed beside the IMU show:
  - **X** points towards the ESP32's antenna end (the top edge in the top view);
  - **Y** points towards the left edge, beside the servo 1 and 3 headers;
  - **Z** comes out of the top face.
- **World frame:** Z up. X and Y are wherever the board pointed when `stream on` was sent, because there's no compass. Yaw drifts slowly (well under a degree a minute after the offset correction), so give the app a "re-centre" button that takes the current `q` as the new zero.
- **In KiCad terms** (x right, y down, top view): board X = −y, board Y = −x, board Z = out of the screen. Use this to build the fixed rotation from the board frame to the 3D model's frame.

## The board on screen
- **3D model:** `tools/blender/.cache/board.glb` (26 MB), exported by KiCad 9 with every part.
  - **Each part is its own node named by its reference:** D201 RGB LED, SW201 RESET, SW202 BOOT, SW203 USER, SW101 power switch, BZ201 buzzer, U202 IMU, J102 battery plug, J301/J302 motors, J401, J402, J407, J408 servos 1–4, J403 ultrasonic, J404 line sensor, J201 Qwiic, J101 USB-C, D101–D105 the status LEDs.
  - **Compress it for the app**, for example `gltf-transform optimize board.glb board-web.glb --compress meshopt`; that keeps the node names.
  - **Fix the materials at load:** KiCad marks every material fully metallic, so it renders dark and washed out. Set metalness 0 on plastics, the solder mask and silkscreen. The Blender renders used ENIG gold pads, a steel ESP32 shield and USB shell, a yellow XT30 and glossy green mask (`tools/blender/render_board.py`, `MATERIALS`).
  - Re-export it with: `kicad-cli pcb export glb --subst-models --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask -o board.glb RoboCore_V2.kicad_pcb`.
- **2D option:** studio renders with a pixel map of every part, in `~/RoboCoreProjects/RoboCore/hardware/controller_v2/renders/` (its README explains `*-parts.json`). The `top` render is 40 px/mm, with no perspective. A CSS 3D tilt of the top render driven by `q`, plus highlights from `top-parts.json`, is a quick first version.

## Safety rules for the app
- **Motors:** use hold-to-run buttons that resend `motor N PCT` while held, and send `motor N 0` on release. The 1 s timeout is the backstop if the app or the cable dies.
- **A big red Stop button** that sends `stop`.
- **Before the first motor or servo command** in a session, say: "Wheels off the table; servos without the arm fitted."
- **Show `nfault` and `mot_ma` prominently.** A fault means stop and look.
- **Never send motor commands without the user pressing something.** No automatic motor tests at start-up.

## Uploading the test program
It's a plain Arduino sketch: the RoboCore IDE, the Arduino IDE or arduino-cli can build and upload it.
```bash
arduino-cli compile --upload -p /dev/cu.usbmodem101 -b esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=enabled firmware/v2_bringup
```
