# Wheel-leg bot v2, rev 3: the leg from Fred's video (2026-11-12)

Fusion document **"RoboCore Wheel-Leg Bot v2.1"** (same document, same name). The rev 1 state is kept as version 18 ("BASELINE rev 1"). Rev 3 is the latest version ("R3j").

## What Fred asked for

- Take the self-balancing robot in the direction of his video and sketch.
- Keep the parallelogram and improve how the pivots are supported (bearings), how the servo drives the linkage, and how the frame joins the pivots to the motor and wheel.
- Keep the existing parts (batteries, battery holder, board, motors, wheels, MG90S servos) and reuse hardware from the RoboCore projects.
- Check the lowest, middle and highest positions.
- Leave simulation and formal topology optimisation for later.

How it got here:
1. **Rev 2**, a ribbed truss frame taken from the lower drawing of the sketch, was built first. Fred stopped it: "follow the design in the video please. I don't like what you've made".
2. **Fred's choices for rev 3:**
   - links: "Video look, 45 mm links"
   - body height: "+48 mm, like the video"
   - resting: "Lean back on a rear skid"
   - servos: "the servos can stick out", then "stick out a little bit I meant"

## How I read the references

**Video:** an animated robot with:
- an orange cube body and a board on top;
- on each side, a round horn disc at the front-top of the body side;
- two parallel dark bars running back to a flat leg plate with a round hole;
- the plate dropping from the knee pivots at its rear edge to a box round the lower part of an upright motor (can and green encoder sticking out of the top);
- the wheel outboard of the box.

The body sits high, above the wheels. The overlays show heights of 125–176 mm, crouch/stand, lean-to-drive, inner-leg-shortens cornering and independent legs.

**Sketch (top drawing):** the same mechanism seen from the side:
- "Servo joint" and "Joint (ball bearing)" on one vertical line on the body;
- two links to "Ball bearing joint (1)" and "(2)" on a triangular "frame";
- that frame reaches down to an I-shaped part with the axle hole at the bottom, which I read as the upright motor.

The lower drawing, "topology optimised frame for the hips", is a ribbed version of that frame. Rev 2 followed it; rev 3 follows the video's plain plate with one round hole.

**Measured from the video:** pivot positions relative to the wheel in a side frame (picture: `renders/video_reading_side.png`). The links come out at about **65–95 mm** (two to three times ours). The pivot spacing is about 23–34 mm. Which value applies depends on whether the scale is taken from the wheel, the body or the motor; the video's proportions don't match our parts exactly.

**Assumed:**
- The video's grey motor stands in for our red DG01D-E.
- The labelled height is roughly the board or hip height.

## What changed (rev 1 → rev 3)

| | Rev 1 | Rev 3 |
|---|---|---|
| Links | 32 mm, pointing forward to a shin box under the knees | **45 mm, pointing back** to a leg plate behind the hips |
| Wheel position | under the knees | **15 mm behind the hip axis**, under the body (centre of mass ~3 mm ahead of the axle at mid travel) |
| Body height on the wheels | — | **48 mm higher**: board top 139 / 168 / 197 mm at −40° / 0° / +40° (rev 1: 94 / 120 / 147) |
| Leg travel | −55° to +57° | **−40° to +40°**. Video: ±16° with its long links; ±40° with 45 mm links gives 58 mm of height change, the video shows 51 mm |
| Crank | plain arm on the horn | **round horn disc** (Ø21, five holes, screw access in the middle) over Fred's 1-spork MG90S horn, with a 45 mm bar to the knee |
| Servo mounting | inside the body, behind a skin, on two printed brackets per side | **case shows 4.5 mm through the side wall**: tabs against the wall's inside face, M2×6 from inside; the brackets are gone. Turned end for end so the case is behind the horn, as in the video |
| Lower hip pivot O2 | printed journal in a 7.4 mm hole | **683ZZ in the rocker hub** on an **orange Ø10 stub axle** from the body; M3×14 from outside (head flush), M3 nut in a hex trap on the inside |
| Knees K1, K2 | printed pins in 7.4 mm holes (0.4 mm play) | **683ZZ in the leg plate bosses**; M3×10 through the inner ring into an insert in the link. A 4.6 mm printed standoff clamps only the inner ring, and a 1 mm lip holds the outer ring |
| Shin / leg frame | closed box round the whole motor | **leg plate** (3.5 mm) from the knee bosses down to a **motor box** round the gearbox (front, back and bottom walls; open top so the can and encoder stick out). Round lightening hole Ø13.4, window behind the gearbox, two pads with inserts for the motor's own M3×25 screws |
| Resting | level on two 8 mm feet at −55° | **leans back 32.5° onto one rear skid** at −40° |
| Track | wheels to ±84.7 mm | wheels to ±90.5 mm (legs 5.8 mm further out because of the servo) |
| Colours | black body, orange links | **orange body, dark legs** (video) |

