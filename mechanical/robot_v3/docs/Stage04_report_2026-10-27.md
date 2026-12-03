# RoboCore V2 — Stage 04: Upright Servo Support Redesign (2026-10-27)

Fusion document **RoboCore V3 Robot**. Saves in order: "Stage 04 checkpoint: before the upright servo-support redesign"
(timeline 1334 items), build v3 (uprights), build v5 (final, timeline 1405). Fusion's version counter was not readable
during this stage (cloud hiccups), so identify the states by their save comments.

Status: **PASS.** Both uprights are now triangulated frames with every interface preserved, and the shoulder servo, which
had been floating since the V3 crossbar/seat were abandoned, has a printed mount. One new interface was introduced
(two M3 holes per rail) because the old diagonal holes had been filled by hand just before the stage; see section 2.

---

## 1. What was there (checkpoint)

| Item | Measured |
|---|---|
| Uprights | two 4 mm plates at x ±(23.5..27.5), merged into the Tray body; y 38..71, z 14.5..85; 1637 mm² each = 6.55 cm³ |
| Shape | solid base block z 14.5..26, a lightening window z 27..39 reaching the rear edge (so no rear post there), a solid "beam" block z 40..52, an inclined rear leg + flat front body above, rounded cap |
| Pivot | Ø4.9 at (y 64, z 77), both sides (left = shoulder-peg bore, right = horn side) |
| Tie to the motor side frame | block x 27..34, y 38..43.5, z ≈22..26 into the front post of the Stage 02 frame |
| Shoulder servo MG90S:1 | shaft axis along +x at (63.3, 77.0); body x −18..10.2; flange x 0..2.65 with tab holes Ø2 at (43.8, 77) and (71.8, 77); **no mount in the model** (the hidden V3 "Servo seat" and "Crossbar" no longer fit) |
| Arm (hidden) | yoke with two thin cheeks at x ≈ −20.5..−18.5 and 16..19 around the pivot, web and boom above/forward of the servo; stored pose horizontal |
| Hand edits found | timeline items 1325–1333 (five cuts, two joins) were made in Fusion between the Stage 03 final and this checkpoint; they filled the three Ø3.2 holes / slot on the rear leg (tray +0.47 cm³). The checkpoint includes them. |

## 2. Preserved and changed interfaces

Preserved (verified by probes): servo model, position and transform (identical matrix), shaft axis, pivot centres and
Ø4.9 bores, tie blocks, floor, the motor side frames, the battery cradle, casters, wheels. The arm's swept volume
(−35.7° floor pose to +85°) stays clear of all new geometry.

Changed: **two new Ø3.4 holes per rail** at (47.5, 56) and (51, 62), both sides, for the servo bridge screws. They are the
last tray features in the timeline ("Stage 04 cut: servo bridge M3 holes in the rail …") and can be deleted without
touching anything else if you prefer another attachment. They replace the three diagonal holes that were filled by hand.

## 3. The redesigned upright (per side, 4 mm plate, all append-only features named "Stage 04 …")

Members (y–z coordinates, mm):
- Bottom chord z 14.5..19.5 on the floor (existing foot, kept).
- Rear post y 38..43.5 from the floor to the rail root, **closed through the old window** (joined box z 26..40.5) so the
  rail load reaches the tie block and the motor side frame.
- Lower diagonal (joined band) from the post/chord corner (43.5, 22)–(48, 19.5) rising to the column/tie corner
  (59.5, 34.4)–(58, 40): the Stage 02 "rising diagonal" motif.
- Front column y 59.5..68 from the chord to the pivot island (9 mm; a 7 mm column was tried first and gave vertical
  compliance 1.64×, 9 mm gives 1.23×).
- Mid tie z 40..44 across the frame.
- Rear rail: the existing inclined leg (≈10–12 mm wide, now solid) carrying the two bridge screws, up to the pivot.
- Pivot island: the existing cap around the Ø4.9 bore, left solid (≥ 7 mm all round).
- Three triangular openings: A1 (post / diagonal / mid tie), A2 (chord / column / diagonal), B (rail / column / mid tie);
  all nine corners per side filleted r 1.5 (x-direction edges only).

Load path: arm weight at the pivot → island → column (compression) and rail (bending/tension) → mid tie → post and
diagonal → tie block / floor. Both sides identical on a 1 mm grid.

## 4. Servo bridge (new printed part, 5.49 cm³ ≈ 7.0 g PETG)

- Plate x 2.75..6.75 (the measured flange face is x 2.65; clearance 0.08 mm), y 40..76, z 54..80.5, with an open-top
  U-slot 23.6 × 12.7 for the MG90S gear case and two Ø1.7 tab holes at (43.8, 77) / (71.8, 77) for M2 thread-forming
  screws. The servo drops in from above or slides in from −x; its flange bears on the plate.
