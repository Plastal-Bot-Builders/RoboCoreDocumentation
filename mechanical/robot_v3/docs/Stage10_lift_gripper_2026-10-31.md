# RoboCore — Stage 10: servo lift + geared gripper on the tray copy (2026-10-31)

Fred: "find the model called tray … implement a robotic lift and gripper mechanism for drag and drop kind of functions.
Make reference to the gripper on this robot arm on the reference images. You can use the middle section that has two
upright structures, with a platform in the middle and with a built in platform for ultrasonic sensor. You can follow
the design aesthetics that the tray model has." — then: "The tray you will find in view is what I need you to work on.
The name is Ultrasonic housing."

Target: the visible tray copy = component **"Ultrasonic housing(Mirror)"**, body **"Ultrasonic housing"** (Fred's
mirror copy of the tray with the integrated sonar housing, centred at world **x −225.6**). Everything below uses
xr = x − (−225.6), y forward, z up (ground z 0). Scripts: `stage10_lift/s10_build.py` (steps a, b1, b2, c),
`stage10_lift/s10_verify.py` (read-only sweep); hardware STEP additions `hardware/tools/gen_hardware_stage10.py`.

## Measured interfaces on the tray copy (read-only, before building)

| Feature | Value |
|---|---|
| Uprights | 4 mm plates xr ±(23.5..27.5), 47 mm clear between them, top z 85 |
| Driven pivot P1 | (y 64, z 77): Ø5.3 bores + Ø8.1 × 2.65 MR85ZZ pockets on both outer faces (Stage 09b layout) |
| Upright front column | solid y 60..69.8 for z 47..71.5 (triangular opening behind it) |
| "Platform in the middle" | sloped cross beam between the uprights, flat top **z 64.73, y 47.5..56.4**, front face y 56.4 |
| Sonar housing (built in) | front face y 82.5, top z 52 (y 69.3..76.5) chamfered to (y 82, z 44), eyes Ø16.6 at xr ±13, z 33.5 |

## Concept (reference: the blue robot's arm in Fred's four photos)