## Reused parts

- **Kept unchanged:**
  - battery holder (3×18650) and battery tray;
  - deck and RoboCore V2 board with their screws;
  - both red DG01D-E motors, wheels and TPU tyres;
  - Fred's linked "Assembly Micro Servo MG90S" (the black RoboCore servo) and "MG90S Servo Horn (1 spork)".
- **From the RoboCore V3 hardware library (`mech/robot_v3/hardware/step`):**
  - 683ZZ bearings
  - ISO 7380 M3 button screws (×10, ×14, ×25)
  - M3 heat-set inserts 4×5
  - ISO 4032 M3 nuts
  - ISO 7045 M2×6 pan screws

  All are in the bought packs except the plain M3 nut, which is the hex-nut pack from the 2026-11-02 quote.
- **Hardware per robot:**
  - 6 × 683ZZ
  - 4 × M3×10 (knee axles) + 4 × M3×10 (deck) + 2 × M3×10 (skid)
  - 2 × M3×14 (O2 axles), 2 × M3 nuts
  - 4 × M3×25 (motors)
  - 14 × M3 inserts
  - 12 × M2×6 (4 horn, 4 tab, 4 board)
  - 2 × MG90S kit horn screws
- **Removed against rev 1:**
  - 4 servo brackets, 4 printed pivot pins, 2 rocker caps
  - 4 × M3×10 and 4 inserts for the brackets
  - the kit tab screws

## Checked in the model (measured)

- **Collision sweep:** both legs at −40, −30, −20, −10, 0, +10, +20, +30, +40°.
  - No overlaps between links, leg plates, motors, wheels, body, servos, skid and hardware.
  - Closest crank-to-rocker gap is 1.09 mm, at −40°. The horn disc is what limits the low end: the rocker would meet it near −42.6°.
  - The links clear the body and the servo cases by 0.4 mm or more throughout.
- **Bearing alignment:** every Fusion joint was created on the bearing pocket faces. The axes run through:
  - O1 (y 9, z 66)
  - O2 (y 9, z 44)
  - K1 (y −36, z 66)
  - K2 (y −36, z 44)
  - wheel (y −6, z −8)

  The closed loops solve at every angle, and both legs move together.
- **Fits:**
  - Cage rib tops and motor pads sit 0.2 mm off the gearbox face.
  - Standoffs pass through the 5.4 mm lip holes with 0.4 mm all round.
  - The O2 M3×14 runs 1.15 mm past its nut.
  - The servo touches the wall only at the tabs.
  - The thread-forming M2 and kit screws overlap their pilots by design.
- **Mass and balance (static, not a simulation):** volumes × the V4 densities, fixed masses for the bought parts, 14 g of wires lumped. Total 540.6 g (rev 1: 544).

  | Leg angle | CoM above axle | CoM ahead of axle | Balance lean | Hip servo hold |
  |---|---|---|---|---|
  | −40° (lowest) | 45 mm | −4.4 mm | −5.5° | 0.063 N·m |
  | −20° | 55 mm | +1.0 mm | +1.0° | 0.077 N·m |
  | 0° (middle) | 65 mm | +2.8 mm | +2.5° | 0.082 N·m |
  | +20° | 76 mm | +1.0 mm | +0.7° | 0.077 N·m |
  | +40° (highest) | 85 mm | −4.4 mm | −3.0° | 0.063 N·m |

  - **Comparison with rev 1:** rev 1's leans ran from +0.6° at −30° to +5.7° at 0° and −7.1° at +55°, with the CoM 23–50 mm above the axle.
  - **Servo load:** the hold is about 40% of the MG90S stall torque (about 0.2 N·m). The video's link length would need 0.13–0.18 N·m.
