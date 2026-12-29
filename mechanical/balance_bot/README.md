# RoboCore balance bot

The newest design in this folder is the wheel-legged robot, version 91 of the CAD model. These are its current files:

- [Print files for the body and the wheels](print/wheel_leg_v91_body_and_wheels/README.md)
- [Simulation model v4](urdf/robocore_wheel_leg_v4/README.md)
- [Findings, results and complete documentation](../../docs/wheel_leg/README.md)

The sections below describe the earlier designs in the order in which they were made, and the word "current" in them refers to that time.

A small 3D-printed self-balancing robot used as a test rig for the RoboCore V2 controller (successor of Gypul).

- **Build report (current design):** `docs/BalanceBot_build_2026-11-09.md`
- Fusion document "RoboCore Balance Bot", built by the scripts in `fusion/` (current layout `d1_flat_battery.py`, checks/views/STLs `d2_check.py`, logs in `fusion/logs/`)
- Printable STLs: `export/` (frame, battery tray, deck, 2 wheels, 2 TPU tyres)
- Views: `renders/d2_*.png` (current); `b4_*`, `c2_*`, `c4_*` are earlier layouts
- Concept brief and massing model (superseded layout): `docs/BalanceBot_concept_2026-11-09.md`, `cad/massing.py`

Current layout: red DG01D-E gearmotors upright, Ø80 PETG wheels with TPU tyres, 3 × 18650 holder lying flat on a tray between the motors under the V2 board. About 392 g, centre of mass 30 mm above the axle.

Before the first run: wire the holder 1S3P with a protection board (series = 11.1 V would damage the board), and wait for the E-015 reversed motor cable.

## Wheel-leg version (2026-11-10)

A second robot built from a reference picture: two MG90S servo legs (hips), the red motors on the legs, five-spoke wheels with treaded tyres, and the same frame, battery and board on top.

- **Review and build report:** `docs/WheelLeg_review_and_build_2026-11-10.md`
- Fusion document "RoboCore Wheel-Leg Bot", built by the scripts in `fusion_wl/` (stages `w0`–`w3b`, views `w_views.py`, logs in `fusion_wl/logs/`)
- Printable STLs: `export/wheel_leg/`
- Views: `renders/wl3_*.png`
- **URDF and MuJoCo model for reinforcement learning:** `urdf/` (see `urdf/README.md`)

About 471 g, centre of mass 44.5 mm above the axle; legs swing ±90° and the robot sits on two feet with the legs at 79°.

## Wheel-leg v2 (2026-11-11)

A redesign in the style of the NavBot EN01. Each leg is a parallelogram driven by one MG90S: Fred's "Assembly Micro Servo MG90S" and "MG90S Servo Horn (1 spork)", linked from the Fusion folder "RoboCore V2". The red encoder motor stands upright in a housing at the end of the links. The housing never rotates, so the motors can't swing into anything, and the servo now sets the body height.

- **Report:** `docs/WheelLeg_v2_redesign_2026-11-11.md`
- Fusion document **"RoboCore Wheel-Leg Bot v2.1"** (rev 1, current: hips 6 mm further back so the body no longer leans forward at low heights), built by the scripts in `fusion_wl2/` (stages `v0` to `v4b`), with joints and limits set up for driving the legs. Rev 0 stays in the document "RoboCore Wheel-Leg Bot v2".
- Printable STLs: `export/wheel_leg_v2/`
- Views: `renders/wlv2_*.png`; the pose strip is `renders/wlv2_poses_strip.png`

About 544 g. Leg travel −55° (sits level on feet and wheels) to +57°, with the board top at 94 to 147 mm. URDF and MuJoCo model: `urdf/robocore_wheel_leg_v2/`, built by `urdf/build_urdf_v2.py`, with mimic joints standing in for each parallelogram. `urdf/view.py` drives it, including height (−30° to +55°) and sit/stand keys. The rev 0 and v1 models are kept beside it.

### Rev 3: the leg from Fred's video (2026-11-12, current CAD)

Same Fusion document "RoboCore Wheel-Leg Bot v2.1". Rev 1 is kept as version 18 ("BASELINE rev 1").

- **Report:** `docs/WheelLeg_v2_rev3_video_design_2026-11-12.md`
- **Legs:** a round horn disc on each crank at the front-top of the body; 45 mm parallel bars pointing back to a flat leg plate with a round hole; the plate drops to a box round the motor's gearbox.
- **Pivots:** 683ZZ bearings at O2, K1 and K2, with M3 screws as axles and the O2 pivot on an orange stub axle.
- **Servos:** show 4.5 mm through the side walls; there are no brackets any more.
- **Body:** rides 48 mm higher, with the board top at 139 to 197 mm over ±40°. It parks by leaning back onto a rear skid.
- **Mass and checks:** 540.6 g. The collision sweep is clean over ±40°.
- **Files:** STLs in `export/wheel_leg_v2/rev3/`, views `renders/wl_r3_*.png`, scripts `fusion_wl2/r3*.py`.
- **Simulation (2026-11-12):** URDF and MuJoCo model `urdf/robocore_wheel_leg_v3/`, built by `urdf/build_urdf_v3.py`. `view.py` drives v3 by default. All checks pass. Parking led to the tail skid.
- **Topology-optimised look (latest version, "R3n"):** waisted links with voids and an organic leg plate with windows in the motor box. Total 533.7 g. STLs in `export/wheel_leg_v2/rev3_to/`, views `renders/wl_r3to_*.png`.
- **Body in the RoboCore design language (latest version, "R3w"):** this replaced the organic body windows. Recessed triangular bays with straight diagonal ribs, like the V3 gripper jaws. Body shell 77 g, robot 520.4 g. STL `export/wheel_leg_v2/rev3_to/WL2r3rc_Body_frame_RoboCore_bays.stl`, views `renders/wl_r3rc_*.png`.
- **3D printing (2026-11-24):** `print/wheel_leg_rev3/PRINT_GUIDE.md`: oriented STLs, plates for the Bambu Lab A1 mini (3MF + ready-sliced `.gcode.3mf`), a fit-test plate and the print settings. Total 11 h 44 min, 226 g PETG + 22 g TPU. The printed **tail skid is corrected** (insert pockets had no side wall); the fix is not in Fusion yet.
