# RoboCore V2 — Stage 07: Arm Module and Gripper Integration (2026-10-27)

Fusion document **RoboCore V3 Robot**. Saves: "Stage 07 checkpoint: before the arm module integration" (timeline 1510) →
"Stage 07 build (before validation)" → **"Stage 07 final: arm module integrated and validated (ground pose −50 deg
checked)"** (timeline 1515). Brief received as a heading plus "Do what you can"; the pre-state is in
`docs/Stage07_inspection_2026-10-27.md`.

Status: **PASS.** The V2 arm module (lattice boom, two-jaw gripper on its wrist MG90S, horns, screws) is integrated
with the Stage 01–06 chassis and shown. Two things were changed to make it work; the arm's printed parts themselves were
not redesigned (V2 remains their master).

---

## 1. Changes made

| Change | Why | Where |
|---|---|---|
| **Shoulder servo MG90S:1 moved +0.71 y, −0.05 z** (and its hidden V2 tab-screw reference with it) | its output shaft sat at (63.29, 77.05) while the upright bores, arm bores, horn and peg all sit on (64.00, 77.00); the arm would have been skewed 1° and bound | occurrence transform, snapshot |
| **Servo bridge rebuilt** with the U-slot at y 46.71..70.31 and the tab pilots at y 44.51 / 72.51 | follows the servo; plate, cross bar, pads and the two rail holes in the uprights unchanged | component `Servo bridge` (5.49 cm³, `stage07/s7_build.py`) |
| **Shoulder pivot = ISO 2338 dowel pin 5 m6 × 10** (reference body `Shoulder pivot pin 5x10 (REF …)`, x −28.5..−18.5 on the pivot axis) | replaces the printed Ø5 split peg (press/snap fit); a plain steel pin is standard hardware, pressed into the upright's Ø4.9 printed bore (≈0.1 interference) and running in the arm's Ø5.4 cheek bore (0.2 radial); ends 0.2 mm short of the servo body | the printed `Shoulder peg` stays hidden, obsolete |
| Arm module **shown**: `Arm`, `Jaw L/R`, `Shoulder horn`, `Wrist horn`, `MG90S:2`, all M2/M3 reference screws | it is now part of the assembly | `Servo seat`, `Crossbar`, `Peg (1)` ×2 remain hidden (obsolete V3-skeleton parts) |

No chassis geometry was cut this stage.

## 2. Validation

| Check | Result |
|---|---|
| Shoulder axis | servo shaft, horn, both upright bores, arm bores and pin all on (64.00, 77.00); horn on the spline (0.00), horn to arm 0.05 |
| Servo in its bridge | flange on the plate 0.08; gear case 0.40 clear each side of the re-cut slot |
| Sweep −55..+95° (pivot (64, 77)) | no collision at any angle: servo bridge ≥ 1.0 (pinch at −36°, 1.5 beyond −45°), ultrasonic housing ≥ 3.0 (5.2 at the ground pose), sensor ≥ 4.5, uprights 2.5 (cheek), shoulder servo 0.2 (the relief disc designed into the V3 arm copy), board ≥ 35, caster bridge ≥ 22 |
| **Ground reach** | jaw tips touch the tyre-contact plane at **−49.7°** (lowest point z +1.0 at −49°, −0.4 at −50°), reach y 149 at that pose; at the V2 "floor" pose (−35.7°) they are 22 mm up. Servo span needed: −50..+95° = 145° of the MG90S's 180° |
| Gripper opening (rotation model about the idle M3 pivot and the wrist shaft) | jaws open ≈ **15° each** (outer tip spread 31 → 40 mm) before the jaw tails touch the boom; the real V2 linkage sets the exact range |
| Hardware access | a Ø4.5 driver passes the right upright's Ø4.9 bore and lands on the horn's M2 centre screw; the dowel is driven in from outside the left upright; the servo tab screws come from −x |
| Interference (18 pairs) | all accounted for: dowel press fit in the upright (3.1 mm³), M2 shanks in the bridge's Ø1.7 thread-forming pilots (designed), the V2 reference screws/horns sitting in solid servo tabs, horn holes and jaw holes (modelling artefacts of the imported references), idle-pivot M3 in the arm, and the known motor-shaft / wheel-bore touch |
| Timeline | 7 warnings (= baseline) |

## 3. Observations for the next step

- **Pinch at −36°**: 1.0 mm between the boom and the servo-bridge posts. Workable; a 1 mm chamfer on the posts' front-top
  corners would make it 2+ mm (bridge change, not done).
- **Jaw tails vs boom** limit the opening to about 15° per jaw in the rotation model; if a wider opening is wanted, the
  jaws' tails or the boom's cheeks near the wrist need relief (arm change, not done).
- **Cables**: shoulder servo lead to SERVO_1 (left side, Stage 05 route); wrist servo lead runs along the boom's lattice
  (tie through the openings) to the shoulder, then down the servo bridge to SERVO_2/4. Not modelled.
- **Balance** with the arm forward + 20 g payload: CG moves 4.5 mm ahead of the axle, the front caster carries 6 %
  (Stage 03 analysis) — the reason the front caster exists.
- The V2 arm is a lattice already; restyling it to the Stage 02/04 truss language is optional and was not started.

## 4. Fasteners (not modelled from scratch)

| Qty | Item | Where |
|---|---|---|
| 1 | Dowel pin ISO 2338 5 m6 × 10, steel (verify a 5 mm × 10 mm pin at McMaster) | left shoulder pivot, pressed into the upright |
| 1 | M2 × 8 (V2 reference) | shoulder horn centre, through the right upright bore |
| 2 + 2 + 2 | M2 × 5 boom-to-horn, M2 × 8 servo tabs, M2 × 8 wrist tabs (V2 references) | as in V2 |
| 1 + 3 | M3 × 8 idle jaw pivot, M2 × 4 gripper horn (V2 references) | as in V2 |

## 5. Views and files

Views: `renders/stage07_{iso,side,front,top,shoulder_L,shoulder_R,gripper}.png` (horizontal pose),
`stage07_pose_floor_side.png` (−40°), `stage07_pose_ground_side.png`, `stage07_pose_ground_iso.png` (−50°, tips on the
ground), `stage07_pose_up_side.png` (+85°); inspection views `stage07_arm_*.png`.
Scripts `stage07/`: `s7_inspect.py`, `s7_build.py`, `s7_validate.py`, `s7_validate2.py`; results
`s7_inspect_results.txt`, `s7_validate_results.txt`, `s7_validate2_results.txt`.
