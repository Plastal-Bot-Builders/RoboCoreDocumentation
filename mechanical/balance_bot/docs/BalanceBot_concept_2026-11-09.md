# RoboCore balance bot — concept brief (2026-11-09)

A small, 3D-printed, two-wheel self-balancing robot whose only job is to **test the RoboCore V2 controller under a hard
real-time load**. It is the successor of Fred's original balancing robot, Gypul (ESP32 + MPU-6050 + 2-layer board), now
rebuilt on the production V2 board.

> **Superseded on 2026-11-09 by the Fusion build** (`BalanceBot_build_2026-11-09.md`): red DG01D-E motors, 3 × 18650 holder lying flat between the motors under the board, Ø80 wheels. This brief is kept for the reasoning, test plan and firmware outline, which still apply.

Status (at the time): **concept and massing model done; the Fusion build had not started** because Fusion's MCP endpoint is wedged
(127.0.0.1:27182 accepts connections and drops them, the desktop connector times out, Fusion itself idle at 8 % CPU —
the same failure as 2026-11-04, which only a Fusion restart fixed).

![iso](../renders/massing_iso.png)

## 1. What the robot must test

| Board function | How the balancer exercises it |
|---|---|
| IMU U202 (LSM6DSOX, alt. LSM6DSO32) | 400 Hz pitch estimate; noise, gyro drift, vibration from the motors |
| ESP32-S3 | fixed-rate control task on one core while the other core runs Wi-Fi/BLE or USB telemetry; loop jitter |
| Two motor drivers (ITRIP 1.0 A) | continuous bidirectional PWM, fast reversals, current trip on hard pushes |
| Encoder inputs J301/J302 | wheel speed and position for the outer loop |
| Power path (1S Li-ion → TPS61089 boost → VMOT ~5.1 V; MCP73871 charger) | motor bursts against a sagging cell; runtime; charging over USB-C |
| Buttons, RGB, buzzer | start/stop, state, fault and low-battery signals |

## 2. Recommended layout (massing model, `cad/massing.py`)

Overall **118 W × 64 D (92 with the parking legs) × 170 H mm**, about **310 g**.

- **Motors standing upright** (two SparkFun XRP motors, ROB-24053): output shafts on the axle, bodies pointing up. The robot
  stays thin front-to-back, symmetric about the axle, and the motor mass sits at mid-height.
- **Frame**: two 4 mm side plates on the gearbox inner faces (|x| 17..21), joined by a bottom brace. Each motor fixes with
  2 × M3 × 25 from the wheel side through its gearbox holes (20 mm above the axle, 17.8 apart) into heat-set inserts in the
  plate — the same joint as the V3 motor mounts. A window in each plate clears the encoder connector and its plug.
- **Parking legs** front and back: the robot rests on one at **10°** when switched off, protecting the board and battery.
- **Deck** 82 × 64 × 3 mm on top of the frame; the **V2 board** on 5 mm standoffs, **X axis forward** (antenna forward, USB-C
  and XT30 at the back), **Y parallel to the axle**, so pitch is rotation about the board's Y axis.
- **Battery on top**: 2 × 18650 (1S2P) lying across the robot in a printed cradle on four posts outside the board footprint.
  The cradle frame doubles as bumper and carry handle. The XT30 plug stays outside the cradle footprint.
- **Cables**: the encoder plugs sit in the centre gap under the deck; a slot in the deck leads both cables to J301/J302.

| Front | Side |
|---|---|
| ![front](../renders/massing_front.png) | ![side](../renders/massing_side.png) |

Why this layout: a high centre of mass makes the robot fall more slowly, which suits the XRP gearmotors' modest speed and
gear backlash. Putting the battery low instead would drop the centre of mass to ~30 mm above the axle and shorten the fall
time constant from ~92 ms to ~70 ms.

## 3. Feasibility (estimates, to confirm on the prototype)

