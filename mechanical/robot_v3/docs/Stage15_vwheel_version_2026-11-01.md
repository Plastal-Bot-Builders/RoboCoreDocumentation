# Stage 15: V-wheel version of the lift robot (2026-11-01)

Fred: "Can you make a copy of another version that uses four 3D printer wheels attached at different points of the robot,
instead of the caster wheels." Choices: four wheels at the corners, the drive pair kept; wheels like his photo (black
POM V-slot "pulley" wheels from 3D printers, two 625ZZ each, M5 bore); the copy lives in this document.

Fusion doc **RoboCore V3 Robot**, component **"RoboCore V3 lift robot - V-wheel version (Stage 15)"**, placed 225.6 mm
further along −x from the lift robot. Saved as "Stage 15: V-wheel version …" (timeline 3027). Scripts
`stage15_vwheels/s15_make_parts.py` (CadQuery parts) and `s15_build.py` (Fusion steps); log `s15_log.txt`. Renders
`renders/stage15_vwheel_{front34,rear34,front_wheel_close,rear_beam_close,side}.png`.

## What it is

* **Shared, not copied:** the frame (tray copy), the whole lift and gripper (Stage 10), the back section (battery, board,
  handle; Stage 11) and the Stage 12 running gear (motors, drive wheels, line sensor, HC-SR04, screws and inserts) are
  instances of the same components. A change to any of them shows in both versions. The frame needed no new holes.
* **Left out:** the front caster bridge, rear caster saddle and both steel balls.
* **New printed parts (PETG):**
  * *Front wheel bracket L and R:* the base takes the old caster bridge's place in each floor-strip channel, using the
    same two M3 heat-set inserts and M3×8 screws from below, and slides in from the front like the bridge. An arm runs
    over the side wall (z 25–29, above the ~24 mm wall) and over the wheel, down to an outer plate with the M5 axle
    boss and a captive M5 nut pocket in its outer face. A 1 mm collar presses the bearing inner race.
  * *Rear wheel beam:* one part across the back. It sits on the floor beside the old saddle notch, using the old saddle's
    two M3×10 thread-forming screws. It rises over the rear rim (z 25.5–29.5) and carries both rear wheels on outer plates
    the same way. About 15 cm³.
* **Wheels:** front pair at x ±56.3–66.5, y 61–85, axle 12.0 mm up, so they **touch the floor** and carry the nose
  (the CG is always ahead of the axle). Rear pair at x ±62.3–72.5, y −92 to −68 (behind the motors), axle 12.5 mm up,
  **0.5 mm above the floor** as backstops. That is the same logic as the caster swap.
* **Axles:** an M5×20 button screw with the head inboard, a DIN 125 washer, the wheel (two 625ZZ), the bracket collar,
  then the captive ISO 4032 nut. The outer face stays nearly flush: the front bolt tip is at x ±75.3 (drive tyres
  ±76.8); at the rear the tips stick out to ±81.3.
* The frame and lift instances are grounded, and everything else is in one rigid group (`RG Stage 15 V-wheel version …`).

## Checks

* Every instance sits exactly 225.6 mm from its original. Fusion first misplaced 22 of 31 (it subtracted the version
  offset along each part's rotated axes); fixed by setting each world transform directly.
* Fit: no overlap anywhere except the designed thread engagement (the rear beam's M3×10, 12.57 mm³ each, the same as
  the saddle). The front brackets sit on the floor strips with the inserts in their pockets. The M5 hardware has 0.15 mm
  in the holes and 0.05 mm in the nut pockets. Wheels are clear of the motors, sonar and battery. Tightest: rear wheel to
  frame edge, 0.27 mm.
* Heights: front wheel bottoms at z 0.00, rear at z 0.50 (side render).

## Trade-offs to know

* The V-wheels are on fixed axles. When the robot turns on the spot, the two front wheels slide sideways on their narrow
  V edge. POM slides easily, but it adds some turning drag compared with the ball caster and may scuff soft floors.
  Swivel mounts or omni wheels would remove that if it matters in testing.
* The V edge is narrow (about 1.5 mm flat), so it rides well on hard floors but may sink into carpet.
* The lift in this version is the shared Stage 10 component without its frame joints, so it is static here. Pose it in
  the main lift robot.

## Hardware for this version (per robot, replaces the casters)

| Item | Qty |
|---|---|
| V-slot POM wheel, OD 24 mm, with 2 × 625ZZ (as in the photo) | 4 |
| M5 × 20 button head screw (ISO 7380) | 4 |
| M5 washer (DIN 125) | 4 |
| M5 hex nut (ISO 4032), captive | 4 |
| M3 heat-set inserts + M3 × 8 (front brackets; same as the old bridge) | 4 + 4 |
| M3 × 10 thread-forming (rear beam; same as the old saddle) | 2 |

Not needed in this version: 2 × ½" steel balls.

## Colours (done after the Fusion restart)

Front brackets and rear beam use `RoboCore PETG navy …` (they match the frame). The V-wheels use `POM black (V-slot
wheel)`, a copy of Fusion's "Plastic - Matte (Black)". All four wheels share one component, so one change colours
them all. The bearings, screws, washers and nuts stay steel. Saved as "Stage 15: V-wheel version - navy brackets and
beam, black POM wheels"; the renders were redone afterwards. The version's rigid group lives inside its own component
(`RG Stage 15 V-wheel version …`).
