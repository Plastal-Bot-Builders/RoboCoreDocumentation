# RoboCore Wheel-Leg for Android and iOS

Use **Bluetooth LE** with firmware 1.17 or **Wi-Fi** with the existing hotspot firmware. Both work offline. The board runs the balance loop. The original [web controller](../README.md) still works over Wi-Fi.

The Android arm64 test build is `releases/RoboCore-1.1.4-arm64.apk` when present. Copy it to the phone and open it to install. For iOS, build and sign the app on a Mac. The Android and ESP32-S3 builds compiled here. Live Bluetooth, physical motion and iOS still need device testing.

![Landscape drive screen in the Flutter simulator](docs/drive.png)

## Try it offline

Open **Robot → Try the simulator → Start balancing**. Push the stick up to drive forward and sideways to turn. Let go to request zero speed and turn. **Park** lowers the simulated robot. **STOP** cuts the outputs. The simulated drive includes adjustable height and push, pull and fall tests.

The app follows the phone orientation. Choose **Lock landscape** on Robot for a sideways layout. On short portrait screens, use the rotation icon in the robot preview. A tablet or the operating system may override this request.

## Connect to a physical robot

Switch on the board and keep it still. Close the web controller and any USB streaming session. Only one wireless controller can own the robot at a time.

**Get the password over USB.** Open a serial monitor at 115200 baud and send `wifi` with a newline. Use the displayed RoboCore name and password for either connection. This firmware generates an eight-digit password on first use or when replacing an older 16-character key. Keep any leading zeros. If your phone remembers an old hotspot password, forget the network and rejoin it.

<img src="docs/connect.png" alt="RoboCore app with Bluetooth selected and Scan for robots available" width="280">

### Bluetooth LE

