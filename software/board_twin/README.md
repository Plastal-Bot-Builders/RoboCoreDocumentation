# RoboCore board test (digital twin)

A web page for testing the RoboCore V2 controller. The board on screen follows the real one live: tilt the board and
the 3D model tilts, hold USER or BOOT and the button goes down on the model. The page shows the readings and drives the
RGB LED, the buzzer, the four servos and the two motors.

Board Twin uses the same telemetry and output commands over USB and Wi-Fi. The bundled test sketch in
`firmware/v2_bringup` adds Wi-Fi in version 1.2 and motor commands over Wi-Fi in 1.3. Version 1.5 brakes the motors
between PWM pulses instead of letting them coast, averages the motor current reading and takes `decay slow|fast`
(built 2026-12-10, not yet on a board: see Status). Existing version 1.1 boards still work over USB.

## Run it
```bash
tools/serve.sh
```
That serves `web/` on http://localhost:8695 and opens Chrome. **Chrome or Edge on a computer** is needed for USB (Web
Serial); the page must come from `localhost` or `https`. It runs `tools/serve.py`, which tells the browser to keep no
copy of the files. Plain `python3 -m http.server` works too, but Chrome then keeps each file for a day or more, and
after an edit or a `git pull` the page runs old scripts against the new HTML (a new button never shows): reload with
Cmd+Shift+R (Ctrl+Shift+R) if that happens. For USB:
1. Upload the `v2_bringup` sketch to the board, plug in a USB-C data cable and switch the board ON.
2. Press **Connect USB** and pick the board (Chrome lists it as "USB JTAG/serial debug unit"). Only boards with USB
   id 303A:1001 are offered; the macOS port name changes, the USB id doesn't. Next time the page reconnects without
   the chooser.
3. Connecting restarts the board (on a Mac at least), so the page shows "The board is starting up…" during its
   self-test (about 3 s), then starts the stream. Keep the board still for half a second then (the gyro offset is
   measured).

**Run demo** runs the same page against a simulated board (`web/js/mock.js`), with no hardware. Like the real board
it restarts when connected and loses commands until its prompt (its self-test takes 1.5 s). Its panel switches between
USB-only power and battery, sensors plugged in or not, and a gentle tilt; USER, BOOT and RESET can be pressed on the
model (or hold the U and B keys).

## Connect over Wi-Fi

1. Flash the bundled sketch using Arduino ESP32 core 3.3.11 and the board settings below. Use a USB data cable for the initial upload.
2. Open a USB serial monitor at 115200 baud and enter `wifi`. The board prints its `RoboCore-XXXX` network name and its unique password.
3. Keep the board powered, close the serial monitor, and join the board’s network from the computer running Board Twin. Stay connected if the computer reports that the network has no internet.
4. Open the local Board Twin page, select **Connect Wi-Fi**, and enter the same password. If Chrome asks for local network access, allow it for the local page.

```sh
arduino-cli compile --upload -p YOUR_BOARD_PORT \
  -b esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=enabled \
  firmware/v2_bringup
```

A build of version 1.5 is kept in `firmware/v2_bringup/build/v1.5` (the 1.3 build is still in
`build/esp32.esp32.esp32s3`, to go back to). To load it without compiling again, with the Board test tab disconnected
(only one program can hold the USB port):

```sh
arduino-cli upload -p YOUR_BOARD_PORT \
  -b esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=enabled \
  --input-dir firmware/v2_bringup/build/v1.5
```

The board hosts its own password-protected hotspot and a WebSocket at `192.168.4.1:81`. Use the local
`http://localhost:8695` page for this direct connection. Disconnect USB in Board Twin before starting Wi-Fi.
The board accepts one wireless session at a time. It shuts off outputs when the wireless session closes or
the browser heartbeat is absent for 1.5 seconds. Reconnect to resume after a timeout.
From v2_bringup 1.3 the motors run over Wi-Fi too (E-015 is fixed with reversed cables, confirmed 2026-11-21). The board
still stops a motor 1 s after the last command and turns every output off when the Wi-Fi session ends (no heartbeat for
1.5 s). A board on 1.2 refuses `motor` over Wi-Fi, and the page says to upload 1.3 or connect USB.

