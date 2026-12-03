# Stage 13: bearings in the gripper, bearing provision at every lift pivot (2026-11-01)

Fred: "Can this section use some bearing and every other join have the provision of bearing for easy rotation" (photo
of the gripper head from below: both jaw gears turned plastic-on-steel).

Fusion doc **RoboCore V3 Robot**, saved as **"Stage 13: 683ZZ bearings …"**. Script `stage13_bearings/s13_bearings.py`
(logs `s13_features_log.txt`, `s13_verify_log.txt`). Bearing STEP from `hardware/tools/gen_hardware_bearings_m3.py`
(`hardware/step/Bearing_683ZZ_3x7x3.step`, plus `Bearing_MR63ZZ_3x6x2.5.step` as a spare option).

## One bearing size: 683ZZ (3 × 7 × 3)

Chosen because it fits the 4 mm plates and the Ø11 lugs (2 mm wall around a Ø7.1 press-fit pocket). An M3 button head
(Ø5.7) bears on the inner ring only (the outer-ring shoulder is about Ø6.0), and a Ø5.0 boss bears on the inner ring
from the other side (inner-ring shoulder about Ø4.2).

| Joint | Moving part (gets the bearing) | Fixed side | What was added |
|---|---|---|---|
| P2 left/right | follower links | frame uprights (tray copy) | Ø7.1 × 3.0 pocket from the link's outer face, web opened to Ø5.6; Ø5.0 boss on the upright (x ±27.5 → ±29.0) |
| H1 left/right | lift arms | gripper head side plates | same pocket in the arms; Ø5.0 boss on the head (x ±27.6 → ±29.0) |
| H2 left/right | follower links | gripper head side plates | same as H1 |
| Jaw L | jaw hub, both ends | head (M3 × 40 axle) | 2 pockets (z 56.8–59.8, 78.1–81.1), bore opened to Ø4.4 so the jaw rides only on the bearings; 0.25 mm Ø5.0 seats on the bottom plate and under the left pivot boss (0.05 mm play per side) |
| Jaw R | jaw hub, bottom | head (new M3 × 8 stub from below) | pocket at the hub bottom; the old Ø5 screwdriver hole filled, Ø3.3 hole + Ø6.2 counterbore like the left; 0.25 mm seat |
| P1 left | (already) | | MR85ZZ in the upright with the Ø5 dowel in the arm, unchanged |
| P1 right | (already) | | arm on the servo spline (servo bearing), unchanged |

**Screws and nylocs at P2/H1/H2 are unchanged** (same lengths and positions): each head now clamps the bearing's inner ring
against the boss, and the plate rides on the outer ring.

## Hardware added

* 9 × 683ZZ: 6 at the lift pivots, 2 in jaw L, 1 in jaw R.
* 1 × M3 × 8 button screw (jaw R lower stub axle).

New rigid groups so each bearing moves with its part: link bearings, arm bearings, jaw L bearings, jaw R bearing, and
head + stub.

## Checks

* Placement: no overlap with any part. Every bearing touches its pocket, screw or axle and boss; the jaw bearings have
  0.05 mm to each seat.
* Motion: lift at −50, 0 and +40 deg, jaw at −20 and +15 deg. Bearings stay seated (gap 0, overlap 0) and none touches
  the frame.
* Clearances: links vs frame, links/arms vs head, and jaws vs head are all ≥ 0.3 mm, so nothing rubs except through
  the bearings.
* Fred's lift pose (−38.4 deg) restored. The timeline rebuild had already put it back after the new features, so the
  bearings on moving parts were placed relative to that pose (rotated with their arm or link, moved with the head).

## Assembly change at jaw R

The Ø5 hole under jaw R was only screwdriver access for the servo horn's centre screw (M2 × 4). The lower bearing now
traps jaw R and the horn between the servo and the stub (0.05 mm play against about 3 mm of spline), so the centre screw is
**optional**. New order:
1. Screw the horn to jaw R (2 × M2 × 6) and press the 683ZZ into the hub.
2. Put the jaw in the head and fit the M3 × 8 stub from below.
3. Drop the servo in from above onto the horn spline, then fit the servo tab screws.

## Print notes

The pockets are Ø7.1 for a PETG press fit. If a printer makes holes oversize, add a drop of CA or reprint at Ø7.0. The
0.25 mm seats print as one or two layers on the head; keep them, because without them the jaw would rub the plate.
