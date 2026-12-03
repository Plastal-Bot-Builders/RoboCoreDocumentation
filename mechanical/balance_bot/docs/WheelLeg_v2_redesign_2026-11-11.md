# RoboCore wheel-leg bot v2: NavBot-style parallelogram legs (2026-11-11)

Fred wasn't happy with v1. He asked for three things:

- **Motors:** the red encoder motors should fit the design properly.
- **Joints:** the joints should let the motors move without hitting anything.
- **Servo parts:** use the real servo and horn models from the Fusion design folder.

He also asked for a NavBot EN01-style robot, built from the hardware we actually have.

Fusion: **"RoboCore Wheel-Leg Bot v2.1"** is the current design (rev 1, hips 6 mm further back; see section 0). The first version, **"RoboCore Wheel-Leg Bot v2"** (rev 0), stays in the UniPod Project as it was, next to v1.
Last save of v2.1: "V4b: views with the wheels on the ground". Scripts: `fusion_wl2/` (stages `v0` to `v4b`, logs in `fusion_wl2/logs/`; rev 0 logs and export in `fusion_wl2/rev0/`).

![poses](../renders/wlv2_poses_strip.png)

## 0. Rev 1: hips 6 mm back (2026-11-11)

The MuJoCo model of rev 0 showed the wheel sitting about 7 mm ahead of the centre of mass at mid travel. To balance, the body had to lean forward: +12° with the links level and +10° at −30°, where the front foot came within 2.5 mm of the floor and caught while driving. Rev 1 moves both hip pivots (servo spline and passive link) 6 mm back, from y −25 to y −31. The whole leg moves with them; the leg itself is unchanged.

![balanced posture before and after](../renders/wlv2_hips_back_before_after.png)

| Balanced body pitch (+ = nose down) | −30° | 0° | +20° | +40° | +55° |
|---|---|---|---|---|---|
| Rev 0 | +10.0° | +12.0° | +8.1° | +2.4° | −2.5° |
| **Rev 1** | **+0.6°** | **+5.7°** | **+2.7°** | **−2.5°** | **−7.1°** |

- **Centre of mass:** at mid travel it is now 3.2 mm behind the axle instead of 6.9 mm, and 31.9 mm above it.
- **Low heights:** at −30° the feet stay 9.2 mm off the floor, so driving now works from −30° to +55° (before: −20°).
- **Unchanged:** mass (544 g), leg travel, body heights, sitting, the collision sweep (closest link gap 0.76 mm) and the servo loads (at most 0.075 N·m holding).

**What changed in the parts:**
- **Frame:**
  - the servo pockets, skin holes and passive-link bearing holes moved 6 mm back;
  - the rear bracket screw holes are now 8.5 mm lower (z 57.5) and further back (y −40.8);
  - the tray ledges start 0.5 mm further out (|y| 42) so the rear servo tab clears them.
- **Rear servo bracket:** now 7 mm long (y −44.3 to −37.3) and 19 mm tall (z 54 to 73), with its wall screw below the tab screw. The servo case now ends 7.5 mm from the end wall, so the screw no longer fits beside the tab screw. It is still one part printed twice: a second tab pilot mirrors the first, so the same part fits the left side turned round.
- **Front servo bracket:** same part, 6 mm further back.
- **Everything else** (links, pins, caps, shins, wheels, tyres, tray, deck, feet): unchanged in shape. Reprint the frame and the rear brackets if rev 0 parts were already printed.

## 1. What was wrong with v1

- **Motor sticking up.** The motor was bolted along the leg, so its long body ran up past the hip. It looked bolted on, and swinging a leg far enough brought the motor round towards the body.
- **Single-joint leg.** A hip move mostly tilted the body. The robot could not crouch while it balanced.
- **Servo carrying traction.** The hip servo carried the wheel's traction force times the full hip-to-ground lever. A jammed wheel overloaded it.

## 2. How NavBot EN01 does it, and what we kept

EN01 uses **one servo per leg**, an STS3032 bus servo. Each servo drives two parallel links (a parallelogram), with a hub motor in each wheel.

We have the same number of servos (two MG90S), so v2 copies that layout. The **red DG01D-E encoder motor stands upright in a "shin" housing** at the end of the links.

**What the parallelogram gives us:**

- **The motor housing never rotates.** It only moves up and down, a little fore and aft, alongside the body and outboard of it. Nothing can swing into the body.
- **The servo now sets the body height.** It moves the body up and down and no longer tilts it.
- **The servo no longer carries the wheel's push and pull.** In the parallelogram that force goes mostly into the links.

## 3. The design