## What it does
- **3D board** (`web/js/board3d.js`, three.js 0.171 vendored in `web/vendor/three`): the KiCad model turned by the
  board's quaternion. Board frame: X towards the antenna end, Y towards the left edge, Z up (the arrows beside the IMU);
  "IMU axes" draws them on the model. **Re-centre** takes the current heading as straight ahead (the IMU has no compass,
  so heading drifts slowly); tilt is always true to gravity. Hover a part for its name.
- **Readings:** battery input, motor-driver nFAULT, motor current and encoder counts (with counts/s), USER/BOOT, tilt,
  accelerometer (with |a|, about 1.00 g when still), gyro, IMU temperature, line sensor L/C/R, ultrasonic, uptime,
  stream rate.
- **Tests** that open over the 3D view: **Sonar test**, **Line test** and **Motor test** (their own sections below).
- **Outputs:** colour picker and swatches for the RGB LED, a beep with pitch and length, a slider per servo
  (500–2500 µs, C = centre, Off = limp), hold-to-run Back/Forward per motor with a speed slider, and **STOP** (or Esc).
- **Board identity** from `hello`: firmware, MAC, and the board's name (V2-01 is known; others can be named, and the name
  is kept in the browser).
- **Starting the stream** (the protocol's Connection rule): `stream on` again once the start-up text has been quiet for
  1.2 s, or every 2 s while no state has come and the board is quiet. After 7 s with no state the page says "The board
  isn't answering" and asks whether the `v2_bringup` test sketch is on it (a RoboCore IDE sketch doesn't answer).
- **Messages:** every ack, refusal, error and text line, newest first; "Copy last state" puts the latest state line on
  the clipboard.

## Stand-in models and the game
Both use only what the test sketch already sends and accepts. There is no firmware or protocol change.

- **Board / Plane / Robot** (under the 3D view): shows a stand-in in place of the board. It follows the same
  orientation. More stand-ins go in `web/js/avatars.js` (add one to `AVATARS` and a button with `data-avatar` in
  `index.html`; a maker may return a promise when its model has to load).
  - **Plane:** the antenna end is the nose and the board's left edge is the left wing. The light on its fin shows the
    RGB LED, and the propeller speeds up while USER is held.
  - **Robot:** the RoboCore robot (`web/models/robot.glb`, 0.8 MB, loaded the first time it is chosen). The file is in
    the board model's frame, so the robot on screen lies exactly as the real one does when the board is in it: the
    antenna end is the robot's front (the gripper end). The RGB LED glows where it is on the robot's board. The two
    driven wheels turn with the encoder counts: 585 counts a turn, motor 1 = left wheel, motor 2 counts down going
    forward (`WHEELS` in `avatars.js`; these are the RoboCore library's defaults and are not yet checked on the robot).
  - **The board's buttons move the robot:** hold **USER** and the gripper closes (the jaws turn 20.7°, until the
    finger tips meet); hold **BOOT** and the lift rises 40° (its top in the design). Let go and they return. Only the
    picture moves: no servo command is sent, so it works with no servos fitted. In the demo, U and B are the buttons.
    Pace and angles are `LIFT_UP`, `LIFT_PACE` and `JAW_PACE` in `avatars.js`.
  - A line over the 3D view says what the buttons do to the stand-in on show; a button's name lights while it is held.
  - Every stand-in is scaled so that it reaches as far from its middle as the board's corners do (the robot: with the
    lift raised). The camera is fitted to that reach, so nothing leaves the picture however the board is turned.
  - If a model can't be loaded, the view keeps what it showed and a message says so.
- **Full screen** (the button at the top right of the 3D view, or the F key): the 3D view, with the game in it, takes
  the whole screen. The controls and the game's score panels are larger there, and a **Stop outputs** button is shown,
  because the browser keeps the first Esc for leaving full screen. Where a browser can't put part of a page in full
  screen, the view fills the window instead (Esc leaves that too).
