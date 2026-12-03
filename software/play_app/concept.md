# RoboCore Play: phone app concept

A playful companion app for the RoboCore robot (the V3 robot, Stage 18 V-wheel version, with the RoboCore V2 controller), over Bluetooth LE or Wi-Fi. Started 2026-11-02 from Fred's request to
reference the ELEGOO app. Clickable prototype (10 phone screens): https://claude.ai/artifact/TWJvQvYBrxEMPDdEgzkQNA
Figma: page "08 — RoboCore Play" in the RoboCore IDE design file (P7i2WBM8G96B2fTPHpp8yi), 39 frames with prototype
links, built by `figma-plugin/` (see its README).

## What ELEGOO does (reference)

ELEGOO's car kits use the **ElegooKit** app (formerly ELEGOO BLE Tool), iOS and Android:

| ElegooKit | Notes |
|---|---|
| Remote control | joystick, 8-direction rocker, speed setting |
| Modes | line tracking, obstacle avoidance, auto-follow, standby (also on the IR remote's MODE key) |
| FPV | live camera from the V4.0 car's ESP32 camera module, servo gimbal |
| Programming | block coding inside the app |
| Build | assembly steps in the app |
| DIY | design your own control layout, send and receive data |
| Connection | Wi-Fi: the car makes an open "ELEGOO-xxxx" network; Bluetooth: HC-08 BLE module |

Problems users report: 3.5 stars from 95 ratings, crashes, Wi-Fi setup confusion (you have to join the robot's network in
phone settings), an update that broke saved programs, no help for firmware updates, and a fiddly IR remote.

Other playful references: Makeblock's app for mBot (Drive, Draw and Run, Musician, Voice Control).

## RoboCore Play: screens and the hardware behind them

| Screen | What you do | Robot hardware |
|---|---|---|
| Find your robot | Bluetooth list with LED colours; shake your robot to find it; Wi-Fi fallback | ESP32-S3 BLE, IMU (shake), WS2812B LED |
| Home | robot card with a mood (happy, curious, ticklish, dizzy), game tiles, Stop everything | IMU, sonar, battery monitor |
| Drive | joystick, Slow/Fast/Turbo, horn, lights, spin 360°, tilt-to-drive, bumper sonar bar, wheel % readout | DG01D-E motors + encoders, IMU yaw, HC-SR04, buzzer, LED |
| Dig | lift and gripper sliders, save poses, play them back, shown as servo blocks | MG90S servo 1 (parallel lift, -44 to +40 degrees), servo 2 (gripper) |
| Draw & Drive | draw a path on a 1 m grid; it becomes move/turn blocks; the robot drives it | encoders (`robot.move` cm), IMU (`robot.turn` degrees) |
| Radar | the robot spins once and plots a sonar map; "drive out" through the widest gap | IMU yaw + HC-SR04 |
| Brains | Line follower, Obstacle dodger, Follow my hand, Sumo, with kid-named tuning sliders | line sensor L/C/R, sonar |
| Party | 8 LED colours, buzzer piano, melodies, dance | WS2812B, CMT-8504 buzzer, motors |
| Missions | levels, stars, badges, class leaderboard; missions span every mode and end in the IDE | all |
| My Pad | build your own buttons, slider and display; the IDE decides what they do | all |

## Connection

- **Bluetooth LE first.** The ESP32-S3 has BLE 5 and no classic Bluetooth. Pairing happens inside the app (no phone
  settings), the phone stays online, and each robot advertises its own name (Copper, Kafue, Zambezi…) and LED colour,
  so a class of 20 can tell robots apart. Shaking a robot moves it to the top of the list.
- **Wi-Fi as the no-install option.** Holding USER for 3 s switches the robot to a soft access point
  "RoboCore-<name>" (password on the sticker) that serves a simple web remote at 192.168.4.1. That covers locked school
  tablets, iPhones (Safari has no Web Bluetooth) and event visitors. The phone has no internet while it is on that
  network, so Bluetooth stays the default.
- One radio at a time in the first version.

## Firmware and IDE side (to design)

- A **Play** service in the RoboCore library: one BLE GATT service (a UART-style RX/TX pair) and the same messages
  over a WebSocket in Wi-Fi mode. Commands: drive left/right %, move cm, turn degrees, servo angle, LED colour,
  beep/melody, start/stop a brain. Telemetry at about 10 Hz: distance, line L/C/R, yaw, tilt, battery.
- The factory sketch runs Play. Uploading your own program replaces it, as with ELEGOO, so the IDE needs a
  one-click "Restore Play firmware". Better still, a program can keep Play running with `play.begin("Copper")`.
- New **App** blocks for the IDE: `when app button [A] pressed`, `app slider [Arm] value`,
  `show (value) on app as [label]`. My Pad and Missions lead into them.
- Updates over the air from the app, which fixes ELEGOO's firmware-update gap.
- App stack: Flutter, like the IDE, for iOS and Android from one codebase (flutter_blue_plus for BLE).

## Open questions for Fred

- Name: "RoboCore Play" is a working title.
- Robot names: Zambian places and rivers (Copper, Kafue, Zambezi, Luangwa) as defaults, renameable?
- First version scope: suggested Find + Home + Drive + Dig + Brains + Party; Draw & Drive, Radar, Missions and My Pad next.
- A printable "Copperbelt track" line-follow mat, drawn from the event branding contours, for mission 5.
