# RoboCore V2 — Stage 07: Arm Module and Gripper Integration — inspection (2026-10-27)

Read-only. No geometry changed; the arm parts were shown only for the renders and are hidden again. Timeline 1510.
The Stage 07 brief had not arrived when this was written; the inspection covers what any brief will need.

## 1. What exists (hidden V2 copies in the V3 document, world coordinates, stored pose = boom horizontal)

| Occurrence | Volume | Box (x, y, z) | Notes |
|---|---|---|---|
| `Arm:1` | 10.79 cm³ | x −23..21, y 57..153.3, z 70..102.5 | lattice boom (triangular cut-outs) with a yoke at the shoulder: cheeks x −20.5..−18.5 (left, peg) and 16..19 (right, horn); bores about x at (64, 77): Ø5.4 (peg), Ø14 / Ø39 (reliefs), Ø4.2, Ø2.4 |
| `Jaw L:1`, `Jaw R:1` | 1.06 / 1.37 | y 135..176.3, z 81..94 | modelled **closed** (0.3 mm gap); idle-jaw pivot M3 × 8, gripper-horn screws M2 × 4 |
| `MG90S:2` (wrist servo) | 7.42 | x −15.2..−2.8, y 115..153, z 83..118 | seated in the boom's pocket (0.00 to the arm); visible, not floating |
| `Shoulder horn:1` | 0.15 | x 11.6..15.6 | Ø4.9 bore on the servo spline, Ø2.2 centre screw, 2 × M2 × 5 to the boom |
| `Shoulder peg:1` | 0.70 | x −35..−18.4 | Ø5.0 / Ø4.8 stepped stub, Ø8/Ø9 head outside the left upright; **press fit** in the upright's Ø4.9 bore (0.00 to the tray) |
| `Servo seat`, `Crossbar`, `Peg (1)` ×2 | | | obsolete V3-skeleton parts, hidden |

Reach at 0°: jaw tips y 176 (91 mm ahead of the prong tips); folded at 85°: y 71.

## 2. Shoulder interface as it stands

| Element | Axis (y, z) |
|---|---|
| Upright pivot bores (both sides, Ø4.9) | **64.00, 77.00** |
| Arm bores, shoulder horn, shoulder peg | 64.00, 77.00 |
| **Shoulder servo output shaft (Ø4.9 spline, x 0..14.2)** | **63.29, 77.05** |

→ the servo shaft is **0.71 mm behind** the pivot axis. With the horn on the shaft and the peg in the bore the arm's axis
is skewed 1° and would bind. Fix options: (a) move the shoulder servo +0.71 y (and re-cut the servo bridge's U-slot and
tab holes by the same amount — a 0.7 mm change to a Stage 04 part), or (b) re-cut the two upright bores and keep the
servo. (a) is cleaner; both touch an approved interface, so they wait for your decision.

The peg is a press-fit pin in a Ø4.9 printed bore. If the no-snap-fit rule applies here too, candidates: a 5 mm steel
dowel with an e-clip, or an M5 shoulder screw into a threaded insert in the cheek (the cheek is only 2 mm; the servo
body sits 0.2 mm inside it, so a nut inside the yoke does not fit).

## 3. Sweep against the Stage 01–06 chassis (pivot (64, 77), minimum distances in mm)

| Angle | Servo bridge | Ultrasonic housing | Sensor | Uprights | Shoulder servo | Board | Caster bridge | Lowest point z | Reach y |
|---|---|---|---|---|---|---|---|---|---|
| −40° | 1.2 | 9.4 | 14.5 | 2.5 | 0.2 | 35 | 34 | 15.0 | 160 |
| −35.7° (V2 "floor" pose) | 1.0 | 11.1 | 17.2 | 2.5 | 0.2 | 35 | 37 | **22.3** | 165 |
| −20° | 3.5 | 16.2 | 22.6 | 2.5 | 0.2 | 35 | 46 | 51 | 175 |
| 0° | 5.2 | 18.5 | 23.5 | 2.5 | 0.2 | 35 | 49 | 70 | 176 |
| 45° | 5.2 | 18.5 | 23.3 | 2.5 | 0.2 | 35 | 49 | 70 | 134 |
| 85° | 5.2 | 18.5 | 23.3 | 2.5 | 0.2 | 35 | 49 | 70 | 71 |
| 95° | 4.1 | 18.5 | 23.3 | 2.5 | 0.2 | 35 | 49 | 70 | 71 |

- Nothing collides anywhere in −40..95°. The 0.2 mm to the shoulder servo is the relief disc designed into the V3 arm copy;
  the 2.5 mm is cheek-to-upright.
- **The gripper does not reach the ground**: at the V2 floor pose the jaw tips are 22 mm above the tyre contact plane
  (the pivot is now 77 mm up). Extrapolating 1.5 mm/°, ground contact needs ≈ −50°, but the boom passes the servo-bridge
  posts with 1.0–1.2 mm at −36..−40° and will touch them a few degrees further. Ground pick-up therefore needs either a
  longer/cranked forearm, a lower pivot, or a servo bridge with shorter posts — a design decision for the brief.
- At the floor pose the jaws reach y 125..165 and z 22..42, the wrist servo z 35..73: all ahead of the nose, clear of the
  ultrasonic cans (≥ 11 mm).

## 4. What the hidden arm is, stylistically

A V2 lattice boom (10.8 cm³) with a closed two-jaw gripper driven by the wrist MG90S. If Stage 07 restyles or re-details
it, the interfaces to keep are: the yoke cheek positions and bores (x −20.5..−18.5 / 16..19, Ø5.4 / Ø4.9), the horn screw
pattern, the wrist-servo pocket, the jaw pivots and horn, and the relief around the shoulder servo.

## 5. Views

`renders/stage07_arm_iso.png`, `stage07_arm_side.png`, `stage07_arm_shoulder.png`, `stage07_arm_gripper.png` (stored
pose), `stage07_arm_floor_side.png`, `stage07_arm_floor_iso.png` (−35.7°). Script `stage07/s7_inspect.py`, results
`stage07/s7_inspect_results.txt`.