| | |
|---|---|
| Size | 169 mm over the tyres, 105 mm long. Board top at 94 mm sitting, 120 mm in the middle, 140 mm at +40° and about 147 mm at +57° |
| Mass (estimate) | 544 g: body 363 g, each motor housing with its motor 50 g, each wheel with tyre 31 g, links about 10 g a side |
| Centre of mass | 32 mm above the axle and 3.2 mm behind it with the links level (rev 1). The balanced body pitch stays between −7° and +6° from −30° to +55° |
| Leg travel | the servo link runs from −55° to +57°. The body moves 53 mm up and down; the wheel moves up to 14 mm fore and aft |
| Sitting | at −55° the feet and tyres touch the floor together, so the robot sits level with the motors off |
| Servo load | about 0.06 N·m holding the body with the links level, against an MG90S rating of about 0.2 N·m (about 3 times margin) |

**The servo and horn are Fred's Fusion parts**, linked from the folder "RoboCore V2": "Assembly Micro Servo MG90S" and "MG90S Servo Horn (1 spork)". The horn is screwed into a pocket in the servo link, with its arm pointing back along the link's tail.

**Each leg has three parts:**

- **Servo link:** on the servo spline at the hip.
- **Passive link:** parallel to it, 22 mm lower.
- **Motor housing:** at the far end of both links.

Both links are 32 mm long.

**The pivots** are small printed flanged pins. Each pin is clamped to its link by an M3×10 into a heat-set insert, and the motor housing turns on the pin. The pin flanges and screw heads sit inside the motor housing, in the space beside the motor's gearbox, so nothing sticks out between the legs and the body.

**The servos** are each screwed to two small brackets on the bench. Each bracket then fixes to the side wall from outside with M3×10s in counterbores, so the heads are flush and the links slide over them. Both hips are at the same point on each side, so the tab screws of the second servo could not be reached inside the body. In rev 1 the front bracket's wall screw is at the hip height, and the rear bracket's sits 8.5 mm lower, below its tab screw.

**The body** is a box: floor, walls, a battery tray above the servos, the 3 × 18650 holder, and a deck with the V2 board. The front has a recessed face panel. The holder sits 1.75 mm forward, which leaves a 3.6 mm cable gap at the back for the servo leads.

| Stand | Leg detail (wheel hidden) | Links (motor housing hidden) |
|---|---|---|
| ![stand](../renders/wlv2_stand_iso.png) | ![leg](../renders/wlv2_leg_detail.png) | ![links](../renders/wlv2_leg_inside.png) |

## 4. Joints in Fusion

Rigid groups: body (grounded), servo link, passive link, motor housing and wheel, one set per side. The revolute joints are:

| Joint | Between | Notes |
|---|---|---|
| Hip O1 R / L | servo link and frame (servo axis) | **drives the leg**. Limits −55° to +57°. For "Hip O1 R" a **negative** value lifts the body; for "Hip O1 L" a **positive** value does (the two sides are mirrored) |
| Hip O2 R / L | passive link and frame | follows the servo link |
| Knee K1 R / L | motor housing on the servo link | |
| Knee K2 R / L | motor housing on the passive link | closes the parallelogram |
| Wheel R / L | wheel on the motor shaft | |

To see the leg move in Fusion, drag a servo link or type a value into a Hip O1 joint. Fusion solves the closed loop.

## 5. Checks

- **At the build pose:** no overlaps between printed parts and bought parts. The two exceptions are intended: the tyre's 0.3 mm stretch over the rim, and screws in their pilots and inserts.
- **Collision sweep, both legs, −55° to +57°:** nothing touches. The links come closest to each other at the ends, 0.76 mm at −55° and 1.25 mm at +57°.
- **Body checks:** the servos sit 0.10 mm off the frame, the servo tabs clear the brackets by 0.14 mm, the battery holder clears the deck, and the board sits on its standoffs.
- **Problems found and fixed during the build:**
  - The links were first drawn too wide and touched at the ends of the travel, so they were trimmed (V3b).
  - Placing the linked servo and horn parts made stray copies in the wrong place, which were removed (V4a). The script is fixed so a rebuild doesn't repeat it.

## 6. Parts

**Printed** (`export/wheel_leg_v2/`, PETG unless marked):

| File | Qty | File | Qty |
|---|---|---|---|
| `WL2_Frame.stl` | 1 | `WL2_Crank_x2.stl` | 2 |
| `WL2_Servo_bracket_rear_x2.stl` | 2 | `WL2_Rocker_x2.stl` | 2 |
| `WL2_Servo_bracket_front_x2.stl` | 2 | `WL2_Pivot_pin_x4.stl` | 4 |
| `WL2_Battery_tray.stl` | 1 | `WL2_Rocker_cap_x2.stl` | 2 |
| `WL2_Deck.stl` | 1 | `WL2_Shin_x2.stl` | 2 |
| `WL2_Foot_x2.stl` | 2 | `WL2_Wheel_80_x2.stl` | 2 |
| | | `WL2_Tyre_80_TPU_x2.stl` (TPU) | 2 |