- **Play game** opens **Ring Run** (`web/js/game.js`). Hold the board flat with the antenna end pointing at the screen
  and tilt it to fly the plane through the rings.
  - **In:** tilt (pitch and roll from the quaternion; heading is not used, because it drifts), USER (start, and boost
    for double points), BOOT (take the way the board is held now as level).
  - **Out:** the RGB LED (yellow when ready, red-yellow-green countdown, blue in flight, a green flash for a ring, red
    for a miss) and the buzzer (`beep`). The computer plays the same notes an octave lower; "Sound on" switches that off.
  - **Rules:** a ring scores 10, plus 5 for each ring in a row before it (up to 50), doubled while boosting. Three
    misses end the run. Every six rings the plane gets faster and the rings smaller. The best score is kept in the
    browser.
  - The last second of the countdown sets what counts as level, so the board can be held at a comfortable angle.
  - **Demo board:** the arrow keys tilt it, U is USER and B is BOOT, so the game can be tried without hardware.
  - Esc or "Back to board test" leaves the game and switches the LED off. Motors and servos are never driven.
- Tuning is at the top of `game.js`: `REACH_DEG` (tilt for full travel), `LIVES`, the LED colours; speed and ring size
  are in `speed` and `_fillRings()`.

## Sonar test (the ultrasonic sensor)