1. Update the board to [v2_bringup 1.17](#update-the-esp32-s3-for-bluetooth) if it still runs 1.16. Look for `Bluetooth LE ready.` at startup over USB.
2. Turn on Bluetooth. In **Robot → Bluetooth**, tap **Scan for robots**. Allow Nearby Devices or Bluetooth access. Older Android versions may ask for location access to scan. You can keep your current Wi-Fi connection.
3. Select your **RoboCore-XXXX**, enter the board password and tap **Connect**. Wait for **BLE** and a battery reading. Before enabling outputs, verify that the readings update and that you can disconnect and reconnect.
4. If no board appears in ten seconds, check the startup message, app permissions and distance to the board. Disconnect any other controller. Use Wi-Fi if the phone cannot negotiate a Bluetooth packet size of at least 100 bytes.

### Wi-Fi

Join **RoboCore-XXXX** in the phone’s Wi-Fi settings. Stay connected if prompted and allow local network access on iOS. In **Robot → Wi-Fi**, enter the board password and tap **Connect**. The default address is `ws://192.168.4.1:81/twin`. **Robot address** accepts a private IPv4 address or loopback and an optional port.

Use these controls in a trusted environment. BLE authenticates the app with a fresh challenge and HMAC-SHA256. The password stays off the BLE link. The app does not require encrypted pairing, and the Wi-Fi WebSocket is unencrypted. The app holds the password in memory for reconnection and clears it on disconnect.

### Update the ESP32-S3 for Bluetooth

Use the [wheel-leg sketch](../firmware/v2_bringup/) and Arduino-ESP32 3.3.7 for the V2 ESP32-S3 N8R2 board. Keep the robot supported with wheels clear. From `software/wheel_leg_app/mobile`, find the board's serial port, close the serial monitor, and substitute that port for `/dev/ttyACM0` in the upload command.

```sh
arduino-cli board list
arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=8M,PartitionScheme=default_8MB,PSRAM=enabled --upload -p /dev/ttyACM0 ../firmware/v2_bringup
```

The local build `releases/RoboCore-v2_bringup-1.17-app.bin` contains only the application. The compiled layout places it at `0x10000` with a separate bootloader and partition table. Do not write it at address zero. Use the sketch upload above for a complete installation.

### Test and drive

1. For **Test**, secure the robot on a stand with both wheels clear. Enable bench tests. Press and hold a wheel direction to run it, then release. Use **Off** to release a servo. Selecting another tab ends manual tests and cycling. Use the seven bench checks only with the corresponding physical setup. Notes, results and calibration stay on this phone. Simulator check results are separate.
2. For **Drive** on a board with its own settings, wait for the blue light. Hold the robot upright on a clear floor, tap **Start balancing**, confirm the prompt, then press **Start balancing** again. Support the robot until green. Start at 0.10 m/s. Hold the robot before tapping **Stop balancing** or the red **STOP**.

**Disconnecting can leave the robot balancing.** If the phone loses contact, hold the robot and use the board’s USER button to switch it off. Returning to the app or reconnecting requires enabling the joystick again. A command sent by the phone cannot guarantee that the hardware received it.

**Log** shows the last ten seconds of readings, estimated path and session messages. Start recording before a run, then stop recording and choose **Share CSV**. A recording holds up to 30,000 samples. It stays in memory after disconnect until you start another recording or close the app.

<img src="docs/test.png" alt="Bench test controls with wheel speed and current" width="280"> <img src="docs/log.png" alt="Recording tools and charts for tilt, speed and motor duty" width="280">

## Build and test

From `software/wheel_leg_app/mobile`, use Flutter with Dart 3.14, Node.js 24 for the test board, and JDK 17 plus Android SDK 36 for Android. The iOS target requires macOS, Xcode and device signing.

```sh
flutter pub get
flutter analyze
flutter test --concurrency=1
flutter run
flutter build apk --release --target-platform android-arm64
```

The Android output is `build/app/outputs/flutter-apk/app-release.apk`. This project uses Flutter’s development signing key for local testing. Configure a private release key before distributing a production build.

The tests start [the repository’s fake board](../tools/fake_board.mjs) on loopback for both test-only and drive-capable firmware, exercise a silent connection and reconnection, and check six phone and tablet layouts in both orientations. A separate small-phone test uses 150% text scaling and exercises form validation. Run `flutter test test/screens_test.dart --dart-define=CAPTURE=true` to write previews to `/tmp/robocore-*.png` using the Flutter SDK’s Material icons. A simulated BLE radio tests discovery, permission denial, authentication, packet loss, STOP ordering and reconnection. The widget screenshots here show the bundled static CAD preview. Test the live WebGL surface, local network permission, CSV share sheet and physical motion on a phone before field use.

## Implementation

![Custom icons for the RoboCore controller](docs/icons.png)

The app loads the ten single-color symbols from `fonts/RoboSymbols.ttf`. To edit their outlines, change `tool/build_icons.py` and run `python3 tool/build_icons.py` with FontTools installed. The generator also produces `lib/symbols.dart`. It uses the original gear from the web wordmark and separates the center ring for small sizes.

- `lib/bluetooth.dart` handles BLE discovery, authentication, serialized command writes and reassembly of notifications. The board side is [twin_ble.h](../firmware/v2_bringup/twin_ble.h). BLE sends up to 10 state updates per second and Wi-Fi up to 50.
- `lib/controller.dart` manages both links, heartbeat, reconnects, command timing, motion gating and logging. `lib/board.dart` interprets board wiring and telemetry. The app sends wiring only when explicitly requested by the firmware capability flags. Boards reporting `own` retain their wiring, level and speed limits.
- `lib/simulator.dart` runs the offline balance model in Dart. It uses the web model’s control gains with deterministic sensors and simplified start, rest and push behaviour.
- The app bundles the [RoboCore packaging artwork and typefaces](../../../mechanical/robot_v2/cardboard/art/). Barlow and Barlow Condensed are distributed under the [SIL Open Font License](assets/Barlow-OFL.txt).
- Flutter provides all four screens, joystick, charts and touch controls. The only WebView renders a local copy of the existing WebGL model. It receives pose values only. The viewer has no command interface or network dependency.
- After changing the source CAD, renderer, checks or controller gains, run `node tool/prepare.mjs` and `dart format lib/reference.dart`. The generated viewer and reference data are included. The static preview in `assets/robot.png` is a separate render.