- **Parking:** at −40° the robot tips back 32.5° until the skid tip touches. The next closest parts are the motor box bottoms (16.1 mm off the ground) and the body's rear bottom edge (21.8 mm).
- **Screw access from outside, wheels on:** the knee screws, the O2 screws and the horn centre screw (through the disc) are all outside the 40 mm tyre radius, so no wheel has to come off for them. The motor's M3×25 still sit under the wheel, as in rev 1.

## Assumptions and things still to check

- **Link length:** 45 mm is a compromise between the video look and the MG90S. The bars are shorter than in the video, so the leg plates sit over the rear half of the body instead of behind it.
- **Servo spline load:** the crank hangs on the servo spline with no outboard bearing; the motor box sweeps over that space. The 683ZZ pivots take everything else. The MG90S output now carries the crank's side load (a few newtons). Watch for play there.
- **Printed bearing pockets:** they are 7.0 mm. Print a test piece and tune for a light press.
- **Servo mounting:** the M2×6 tab screws go in from inside the body. Fit the first servo before the second one and use a stubby screwdriver; there is about 57 mm between the two tab faces.
- **Wiring:** the motor encoder sits 64 mm above the axle. At mid travel it is at the body's lower half, outboard. The cable needs about 80 mm with a loop to reach the board, plus about 30 mm of extra slack for the highest pose. The servo cables now leave at the rear end of each case, inside the body, toward the tray notches. Not yet routed in CAD.
- **Balance:** the static leans above are small. The higher centre of mass (65 mm above the axle at mid) makes the robot slower to fall but needs more wheel torque to catch big leans. This, the lowest driving height and the parking behaviour need the URDF/MuJoCo rebuild, which is left for the simulation stage as Fred asked.
- **Video features not modelled:** the motor colour (ours is the real red DG01D-E) and the video's taller body proportions.

## Pictures (`renders/`)

| File | What it shows |
|---|---|
| `wl_r3_poses_strip.png` | lowest, middle, highest and parked, side view |
| `wl_r3_mid_iso.png` | front 3/4 view (compare with the video) |
| `wl_r3_mid_rear_iso.png` | rear 3/4 view with the skid |
| `wl_r3_mid_front.png` | front view: track width and leg layering |
| `wl_r3_leg_detail.png` | leg without the wheel: motor box, plate, bearing bosses |
| `wl_r3_hip_closeup.png` | horn disc, bars, knee screws, O2 stub axle |
| `wl_r3_low_iso.png` | lowest pose, 3/4 view |
| `wl_r3_high_iso.png` | highest pose, 3/4 view |
| `wl_r3_parked_iso.png` | parked, 3/4 view |
| `video_reading_side.png` | the pivots read from the video |
| `r3_height_compare.png` | the body-height choice |

## Files

- **Printable STLs (`export/wheel_leg_v2/rev3/`):**
  - body frame, rear skid, leg plate R and leg plate L
  - crank ×2, rocker ×2
  - battery tray, deck
  - wheel ×2, TPU tyre ×2

  The rev 1 STLs stay in `export/wheel_leg_v2/`.
- **Scripts (`fusion_wl2/`):** `r3_common.py` holds the final geometry. Stages:
  - `r3a_reset` → `r3b_body` → `r3c_legs`: built with the first rev 3 constants (body +25 mm, servos inside behind a window).
  - `r3d_update`: body +48 mm, servos out, skid.
  - `r3f_inset`: servos only 4.5 mm out.
  - `r3g_fix`: re-applies the move-in that `r3f` lost.
  - `r3e_joints`: joints and sweep.
  - `r3h_views`: mass, parking, STLs.
  - `r3i_views`: final pictures.
  - Logs in `fusion_wl2/logs/r3*.log`. Mass table: `logs/r3h_mass.json`.
- **Rev 2 (rejected ribbed truss):** Fusion versions "R2a" to "R2d4", scripts `r2*.py`.

## Topology-optimised look (2026-11-12, latest Fusion version "R3n")

Fred: "Now give it a topology optimized look".

This is a look drawn by hand along the load paths, not a solver result; a formal optimisation study is still for the simulation stage. The pivots, bearing stacks, inserts, motor pads and all other parts are unchanged.

### What changed
- **Crank:**
  - the horn disc stays;
  - the bar is now waisted (concave sides), from 8.4 mm half-width at the disc to 5.2 mm at the knee;
  - a teardrop void runs from 21 to 39 mm along it;
  - the knee boss is r 5.
