# RoboCore wheel-leg balance bot: design review and build (2026-11-10)

Fred asked for a review of a reference picture of a small wheel-legged robot, and for a version of it that uses our
servos, borrows its look (wheels, legs, styling) and keeps our frame on top, with a URDF for reinforcement learning.

Fusion: new document **"RoboCore Wheel-Leg Bot"** (same folder as "RoboCore Balance Bot", which is unchanged).
Last save: "W3g: final views". Scripts in `fusion_wl/`, URDF in `urdf/`.

![iso](../renders/wl3_iso.png)

## 1. Review of the reference design

The picture shows a cube body, one hobby servo per side driving a single rigid leg, a compact hub motor at the end of
each leg, and large spoked wheels with treaded tyres. The fourth view shows a leg swung forward, so each leg has one
degree of freedom.

**What works well**

- **Two actuators for legs.** One servo per leg keeps the cost, wiring and failure points low.
- **Simple kinematics.** Body, two hips and two wheels form a plain chain, which suits a URDF and reinforcement learning.
- **Posture control.** The legs can raise and lower the body, shift the wheels fore and aft, sit down and stand up, and
  lean the body sideways on a slope.
- **Big wheels.** They give speed and step over small obstacles.
- **A closed body.** It protects the electronics and gives a clean, friendly look.

**Risks and weak points**

- **One degree of freedom per leg couples height and position.** Swinging a leg lowers the body and moves the wheel
  fore or aft at the same time, so every posture change moves the balance point. A controller (or a learned policy) has
  to coordinate legs and wheels.
- **The hip servo carries the leg.** The servo output shaft takes the leg's weight and its bending load. Hobby servo
  bearings are small, so a thrust face between leg and body is needed.
- **Hip load from the wheels.** The hip holds the traction force of its wheel acting over the distance from hip to
  ground (hip-to-axle length plus wheel radius). In normal balancing this is small. When a wheel is jammed against an
  obstacle at full power, it reaches the servo's limit (simulation results in section 5).
- **No safe resting pose.** When the servos lose power the legs go limp, so the body needs feet or stops.
- **Chunky tread.** Big tread blocks shake the body on hard floors and add noise to the IMU.
- **Moving cables.** The motor cables cross a moving hip and need a slack loop.
- **Different motors.** The picture uses compact coaxial hub motors. Our red DG01D-E motors are long boxes, so the leg
  has to carry the motor along its length.

**Two or four servos.** I read "servo 2 or 4" as two or four servos; the board has four servo headers, so both fit.
I built the **two-servo** version, like the picture:

| | 2 servos (built) | 4 servos |
|---|---|---|
| Leg | one hip joint, rigid leg | hip + knee, or a five-bar linkage per side |
| Height vs. fore-aft | coupled | independent |
| Load sharing | one servo per leg | two servos per leg |
| URDF / RL | plain tree, 4 actuated joints | a five-bar leg is a closed loop, which URDF cannot describe (needs MJCF constraints or a simplified "virtual leg") |
| Headers used | 2 of 4 | all 4 |

The four-servo five-bar leg is a good second step once the two-servo robot balances.

## 2. What was built

| | |
|---|---|
| Size | 173 W × 92 D × 137 H mm (over the tyres, over the frame, to the XT30 top) |
| Mass (estimate) | 471 g: body 311 g, each leg with its motor 53 g, each wheel with tyre 27 g |
| Centre of mass | 44.5 mm above the axle (body without wheels: 50.3 mm); falls with a time constant of about 98 ms |
| Hips | MG90S servos inside the frame, axis 80 mm above the ground, case top flush with the side plate |
| Legs | 40 mm from hip to axle; swing ±90° without touching anything |
| Wheels | Ø80 five-spoke PETG wheel, 8.5 mm treaded TPU tyre (shallow 0.8 mm grooves), track 163 mm |
| Motors | the red DG01D-E motors, one on each leg, wheel on the outside |
| Body | our frame on top: side plates, floor, servo blocks, battery tray with the 3 × 18650 holder, deck with the V2 board |
| Feet | two small feet under the body; with both legs swung 79° forward the robot sits level on feet and wheels |

**Borrowed from the picture:** the orange body with charcoal deck and vent grille, the round hip disc on each side,
dark legs, five-spoke orange wheels with black treaded tyres, the single-servo leg and the wheel outboard of the motor.

**Kept from our design:** the open frame with the board on top (antenna forward, so the IMU axes match the robot:
X forward, Y left), the 3-cell holder lying flat on its tray, the red motors and the V3 fastener packs.

| Front | Side |
|---|---|
| ![front](../renders/wl3_front.png) | ![side](../renders/wl3_side.png) |

| Leg and hip (wheel hidden) | Hip without the leg |
|---|---|
| ![leg](../renders/wl3_leg_hip.png) | ![hip](../renders/wl3_hip_inside.png) |

**How the hip works.** The servo sits inside the frame with its tabs screwed to a servo block; its case top is flush
with the side plate. The single-arm horn is screwed into a pocket on the leg's inner face. The leg's flat inner face
runs 0.35 mm off the side plate, so a tilting leg bears on the plate instead of bending the servo shaft. The horn screw
goes in through a hole in the leg before the motor is fitted.

**How the leg carries the motor.** The motor bolts to two pads on the leg's outer side with 2 × M3 × 25 from the wheel
side into heat-set inserts, the same joint as the earlier balance bot. The motor body runs up the leg past the hip.

More views: `renders/wl3_*.png` (iso, rear iso, front, side, top, leg and hip, hip without the leg, body inside).

## 3. Checks in Fusion

- **Interference:** none between printed parts, servos, horns, motors, holder, board and wheels. The overlaps left are
  intended: screws in pilot holes and inserts, and the 0.3 mm tyre stretch on the rim.
