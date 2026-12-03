# RoboCore — Stage 09b: Hardware pass (bearings, heat-set inserts, screws) and motor-plug clearance (2026-10-30)

Fusion document **RoboCore V3 Robot**. Fred's review of Stage 09: "Heated inserts, actual screws, and bearings" and
"JST connectors [of the motors] might run into the battery holder case", plus "I've made a couple of changes that I
would like for you to maintain". Saves: **"Stage 09b checkpoint: Fred's edits after Stage 09 (timeline 1881)"** →
build 1–4 → validation → fixes → **"Stage 09b final: cradle plug clearance only; bearings, inserts, screws modelled"**
(timeline 1992). Views `renders/stage09b_*.png` (rendered in Fred's component-colour display mode), scripts `stage09b/`.

## 1. Fred's edits since Stage 09 (timeline 1784 → 1881), all preserved

Servo bridge reworked (6.61 → **11.84 cm³**: deeper cross block z 48.9..74.1 with a servo pocket, plate extended,
chamfers); ultrasonic housing reworked (3.68 → **11.16 cm³**, now y 62.25..82.5); arm lattice edited (10.64 → 10.26 cm³,
`Extrude4–8`); tray side-wall plates re-made (80.92 → 81.06 cm³). The battery cradle occurrence is **offset +10 mm in y**
(like the cells): component coordinates ≠ world coordinates — this caught my first cradle cuts (see §4).
Fred's bridge pocket touches the servo case (0.91 mm³ overlap at the pocket) — left as is, worth a 0.2 mm relief.

## 2. Hardware now in the model (modelled to ISO / catalogue dimensions; swap one-for-one for McMaster inserts)

Two components: **Hardware chassis** (16 bodies, in RG chassis) and **Hardware arm** (M2 × 20, in RG arm); the
magenta placeholders are deleted; the V2 `Screws M2x8 (shoulder servo tabs)` and `Screw M2x8 (shoulder horn centre)`
references are hidden in `RG archive`.

| Qty | Part | Where | Model / fit (CAD) |
|---|---|---|---|
| 2 | **Ball bearing MR85ZZ 5 × 8 × 2.5** (shielded) | both uprights, pockets Ø8.1 × 2.6 cut from the outer faces (`Stage 09b cut: … bearing pocket`), through bore Ø5.3 | bearing/pocket 0.05 radial; wall around the pocket 3.85 mm (boss r 7.9) |
| 1 | Dowel ISO 2338 5 m6 × 10, steel | **now pressed in the arm's left cheek** (cheek bore filled and re-bored Ø4.9, `Stage 09b join/cut`), runs in the left bearing | press 0.05 radial over 2.05 mm (add a drop of CA); 0.15 to the Ø5.3 bore; 1.05 proud outside |
| 1 | Printed sleeve R (Stage 09) | journal Ø4.9 in the right bearing | 0.05 radial; flange 0.31 off the upright, 0.8 off the bearing |
| 1 | **M2 × 20 pan head ISO 7045** | sleeve → cheek → horn → MG90S spline | head on the flange, tip 5.4 mm into the 6.0 mm modelled tap (*confirm the real tap depth*) |
| 4 | **Heat-set insert M3, Ø4.0 × 5.0** (brass) | bridge pads (existing Ø4 × 5 pockets) | 0 clearance (press); screw thread engagement modelled as overlap 8.75 mm³ |
| 4 | **M3 × 8 button head ISO 7380-1** | uprights → pads, from outside | 3.9 through + 4.1 in the insert; head Ø5.7 on the outer face (0.8 mm³ sliver vs the rail face: negligible) |
| 2 | **Heat-set insert M2, Ø3.2 × 3.0** (brass) | bridge plate, **new pockets Ø3.2 × 3.2** from the −x face at the tab pilots (y 44.51 / 72.51, z 76.95); 0.8 mm floor | 0 clearance |
| 2 | **M2 × 6 pan head ISO 7045** | servo tabs → inserts (replaces M2 × 8 thread-forming) | 2.65 tab + 3.0 insert; 0.35 short of the pocket floor |
| 2 | **M2 × 10 pan head ISO 7045**, thread-forming | housing ears → upright pilots Ø1.7 × 6 (ear holes confirmed in Fred's reworked housing at ±25.5, y 69.25..74) | 5.25 in the 6 mm pilot (overlap 4.45 mm³ = thread) |
| — | V2 references kept | boom-to-horn M2 × 5 ×2, wrist tabs M2 × 8 ×2, gripper horn M2 × 4 ×3, idle jaw M3 × 8 | unchanged |

Not changed to inserts, with reason: housing ear screws (the post is 3.9 wide; an M2 insert needs Ø3.2 → 0.35 mm wall)
and the rear caster saddle / caster bridge (Stage 03/08 interfaces, Fred's call). McMaster part numbers are not quoted
(the API cannot insert them); when inserting by hand use: ball bearing 5 × 8 × 2.5 shielded (MR85-2Z), ISO 2338 dowel
5 × 10, ISO 7045 M2 × 6 / × 10 / × 20, ISO 7380 M3 × 8, heat-set inserts M3 (Ø4 × 5) and M2 (Ø3.2 × 3).

## 3. Shoulder bearing arrangement (both sides)

Left: dowel fixed to the arm (press in the cheek), rotating in the left MR85ZZ inner race; right: printed sleeve clamped
to the arm by the M2 × 20, rotating in the right MR85ZZ. The arm is axially located by the spline clamp; both bearing
outer races sit in printed Ø8.1 pockets 0.1 mm below the upright outer faces. Joint-driven sweep re-run with the
hardware: tray 0.15 (dowel in its clearance bore), bearings 0.0/0.05 (contact by design), servo bridge ≥ 2.45 (Fred's
larger bridge, at −45°), ultrasonic housing ≥ 7.39, sensor ≥ 11.25, floor contact unchanged at design −45.5° (limit −45°).
The wrist servo, dowel and M2 × 20 all move with the arm (checked at −30°). Interference across the whole visible model:
only thread engagements, press fits, the V2 reference artefacts, the wheel/tyre and motor-shaft overlaps, and Fred's
bridge pocket (0.91 mm³) — nothing new (`stage09b/s12_validate_results.txt`).

## 4. Motor encoder JST plugs vs the battery cradle

Measured: each DG01D-E encoder board (vertical, y ≈ −54) carries a JST PH side-entry header (`S?B-PH-SM4-TB`,
x ±(35.47..43.07), y −60.07..−54.57, z 20..36) at the board's inner end, opening toward the chassis centreline. The
cradle's rear block (x ±29, y −63..−49.3, z to 33) stood 6.5 mm from the header face — **a PH plug (≈ 8 mm housing plus
the wire bend) cannot be inserted**: confirmed clash. Fix: a plug-and-wire clearance zone cut from each rear-block outer
corner, world x ±(24..29.6), y −61..−53.5, z 19.5..36 (`Stage 09b cut: right/left motor encoder JST plug + wire
clearance`, 0.81 cm³ total, behind the cells which end at y −50.5; the series-link slots at x ±(6.5..13.5) untouched).
Result: plug housing envelope → cradle 0.93 mm, cells 4.07; wire-bend zone → cradle 0.50. Assumption to confirm on the
physical motor: the header opens toward −x (inward); if it opens outward the zone is unnecessary.
Housekeeping: my first two attempts were cut in component coordinates and landed 10 mm forward (the cradle occurrence
offset); they were deleted. A rollback comparison (checkpoint vs just before my cuts, 288 probes + volume) shows the
cradle unchanged except for the two plug zones.

## 5. Physical validation still required

1. Bearing pockets (printed Ø8.1) and the printed sleeve journal in a 5.0 race; dowel press in 2 mm of PETG (CA).
2. Heat-set insert pockets (Ø4 × 5, Ø3.2 × 3.2) and screw lengths vs the real inserts.
3. Motor header opening direction and the plug's actual size (PHR-6 assumed).
4. M2 × 20 engagement in the real MG90S spline tap.
5. Everything listed in Stage 09 §10 (floor-contact angle, gripper range, bridge splay).

## 6. Files

Views: `renders/stage09b_{iso,rear_iso,bearing_R,bearing_R_axis,pivot_L,pivot_L_axis,pads_R,tabs,bridge_inside,motor_plug_R,motor_plug_R_top,motor_plug_L,front_axis,housing_front,side_R,pose_floor_iso,pose_up95_iso}.png`.
Scripts `stage09b/`: `s12_measure.py`, `s12_check.py` (checkpoint + whole-model scan), `s12_motorjst.py`, `s12_build.py`,
`s12_validate.py`, `s12_views.py`, `s12_fix*.py`, `s12_cradlecheck.py`; results `s12_*_results.txt`, `s12_sweep.json`.
STL: `export/ready/` tray, bridge, sleeve, arm copy, housing (Fred's version); `export/provisional/Battery_cradle.stl`.

## 7. Addendum (2026-10-30, after review): servo pocket relief

Fred approved the relief. The overlap between his bridge pocket and the MG90S case was a single sliver at the pocket's
rear wall (x 2.75..4.47, y 47.20..47.26, z 70.9..80.5, 0.91 mm³). It was cut away with one feature, `Stage 09b cut:
0.2 mm relief at the servo pocket overlap 1` (the overlap box grown by 0.2 mm; bridge 11.804 → 11.799 cm³). Interference
bridge/case is now zero; the closest point is the flange on the plate at 0.08 mm, by design. Saved as "Stage 09b: 0.2 mm
relief at the servo pocket overlap (Fred-approved)" (timeline 1995); `export/ready/Servo_bridge.stl` re-exported.

## 8. Addendum (2026-10-30): hardware as STEP CAD models

Fred asked for CAD models of the hardware (McMaster is not an option). No vendor site was confirmed to give STEP files
without an account, so the eight parts were generated to ISO / catalogue dimensions with CadQuery
(`hardware/tools/gen_hardware.py`, run through `uv run --no-project --python 3.12 --with cadquery`) and stored as
`hardware/step/*.step` with a README giving every placement (origin and axis in world mm) and the vendor sources for
official models (TraceParts, Misumi, Accu, Ruthex, SKF/NSK/NMB) that can replace each file one-for-one.

The STEP files were imported into the Fusion document as components (the API's `importToTarget` raises
"InternalValidationError: results" but still creates the occurrence; the script tolerates that and places the new
occurrence) and placed with explicit coordinate-system transforms: 2 × MR85ZZ, 1 × dowel 5 m6 × 10, 1 × M2 × 20,
4 × M3 × 8 button, 2 × M2 × 6, 2 × M2 × 10, 4 × M3 inserts, 2 × M2 inserts — 18 occurrences, each named "… (STEP; where
it goes)". The earlier dimension-only `Hardware chassis` / `Hardware arm` bodies were deleted and the old dowel reference
archived; RG chassis / RG arm were rebuilt with the STEP hardware (chassis 254, arm 19 occurrences).

Fits re-verified with the STEP parts: bearings 0.05 mm to the pockets and to the sleeve, dowel press 1.65 mm³ in the
cheek and 0.15 to its clearance bore, M2 × 20 seated on the sleeve flange, M3 × 8 heads on the upright faces (0.82 mm³
sliver on the rail face, negligible), M2 × 10 thread engagement 4.34 mm³, inserts seated in their pockets (two M3
inserts bottom with 3.7–4.1 mm³ overlap at the pocket floor: the pockets are a touch under 5 mm there, harmless for a
press-in insert). At design −30° the dowel and M2 × 20 rotate with the arm and the bearings stay. Saved as
"Stage 09b final v2: STEP hardware library in place" (timeline 1874 — lower than before because the deleted
dimension-only hardware took its 120 features with it). Views `renders/stage09b_step_*.png`.

Lesson recorded: Fusion `Matrix3D.setToRotation` + `translation` gave wrong placements for several instances; building the
matrix with `setWithCoordinateSystem(origin, x, y, z)` is reliable, and transforms must be set before the occurrences
join a rigid group.

## 9. Addendum (2026-10-30): hardware for the remaining interfaces

A scan of every screw-sized cylinder in the printed parts and PCBs (124 axes, `stage09b/s13_holes_results.txt`) found
the interfaces still without hardware; 28 more STEP instances were imported and placed (saved "Stage 09b hardware 2",
timeline 1904; RG chassis now 282 occurrences):

| Interface | Hardware | Fit (CAD) |
|---|---|---|
| Floor → front caster bridge | 4 × M3 inserts Ø4 × 5 in the bridge pads (entry from the floor side) + 4 × M3 × 8 button from below | insert pockets 0 clearance; heads under the floor at z 9.0 |
| Floor → rear caster saddle | 2 × M3 × 10 button, thread-forming in the Ø2.5 × 6.5 pilots | thread overlap 12.6 mm³ (= engagement), through the Ø3.4 floor holes |
| Floor → battery cradle | 4 × M3 × 10 button, thread-forming through the Ø2.5 floor holes into the Ø2.5 cradle pilots | overlap 8.6 (floor) + 12.6 (cradle) mm³ |
| Controller PCB → tray tabs | 2 × M2 × 6 (front, 6 mm pilots) + 2 × M2 × 4 (rear, 3 mm pilots), from above | engagement 4.5 / 2.5 mm; the PCB model has no mounting holes (0.3 mm³ overlap with the board) |
| Line sensor → floor | 2 × M2 × 8 from below, through the PCB and the Ø2.5 floor hole into the Ø1.7 pilot | engagement 4 mm; floor hole 0.3 mm off the pilot axis (shaved by the thread-forming screw) |
| Casters → bridge / saddle (PROVISIONAL) | 4 × M3 × 16 pan from below + 4 × M3 nuts in the round pockets | nut corners bite 1.1 mm³ into the pocket wall (Ø6 round pocket, hex nut); heads 2.6–3.1 mm above the tyre plane |

Not fitted: housing PCB keepers (lugs 1.4 mm thick after the rework: no M2 screw fits without protruding under the
housing — thicken the lugs or retain the PCB by the pocket and a cable tie), upper bridge (its four Ø2.5 pilots have no
holes in the rebuilt side walls: add 4 × Ø3.4 through the walls at y −33 / −25, z 44.5 to use 4 × M3 × 10), HC-SR04 corner
holes (unused by design). The V2 arm references (boom-to-horn, wrist tabs, gripper horn, idle pivot) stay as V2 bodies.
Fusion API note: after a STEP import, set no transforms until all imports are done; then place every instance with
`setWithCoordinateSystem` in one pass (transforms set between imports were lost; `addExistingComponent` matrices on a
freshly imported component came out composed with the first instance).
