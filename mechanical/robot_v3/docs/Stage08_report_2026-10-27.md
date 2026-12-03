# RoboCore V2 — Stage 08: Mechanical Corrections and Prototype Preparation (2026-10-27)

Fusion document **RoboCore V3 Robot**. Checkpoint **"Stage 08 checkpoint: before the mechanical corrections"**
(timeline 1515) → "Stage 08 build (before validation)" → "Stage 08 final v2/v3" → **"Stage 08 final v4: jaw top skim at
the boom-bar crossing; exports complete"** (timeline 1544, 7 pre-existing timeline warnings, no new ones).
Source of findings: `docs/Stage07_DFMA_report_2026-10-27.md`. Scripts and probe results: `stage08/`.
Views: `renders/stage08_*.png` (before = `stage08_before_*`, after = `stage08_after_*`, `stage08_iso`,
`stage08_exploded_iso`). Exports: `export/ready/` and `export/provisional/`.

Hardware positions: all 18 recorded occurrence transforms (motors, wheels, tyres, both servos, HC-SR04, line sensor,
controller, cells, arm, jaws, horn, caster references) are identical before and after this stage.

---

## 1. Corrections implemented (one batch, all append-only or script-rebuilt parts)

| # | Component | Defect (DFMA) | Correction | Result (probed) |
|---|---|---|---|---|
| 1 | **Ultrasonic housing** (rebuilt, 3.68 cm³) | ear counterbores broke out (−0.15 mm), ear hole wall 0.75 | ears extended to x ±29.5; pilots in the uprights unchanged at (±25.5, 49) | counterbore wall 1.85, hole wall 2.8; ears bear on the upright faces (0.05); sensor in its pocket (0.00); eyes clear r 8; caster bridge 0.50, servo bridge 8.2; slides out forward 10 mm freely |
| 2 | Ultrasonic housing | keeper lug walls 0.60 | lugs 4 mm wide (x ±18.5..22.5), pilots at x ±21 | wall 1.65 inboard, continuous with the side wall outboard |
| 3 | **Tray, rear board tabs** | 0.2 mm to the upper-bridge pads | tab undersides trimmed from z 48.5 to 49.0 (3.0 mm tabs) | pad top 48.0, tab underside 49.0 → **1.0 mm**; PCB still rests on the tabs (0.00); M2 engagement 3.0 mm; ULTRASONIC header pins 1.38 from the tab |
| 4 | **Rear caster saddle** (rebuilt, 2.82 cm³) | 0.95 mm walls round Ø4 insert holes | lugs lengthened to y −81.5..−74.5 (7 mm); heat-set inserts replaced by **Ø2.5 × 6.5 thread-forming M3 pilots** (nuts on the lug tops were evaluated: 0.35 mm to the bumper lip, rejected) | pilot walls 1.70 / 2.70; chassis holes (±17, −78.5) untouched; caster seat, pitch, notch, heights still provisional |
| 5 | **Arm (V3 copy)** | 0.2 mm relief to the shoulder servo | cheek inner skin cut back 0.35 mm over the whole ring facing the servo (x −18.95.., y 48..82, z 64..94) | **0.59 mm** to the servo body at every angle of the sweep |
| 6 | **Servo bridge** | 1.0 mm boom pinch at −36° | 5 mm chamfer on the front post's top-front edge + front face set back 1.5 mm above z 75 (tab pilot at y 72.5 keeps 1.1 mm) | sweep minimum to the bridge **1.9 mm** (at −50°); 2.6 at −36° |
| 7 | **Jaw R (V3 copy)** | 0.07 mm to the boom at 15° open (rotation model) | two local skims of the jaw top where it passes under the boom's diagonal bar | 0.25 at 10°, **0.12 at 15°**, contact beyond ≈17° — the contact migrates along the jaw's top edge; a further fix needs 1 mm off the boom bar's underside (a V2 arm change) → left as a documented limit |
| 8 | **Tray, line-sensor mount** | 2 mm floor slots vs Ø3.2 PCB holes | Ø1.7 thread-forming pilots cut into the upright bottom chords above the slots at (±25.5, 40.1), z 14.2..20 (slots remain as clearance) | pilots open, chord walls 1.8 / 2.4; sensor PCB and recess untouched; fastener = M2 × 10 thread-forming + Ø5 washer, head under the PCB at z 9..10.5 |
| 9 | Battery cradle | end plates float 1.5 mm when printed base-down | no geometry change (feet would collide with the floor top; no better orientation exists): print base-down with two 56 × 12 mm support patches under the end plates | cradle 15.63 cm³ unchanged |
| 10 | Upper bridge | found **hidden** in the document | set visible (operating configuration) | installed, 1.0 mm under the rear tabs |

