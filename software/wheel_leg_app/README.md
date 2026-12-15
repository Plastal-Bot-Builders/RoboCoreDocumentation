# RoboCore Wheel-Leg: test and drive app

A web app for the RoboCore wheel-leg robot (working name), made for a phone held on its side and for a computer.
It does two jobs:

1. **Test** the real robot part by part over its own Wi-Fi: battery, tilt sensor, each wheel with its encoder, the two
   hip servos, and the seven bench checks from the leg report. This works **today**, with the test program
   (`v2_bringup`) that is already on the V2 board.
2. **Drive** a balancing robot with a stick, against a **simulated robot** inside the page, or the real robot once
   its board runs `v2_bringup 1.6` (lines in [docs/DRIVE_PROTOCOL_proposal.md](docs/DRIVE_PROTOCOL_proposal.md)).
   1.6 runs the MuJoCo simulation's reference balance controller on the board itself, and adds **Wheels in the air**
   (the stick turns the wheels and the height slider moves both legs, with no balancing) for the first checks.

The robot on the screens is the real design in 3D: the R5 model read from Fusion, moving at its real joints.

Bluetooth comes later (see Limits).

![Robot, Test and Drive screens](docs/screens/overview.png)

## Try it now (no robot)

```bash
python3 tools/serve.py
```

Open http://localhost:8703, press **Use the simulated robot**, then look at Test and Drive. On a computer the arrow
keys drive too.

### On a phone, on the same Wi-Fi as this computer

```bash
python3 tools/serve.py --lan
```

It prints an address such as `http://192.168.1.125:8703`, and a code to scan. Open that on the phone. It works while
the command runs and the phone is on the same Wi-Fi. The address is this computer's and can change when the router
restarts; the command prints the current one each time.

### On a phone, anywhere (simulated robot only)

**https://plastal-bot-builders.github.io/RoboCoreDocumentation/wheel-leg/**

The same app, published with GitHub Pages. A page from the internet cannot talk to the real robot: phone browsers
do not let an https page reach the robot's hotspot. So this copy runs the simulated robot, and the real robot is
reached from the page it serves itself (next section). In the browser's menu, **Add to Home Screen** gives an app
icon that opens full screen (on Android it also opens sideways).

To publish a new version:

```bash
python3 tools/publish_pages.py --push
```

Without `--push` it only lists what would change. Only `web/` goes up, to the `gh-pages` branch. GitHub Pages
publishes that branch and nothing else of the private repository, and the page asks search engines not to list it.

### Sideways, whichever way the phone is held

The app is made for a phone on its side: the name, the four screens and Stop sit on a rail on the left; Drive is a
cockpit with the settings under the left thumb, the robot in the middle with its readings under it, and the stick
under the right thumb; on Test the robot stays in view on the left, with its tilt numbers beside it, while the tests
scroll on the right.