The ultrasonic sensor on J403 (TRIG IO40, ECHO IO41, powered from J403's 3.3 V) is read by the test sketch 5 times a
second and sent as `us_cm` (null: no echo within about 2 m, or no sensor). Nothing new on the board or in the protocol.

- **Sonar test** (next to Play game) opens over the 3D view (`web/js/sonar.js`):
  - the distance, how steady it is over the last second, and the nearest and farthest of the last 10 s;
  - the sensor seen from above: its beam (about 15° either side), distance rings to 2 m on a square-root scale (near
    distances get room), a ring going out at each reading, and a wall across the beam at the distance read, red under
    15 cm, amber under 40 cm, green beyond;
  - the last 10 s as a trace;
  - **Check the sensor**: hold a hand at about 10, 30 and 60 cm; each step passes once the reading stays in its band
    for 1.2 s (a moment outside only drains the bar), and the end says what it read at each step. With no echo for 3 s
    it says what to check (plugged in the right way round, a 3.3 V sensor such as the HC-SR04P or RCWL-1601);
  - the board's RGB LED shows the zone; **Beeps** makes the buzzer beep like a car's parking sensor (quicker when
    closer, silent past 80 cm). Stop outputs (or Esc) silences it.
  - **Demo board:** drag along the beam to move a "hand" in front of the demo sensor.
- **Robot stand-in:** while the sensor echoes, a beam goes from the robot's HC-SR04 (the `sonar` node in `robot.glb`)
  to a disc at the distance read, with the distance above it, drawn over the robot's parts and to the same shortened
  scale. No echo: no beam.
- Tuning is at the top of `sonar.js`: `STEPS` (the check's distances and bands), `HOLD_S`, the zones.

## Line test (the line tracker)

The line module on J404 (3V3, GND, L IO7, C IO10, R IO2) is read by the test sketch 50 times a second and sent as
`line_mv`, three readings in mV. Nothing new on the board or in the protocol.

Line modules differ: some give a smooth voltage, some switch between two levels (a comparator with a trimmer, like the
"Tracker Sensor" board bought for the first robots); on some the line reads high, on others low. So the test assumes
nothing. It first learns the floor (the three readings alike and steady), and a sensor sees the line when its reading
leaves its floor level by 600 mV. The farthest a reading has gone from its floor is kept as its line level, and from
then on the reading is judged half way between the two.

- **Line test** (next to Sonar test) opens over the 3D view (`web/js/line.js`):
  - a reading a sensor, the line's place from −1 (under L) to +1 (under R), worked out as the library's `line.read()`
    does, and where the line is in words;
  - the module seen from above: an eye a sensor, filled with what it sees (floor or line, said in words too), and the
    line's place on a scale under it;
  - a lane a sensor for the last 10 s, shaded while it saw the line;
  - **Check the sensor**: hold all three over white paper, then slide a black line under L, C and R in turn. Each
    sensor's step passes once it alone has seen the line for 0.7 s, after having been off it. The end says the two
    levels, which way the reading goes on the line (if it goes down, it gives the line to add to a sketch:
    `line.setDarkIsHigh(false);`) and whether the module is the on/off or the smooth kind;
  - what to check when a step doesn't pass: readings that never settle (wiring, the power light, the trimmer), a
    reading that never changes, more than one sensor on the line, and the wrong sensor answering (two wires swapped at
    J404);
  - **How to plug it in**: the wiring as a picture. The Tracker Sensor's pins run VCC, L, C, R, GND and the board's
    run 3V3, GND, L, C, R, so the wires go by name and the ground wire crosses over;
  - if all three readings change together and settle (off the table and onto the paper), that is taken as the floor
    again and the check starts again at L. Once the check has passed it is shown as "All three see it" instead;
  - the board's RGB LED is green while the line is under the middle and amber while it is to one side; **Beeps** plays
    a note as each sensor finds the line (L low, R high). Stop outputs (or Esc) silences it.
  - **Demo board:** white paper under the module with a black line to drag. The demo module is the on/off kind that
    reads high on the line; in the console `rcTwin.app.link.lineModule` makes it smooth (`kind: 'analog'`), turns the
    levels round (`lineHigh: false`) or swaps two wires (`order: [1, 0, 2]`).
- Tuning is at the top of `line.js`: `MARGIN_MV`, `ALIKE_MV`, `STEADY_MV`, the hold times, `SMOOTH_SHARE`.

![The Line test on the demo board](docs/line-test-demo.jpg)

## Motor test (the motor plugs, then a spin both ways)

On a V2.0 board a motor plugged in with a straight cable has its six wires back to front (errata E-015): `motor` then
drives the encoder instead of the coil (about 300 mA through it on 7 Nov). With the plug that way the encoder has no
power, so **turning the wheel by hand gives no counts**. The page uses exactly that: a motor unlocks only once its
encoder has counted 150 (a quarter of a wheel turn) since connecting. A back-to-front plug can never pass, so the page
never sends it a motor command. This replaced the blanket `MOTORS_PAUSED` switch on 2026-11-21. Nothing new on the board
or in the protocol: it reads `enc`, `mot_ma`, `nfault`, `bat` and sends `motor N PCT`.

- **Motor test** (next to Sonar test) opens over the 3D view (`web/js/motors.js`), one card a motor (motor 1 = J301,
  motor 2 = J302):
  - the wheel drawn side on, turning with the encoder (585 counts a wheel turn), an arrow and rpm while it turns, and a
    ring that fills yellow as the wheel is turned by hand and goes green when the plug is proved;
  - encoder counts, counts a second and current;
  - **1. Turn the wheel by hand** (no battery needed). After 8 s with no counts it says what to check: plugged into the
    right socket, and on a V2.0 board a reversed cable;
  - **2. Spin check**: forward then back (asks "wheels off the table" first). Each way the power steps up, 20, 40, 60,
    80 then 100 %, 0.6 s a step, until the wheel turns; it is then measured for about a second at that power. It reports
    counts a second, rpm and the power each way, which way forward makes the counts go, and when a wheel didn't start
    at 20 %. If the motor supply drops (nFAULT, or the battery input under 3 V) it stops and asks for the battery
    (errata E-014); it also says when a wheel stayed still even at 100 % (with no current: nothing reached the coil;
    with current: blocked), turned one way only or didn't reverse. Each direction starts from a wheel at rest;
  - **Check again** locks both motors and starts over. Stop outputs, Esc or leaving the page stops a spin at once.
  - **Between pulses: brake or coast** (shown only with `v2_bringup 1.5` or later, beside Check again). The sketch now
    brakes the motor between PWM pulses (slow decay, what the driver's datasheet recommends); "coast (as before)"
    switches it back to the old drive with `decay fast`, so the same board can be measured both ways in one sitting.
    Each result says which drive it was measured with and repeats where the other one started ("With coast drive it
    started forward from 60 %, back from 40 %"). The choice can't change during a spin, the sketch stops both motors
    when it changes, and coast is only ever on while the test is open: opening and closing the test both send
    `decay slow`, and the sketch goes back to brake at every `stream on`. The demo board acknowledges the command but
    its wheels turn the same either way: what the change does has to be measured on a real board.
  - **Demo board:** drag a wheel round to turn it by hand. The demo panel's **Motor plugs: Back to front (E-015)** shows
    the failing case (no counts, the motor stays locked). In the console
    `rcTwin.app.link.motorStart = [[60, 40], [80, 80]]` gives each wheel a least power to start with, forward and back
    (as the real board showed; 0 = starts at any power).
- **Outputs → Motors:** each motor's hold buttons and speed slider unlock on the same check, whether or not the test
  was opened (turning the wheel with the Readings tab open works too). The note above them says which motor is still
  locked and opens the test.
- **Over Wi-Fi** (v2_bringup 1.3 or later) the motors work as over USB, after the same hand check. A board on 1.2 refuses
  motor commands over Wi-Fi itself; the page then keeps the spin check and hold buttons off and says to upload 1.3.
- **Answer time:** beside the readings rate ("50 Hz · 85 ms") and in the Motor test, how long the board takes to answer
  a command, there and back (from each command to its ack). Over Wi-Fi it is the delay between pressing a button and the
  wheel moving.
- Tuning is at the top of `motors.js`: `HAND_COUNTS`, `SPIN_LEVELS`, `START_S`, `START_COUNTS`, `PHASES`, `MIN_RATE`, `MIN_MA`.

## Safety (from the protocol)
- **A motor runs only once its plug has been proved** by the hand check above (`PlugCheck` in `web/js/motors.js`), per
  motor and per connection. A back-to-front plug (errata E-015) leaves the encoder without power, so it never unlocks.
- The first motor or servo action of a session asks: "Wheels off the table; servos without the arm fitted."
- Motors run only while a button is held: the command is repeated every 300 ms and `motor N 0` is sent on release,
  when the window loses focus, or on a fault. The board's own 1 s time-out is the backstop. Nothing moves at start-up
  or after a reconnect.
- nFAULT and motor current are shown prominently. **When nFAULT is 1, or the battery input drops under 3 V after a motor
  command, the page says "Motors and servos need the battery connected"**: on USB power alone the motor supply collapses
  (errata E-014). That was measured with the reversed motor plugs, so it is still being confirmed.
- A board restart (RESET, the switch, a brown-out) is spotted from the start-up text; the stream starts again by itself
  and the safety question is asked again.

## Files
- `web/index.html`, `web/css/twin.css`, `web/js/main.js` (the page), `link.js` (Web Serial), `mock.js` (demo board),
  `board3d.js` (3D), `parts.js` (part names, tags, known boards), `avatars.js` (the plane and the robot), `game.js`
  (Ring Run), `sonar.js` (Sonar test), `line.js` (Line test), `motors.js` (Motor test and the plug check that unlocks
  the motors).
- `web/models/board.glb` (1.1 MB): made from KiCad's 26 MB GLB by `tools/make_board_glb.py` in Blender: the finishes of
  the studio renders, Draco compression, the copper and via layers dropped (they sit under the opaque mask), every part
  still named by its reference.
  `Blender -b --python "$PWD/tools/make_board_glb.py" -- [kicad.glb] [out.glb]`
- `web/models/robot.glb` (0.8 MB, 150,000 triangles): made by `tools/make_robot_glb.py` in Blender from the
  publications' robot model (`RoboCore_V3_Renders/renders/robocore_v3_full.glb`, 7.8 MB). The script stops if the board
  inside the robot is not in the same frame as `board.glb` (it checks 43 parts), gives the board the twin's finishes,
  keeps the parts that move as their own nodes with their origins on their pivots (`wheel_L`, `wheel_R`, `lift_arm`,
  `lift_link`, `lift_head` with `jaw_L` and `jaw_R` under it), marks the LED (`led`) and the ultrasonic sensor
  (`sonar`, the middle of its transducers' faces; it stops if the sensor doesn't face the front), joins the rest, thins it and
  Draco-compresses it. It measures the lift's pivots and the jaws' closing angle from the shapes and stops if they
  don't agree (a level parallelogram, jaw pivots on the gripper servo's shaft). Run it again after the robot model
  changes:
  `Blender -b --python "$PWD/tools/make_robot_glb.py" -- [robot.glb] [out.glb] [triangles]`
- `window.rcTwin` in the browser console gives `{ app, board, game, sonar, line, motors, plugs, demo }` for debugging.
  The game's and the three tests' logic run in `rcTwin.game.update(dt)`, `rcTwin.sonar.update(dt)`,
  `rcTwin.line.update(dt)` and `rcTwin.motors.update(dt)`, so they can be stepped by hand. On the demo board
  `rcTwin.app.link.turn(0, 200)` turns wheel 1 by hand and `rcTwin.app.link.slide(-1)` puts a black line under
  sensor L.

## Status (2026-11-08)
Tried end to end against the demo board: stream at 50 Hz, orientation (the real V2-01 sample line shows antenna end down
16.8°), buttons, LED, beep, servos, motors with the USB-only collapse and with the battery, STOP, restart detection,
disconnect.

First connection to the real V2-01 in Chrome (2026-11-08, PCB chat with Fred): opening the port restarts the board, so
the first `stream on` was lost and the page waited for ever. Fixed (the PCB chat's onText change, plus the 2 s re-ask
and the "isn't answering" message); the demo board now restarts on connect the same way. Checked against the demo:
commands lost during boot, a boot with no text, a silent program, a chatty program, RESET while streaming and RESET
after "isn't answering". **The fixed page still needs a run on the real board.**

**Plane and Ring Run (2026-11-13):** checked against the demo board only. Checked: the model switch; a full run
(countdown, 15 rings in a row on autopilot, boost, set level, three misses, play again); the LED and buzzer commands
sent; the arrow keys through the demo board (right = plane right, up = plane up); Esc. **Not yet played on the real
board**: check that tilting the antenna end up makes the plane climb and that the buzzer notes are loud enough.
Pictures: `docs/ring-run-demo.jpg`, `docs/plane-model-demo.jpg`.

**Robot stand-in (2026-11-13):** checked against the demo board only. Checked: the model loads and shows; the arrow
keys tilt it the right way (antenna end up lifts the gripper end, right edge down lowers the right wheel); the LED
glow; encoder counts turn the wheels (146 counts = a quarter turn); choosing Plane while the robot is still loading;
a model file that fails to load (message, the board stays, a second try works); Ring Run still opens and closes.
**Not yet seen on the real robot:** which way each wheel turns on screen against the real wheels (`WHEELS.forward`).
Picture: `docs/robot-model-demo.jpg`.

**Buttons move the robot, and full screen (2026-11-13):** checked against the demo board, in the app's browser pane and
in Chrome. Checked: BOOT held raises the lift 40° and the head 42.4 mm, USER held closes the jaws 20.7°, both return on
release; the names light in the line over the view; the line changes with the stand-in and goes with the board; the
robot stays inside the picture with the lift raised and the board tilted; the full-screen layout for the robot, the
board and Ring Run at 1600 × 900, and for the robot at 1680 × 919 in Chrome; Esc and the button leave it. **Not checked:** the browser's real full
screen. Chrome refused it for a tab driven by automation ("not granted"), so those runs used the fill-the-window form;
one real click on **Full screen** will show whether it takes the whole screen. Also not yet tried with the real
board's buttons. Picture: `docs/robot-full-screen-demo.jpg`.

**Sonar test (2026-11-21):** checked against the demo board in the browser pane (Chromium): opening and closing; the
three check steps (a reading slipping out of its band drains the bar but doesn't restart the step; the end message
lists what each step read); the LED zones and step flashes; the parking beeps' pace at 60, 20 and 6 cm and silence at
120 cm; Stop outputs muting them; Check again; the no-echo tip after 3 s; dragging along the beam (15, 30 and 100 cm
land where pointed); the wide layout at 1440 × 900 and the one-column layout at 702 px; the robot stand-in's beam from
its HC-SR04 (`robot.glb` rebuilt with the `sonar` node: same 149,985 triangles); no console errors. **Not checked:** a
real sensor on a real board, and Safari.

**Motor test and the plug check (2026-11-21):** checked against the demo board in the browser pane (Chromium): both
motors locked at connect (hold buttons, sliders, spin check); 80 counts by hand fills the ring to 53 % and stays locked,
200 unlocks motor 1 only (log line, note, hold buttons); the spin check on USB power stops with the E-014 message, on
battery it passes (+561 / −562 counts/s, 58 rpm, 186 mA); holding Forward on motor 1 runs it and motor 2 stays locked;
Esc mid-spin sends `motor 1 0` and `stop`; Check again locks both; with the demo plug back to front, turning gives no
counts and the tip comes after 8 s; Wi-Fi (link kind forced) keeps the spin and hold buttons off with its own message;
the wide layout at 1440 × 900 and one column at 702 and 375 px; no console errors. **Not checked:** real motors on a real
board (needs a reversed cable on V2.0, the battery and Fred in Chrome), and Safari.

**Line test (2026-12-09):** checked against the demo board in Chrome: the floor learned by itself over the demo's
paper; dragging the line under L, C and R passes the three steps; the verdict for an on/off module reading high, one
reading low (it gives the `setDarkIsHigh(false)` line) and a smooth one; two wires swapped (the hint names them, opens
the wiring picture and fades once the line has moved on); no module (floating readings: the floor is never learned and
the tip comes after 10 s); a reading that never changes; two sensors on the line; off a dark surface onto paper (the
floor is learned again); all three on the line and the line lost after the check; the LED colours, a note a sensor
with Beeps on, Stop outputs muting them; Esc, Back and Disconnect closing it; the wide layout at 1440 × 900 and one
column at 412 px; no console errors. The same day the lanes were found to smear when a tip or the wiring opened under
them (the canvas kept its old size); fixed here and in the Sonar test, whose trace had the same fault. **Not checked:**
a real module on a real board (which way the Tracker Sensor reads, and that it works from 3.3 V), and Safari.

**The Line test button that never showed (2026-12-09):** on Fred's first try the button wasn't there. The page was
served by `python3 -m http.server`, which sends no caching rule, and his Chrome still held the morning's `main.js`,
which doesn't know the button and so never un-hides it. Fixed with `tools/serve.py` (`Cache-Control: no-store`),
used by `tools/serve.sh`; the start screen now also says that the test buttons appear under the 3D view once
connected. Checked in his Chrome: after Run demo the button shows and opens the test.

**First spin check on the real board, and the stepped power (2026-12-09/10):** Fred on V2-01 (`v2_bringup 1.2`, USB,
battery 3.69 V, reversed cables): both hand checks passed and holding Forward or Back at 100 % ran both motors (motor
1: 2053 counts/s, 211 rpm; forward makes its counts go down). The spin check at its fixed 40 % failed: motor 1 "turned
back only" (about 250 counts/s, 25 rpm, reading 3 mA), motor 2 "no current" (wheel still, 4 to 19 mA read). So 40 %
doesn't reliably start these motors on this board, and the "no current: nothing reached the coil" message was wrong.
Likely cause, not measured: the sketch (and the library) put PWM on one input with the other low, so the motor coasts
between pulses, and at 20 kHz a low setting gives little push and little readable current. Changed in the page only:
the spin check steps the power up until the wheel turns, reports the power that started it, and uses the current
reading only at 100 %. Checked on the demo board with `motorStart` set as above: 60 % forward / 40 % back, 80 % both
ways, any power, one way never, neither way (no current), Esc mid-check.

**Run on the real V2-01 (2026-12-10, on Fred's word, from his Chrome tab; battery 3.6 V, no fault; the new code was
loaded into his open session, so his hand checks stood):** both motors pass.
- Motor 1 (J301): forward didn't start at 40 %, at 60 % it ran −1312 counts/s (135 rpm); back started at 40 %,
  +572 counts/s (59 rpm). Forward makes its counts go down.
- Motor 2 (J302): neither way started at 40 %; at 60 % forward +1288 counts/s (132 rpm), back −1253 (129 rpm).
  Forward makes its counts go up.
- For scale: 100 % gave 2053 counts/s (211 rpm). So between 40 and 60 % the speed jumps from nothing to about 60 % of
  full speed: a dead band at low power.
- The current reading stayed low and jumpy while turning (means 14 to 50 mA, peaks 75 to 140 mA).
The hold buttons still start at 40 %, which does nothing on this board until the slider is raised. For the PCB chat:
this dead band, and whether driving with the other input high (slow decay) removes it.
The same session, sensors at rest: `line_mv` about 2110 / 2125 / 2045 mV, steady (the Line test learned its floor and
waits for a line under L; one L sample fell to 26 mV); `us_cm` 3 to 60 cm with a few misses. Their checks need hands.
Also seen, for the record: the IMU's temperature read 58.6 °C after 25 minutes on USB with the battery in (the
idle sample in the protocol note is 37 to 39 °C), and 54.7 °C a minute and a half later, when `bat` had gone from
3.64 to 4.05 V (the USB-only reading: battery out). The session then ended with the USB link closing.

**Brake between pulses, firmware 1.5 (2026-12-10, on Fred's word; BUILT, NOT LOADED ONTO A BOARD, so nothing below is
measured yet):** the dead band above is what the DRV8411A datasheet predicts for the old drive. Its table 8-3 gives two
ways to PWM a motor: PWM on one input with the other low ("fast decay", the motor coasts between pulses: what the
sketch and the RoboCore library do), or the driven side's input held high with the PWM on the other ("slow decay", the
driver brakes between pulses), and it says switching between drive and slow decay "typically works best". It also says
the current output cannot sense the current while coasting, which fits the low, jumpy `mot_ma`. Changed in
`firmware/v2_bringup/v2_bringup.ino`:
- `motorDrive()` drives with slow decay by default: forward = IN1 high, IN2 PWM at 1 − duty; reverse = IN1 PWM at
  1 − duty, IN2 high. `motor N PCT` keeps its meaning and its sign, and `motor N 0`, the 1 s time-out and `stop` still
  coast (both inputs low), as before.
- `decay slow|fast` (new app command, answered with an `ack`) switches to the old drive and back, stopping both motors
  first; every `stream on` starts in slow again. No change to `hello` or to the `state` line.
- `motorAmps()` takes the mean of 8 samples with uneven gaps (about 0.5 ms a reading) instead of one sample.
- `FW_VERSION` is `v2_bringup 1.5` (1.4 is the wheel-leg app's copy of this sketch, which also serves the phone app;
  that copy does not have this change). It compiles with core 3.3.11: 966,894 bytes (28 %); the build is in
  `firmware/v2_bringup/build/v1.5`.
In the page: the spin check starts at 20 %, the Motor test has the brake/coast choice described above, and 1.3, 1.4
and 1.5 are all accepted without the "expected" warning. Checked on the demo board (battery power): `decay slow` on
opening the test, coast with `motorStart = [[60, 40], [60, 60]]` reports 60 % forward / 40 % back; brake, with
`motorStart` put back to 0 by hand (the demo doesn't know what brake does), reports 20 % both ways with the coast
numbers beside it; the choice is locked during a spin, and leaving the test on coast sends
`decay slow`. Still to do on the real board, in this order: load 1.5, run the spin check on brake, then on coast.
It has worked if both motors start at 40 % or lower both ways on brake and `mot_ma` holds steady while they turn. Not
done: the same change in the wheel-leg app's sketch (1.4) and in the RoboCore library (`RoboCoreMotors.cpp`, the IDE
chat's), which should wait for that measurement; the protocol note (`RoboCore_V2_twin_protocol.md`, the PCB chat's)
doesn't list `decay` yet.

Next: a guided test mode for the bench checks (groups A–F of the board test tracker), and the page inside the RoboCore
IDE Mac app (its WebView has no Web Serial, so the app would pass the serial lines through, much as it does for upload).

**Motors over Wi-Fi, firmware 1.3 (2026-11-22,** from the PCB chat: E-015 confirmed fixed with reversed cables, Fred
wants motor commands over Wi-Fi): the sketch no longer refuses `motor` in a wireless session (its 1 s time-out and the
end-of-session stop stay); `FW_VERSION` is `v2_bringup 1.3` and compiles (966,466 bytes, 28 %). The page allows motors
over Wi-Fi from 1.3 (`WIFI_MOTORS_FROM` in parts.js) and keeps them off with a message on 1.2; it shows the answer time.
Checked against the demo board with the link made to look like Wi-Fi: 1.2 locked with its message, 1.3 unlocked after
the hand check, the spin check sending `motor 1 40 / 0 / -40` and Stop `motor 1 0`, the answer time in the Motor test.
**Not yet run on a real board over Wi-Fi** (needs 1.3 uploaded).