Housekeeping: one empty cut feature (the first jaw trim, which removed nothing and raised a timeline warning) was
deleted; the timeline is back to the 7 pre-existing warnings (3 unnamed items + 4 "Snap slot" cuts, all older than
Stage 01).

## 2. Validation of the reassembled model

| Check | Result |
|---|---|
| Components present and visible | tray, cradle, cells, upper bridge, front caster bridge, rear saddle, servo bridge, ultrasonic housing + HC-SR04, controller, line sensor, 2 motors, 2 wheels + tyres, 2 servos, arm, jaws, horns, dowel pin, 2 caster references — all present |
| Hardware positions | unchanged (18 transforms) |
| Interference | 18 pairs, all explained: dowel press fit (3.1 mm³), M2/M3 thread engagement in pilots, V2 reference screws/horns in solid servo tabs and horn holes, the known motor-shaft / wheel-bore touch |
| Screw access | housing ears from the front; keepers from above; board M2 from above; saddle and caster bridge from below; bridge screws from outside the walls; servo tabs from −x; horn centre screw through the right upright bore; line-sensor M2 from below |
| Arm sweep −55..+95° | servo bridge ≥ 1.9, servo body ≥ 0.59, housing ≥ 3.0, uprights 2.5, caster bridge ≥ 22; ground contact at −49.7° unchanged |
| Electronics | board on the tabs, pilots under the holes, USB-C clear, pins 1.38 from the tabs |
| Ultrasonic housing | installs from the front, removes by sliding forward; sensor fit as before |
| Battery cradle | still removable from below (4 × M3) with the bridge off; cells tilt out past the board |
| Structural bridge | visible and installed |
| Timeline | 7 pre-existing warnings, 0 new |

## 3. Print-readiness table (PETG; build volume assumed ≥ 180 × 180 × 180 mm — confirm your printer)

| Part | Export | Status | Orientation | Supports | Min wall | Notes |
|---|---|---|---|---|---|---|
| Tray | `ready/RoboCore_V2_Tray.stl` (145 × 170 × 74.5, 82.6 cm³) | **ready** | floor down | none (bridges ≤ 21 mm) | 4 mm plates, 3 mm rear tabs | contains the two Ø1.7 line-sensor pilots and the provisional rear caster notch (26 mm) |
| Upper bridge | `ready/RoboCore_V2_Upper_bridge.stl` (68 × 12 × 15) | **ready** | bar bottom down | none | 4 mm | structural, always fitted |
| Servo bridge | `ready/RoboCore_V2_Servo_bridge.stl` (47 × 36 × 26.5) | **ready** | flat bottom down | none | 4 mm, post wall 1.1–1.3 at the tab pilots | 4 inserts Ø4 |
| Ultrasonic housing | `ready/RoboCore_V2_Ultrasonic_housing.stl` (59 × 7.3 × 30.5) | **ready** | front face down | none | 1.8 bottom, 2.0 top, 2.4 sides, 1.85 ears | fits the imported HC-SR04; connector style to confirm (no geometry impact) |
| Arm, Jaw L, Jaw R | `ready/RoboCore_V2_Arm_V3copy_relief.stl`, `..._Jaw_L_V3copy.stl`, `..._Jaw_R_V3copy_tailtrim.stl` | **ready (V3 copies)** | per the V2 print files | per V2 | V2 | differ from V2 only by the 0.35 mm cheek relief and the jaw skims; the V2 files are otherwise the masters |
| Front caster bridge | `provisional/RoboCore_V2_Front_caster_bridge_PROVISIONAL_caster.stl` | **provisional** | flat top down | none | 4.5 span, 6.5 pads | caster seat height, pitch and footprint assume the N20-type reference |
| Rear caster saddle | `provisional/RoboCore_V2_Rear_caster_saddle_PROVISIONAL_caster.stl` | **provisional** | flat top down | none | 5 span, 7 mm lugs | same; chassis holes at (±17, −78.5) are also provisional |
| Battery cradle | `provisional/RoboCore_V2_Battery_cradle_PROVISIONAL_cells_contacts.stl` | **provisional** | base down + 2 support patches | yes (end plates) | 2 mm plate | cell length (protected vs unprotected) and contact design unverified |

Printed hardware that is not exported: nothing else; horns, servos, sensors and the dowel are purchased parts.

## 4. Fastener and assembly checklist