- **Rocker:**
  - waisted bar with a slot void;
  - hub r 6 round the 683ZZ, knee boss r 5.
- **Leg plate:**
  - a curved arm from the knee bearing bosses down to the motor box, with two organic voids (a slot by the knees and a long teardrop down the arm);
  - an arched window in the box's inner wall between the motor pads;
  - lens-shaped windows in the front, back and bottom walls of the box.
- **Edges:** 1 mm fillets on all outer faces, which are the top faces when printed flat. The bed faces stay sharp for printing.
- **Point lists:** the `TO_*` constants in `fusion_wl2/r3_common.py`. They were checked offline before building:
  - webs of 2.3 mm or more to the bearing bosses;
  - 2.8 mm or more to the outlines, motor box walls and pads;
  - link rails 3.5 mm (crank) and 2.7 mm (rocker);
  - the plate's top edge kept below the motor encoder.

### Checks
- **Collision sweep at −40…+40°:** no overlaps. The closest crank-to-rocker gap is now 2.02 mm at −40° (plain rev 3: 1.09 mm), because the links are slimmer where they pass each other. The links clear the body and servos by 0.4 mm or more.
- **Mass:** 533.7 g (plain rev 3: 540.6 g). Both leg plates together are 23.6 g (was 28.6), the cranks 6.0 g (was 7.2) and the rockers 3.8 g (was 4.6).
- **Balance and servo load:** essentially unchanged. Lean −5.5° … +2.5°, centre of mass 65.7 mm above the axle at mid travel, hip servo hold 0.082 N·m.

### Still to check
- The thinnest parts are the rocker rails (2.7 mm × 6 mm) and the 2.5–3 mm webs round the plate voids. They are fine for a 0.5 kg robot by hand estimate, but a test print and the later optimisation study should confirm them.

### Files
- **STLs:** `export/wheel_leg_v2/rev3_to/` (crank ×2, rocker ×2, leg plate R and L). The body, skid, tray, deck, wheels and tyres are unchanged; take those from `rev3/`.
- **Views:** `renders/wl_r3to_*.png`, including `wl_r3to_before_after.png` and `wl_r3to_leg_side_nowheel_nomotor.png`.
- **Scripts:** `r3k_to_look.py`, the joints rerun in `r3e_joints.py`, views in `r3l_views.py`, mass and STLs in `r3m_mass_stl.py`. Mass table: `logs/r3m_mass.json`.

## Topology-optimised body (2026-11-12, latest Fusion version "R3s")

Fred: "How about the box?", then "The orange body".

Added to the existing body frame as features, so the joints and the other parts are unchanged.

### What changed
- **Front panel recess:** filled, so the front face is flat.
- **Windows:** organic windows cut through the body:
  - side walls: 6 per wall, around the servo cut-out and the O2 stub axle;
  - end walls: 5 per wall (a tall centre window, plus two above and two below the tray ledges);
  - floor: a larger centre window that contains the old one, plus four small side slots.
- **Edges:** 1 mm fillets on the outer edges of the windows.
- **Point lists:** `TO_BODY_SIDE`, `TO_BODY_END` and `TO_BODY_FLOOR` in `fusion_wl2/r3_common.py`.

### What was kept solid
Each keep-out zone has a margin of at least 3 mm built in, and every window stays at least 1.1 mm beyond it:
- the servo cut-outs and tab screws;
- the O2 stub axles and nut traps;
- a 7 mm rim under the deck and a 4 mm rim above the floor;
- the end-wall corners, the tray ledges and the deck screw inserts;
- the skid screws.

The webs between windows are at least 3.2 mm.

### Printing
The body prints standing on its floor. Every wall window has a pointed top: the bridge 1 mm below the apex is 1.3–1.5 mm on most windows and 3.4 mm at most, so no supports are needed.

### Checks
- **Clashes:** none with the servos, battery holder, tray, deck, board, links, skid or bearings. The thread-forming screws overlapping their pilots is by design.
- **Mass:** the body shell goes from 118.3 to 89.4 cm³ (90.3 g → 68.2 g). The whole robot is now 511.6 g.
- **Balance:** lean −5.2° … +2.6°, centre of mass 65.6 mm above the axle at mid travel.
- **Servo load:** hip hold 0.077 N·m.