- **Leg sweep:** legs, motors and wheels clear the body at every angle from −90° to +90°.
- **Sit pose:** at 79.2° the wheel bottoms are level with the feet tips (32.5 mm), so the body sits level.
- **Fixes made during the build:** the tray screws first sat under the holder base; they moved to corner blocks that
  double as the holder end stops. The deck screws needed a tip clearance below their inserts.

## 4. Parts

**Printed** (`export/wheel_leg/`):

| File | Qty | Material | Suggested orientation |
|---|---|---|---|
| `WL_Frame.stl` | 1 | PETG | upright on its floor; the servo blocks and tray rails are ledges inside the plates and may need supports |
| `WL_Battery_tray.stl` | 1 | PETG | plate on the bed |
| `WL_Deck.stl` | 1 | PETG (charcoal) | plate on the bed, standoffs up |
| `WL_Foot_x2.stl` | 2 | PETG | top face on the bed |
| `WL_Leg_x2.stl` | 2 | PETG (charcoal) | inner (flat) face on the bed |
| `WL_Wheel_spoked_80_x2.stl` | 2 | PETG (orange) | outer face on the bed |
| `WL_Tyre_treaded_80_TPU_x2.stl` | 2 | TPU | flat |

Roughly 125 g PETG and 35 g TPU. Orientations are not slicer-checked yet.

**Fasteners**, all from the V3 packs except the servo-kit screws:

| Qty | Part | Where |
|---|---|---|
| 4 | M3 × 25 button + 4 inserts | motors to the leg pads, from the wheel side |
| 4 | M3 × 14 button + 4 inserts | battery tray corners to the frame rails |
| 4 | M3 × 10 button + 4 inserts | deck to the frame bosses |
| 4 | M3 × 10 button + 4 inserts | floor to the feet, from inside |
| 4 | M2 × 6 pan | board to the deck standoffs |
| 4 | M2 × 6 pan | horn arms to the legs (drill the horn holes to 2.2 mm first) |
| 4 + 2 | servo-kit PWA2.0 × 8 and PM2.5 × 4 | servo tabs; horns on the splines |

**Bought or re-used:** 2 × MG90S (SERVO 1 and SERVO 2 headers, or any two of the four), 2 × red DG01D-E motors, the
3 × 18650 holder, the V2 board.

**Assembly order:** inserts first; servos into the frame from inside; centre the servos and fit horns to the legs; push
each leg onto its spline in the vertical position and fit the horn screw through the leg; then the motor, the wheel
and the tyre; feet, battery tray, holder, deck and board last. Leave a slack loop in each motor cable at the hip.

## 5. URDF for reinforcement learning

Files in `urdf/robocore_wheel_leg/` (details in `urdf/README.md`):

- **URDF.** `robocore_wheel_leg.urdf` has 5 links and 4 joints in the ROS frame (x forward, y left, z up). Masses and
  inertias come from Fusion. Visual meshes are under `meshes/`, and collisions use simple boxes and cylinders.
- **MuJoCo scene.** `robocore_wheel_leg_scene.xml` adds a floor and a free base. It models the servos as position
  actuators with a torque limit and the wheels as DC motors driven by PWM duty. It also adds an IMU at the board.
- **Reference controller.** `balance_lqr.txt` holds the gains of the reference balance controller.
- **Build script.** `build_urdf.py` rebuilds everything from the Fusion export and runs the checks.

Simulation checks (MuJoCo 4.0):

| Test | Result |
|---|---|
| Masses and inertias | identical to the URDF (471 g total) |
| Balance with the reference LQR controller from a 0.03 rad tilt | stays up; 0.032 N·m per wheel at most |
| Pushes of 0.5 to 2 N for 0.1 s | recovers from all; the 2 N push needs full PWM duty, so motor speed is the limit |
| Hip servo load while balancing and recovering | 0.006 N·m at most (servo limit 0.20) |
| Wheels jammed at full duty (worst case) | hip servo at its 0.20 N·m limit, leg pushed back about 4° |
| Sit command (both hips to −79°) | sits level on feet and wheels |
| No control | falls over and comes to rest without numerical trouble |

The MuJoCo snapshots `sim_stance.png` and `sim_sit.png` show the model.

## 6. Open items

1. **E-015 still blocks the motors.** The motor sockets are back to front for these cables; nothing drives until the
   reversed cable is confirmed.
2. **Battery:** wire the holder 1S3P with a protection board, as for the earlier balance bot. A series pack (11.1 V)
   would damage the board.
3. **Stall cut-out:** the firmware should cut wheel power when a wheel is stalled. A jammed wheel at full power
   overloads the hip servos.
4. **Servo set-up:** centre both servos before fitting the legs. The two servos are mirrored, so one direction must be
   reversed in firmware.
5. **Measure and update the model:** weigh the parts; measure motor stall torque and no-load speed and the servo
   stiffness; put the numbers in `build_urdf.py` and rebuild.
6. **Holder hold-down:** add a strap or foam tape, as before.
7. **Slicer check** of the frame and the legs.
8. **Untested:** what the robot does when the servos lose power mid-balance. It should sink onto its feet; check it in
   the simulation and on the bench.

## 7. Files

- `fusion_wl/w0_new_doc.py` … `w3b_check_export.py`: build stages (append-only), with logs in `fusion_wl/logs/`.
- `fusion_wl/w_views.py`: the views. `fusion_wl/urdf_src/`: mass properties, meshes and transforms exported for the URDF.
- `urdf/build_urdf.py`, `urdf/build_log.txt`, `urdf/robocore_wheel_leg/`.
- `export/wheel_leg/`: printable STLs. `renders/wl3_*.png`: views.