| Step | Fasteners | Check |
|---|---|---|
| Inserts | 8 × M3 heat-set for Ø4.0 (front caster bridge 4, servo bridge 4) | pressed flush, screw runs freely |
| Motors → side frames | 4 × M3 × 30 button head + 4 × M3 nuts in the wall pockets | nuts in before cells/bridge; shafts turn freely |
| Line sensor → floor recess | 2 × M2 × 10 thread-forming + Ø5 washers, from below | TCRT bottoms 3.4 mm above the ground |
| Battery cradle → floor | 4 × M3 × 8 countersunk flat head, from below | end plates seated on the floor top |
| Casters → carriers | 2 × (2 × M3 × 10 + M3 nut in the top pockets) — **provisional** | ball bottoms: rear 0, front 0.5 above the tyre plane |
| Front caster bridge → prongs | 4 × M3 × 8 button head, from below into inserts | pads flat on the prongs |
| Rear caster saddle → rear band | 2 × M3 × 10 thread-forming, from below into the Ø2.5 lug pilots | lugs flat on the floor, clear of the lip |
| Shoulder servo → servo bridge | 2 × M2 × 6 thread-forming, from −x | gear case centred in the slot, shaft on (64, 77) |
| Servo bridge → uprights | 4 × M3 × 10 button head, from outside, into inserts | pads flat on the upright inner faces |
| Ultrasonic housing | sensor from the rear → 2 × M2 × 4 + Ø5 washer keepers from above → 2 × M2 × 12 thread-forming into the upright pilots from the front | cans flush in the eyes; ears flat on the uprights |
| Cells + upper bridge | 3 × 18650 (tilt in) → 4 × M3 × 10 button head from outside | scallops over the cells, bridge 1.0 mm under the board tabs |
| Controller | 4 × M2 × 6 thread-forming, from above | all cables dressed under the board first |
| Arm | horn on the right cheek (2 × M2 × 5) → yoke between the uprights → 5 × 10 dowel pressed from outside the left upright → M2 × 8 horn centre screw through the right upright bore | sweep −50..+85° by hand before power |
| Wheels | press on the D-shafts | tyres on, both touching a flat surface with the rear caster |
| Cable ties | ≈ 8 × 2.5 mm (board tabs 4, housing 2, boom 2) | no tie on moving joints |

## 5. Remaining provisional hardware interfaces (do not treat as final)

| Interface | Needs | Parts affected |
|---|---|---|
| Ball casters | height, footprint, hole Ø/pitch, tapped/through, load | front caster bridge, rear saddle, rear notch width, carrier screws |
| 18650 cells | length (protected 67–70 mm will not fit), diameter | battery cradle |
| Battery contacts | contact plates / leads / series links / polarity (electrical design) | cradle contact walls, wiring |
| HC-SR04 header style | straight-back (standard DuPont fits, 8.8 mm clear) vs upturned right-angle (needs a 90° exit) | cable only |
| Gripper opening | real V2 linkage range vs the rotation model (0.12 mm under the boom bar at 15°) | jaw R / boom bar |
| Print tolerances | Ø4.0 insert holes, Ø1.7 / Ø2.5 thread-forming pilots, Ø4.9 dowel bore | first prints |

## 6. First-prototype inspection checklist

1. Tray off the bed: flatness of the floor (sight along the prongs); no sagging of the top chords over the bays.
2. Hand torsion test of the tray with and without the upper bridge fitted; note the difference.
3. Thread-forming pilots: drive one M2 and one M3 into a scrap print of the same settings first.
4. Dowel: test the Ø4.9 bore with the 5 mm pin before fitting the arm (ream to 4.95 if the press is too hard).
5. Housing: sensor slides in, keepers hold it, ears sit flat, the two ear screws reach the upright pilots.
6. Board: all four M2 reach; USB-C plug fits from the rear; XT30 plug from above.
7. Arm: swing −50..+85° by hand; watch the cheek/servo gap, the servo-bridge post and the jaw/boom-bar crossing.
8. Casters: with the real units fitted, both tyres and the rear ball touch a flat plate; the front ball hovers ≈ 0.5.
9. Cells: measured length against the cradle's 65.8 reference; springs compress without bottoming.
10. Weigh the assembled robot and compare with the 467 g estimate; check it rests on the rear caster.

## 7. Files

- Scripts `stage08/`: `s9_probe.py` (read-only), `s9_build.py` (batch), `s9_validate.py`, `s9_fix.py`, `s9_fix2.py`,
  `s9_fix3.py`; results `s9_probe_results.txt`, `s9_validate_results.txt`, `s9_fix_results.txt`, `s9_fix2_results.txt`;
  `s9_hw_before.json` (hardware transform snapshot).
- Views `renders/stage08_before_{ear,saddle,tabgap,keeper}.png`, `stage08_after_{ear,saddle,tabgap,keeper,housing_front,bridge_chamfer,cheek}.png`, `stage08_iso.png`, `stage08_front.png`, `stage08_side.png`, `stage08_exploded_iso.png`.
- Exports `export/ready/` (7 STL) and `export/provisional/` (3 STL).