### Notes
- The 3×18650 holder and cells can now be seen, and touched, through the side and end windows.
- The servo cables gain extra exits at the rear.
- Stiffness relies more on the deck being screwed on: the box is open-topped, and the deck closes it.

### Files
- **STL:** `export/wheel_leg_v2/rev3_to/WL2r3to_Body_frame.stl`
- **Views:** `renders/wl_r3tob_*.png`, including `wl_r3tob_before_after.png`
- **Script:** `fusion_wl2/r3p_body_to.py`
- **Mass table:** `logs/r3r_mass.json`

## Body restyled in the RoboCore design language (2026-11-12, latest Fusion version "R3w"; replaces the organic body)

Fred: "I don't like the pattern you've made. please reference the robocore design aesthetics of it's chassis and robotic gripper ... The orange box kinda of looks like a Hindu temple or something".

### The RoboCore V3 language (from the gripper jaws, the white gripper bracket and the navy chassis frames)
- Rimmed rectangular bays, each split by one straight diagonal rib into two triangular pockets (the "N" panels on the gripper jaws).
- Small corner radii, crisp straight edges.
- Long stadium slots in the links.

### What changed
- **Removed:** the organic windows and their fillets (stage R3p). The filled front face stays, and the floor is back to its original rounded-rectangle window.
- **New recessed triangular pockets:** two per bay, with a 3 mm diagonal rib and r 1.2 corners.
  - Side walls: 5 bays per wall, 2.0 mm deep (the walls are 4 mm). The diagonals point at the servo mount, the load centre.
  - End walls: 4 bays per wall, 3.0 mm deep (the walls are 7 mm). The diagonals form a diamond.
- **Why recessed rather than cut through:** the battery stays covered, and the walls print upright without supports.

### Checks
- **Clashes:** none with the servos, holder, tray, deck, links or skid.
- **Mass:** body shell 77.0 g (organic version 68.2 g; plain body 90.3 g). Robot 520.4 g.
- **Balance and servo load:** unchanged; hip hold 0.079 N·m.

### Files
- **STL:** `export/wheel_leg_v2/rev3_to/WL2r3rc_Body_frame_RoboCore_bays.stl`. Use this instead of `WL2r3to_Body_frame.stl`.
- **Views:** `renders/wl_r3rc_*.png`, including the comparison `wl_r3rc_vs_robocore.png`.
- **Script:** `fusion_wl2/r3t_body_rc.py`.
- **Not restyled yet:** the legs still have the organic look. They can be moved to the same language (stadium slots in the links, triangular pockets in the leg plate) if Fred wants.

## Simulation phase (2026-11-12)

Fred: "let's go ahead with the next phase".

### Model
- **Built:** the URDF and MuJoCo model of the current CAD, `urdf/robocore_wheel_leg_v3/`. The export comes from `fusion_wl2/r3x_urdf_export.py`, the model from `urdf/build_urdf_v3.py`, and its checks are in `urdf/build_log_v3.txt`.
- **Viewer:** `view.py` drives v3 by default.

### Results
- **Mass and parallelogram:** 521 g, and the parallelogram is reproduced exactly.
- **Balance and pushes:** the reference controller balances it at every height from −40 to +40°, and it survives 2.5 N pushes.
- **Height changes:** works while balancing; the body pitch stays at 6.5° or less.
- **Hip servo load:** 0.08–0.10 N·m while balancing and 0.093 N·m with the wheels jammed. That is about half the MG90S rating, a little above the static estimate of 0.079 because of the dynamics.

### Design change from the simulation: tail skid
- **Problem:** the straight skid let the robot roll right over onto its back when the motors were cut. The centre of mass was only 8 mm ahead of the contact and about 80 mm up.
- **Fix:** an angled tail with its tip at y −55, z 6, about 2.5 mm behind the body (Fusion "R3z", `fusion_wl2/r3z_skid_tail.py`).
- **Result:**
  - it now parks at −24° from a plain motor cut, and stands up again;
  - the tip clears the floor by 30 mm at the lowest pose;
  - the tail STL comes from the Fusion model; it was not re-exported to `rev3_to` yet.

### Next
- **Formal topology optimisation of the leg plate:** use the joint loads from these simulations (pushes, jammed wheels, height ramps) as the load cases.
- **RL:** the ML chat to retrain on v3.