"Crank" is the servo link and "Rocker" is the passive link. Each link prints flat: the servo link with its outer face on the bed, the passive link with its outer face down and the journal up. The left parts are the same parts turned round, so print each file the number of times shown.

**Fasteners**, all from the V3 packs plus the servo kit:

| Qty | Part | Where |
|---|---|---|
| 18 | M3×10 button | pivot pins 4, passive-link caps 2, servo brackets 4, deck 4, feet 4 |
| 4 | M3×25 button | motors to the housing pads, through the gearbox |
| 22 | M3 heat-set insert 4×5 | links 6, motor housing pads 4, brackets 4, deck 4, feet 4 |
| 8 | M2×6 pan | horn to servo link 4 (drill two horn holes to 2.2 mm first), board 4 |
| 4 + 2 | servo kit PWA2.0×8, PM2.5×4 | servo tabs to brackets; horn screw on the spline |

**Assembly order:**

1. **Inserts:** fit all the heat-set inserts.
2. **Servos on brackets:** centre the servos, then screw each one to its two brackets with the kit tab screws, on the bench.
3. **Servos into the body:** lower each servo with its brackets into the body and slide it outward so the case top sits in the wall pocket. Fix it with 2 × M3×10 from outside: the front one at the hip height, the rear one lower down. Use the rear bracket's tab pilot nearer the servo; the other pilot is for the other side.
4. **Passive links:** push each journal through its wall hole, then fit the cap and an M3×10 from inside.
5. **Horns:** drill the 4th and 6th horn holes to 2.2 mm. Fix each horn in its servo link with 2 × M2×6 from the horn side.
6. **Servo links:** push each link onto its spline with the links level, then fit the horn screw through the access hole.
7. **Pivot pins:** with each motor housing empty, push the pins through from the inside and screw them into the link inserts with M3×10.
8. **Motors and wheels:** slide each motor into its housing from outside and fit 2 × M3×25. Fit the wheel and tyre on the shaft.
9. **Body top:** fit the tray, the holder, the deck (4 × M3×10), the board (4 × M2×6) and the feet.

**Cables:** run the servo leads through the tray notches and up the gap behind the holder to the deck's rear slot. The motor cables leave the top of each housing and loop up to the board.

## 7. Open items

1. **URDF and MuJoCo model: done** (2026-11-11). The model is in `urdf/robocore_wheel_leg_v2/`, and `urdf/README.md` describes it. Each leg is written as a tree with mimic joints, which MuJoCo turns into equality constraints.
   - **Matches Fusion:** the kinematics are identical to the Fusion sweep.
   - **Balance:** the reference controller balances, takes pushes up to 2.5 N and changes height while balancing.
   - **Sitting:** the model sits level.
   - **Servo load:** at most 0.075 N·m holding the body, and 0.12 N·m with the wheels jammed.
   - **Driving:** `view.py` drives it with height and sit/stand keys.
1a. **Body lean at low heights: done in rev 1** (2026-11-11). The hips moved 6 mm back (section 0). The balanced pitch is now +0.6° at −30° and +5.7° at 0° (rev 0: +10° and +12°), the feet stay 9.2 mm off the floor at −30°, and driving works from −30° to +55°. The URDF and MuJoCo model were rebuilt from v2.1; the rev 0 model is kept in `urdf/robocore_wheel_leg_v2_rev0/`.
2. **Frame weight.** The box frame is about 90 g of PETG. Windows in the end walls and floor could save 20–30 g.
3. **Slicer check.** None of the parts have been checked in a slicer.
4. **Servo margin.** The servo margin is about 3 times static. If the body bounces, a rubber band from the body to each servo link would take some of the weight.
5. **Carried over from v1:**
   - The E-015 motor-socket cable.
   - The 1S3P battery wiring with a protection board.
   - Mirrored servo directions in firmware.
   - A wheel-stall cut-out.

## 8. Files

- `fusion_wl2/`: `wl2_common.py` (layout and placement; `HIP_Y` sets the hip position), `v0_new_doc.py`, `v1_body.py`, `v2_legs.py`, `v3_joints.py`, `v3b_slim_links.py`, `v4_export.py`, `v4b_views.py`, and `urdf_src/` (mass properties, meshes and transforms for the URDF). The scripts now build rev 1 (document "RoboCore Wheel-Leg Bot v2.1"). `fusion_wl2/rev0/` keeps the rev 0 logs and export.
- `export/wheel_leg_v2/`: printable STLs (rev 1).
- `renders/wlv2_*.png`: the views and the pose strip (rev 1); `renders/wlv2_hips_back_before_after.png`; rev 0 views in `renders/wlv2_rev0/`.