- Cross bar x ±20, y 46..54, z 54..63 and two 6.5 mm end pads (x ±(17..23.5), inclined parallelogram around the two
  rail holes) with Ø4 × 5 heat-set insert holes. M3 × 10 button heads from outside through the uprights into the pads.
- Flat bottom at z 54 → prints upright on the bed with no supports; the slot opens upward; the horizontal insert holes
  and tab holes are small enough to print as-is.
- Posts beside the slot end at z 80.5 (was 83.4) to keep the boom clear at −20°.

## 5. Validation

| Check | Result |
|---|---|
| Servo mounting alignment | plate on the flange face (0.08 mm), slot 0.2–0.4 mm around the gear case, tab holes on the Ø2 tab centres |
| Pivot geometry | Ø4.9 at (64, 77) both sides: bore empty, rim solid |
| Linkage / servo range | hidden arm parts rotated about the pivot at −35.7, −28, −20, −10, 0, 20, 45, 65, 85°: min clearance to the bridge 1.0 mm (floor pose), 1.9 mm at −28°, ≥ 3.5 mm elsewhere; to the uprights 2.5 mm (cheek to inner face) |
| Structural continuity | tray still one body; every member probed solid, every opening empty; rear post continuous |
| Out-of-plane rigidity | not computed; the cross bar now ties the two uprights at z 54..63 (they were connected only through the floor and tie blocks), which is the main change |
| Hardware access | servo screws from the −x side (open), bridge screws from outside the uprights, bridge removable with four M3 |
| Printability | uprights are part of the flat-printed tray; bridge prints on its flat bottom |
| Interference | only the known motor-shaft / wheel-bore touch (2.27 mm³) |
| Chassis compatibility | no change to floor, side frames, cradle, casters; timeline warnings 7 (= baseline) |

## 6. Before / after

| | Before (checkpoint) | After |
|---|---|---|
| Upright area / volume (each) | 1637 mm² / 6.55 cm³ | 1474 mm² / 5.90 cm³ (−10 %) |
| Tray volume | 82.541 cm³ | 81.337 cm³ (−1.20 cm³, −1.5 g) |
| Servo mount | none | Servo bridge 5.49 cm³ (+7.0 g), 4 × M3 + 2 × M2 |
| Net printed mass | | +5.5 g, and the servo is actually held |
| In-plane compliance at the pivot (plane-stress Q4, 1 mm, fixed at the floor and the tie block) | 1.00 | vertical 1.23 (less stiff), fore-aft 0.19 (5.3× stiffer), rearward 0.19 |
| Openings | 1 window + 1 slot | 3 triangles + the old window |

The vertical loss comes from the narrower column; vertical loads on the pivot are small (arm ≈ 0.5 N) and the member is
axially loaded, so this is acceptable. The fore-aft gain is what the arm needs. These are relative 2D figures, not
absolute strength claims; out-of-plane stiffness was not modelled.

## 7. Fasteners (not modelled; McMaster insert is a UI dialog)

| Qty | Item | Where |
|---|---|---|
| 4 | M3 × 10 button head (92095A182, verify) | uprights → bridge pads, from outside |
| 4 | M3 heat-set insert for Ø4.0 holes (Fred's inventory) | bridge pads |
| 2 | M2 × 6 thread-forming (or M2 × 8 + nut 90591A111) | servo tabs → plate, from −x |

## 8. Unresolved

1. The two rail holes per side are a **new interface** added after the old diagonal holes were filled by hand; confirm or
   delete the two "Stage 04 cut: servo bridge M3 holes" features.
2. Floor-pose clearance between the boom and the bridge is 1.0 mm (hidden arm geometry, V2 copy); fine for the current
   arm, re-check if the arm is redesigned.
3. Out-of-plane stiffness only argued qualitatively (cross bar ties the uprights); no FE.
4. Hidden V3 "Crossbar", "Servo seat", "Peg" components remain hidden and obsolete; delete when convenient.
5. Someone was editing the model in Fusion while this stage ran (items 1325–1333, an open command dialog); the checkpoint
   captured those edits, but concurrent editing and scripted append-only work can collide. Best to pause hand edits
   while a stage script runs.

## 9. Files

- Views: `renders/stage04_{iso,rear_iso,front,rear,side_R,side_L,top,after_side_R,after_upright_R,upright_L,servo_bridge,servo_bridge_rear}.png`;
  before: `renders/stage04_before_{side_R,upright_R,front}.png`.
- Scripts `stage04/`: `s4_inspect.py`, `s4_probe.py` (read-only), `s4_checkpoint.py`, `s4_geom.py` (member geometry),
  `s4_build.py` (rollback + uprights + first bridge), `s4_bridge2.py` (final bridge + rail holes + checkpoint mask),
  `s4_validate.py` (+ `s4_validate_results.txt`), `s4_views.py`, `s4_whatchanged.py`, `s4_fe_v3.py` (+ `s4_fe_results.txt`,
  `s4_fe_newmask_v3.txt`, `s4_masks_chk.json`).
