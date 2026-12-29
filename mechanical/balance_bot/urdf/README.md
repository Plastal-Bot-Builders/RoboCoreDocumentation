# RoboCore wheel-leg bot: URDF and MuJoCo models

This folder contains four simulation models. The newest is **v4**, which follows the current design of the robot. It has [its own page](robocore_wheel_leg_v4/README.md), with the results and the commands to run it. The other three models are earlier designs, kept for comparison: v3 has the one-piece frame of the earlier print set, v2 is the first version with parallelogram legs, and v1 has one rigid leg on each side.

# v2: parallelogram legs

This models **rev 1** of v2: the Fusion document "RoboCore Wheel-Leg Bot v2.1", with the hips 6 mm further back than rev 0 so the centre of mass sits over the axle through the leg travel. The design report is `../docs/WheelLeg_v2_redesign_2026-11-11.md`. `build_urdf_v2.py` builds the model from `../fusion_wl2/urdf_src/` and logs to `build_log_v2.txt`.

The rev 0 model (Fusion document "RoboCore Wheel-Leg Bot v2", hips at the old position) is kept in `robocore_wheel_leg_v2_rev0/`, with its log in `build_log_v2_rev0.txt`, for comparison and for policies trained on it.

![balanced posture before and after the hip move](../renders/wlv2_hips_back_before_after.png)

![v2 in MuJoCo: stand, mid, sit, stand side, sit side](robocore_wheel_leg_v2/sim_overview.png)

| File | What it is |
|---|---|
| `robocore_wheel_leg_v2/robocore_wheel_leg_v2.urdf` + `meshes/` | URDF: 9 links, 8 joints (4 of them mimic joints), masses and inertias from Fusion |
| `robocore_wheel_leg_v2/robocore_wheel_leg_v2_scene.xml` | MuJoCo scene: floor, free base, the parallelogram couplings, servo and DC-motor actuators, IMU, keyframes |
| `robocore_wheel_leg_v2/balance_lqr.txt` | gains of the reference balance controller (for the standing pose) |
| `view.py` | drivable viewer and headless check (v2 by default; `--v1` for the first design) |

## Frames and joints

The URDF uses REP-103 axes: x forward, y left, z up. `base_link` sits at the body centre at the hip height. With all joints at 0 the links are level and the origin is 0.066 m above the ground. Every joint axis is +y. The IMU site is at the board centre, with the same axes as `base_link`.

The real leg is a closed parallelogram. A URDF can't hold a closed loop, so each leg is written as a tree with mimic joints. They reproduce the parallelogram exactly: the motor housing moves within 0.000 mm of the CAD sweep and stays level.

| Joint | Parent → child | Type | Range | Note |
|---|---|---|---|---|
| `hip_r`, `hip_l` | base → crank (servo link) | revolute, **actuated** | −55° to +57° | **+ = body up**; 0 = links level |
| `rocker_r_joint`, `rocker_l_joint` | base → rocker (passive link) | revolute | same | `<mimic joint="hip_x" multiplier="1"/>` |
| `knee_r`, `knee_l` | crank → shin (motor housing) | revolute | mirror of the hip | `<mimic joint="hip_x" multiplier="-1"/>`, keeps the shin parallel to the body |
| `wheel_r_joint`, `wheel_l_joint` | shin → wheel | continuous | | + = drives forward |

| Link | Mass |
|---|---|
| base_link (frame, brackets, tray, deck, board, battery, servos) | 0.362 kg |
| crank_x / rocker_x / shin_x (with motor) / wheel_x (with tyre) | 0.0056 / 0.0043 / 0.050 / 0.031 kg each side |
| **total** | **0.544 kg** |

## Using it in a simulator

- **MuJoCo:** the URDF importer turns the mimic tags into joint equality constraints. The scene sets them stiffer, at a time constant of 0.005 s; the default 0.02 s lets the loop drift about 0.5°. Keyframes: `stand` (hips +40°), `mid` (0°) and `high` (+55°), each pitched so the centre of mass is over the axle, and `sit` (−55°, resting on the feet and wheels). Start from the `stand` keyframe.
- **Isaac Lab / Isaac Sim:**
  - Mimic joints are supported. Otherwise, tie each mimic joint to its hip with a joint constraint or a very stiff drive.
  - Drive the hips by position and the wheels by effort.
  - With "fix base" off, the rocker and knee must not get their own drives.
- **PyBullet:** it ignores mimic tags. Couple the joints with `p.createConstraint(..., p.JOINT_GEAR, ...)` and check the gear sign on one pose. Or simply set the rocker to the hip angle and the knee to minus the hip angle every step.