| Quantity | Value | Basis |
|---|---|---|
| Mass | 312 g | budget in `renders/massing_budget.txt` (cells 92 g, motors 62 g, printed parts ~110 g) |
| Centre of mass | 58.8 mm above the axle (99 mm above ground) | same budget |
| Motor | 1:48, 4.5–9 V, ~140 rpm no-load at 4.5 V (SparkFun's measurement; the datasheet says 90), 0.15 A no-load | SparkFun / DigiKey listing |
| Stall torque | ~0.8 kgf·cm assumed | typical 1:48 TT gearmotor; **not published for ROB-24053 — measure** |
| Torque to hold a 15° lean | 0.024 N·m = 0.24 kgf·cm per motor (~30 % of the assumed stall) | m·g·L·sin 15° / 2 |
| Top speed (loaded, VMOT 5.1 V, ~120 rpm) | ~0.5 m/s with Ø80 wheels; ~0.35 m/s with the V2 Ø56 wheels | v = n·π·D |
| Fall time constant | ~92 ms (ω ≈ 10.9 rad/s, inertia about the axle ≈ 1.5 × 10⁻³ kg·m²) | inverted pendulum |
| Control rate | 400 Hz IMU, 200–400 Hz balance loop → ≥ 18 samples per time constant | LSM6DSOX ODR 416 Hz |
| Encoder resolution | ~576–585 counts per wheel turn (12 CPR × 48; the XRP library uses 585) → ~0.43 mm per count at Ø80 | to confirm |
| Runtime | ~5 h on 2 × 2600 mAh (≈ 3 W average incl. boost losses) | estimate |

Conclusion: torque has a comfortable margin; **speed is the limiting factor**, which is why the default wheel grows from
Ø56 to Ø80 (the torque margin pays for it).

## 4. Parts

**Re-used, already stocked or bought for V3:** V2 controller, 2 × XRP motors with their cables, the V3 fastener packs.

**Printed (PETG unless noted):** frame (plates + brace + legs), deck, cradle + posts, 2 wheels (Ø80, double-D press fit like
the V3 wheels), 2 tyres (TPU). Roughly 70 g PETG + 12 g TPU.

**Fasteners — all from the allowed V3 set, no new packs:**

| Qty | Part | Where |
|---|---|---|
| 4 + 4 | M3 × 25 button head + M3 insert 4 × 5 | motors → side plates |
| 4 + 4 | M3 × 10 button head + M3 insert | deck → frame |
| 4 + 4 | M3 × 10 button head + M3 insert | cradle posts → deck |
| 4 | M2 × 6 pan head (salvaged, as planned for V3) | board → standoffs |

**To buy:** 2 × 18650 cells, a 1S protection board (the V2 board has none; the PCB audit flagged that J102 assumes a protected
pack), nickel strip or a 2-cell holder, and a female XT30 pigtail (Fred has none, per the 2026-11-07 bring-up note).

## 5. Board integration and dependencies

- **E-015 blocks the motors**: J301/J302 are back to front for the XRP motors. The balancer cannot drive or read its wheels
  until the reversed cable that the PCB chat is preparing is confirmed (motor controls in the board twin are paused for the
  same reason).
- IMU axes: board X = antenna edge, Y = left edge, Z up (U202 is rotated 90° on the board; the firmware remaps). The
  bring-up sketch runs the IMU at 104 Hz; the balancer needs 416 Hz, gyro ±500 dps, accel ±4 g, read on INT1 data-ready.
- VMOT comes from the boost converter, so motor speed does not fall with the cell voltage — good for tuning stability.
- ITRIP 1.0 A per motor is below a TT motor's stall current (~1.2–1.5 A): expect trips on hard pushes. That is a test item,
  not a defect.

## 6. Firmware and test plan (outline)

Same Arduino toolchain and FQBN as `firmware/v2_bringup`.

- **Core 1:** 400 Hz task triggered by IMU INT1. It runs a complementary filter (α ≈ 0.98) for pitch, then a balance PD
  loop (angle + gyro rate) that sets the PWM. A 50 Hz speed PI loop from the encoders feeds the angle setpoint. Turning is a
  differential term.
- **Core 0:** telemetry and live tuning over USB Web Serial, so the existing board-twin page can plot pitch, PWM and
  speed. Wi-Fi/BLE comes later. Gains are stored in NVS.
- **Safety and UX:** motors off beyond ±35°, on driver fault, and on low battery. Stand up from the parking leg with a
  short pulse. The USER button starts and stops; the RGB shows the state.
- **Measurements that define "how well the controller works":** loop period and jitter; IMU noise and gyro drift at rest
  and with motors running; pitch RMS while balancing; recovery from a standard tap; largest recoverable lean; encoder
  counts over 10 wheel turns; current-trip events; cell voltage sag under bursts; runtime; boost and driver temperature.

## 7. Fusion build plan (starts once Fusion is restarted)

A new document, "RoboCore Balance Bot", in the same Fusion project. It is script-built with named, append-only features
and user parameters (wheel Ø, motor spacing, deck height, cradle height), as in V3.

1. **B1** — motor and board models imported as STEP (exported from the V3 document); frame, deck and motor mounts.
2. **B2** — battery cradle, posts and bumper; cable slots; 18650 references.
3. **B3** — Ø80 wheels with double-D bore and TPU tyres.
4. **B4** — hardware from `robot_v3/hardware/step`, wheel joints, mass and centre-of-mass check in Fusion, print
   orientations, STLs, report.

## 8. Defaults used (Fred can override)

1. **Wheels:** Ø80 new printed wheel with TPU tyre. The alternative is re-using the V2 Ø56 wheel (simpler, ~0.35 m/s).
2. **Battery:** 2 × 18650 in a printed cradle with nickel strip and a 1S protection board. The alternatives are a commercial
   1S2P holder or a flat 1S LiPo.
3. **Board:** horizontal on the top deck, so the buttons, USB-C, RGB and switch stay reachable.

## 9. Files

- `cad/massing.py`: concept generator (CadQuery; run with
  `uv run --no-project --python 3.12 --with cadquery --with matplotlib python -I massing.py ../renders`).
- `renders/balance_bot_massing.step`: coloured reference assembly, importable into Fusion.
- `renders/massing_{iso,front,side}.png`, `renders/massing_budget.txt`.