The phone does **not** need its auto-rotate switched on. Held upright, or with rotation locked, the app draws itself a
quarter turn round, so it reads right with the phone on its side and its top to the left. While you type (the Wi-Fi
password, the robot's address) the page stands upright, because the keyboard comes up the way the phone is held, and
turns back when you are done.

Someone who wants the old behaviour (upright while the phone is upright) can choose it on the Robot screen, under
**Screen**: *Always sideways* (the usual) or *Follow the phone*. The app remembers the choice.

Inside a phone browser the address and tab bars leave only about 260 to 300 px of height. Below 350 px everything
gets tighter so that Drive still fits one screen and Stop is always in view (checked down to 240 px). Added to the
home screen, the app opens without those bars and has the full height.

### On a computer

Open the same address in a browser on a PC or a Mac. From a window 900 px wide the app lays itself out for a
computer: a wider rail with the names of the screens, a big 3D view, the stick on the right. The arrow keys or
W A S D drive; the mouse works on the stick, the sliders and the 3D view. A narrower window shows the upright column,
and a computer's window is never turned. A tablet is treated like a computer.

How the layout is chosen is in `web/js/layout.js` (one function, with tests): the app puts `wide`, `turned`, `short`,
`tiny` or `desk` on the page, and the style sheet follows those names, not the phone's own idea of which way is up.

![Drive on a computer](docs/screens/desktop-drive.jpeg)

![Drive on a phone held upright with rotation locked: the app has turned itself](docs/screens/upright-phone-drive.jpeg)

![Drive, held sideways](docs/screens/landscape-drive.jpeg)

![Test, held sideways inside a phone browser](docs/screens/landscape-test-in-browser.jpeg)

## With the real robot

The robot serves the app itself, because a phone on the robot's hotspot has no internet.

1. Upload `firmware/v2_bringup` to the board. This is `v2_bringup 1.6`: the Board Twin's 1.5 test program, the app
   page and the 3D model, and the balance and drive code (`wheel_leg.h`). Every 1.5 command still works, so the Board
   Twin works with it too. **Built 2026-12-14, not uploaded yet.** Build:
   `arduino-cli compile -b esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=enabled --output-dir firmware/v2_bringup/build/v1.6 firmware/v2_bringup`
2. Switch the robot on and keep it still. In the phone's Wi-Fi settings join `RoboCore-XXXX`. If the phone says the
   network has no internet, choose to stay connected.
3. Open **http://192.168.4.1** in the phone's browser. Type the hotspot password and press Connect.
   (Name and password: plug the board into a computer and type `wifi` in the serial monitor.)
4. Put the robot on a stand with the wheels off the table before you press anything on the Test screen.

Only one phone or computer can be on the hotspot at a time, and only one app can hold the board (close the Board Twin
first).

### First drive of the real robot (1.6)

1. **Test screen first**, wheels in the air: each wheel button turns its wheel forward, the counts go up, and one hand
   turn of a wheel gives the counts per turn (set it under Wiring; 585 is the red XRP motor's figure, not yet measured
   on the blue DG01D-E). Each hip at 0° puts its links level (set the centres). **Set level here** with the body flat.
   The board takes these settings from the app whenever they change.
2. **Drive screen, Wheels in the air**: stick up turns both wheels forward, stick right turns the left wheel forward
   and the right one back, the height slider moves both legs.
3. **Hold-and-tilt**, still in the air: Start balancing, hold the body upright, tip it a little. Both wheels should
   spin the way it leans. It stops itself after half a second of fast wheels, which is right in the air.
4. Only then on the floor, a hand ready: hold it upright, Start balancing, let go gently once it holds.

The gains are the simulation's, for the simulation's motor (0.14 N·m stall, 18 rad/s). The real motors are not yet
measured, so expect tuning (`tune` over USB serial, or a later app screen).

## The screens

| Screen | What it does |
|---|---|
| **Robot** | Connect over Wi-Fi or start the simulated robot. Board, program, battery. Beep and light to check the link. |
| **Test** | Health (battery, motor driver, readings a second, temperature). Tilt, with the robot in 3D moving as the sensor and the legs do. Wheels: hold to run, counts, turns a minute, current, counts for one turn, wiring. Hips: angle sliders, presets, limp, servo set-up. Bench checks T0 to T6 with pass or fail and notes. |
| **Drive** | Start balancing or park. The robot in 3D on a floor that moves as it drives (drag to look round it, double tap to go back), with a map of the path in the corner. Stick, top speed, body height. Charts of tilt, speed and motor effort. Pushes to try to tip it (simulator only). |
| **Log** | Record every reading to a CSV file. Messages from the app and the robot. |

The red **Stop** button is on every screen while a robot is connected. It sends `stop`: motors and servos off.

### Safety habits built in

- Nothing moves on a real robot until you have agreed, once for each connection, that the wheels are off the table.
- Wheels run only while a button is held. The app repeats the command every 0.3 s; the board stops a motor 1 s after
  the last one, and turns everything off when it hears nothing for 1.5 s.
- Hips move to a new angle at about 60° a second, not in a jump (the first move from limp is a jump: the app cannot
  know where the leg was).
- Leaving a screen or hiding the page lets go of the wheels and the stick.

### Settings the Test screen is there to find

Which motor is the left wheel, which way each motor and encoder is wired, which servo is which hip, its direction and
its centre. They are saved on the phone. The defaults: left wheel = motor 1, right wheel = motor 2 reversed; left hip
= servo 1, right hip = servo 2 reversed; 585 counts for one wheel turn (to be measured); 11.1 µs for one degree.

## Limits (true today)

- **Driving the real robot is untried.** Firmware 1.6 has passed 12 checks on the computer against a simple model of
  the robot (balance, drive, turn, height change, a 1.5 N push, park, fall, wheels in the air, a wrong encoder
  setting), but it has not been loaded or tried on the robot.
- **The simulator is a simple model**, not the MuJoCo one. It is for learning the controls, not for tuning.
- **Opened from the robot the page is plain `http`.** So no install to the home screen as an offline app, the screen
  cannot be kept awake by the page (set the phone's auto-lock to Never for the long checks), and no Bluetooth.
- **Bluetooth later** means an `https` page and Web Bluetooth, which works in Chrome on Android but **not on iPhone**
  (Safari has no Web Bluetooth). An iPhone would need a native app for Bluetooth.
- **The 3D robot is a copy of the design as it was on 2026-12-09** (Fusion "RoboCore Wheel-Leg Bot v2.1", timeline
  1305, the R5 open frame). It does not follow later CAD changes by itself: export again (see The 3D robot).
  Left out to keep the file small: heat-set inserts, the silkscreen, board parts smaller than 2.2 mm, the insides of
  the servos, the wiring and the knee bearings. Where a phone has no WebGL, the old side sketch shows instead.
- **The turned page (phone upright) is checked only in a desktop browser pretending to be a phone.** The stick, the
  3D view, the sliders, the Stop dialog and typing all answer correctly there, but how a real iPhone or Android
  phone scrolls a turned page with a finger has not been tried yet.
- Checked so far: 54 automated tests, the screens in a browser at phone and computer sizes against the simulator, and
  the Wi-Fi path against a pretend board on this computer.

## Working on it

```bash
node --test tests/*.test.mjs
```

```bash
python3 tools/build.py
```

```bash
node tools/fake_board.mjs
```

- `tools/serve.py`: the app from `web/` with caching off. `/one` shows the packed single file.
- `tools/build.py`: packs `web/` into `dist/wheel-leg.html` and into `firmware/v2_bringup/app_page.h`, and the 3D
  model into `app_model.h`. Run it after any change in `web/`, then upload the firmware again.
- `tools/fake_board.mjs`: a pretend board with the test program's Wi-Fi link, for the connection path. In the app:
  Robot, Robot address, `127.0.0.1:8181`. Its password is in the file.

No dependencies in the app: plain JavaScript modules. The tools use Python 3 and Node; `make_model.py` also needs
numpy and scipy.

### The 3D robot

`web/model.bin` holds the robot's shape: about 121,000 triangles in nine moving pieces (body, two cranks, two
rockers, two leg plates with their motors, two wheels), with the colours of the Fusion model. It is 1.9 MB, 0.4 MB as
the board sends it. The page shows at once with the sketch and swaps the model in when it has arrived.
`web/js/model3d.js` draws it with WebGL and moves the pieces: the links swing about the hip pivots, the leg plates
slide with them, the wheels turn with the encoders, and the whole robot leans about its axles. The joint positions
come from the Fusion joints, not from numbers typed by hand.

When the CAD changes:

1. In Fusion, with "RoboCore Wheel-Leg Bot v2.1" open and every joint at 0, run `tools/fusion/export_probe.py` and
   then `tools/fusion/export_meshes.py`. They only read: they do not switch, change or save the document. They
   write `model_src/`.
2. `python3 tools/make_model.py` packs `model_src/` into `web/model.bin`.
3. `node --test tests/*.test.mjs`, then `python3 tools/build.py`.

The tests check the model against the design (wheel size, track, link length, tyres on the floor at every height)
and the simulator against the model. One thing they showed: **the tail skid only catches the robot with the legs
down** (it rests at 28° nose up). Standing tall, a robot that stops balancing tips back to about 69° before the skid
reaches the floor. The simulator now rests at these angles; before, it used one angle for each way of falling (24° back, 72° forward)
whatever the leg height.

| File | What is in it |
|---|---|
| `web/js/physics.js` | The simulated robot's body: model numbers, balance controller, dynamics |
| `web/js/simrobot.js` | The simulated robot: speaks the board's text lines, plus the proposed drive commands |
| `web/js/link.js` | The two links: Wi-Fi WebSocket to the board, and the simulator |
| `web/js/robot.js` | One session: stream start, readings in the robot's terms, safe outputs, path, recording |
| `web/js/ui_*.js`, `main.js` | The four screens and the frame around them |
| `web/js/model3d.js`, `web/model.bin` | The 3D view and the robot's shape |
| `web/js/drawing.js`, `charts.js` | The robot sketch (stand-in for the 3D view), the path map, the moving charts |
| `tools/fusion/`, `tools/make_model.py`, `model_src/` | From Fusion to `web/model.bin` |
| `tools/serve.py`, `tools/publish_pages.py` | Serve it on this computer (`--lan`: also to a phone on the same Wi-Fi); publish `web/` with GitHub Pages |
| `web/manifest.webmanifest`, `web/brand/icon*.png` | What a phone needs to add the app to its home screen (web copy only) |
| `firmware/v2_bringup/` | The board's program 1.6 = the Board Twin's 1.5 + `app_server.h` + `app_page.h` + `app_model.h` + `wheel_leg.h` (balance and drive) (1.47 MB, 44% of the space) |

The copy on GitHub leaves out `dist/` and `model_src/`. `python3 tools/build.py` makes `dist/` again; the two
Fusion scripts make `model_src/` again (about 11 MB).

## Next

1. Upload 1.6 and do the first drive steps above; fix what the first contact shows.
2. Measure the motors (counts per turn, speed, torque) and tune; the ML & AI chat's trained controller can later
   replace the LQR in `wheel_leg.h`.
3. Bluetooth.