**Actuators** in the scene:
- **Hip servos:** position control, 2.5 N·m/rad, limited to ±0.20 N·m.
- **Wheel motors:** DC model, torque = 0.14 × duty − 0.0078 × speed, capped at ±0.20 N·m (the driver's current limit; it only matters when braking against the motion). The URDF wheel effort limit is that 0.20 cap, not the 0.14 stall torque, because MuJoCo turns it into a joint torque clamp. The wheel joints carry 3 × 10⁻⁴ kg·m² of reflected motor inertia.

**Sensors:**
- the IMU: gyro, accelerometer and orientation;
- hip and wheel position and velocity.

## Checks (MuJoCo 4.0, `build_log_v2.txt`)

| Test | Result |
|---|---|
| Masses and inertias | identical to the URDF (0.544 kg) |
| Kinematics against the Fusion sweep (−55° to +57°) | identical; the shin stays level; the loop gap is 0.000 mm |
| Reference controller at the standing pose (+40°) | balances; pushes up to 2.5 N for 0.1 s recovered |
| Height change while balancing, +40° → −30° → +55° in 2 s or 3 s ramps | stays up; body height 49 to 93 mm; body pitch at most 8° (rev 0: 14°) |
| Hip servo torque | holding the body: 0.05 to 0.07 N·m; wheels jammed at full power: 0.12 N·m. The limit is 0.20, and v1 saturated at 0.20 |
| Sit (down to −30° balancing, motors off, hips to −55°) | sits level, with the base at 39.7 mm |
| `view.py --test` | balance, pushes, 0.30 m/s driving and 2 rad/s turning at +40°, 0.2 m/s driving at −30° and +55°, sit down, stand up |

**Body pitch while balancing** (+ = nose down; the controller holds the centre of mass over the axle). Moving the hips 6 mm back took the forward lean at low heights away:

| Leg angle | −40° | −30° | −20° | 0° | +20° | +40° | +55° |
|---|---|---|---|---|---|---|---|
| Rev 1 (this model) | −6.4° | +0.6° | +4.3° | +5.7° | +2.7° | −2.5° | −7.1° |
| Rev 0 | | +10.0° | | +12.0° | +8.1° | +2.4° | −2.5° |
| Lowest foot, rev 1 | 0.5 mm | 9.2 mm | 11.1 mm | 20.8 mm | 33.8 mm | 44.5 mm | 47.9 mm |

At −30° the feet now stay 9 mm off the floor (rev 0: 2.5 mm), so `view.py` lets the body go down to −30° while driving. Below that the body leans back and the rear foot comes within 0.5 mm of the floor at −40°, so −30° is the lowest balancing height.

## Notes for reinforcement learning

- **Actions:** two hip targets (rate-limit to about 0.6 rad/s) and two wheel duties. The hips now set the body height.
- **Observations:**
  - IMU orientation and gyro;
  - hip angles;
  - wheel speeds;
  - the previous action.
- **Constraint check:** randomise as for v1, and check that the equality constraints stay tight (`data.qpos` rocker ≈ hip, knee ≈ −hip).
- **Skills now possible:**
  - balance at a commanded height;
  - drive and turn at any height from −30° to +55°;
  - sit down and stand up (sitting = lower, motors off, hips to −55°).
- **What to penalise:** foot contact while balancing, hip torque above 0.15 N·m, wheel stall, body contact.

Rebuild after CAD changes (run `../fusion_wl2/v4_export.py` in Fusion first):

```bash
uv run --no-project --python 3.12 --with mujoco --with trimesh --with numpy --with scipy --with fast-simplification --with pillow python -I build_urdf_v2.py
```

# v1: one rigid leg per side (first design)

Robot description of the first wheel-leg balance bot (Fusion document "RoboCore Wheel-Leg Bot"). Design review and build report: `../docs/WheelLeg_review_and_build_2026-11-10.md`.

![stance](robocore_wheel_leg/sim_stance.png)

## Files

| File | What it is |
|---|---|
| `robocore_wheel_leg/robocore_wheel_leg.urdf` | the URDF: 5 links, 4 joints, masses and inertias from Fusion |
| `robocore_wheel_leg/meshes/*.stl` | visual meshes per link, in metres, in each link's frame |
| `robocore_wheel_leg/robocore_wheel_leg_scene.xml` | MuJoCo scene: floor, free base, actuators, IMU and joint sensors |
| `robocore_wheel_leg/balance_lqr.txt` | gains of a reference balance controller (useful as a baseline or for warm-starting RL) |
| `robocore_wheel_leg/sim_*.png` | MuJoCo snapshots: stance, sit, side, legs swung back |
| `build_urdf.py` | rebuilds all of the above from the Fusion export and runs the checks |
| `build_log.txt` | output of the last build: masses, gains, simulation results |

## Frames and joints

The URDF uses the ROS convention (REP-103): **x forward, y left, z up**, metres, kilograms.
`base_link` sits at the midpoint of the two hip (servo) axes, **0.080 m above the ground** in the stance pose with the legs
vertical. The board's IMU axes match `base_link` (IMU X forward, Y left, Z up), so no remapping is needed.

| Joint | Type | Parent → child | Axis | Range | Effort | Speed | Positive direction |
|---|---|---|---|---|---|---|---|
| `hip_r` | revolute | base_link → leg_r | +y | ±1.57 rad | 0.20 N·m | 10.5 rad/s | wheel swings backward |
| `hip_l` | revolute | base_link → leg_l | +y | ±1.57 rad | 0.20 N·m | 10.5 rad/s | wheel swings backward |
| `wheel_r_joint` | continuous | leg_r → wheel_r | +y | — | 0.14 N·m | 18 rad/s | drives the robot forward |
| `wheel_l_joint` | continuous | leg_l → wheel_l | +y | — | 0.14 N·m | 18 rad/s | drives the robot forward |

Both hips share the same axis, so equal hip angles mean a symmetric pose. A hip angle of −1.38 rad on both legs swings
the wheels forward and makes the robot sit on its feet. The real servos are mirrored, so firmware reverses one of them.

| Link | Mass |
|---|---|
| base_link (frame, deck, board, battery, servos) | 0.311 kg |
| leg_r, leg_l (leg, horn, red motor) | 0.053 kg each |
| wheel_r, wheel_l (wheel + tyre) | 0.027 kg each |
| **total** | **0.471 kg** |

Collision shapes are simple: boxes for the body, board, feet and legs, and a cylinder (r 0.040 m, 0.0085 m wide) per tyre.

## MuJoCo scene

```bash
uv run --no-project --python 3.12 --with mujoco --with numpy mjpython view.py --v1
```

`view.py` opens the viewer with the reference balance controller running, so the robot stands, and you can drive
it from the keyboard. Click the 3D view first, then:

| Key | Does |
|---|---|
| Up / Down | faster forward / faster backward, 0.05 m/s per press, up to 0.30 m/s |
| Left / Right | turn left / right, 0.5 rad/s per press, up to 2 rad/s |
| Space | stop |
| Backspace | put the robot back at the start |

The camera follows the robot (Esc frees it), and the bottom-left corner shows the speed and turn rate. To push it,
double-click the body, then hold Ctrl and drag with the right mouse button. The hip sliders in the Control panel tilt
the body while it balances. On macOS the viewer needs `mjpython`, which comes with the mujoco package. Add
`--no-control` to open it without the controller. `python view.py --test` runs a headless check of balancing, driving
and turning.
The plain scene without any controller opens with
`uv run --no-project --python 3.12 --with mujoco python -m mujoco.viewer --mjcf=robocore_wheel_leg/robocore_wheel_leg_scene.xml`;
it falls over straight away.

| Actuator | Model | Control input |
|---|---|---|
| `hip_r_servo`, `hip_l_servo` | position servo, stiffness 2.5 N·m/rad, torque limit ±0.20 N·m | target angle in rad |
| `wheel_r_motor`, `wheel_l_motor` | DC motor: torque = 0.14 × duty − 0.0078 × speed, capped at ±0.20 N·m by the driver current limit | PWM duty, −1 to 1 |

Sensors: `imu_gyro`, `imu_accel`, `imu_quat` at the board centre, plus position and velocity for every joint.
The wheel joints carry 3 × 10⁻⁴ kg·m² of reflected motor inertia (armature). It is larger than the wheel's own inertia
and changes the dynamics noticeably.

The URDF loads in other simulators too:

- **Isaac Lab or Isaac Sim:** import the URDF with "fix base" off. Then set the hip drives to position control and the wheels to effort control.
- **PyBullet:** `p.loadURDF('robocore_wheel_leg.urdf', [0, 0, 0.081])`. Then set velocity control with force 0 on the wheels before applying torques.
- **Gazebo or ROS:** the mesh paths are relative. Wrap them in a package if your tools need `package://` paths.

Other simulators only see the URDF limits, so model the DC motor curve and the servo yourself, as in the table above.

## Checks (last build)

| Test | Result |
|---|---|
| MuJoCo masses and inertias | identical to the URDF |
| Reference LQR controller, 0.03 rad start tilt | balances; 0.032 N·m per wheel at most |
| Pushes of 0.5, 1, 1.5 and 2 N for 0.1 s | recovers from all; the 2 N push uses full duty |
| Hip servo torque while balancing | 0.006 N·m at most |
| Wheels jammed at full duty | hip servo saturates at 0.20 N·m, leg gives about 4° |
| Both hips to −1.38 rad | sits level on feet and wheels (base 0.047 m high) |
| No control | falls over cleanly, no numerical problems |

## Notes for reinforcement learning

- **Observation (what the real robot can measure):** IMU orientation and gyro, hip angles, wheel speeds from the
  encoders, and the previous action. Base position is not measurable on the robot, so leave it out of the policy input.
- **Action:** two hip target angles and two wheel duties. Rate-limit the hip targets to the servo speed (about
  10 rad/s); MuJoCo's position actuator has no speed limit of its own.
- **Control rate:** 100–200 Hz is enough. The robot falls with a time constant of about 98 ms.
- **Domain randomisation:** masses ±15 %, centre of mass ±5 mm, motor torque ±20 %, no-load speed ±15 %, servo
  stiffness and a 10–30 ms servo delay, floor friction 0.5–1.2, IMU noise and bias.
- **Skills to try:** balance in place, drive at a commanded speed and turn rate, sit down and stand up, and
  recover from pushes. Add a crouch for stability as a learned behaviour.
- **Safety terms worth rewarding against:** large hip torque (the servos are the weak point), wheel stall, and body
  contacts with the floor.

## Assumptions to replace with measurements

Masses of bought parts: MG90S 13.4 g, red motor 31 g, board 26 g, cells 46 g each, holder 18.4 g, wires 12 g. Printed
parts are at 60 % infill-equivalent density, PETG 0.763 g/cm³ and TPU 1.21 g/cm³. Motor: 0.14 N·m stall and 18 rad/s
no-load speed at 5.5 V. Servo: 0.20 N·m and 2.5 N·m/rad. Weigh and measure, change the constants at the top of
`build_urdf.py`, and rebuild:

```bash
uv run --no-project --python 3.12 --with mujoco --with trimesh --with numpy --with scipy --with fast-simplification --with pillow python -I build_urdf.py
```

If the CAD changes, re-run `../fusion_wl/w3b_check_export.py` in Fusion first. It exports `urdf_src/` with the mass
properties, meshes and transforms.

## v3: rev 3 of the v2 CAD

`robocore_wheel_leg_v3/` is built by `build_urdf_v3.py` from the Fusion export `fusion_wl2/urdf_src_r3/`, which comes from `fusion_wl2/r3x_urdf_export.py`. The build log is `build_log_v3.txt`. `view.py` now opens v3 by default; use `--v2` or `--v1` for the older models.

### Model
- **Links and names:** the same link and joint names as v2, so controllers and RL environments carry over. `shin_x` is now the leg plate together with the motor box and motor.
- **Geometry:** 45 mm links pointing back from the hips. The hip, rocker and knee axes are −y, so positive hip still means body up.
- **Travel and mass:** leg travel −40 to +40°. Mass 521.0 g, the same as Fusion.
- **Keyframes:**
  - `stand` (+20°), `mid`, `high` (+40°), `low` (−40°): balanced poses;
  - `park`: motors off, the robot leaning back on the tail skid at −24°.

### Results
| Check | Result |
|---|---|
| Parallelogram | reproduced exactly (loop gap 0.000 mm) |
| Balance (reference LQR) | at every height |
| Lean at balance | +5.3° at −40, −2.5° at 0, +2.9° at +40 |
| Pushes | survives 2.5 N for 0.1 s (rev 1: about 2 N at full duty) |
| Height ramps | −40 to +40° while balancing; body pitch at most 6.5° |
| Hip servo while balancing | 0.08–0.10 N·m, about half the MG90S limit |
| Wheels jammed at full duty | hip servo 0.093 N·m at most |
| Park and stand up | motors cut at −40°, it settles on the tail at −24° and stands up again under the LQR |
| `view.py --test` | passes on v3 |

### Simulation-led design change
With the first, straight skid (tip under the body at y −43) the robot rolled over onto its back when the motors were cut. A parking study on the tip position (y −43 … −70) chose an angled tail with the tip at y −55, z 6:
- the centre of mass sits 27 mm ahead of the contact;
- it parks even when released 25° before the contact;
- the tip clears the floor by 30 mm at the lowest pose.

The Fusion change is `fusion_wl2/r3z_skid_tail.py`.