* **Lift = parallel four-bar.** A servo-driven yoke on P1 and two follower links on a new lower pivot **P2 (y 64.9,
  z 59)**, 18 mm below P1. Links are 66 mm long, so the gripper head translates on an arc and **stays level**: what it
  carries never tips (the photos' arm works the same way).
* **Gripper = two jaws on vertical pivots, coupled by spur gears**, servo on top of the head driving one jaw directly
  (as in the photos: servo on the head, gear teeth under it, C-shaped claws with black pads).
* **Aesthetic = the tray's:** 4 mm PETG plates, round lugs on every pivot, chamfered polygon / hex-slot windows,
  triangle truss pockets on the jaws.

## Geometry

| Item | Value |
|---|---|
| Lift range | θ −50° (floor) … +40° (carry/drop); servo travel 90° |
| Head pivots | H1 = P1 + 66·(cos θ, sin θ); H2 = H1 + (0.9, −18) |
| Floor pose −50° | jaw/head bottoms at z ≈ 2.4, jaws reach y ≈ 106…172 (nose at y 86) |
| Carry pose +40° | jaw bottoms at z ≈ 95 — above the 85 mm chassis top, drops into a bin < 90 mm |
| Jaws | pivots xr ±10, y′ 19 from H1; gears m 1.25, z 16, PD 20, 20° PA, backlash 0.08 per flank; 28 mm tall fingers |
| Jaw stroke | pads 30 mm apart in the built pose; close fully at +18…20°, open to ≈ 66 mm at −25° (servo ±, 1:1) |

## Parts (all in "Stage 10 Lift + gripper (tray copy)")

| Part | Notes |
|---|---|
| Lift servo cradle (PETG) | base block on the platform top (2 × M3×10 button, counterbored, thread-forming into new Ø2.5 pilots) + U-plate for the MG90S tabs (same plate plane x 2.75..6.75 as the Stage 09b bridge; M2×6 into Ø1.7 pilots); front post rests on the sonar housing top |
| Lift arm (driven yoke) | cheeks xr −23..−19 (dowel side) and 15.8..19.8 (horn side), cross-member at 30–37 mm from P1; banana-shaped lower edge for clearance over the sonar housing at −50° |
| Lift link L / R (followers) | outside the uprights, xr ±(28..32), Ø3.3 pivots, hex-slot window |
| Gripper head | side plates xr ±(23.6..27.6), servo deck z′ 14..17, bottom pivot plate z′ −24..−20.5, back wall, left jaw boss, nut pocket |
| Jaw R / Jaw L | finger wall + hub + integrated spur gear; R carries the servo horn, L runs on an M3×40 axle |
| Jaw pad L / R | 2 mm TPU 95A on the finger inner faces |

## Tray copy changes (append-only, 2 features, saved "Stage 10a …")

* `Stage 10a cut: lift follower pivot holes d3.4` — through both uprights at (y 64.9, z 59): −72.6 mm³ (= expected).
* `Stage 10a cut: lift cradle pilot holes d2.5 x 8` — into the platform top at xr −13 / −4, y 52: −78.5 mm³ (= expected).

## Hardware

MG90S ×2 (lift + gripper), MR85ZZ ×2 + dowel 5×10 + printed shoulder sleeve + M2×20 (the Stage 09 shoulder, reused),
MG90S horns ×2 with M2×6 screws, M3×14 button ×5 + M3×18 ×1 + M3 nyloc ×6 (pivots P2, H1, H2), M3×10 button ×2
(cradle), M3×40 button + ISO 4032 nut (left jaw axle), M2×6 ×4 (servo tabs), M2×4 (gripper horn centre screw).
New STEP models generated for M3×14 / M3×18 / M3×40 button and the M3 nyloc.

## Saves (RoboCore V3 Robot)

"Stage 10a …" (tray cuts) → "Stage 10b1 …" (cradle, yoke, links) → "Stage 10b2 …" (head, jaws, pads) → "Stage 10c …"
(hardware) → "Stage 10c v2 …" (servo poses fixed) → **"Stage 10 final: four-bar servo lift + geared gripper on the tray
copy, sweep −50..+40 clash-free, parts shown at theta 0"** (timeline 2317). No timeline warnings in anything added.
Parts are shown at θ = 0 (links level). `stage10_lift/s10_pose.py` moves everything to any (θ, jaw angle) for
pictures and `restore()` puts it back (build transforms kept in `s10_pose_saved.json`).

## Verification (`s10_verify_results.txt`, read-only temporary-body sweep)

| Check | Result |
|---|---|
| Lift sweep −50, −25, 0, +20, +40° | no clash between yoke / links / head+jaws and the tray copy, cradle, lift servo or each other; only designed contacts (dowel/sleeve in the bearings, screws in their bores, nylocs seated, horn on the spline 0.05 mm³) |
| Yoke over the sonar housing | 2.83 mm at −50°, 1.89 at −52°, 0.46 at −55° (top edge y 76.5, z 52) |
| Floor contact | jaws and head bottom at z 2.4 at −50°; they would touch the floor at ≈ −53°, before the yoke reaches the housing — the floor is the hard stop |
| Side gaps | yoke cheek / follower link to the upright faces 0.5; yoke to the lift servo 0.67; yoke to cradle 3.96; follower to head 0.4 |
| Jaw sweep −25 … +18° | gears never clash (0.15 mm backlash throughout); pads 2.6 mm apart at +18°; jaws 0.3 from the head plates |
| Head vs chassis | > 16 mm everywhere in the range (nothing within 3 mm) |

The only "clashes" the script flags are artefacts: the gripper-horn screws are classed with the head while the jaw
turns (they actually turn with Jaw R).

## Loads (estimates)

Head + jaws + pads + gripper servo ≈ 57 g, links ≈ 15 g. Worst case (θ 0, 30 g object) ≈ 0.09 N·m ≈ 0.9 kg·cm on the
lift servo, about half the MG90S stall torque (1.8 kg·cm at 4.8 V). Keep the payload under ≈ 50 g, or add a return
spring. Grip: 1:1 gears, pads 30–44 mm from the jaw axes → roughly 4–5 N per pad at stall.

## Assembly order

1. Bearings into the upright pockets; cradle onto the platform (2 × M3×10 from above, counterbored).
2. Lift servo dropped into the cradle U-plate, 2 × M2×6 through the tabs (driver reaches from behind the uprights).
3. Yoke between the uprights: horn on the spline and screwed to the right cheek (2 × M2×6 from outside), dowel pressed
   through the left bearing into the left cheek, sleeve + M2×20 from outside on the right.
4. Follower links on M3×14 + nyloc at P2 (nyloc inside, snug, not clamped).
5. Head: jaws in (left on the M3×40 axle from below, nut in the top pocket; right jaw with the horn already screwed on),
   gripper servo dropped into the deck slot onto the horn, centre screw from below through the right jaw bore, 2 × M2×6
   tab screws. Then the head onto the yoke (H1) and links (H2) with M3×14 / M3×18 + nylocs.

## Printing notes / open points

* Jaws: print upside down (gear face on the bed — the gear, hub and finger tops are one flat face).
* Cradle: print on the U-plate's outer face (x 6.75 side down); the front post reaches below the base block.
* Yoke: a U-shape — needs support under one cheek in any orientation; if that prints badly, split into two cheeks + a
  screwed cross-member (DFMA follow-up).
* Head: deck-down print needs support under the bottom plate (47 mm span between the side plates).
* Pads: TPU 95A glued (CA), or replace with O-rings like the reference robot.
* Firmware limits: lift −50 … +40°, jaws −25 … +18° from the built pose. The lowered gripper sits in front of the sonar
  eyes (sonar is only usable with the arm at θ ≥ 0).
* Not modelled: servo cables (gripper lead runs back along the yoke), joints / rigid groups (parts do not move when
  dragged in Fusion yet).
* The original Tray, the old Stage 07/09 arm and every other V3 part are untouched; Stage 10 parts sit only on the copy.

Views: `renders/stage10_floor_pose_iso.png`, `stage10_floor_pose_side.png`, `stage10_carry_pose_iso.png`,
`stage10_carry_pose_side.png`, `stage10_gripper_gears_build_pose.png`.

## Rev 2 + rev 3 (same day, Fred's review)

Fred: put the blue (driven) arm "on the outside instead to maintain the look the one at the bottom has", and move
the lift servo "slightly towards the right so that it's closer to the joint". Scripts `stage10_lift/s10_rev2.py`,
`s10_rev3.py`; final save **"Stage 10 rev3 final: outer driven arms, lift servo +3 mm, slim links; sweep −50..+40
clash-free (links 1.38 mm at −50)"** (timeline 2336). Sweep log `s10_verify_results_rev3.txt`.

| Change | Detail |
|---|---|
| Driven arm outside | inside yoke deleted; new **Lift arm L / R (driven)** = plain links in the same plane as the followers (xr ±28..32), same outline and hex window. Left arm: 5×10 dowel pressed in, runs in the left MR85ZZ (dowel now x −32..−22). Right arm: D-hole on the drive hub |
| Drive hub (new, PETG) | lever screwed to the servo horn inside (2 × M2×6 in Ø4.4 × 1.7 counterbores), Ø5.0 journal through the right MR85ZZ, D-key (flat at 2.0) into Lift arm R, held by M2×6 + DIN 9021 M2 washer; horn now has its own M2×4 centre screw. Replaces the shoulder sleeve + M2×20 |
| Head | right H1 spacer boss removed; H1 screws now from outside like H2 (M3×14 + nyloc inside the head plates); M3×18 dropped |
| Lift servo +3 mm | servo, horn, horn/centre/tab screws +3 mm in x; cradle U-plate +3 mm, base block widened to x 9.75 (its M3 holes and the tray-copy pilots unchanged); hub lever now x 18.8..22.8, 0.7 mm from the upright, horn screw heads 0.8 mm |
| Slimmer links | all four links: lugs r 6 → 5.5, bars 9 → 8 mm. Arm-to-link clearance (same plane) at the floor pose −50°: 0.38 → **1.38 mm**; 0.61 mm at −53° where the jaws are already on the floor, so the links never touch |

Rev 3 sweep: no clashes anywhere from −53° to +40°; only designed contacts (journal and dowel in the bearings, horn on
the spline, screws in their bores). Views: `renders/stage10_rev3_floor_pose_iso.png`, `stage10_rev3_rear_view.png`.

Servo horn: Fred added "MG90S Servo Horn (1 spork)" (and "HS-805 Servo Horn B") to the RoboCore V2 folder; inserting
either into V3 failed repeatedly with "failed to download file" (Fusion cloud) — still to swap in for the simplified
SG90 horn copies on both servos.

## Review of Fred's manual edits (2026-11-01, unsaved, timeline 2336–2340)

| Edit | Finding |
|---|---|
| Rigid Group 1 (MG90S:3 + its 10 sub-parts) | fine — keeps the servo model's loose bodies together |
| Lift servo + cradle + 2 tab screws moved **+9 mm** (total +12) | servo case now x −6.3..22.2 (1.3 mm from the right upright), spline x 12.0..26.2. The horn, its screws, the centre screw and the drive hub were not moved → the servo now overlaps them (case × hub 269 mm³, × horn 92 mm³; spline through the hub 80 mm³). Cradle front post now hits the horn (27 mm³), horn screws and the P2 screw tip; cradle screw holes now at xr −4 / +5 but the tray-copy pilots are at −13 / −4 (one screw has no pilot) |
| Sketch124 on the left upright's outer face | a −3 mm offset of the upright/housing outline and of its windows (13 offset dimensions = 3 mm) — the start of a framed "rim" look |
| Extrude51 (cut −59 mm) and Extrude52 (cut −6 mm) | both use only profile 9 — the 4 mm strip in the middle of the sloped back strut — and both fail "No target body", so nothing has changed. If they computed: 51 would slot that strip through the left upright, the whole platform beam (under the servo cradle) and the right upright; 52 through the left upright and 2 mm into the platform. Behind that strip the platform beam joins the upright, so a through-cut there can never look open |

Views: `renders/stage10_review_fred_offset_sketch_left_upright.png`, `stage10_review_servo_moved_12mm_top.png`.

## Rev 4 (2026-11-01): direct-drive lift joint, servo cradle merged into the tray

Fred: keep the servo where he moved it (against the right upright), "remove the horn and find a way we can connect it
directly into the hole … less components and less connections", and merge the servo holder into the tray.
Script `stage10_lift/s10_rev4.py`. Saves: checkpoint with Fred's edits → "Stage 10 rev4a …" → "Stage 10 rev4 …" →
**"Stage 10 rev4 final: direct-drive lift joint …, servo cradle merged into the tray copy; sweep clean"**.

| Change | Detail |
|---|---|
| Direct drive | **Lift arm R** got a Ø9 boss (x 22.5..32) that runs in a new **Ø9.4 hole through the right upright** (plain bearing, 0.2 mm radial clearance, takes the arm's side load) and has a **Ø4.6 × 3.9 press socket** that goes straight onto the MG90S spline (Ø4.9 — the metal spline cuts its own teeth); **M2×10 + DIN 9021 washer** from outside into the spline screw hole. Boss end 0.33 mm from the servo case |
| Removed (9 parts) | lift servo horn, printed drive hub, right MR85ZZ bearing, 2 horn screws, horn centre screw, hub retaining screw, 2 cradle M3×10 screws |
| Cradle merged | M3 holes deleted, 0.2 mm feet into the platform top and the sonar-housing top, then **Combine** (join) into the tray-copy body (still one body, +3.23 cm³); empty component kept (renamed "… merged into the tray copy - empty") because the Combine references it. Tray pilots for the old cradle screws deleted (filled). Relief Ø7 in the merged gusset for the right P2 screw tip (0.2 mm) |
| Kept | left side: 5×10 dowel in Lift arm L running in the left MR85ZZ; servo tab screws M2×6 into the merged plate; Fred's Rigid Group 1 and his sketch |

Checks (`s10_verify_results_rev4.txt` + targeted): sweep −53…+40° clean (arm/link 1.38 mm at −50°); spline press
overlap 5.1 mm³ (designed); servo tabs 0.08 mm from the merged plate. Views `renders/stage10_rev4_floor_pose_iso.png`,
`stage10_rev4_servo_merged_cradle.png`.

Assembly order now: servo dropped into the merged U-plate shifted 2.7 mm left, slid right until the spline enters the
Ø9.4 hole, 2 × M2×6 tab screws; then Lift arm R pressed on from outside (boss through the hole onto the spline) and
the M2×10 + washer; left arm with the dowel through the left bearing as before.

Lesson (Fusion): instances placed with `addExistingComponent` are "CopyPaste" items pasted from the previous instance
— deleting one deletes its later copies; record the keepers first and re-create the ones that vanish (done in
`restore_keepers`). Fred's Extrude51/52 still fail ("No target body") and do nothing.

## Rev 5 (2026-11-01): framed uprights

Fred: yes to replacing his two failing cuts with a 1 mm recess based on his 3 mm offset. Done in `stage10_lift/
s10_rev5.py` with `s10_panels.py`: the outer-face loops of both uprights were read from Fusion, shrunk 3 mm with
shapely (mitred), and the resulting panels (`upright_panels.json`, plan `renders/stage10_upright_recess_plan.png`)
cut 1 mm deep on each outer face. A 3 mm rim stays round the outline, every window, the left bearing pocket / right
drive hole and both P2 holes, so the bearing seat and the link pivot faces keep full depth.

| Side | Panels | Removed |
|---|---|---|
| Left | strut 170.9 mm² + housing side / front column 314.4 mm² | 485.1 mm³ |
| Right | 163.9 + 314.4 mm² | 478.3 mm³ |

Extrude51 / Extrude52 deleted; Fred's Sketch124 kept but hidden. No timeline warnings. Save **"Stage 10 rev5: framed
uprights …"**. View `renders/stage10_rev5_framed_upright_right.png`.

## Joints (2026-11-01): lift and jaws draggable

Script `stage10_lift/s10_joints.py` (steps j1–j3). Final save **"Stage 10 joints final: lift + jaws draggable …"**.

| Item | Detail |
|---|---|
| Ground | tray copy ("Ultrasonic housing(Mirror):1") grounded |
| Rigid groups | chassis (tray copy, lift servo, left bearing, tab + P2 screws/nylocs, empty cradle comp — 10), arms (Lift arm L + R, dowel, M2×10, washer — 5), links (L + R — 2), head (head, gripper servo, H1/H2 screws + nylocs, M3×40 + nut, tab screws — 14), jaw R (jaw, pad, gripper horn + 3 screws — 6), jaw L (jaw, pad — 2) |
| As-built revolute joints | P1 arms–tray (servo axis) and P2 links–tray at the root; H1 arms–head, H2 links–head, jaw R–head, jaw L–head inside the Stage 10 assembly → one four-bar loop |
| Limits | P1 −50° … +40° (positive = up, from the level build pose); jaw R −18° (closing) … +25° (opening) |
| Motion link | "Stage 10 jaw gears 1:1 (m1.25 z16 pair)": jaw R ↔ jaw L, 360°:360°, not reversed (checked: jaw R −12° → left pad x −16.0 → −9.8, both close) |
| Test drive | P1 −50° → H1 (106.4, 26.4), +40° → (114.5, 119.4) = hand calculation; head stays level |

Drag the gripper head (or set the P1 joint) to lift; drag either jaw to open/close both. `s10_pose.py` is superseded
by the joints (it sets transforms directly). View `renders/stage10_joints_driven_lift28_jaws10.png`.
