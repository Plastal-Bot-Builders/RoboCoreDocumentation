# Stage 12: running gear, sensors, joints and balance (tray copy), 2026-11-01

Fusion doc **RoboCore V3 Robot**, parent occurrence `Stage 12 Running gear + sensors (tray copy):1`.
Generator files: `stage12_running_gear/` (`s12_gear.py`, `s12_fit.py`, `s12_sweep.py`, `s12_joints.py`,
`s12_mass_dump.py`, `s12_balance.py`, `s12_balance_plot.py`). Follows the Stage 10 and Stage 11 notes in this folder.

## What was fitted

32 parts on the tray copy (`Ultrasonic housing(Mirror)`, world x -225.6), each one an instance of the same component the
original robot uses (`addExistingComponent`), so they stay in sync with Fred's parts:

| Part | Qty | Where (y, z mm; axle at y 0, z 28) |
|---|---|---|
| DG01D-E motor with encoder + 4 x M3x25 + 4 heat-set inserts | 2 | x +-49.8, y -24 |
| Wheel (3) + Tyre (2) | 2 + 2 | x +-69, y 0, z 28 (tyre r 28) |
| Front caster bridge + 4 x M3x8 + 4 inserts | 1 | y 73 |
| Rear caster saddle + 2 x M3x10 | 1 | y -82.5 |
| Steel ball 12.7 | 2 | front y 73 (0.55 mm above the floor), rear y -82.5 (touching) |
| RoboCore line sensor + 2 x M2x8 | 1 | y 41, under the floor |
| HC-SR04 in the integrated housing | 1 | y 75, z 35 |

Fit check (`s12_fit_results.txt`): the only real clash was the HC-SR04 crystal and its top-centre part against the
integrated housing. Fixed with two pockets in the tray copy ("Stage 12c"). The remaining overlaps are intended: the motor shaft
in the wheel bore, the stretch-fit tyre, thread-forming screws in their pilots and the inserts.

## Lift sweep vs the new parts

`s12_sweep.py` reads the current lift angle from the H2 hole and then moves the arms, links and head by relative transforms. The
first version wrongly assumed the lift started level, which produced a false clash. From -50 to +40 deg there is no clash:

| Lift angle | Closest new part | Gap |
|---|---|---|
| -50 (floor) | front caster bridge vs lower link | 7.3 mm |
| -40 | front caster bridge vs lower link | 14.1 mm |
| -30 / -20 | HC-SR04 vs arm R | 20.0 / 24.7 mm |
| -10 .. +40 | nothing within 5 mm | |

## Joints and rigid groups (saved as version 133)

* `RG Stage 12 chassis`: the tray copy, the whole Stage 11 back (battery, cells, PCB, upper bridge, handle, screws) and
  every static Stage 12 part. Stage 11 parts were not in any group before, so they could be dragged loose.
* `RG Stage 12 wheel left/right`: wheel + tyre.
* `Stage 12 wheel revolute left/right (about the motor shaft)`: as-built revolute joints from the motor to the wheel, built on
  the wheel's r 25 cylinder. Tested: at 37 deg the wheel width stays 14.42 mm and its centre does not move.
* `Stage 12 caster ball front/rear`: ball joints with the ball centre in the socket.

Version 132 ("Stage 12d") was saved, but Fusion closed for an update before the upload finished, and the doc reopened
without the joints. They were rebuilt the same way and saved as version 133.

## Balance: will it stay upright?

**Yes.** The centre of gravity stays ahead of the axle and well inside the area between the wheels and the two casters in
every lift pose, with payloads up to 100 g. The robot cannot tip over in normal driving. Two effects are worth fixing (below).

Method: the model's 405 visible bodies, each at its own volume and centroid. Printed PETG = 1.27 g/cm3 x 0.8 fill
(1.02 g/cm3). TPU, steel and brass parts by volume. Bought modules at catalogue mass, placed at their own centroids: MG90S 13.4 g,
DG01D-E 35 g, 18650 cell 46 g, RoboCore V2 PCB 25 g, HC-SR04 8.5 g, line sensor 6 g. Plus 20 g of wiring at the centre. Lift
poses move the bodies the same way the joints do.

**Total 588 g. With the lift level and no payload, the CG is 12.7 mm ahead of the axle and 34.9 mm high.** The heaviest
items: three cells 138 g (y -18), tray 108 g, two motors 70 g (y -29), two servos 27 g (y +107), PCB 25 g.

![CG vs supports](../renders/stage12_balance_side.png)

| Lift | Payload | CG y | CG z | Wheels | Front ball | Nose lifts at | Tips forward when braking at | Tips sideways in a turn at | Payload that tips it at rest |
|---|---|---|---|---|---|---|---|---|---|
| -50 | 0 | 10.3 | 29.6 | 86 % | 14 % | 3.4 m/s2 | 20.8 m/s2 | 14.1 m/s2 | 442 g |
| -50 | 50 g | 21.7 | 28.6 | 70 % | 30 % | 7.5 | 17.6 | 12.0 | |
| -50 | 100 g | 31.5 | 27.7 | 57 % | 43 % | 11.2 | 14.7 | 10.0 | |
| 0 | 0 | 12.7 | 34.9 | 83 % | 17 % | 3.6 | 16.9 | 11.5 | 331 g |
| 0 | 50 g | 25.8 | 37.4 | 65 % | 35 % | 6.8 | 12.4 | 8.4 | |
| 0 | 100 g | 37.0 | 39.6 | 49 % | 51 % | 9.2 | 8.9 | 6.0 | |
| +40 | 0 | 11.1 | 39.4 | 85 % | 15 % | 2.8 | 15.4 | 10.5 | 398 g |
| +40 | 50 g | 23.1 | 44.9 | 68 % | 32 % | 5.1 | 10.9 | 7.4 | |
| +40 | 100 g | 33.4 | 49.6 | 54 % | 46 % | 6.6 | 7.8 | 5.3 | |

How to read it:

* **Tipping forward when braking:** the tyres can brake at most about mu x g x (wheel share), roughly 4–7 m/s2. Every tip
  threshold is higher than that. The tightest case is 100 g held up at +40 deg: 7.8 vs about 4.2 m/s2.
* **Tipping sideways:** a 0.4 m/s robot would need a turn radius under 3 cm to reach 5 m/s2. It cannot happen while
  driving.
* **Payload that tips it at rest:** 331 g held at full level reach. The lift servo gives out first (see below).
* **Nose lifting:** this is a 0.5 mm rock onto the rear ball, not a fall. Empty, it starts at 2.8–3.6 m/s2. A hard start
  (0 to 0.4 m/s in under 0.15 s) can reach that.
* Sensitivity: with PETG fill 0.7–0.95 and motors 30–40 g, the level CG stays at 12.6–13.1 mm (empty) and 24.8–26.9 mm
  (+50 g), and the total mass is 552–638 g. The verdict does not change.

Lift servo (MG90S, stall torque about 2.2 kg·cm at 6 V), holding at full level reach: 0.41 kg·cm empty, 0.74 with 50 g,
1.07 with 100 g, 1.40 with 150 g. **Practical payload limit is about 100 g** (half of stall torque, for continuous holding).

## What to change

1. **Swap the caster clearances (recommended, small).** The front ball was designed to sit 0.55 mm above the floor and the
   rear ball to touch, which only suits a CG behind the axle. This robot's CG is always 10–37 mm ahead. So it really sits
   nose-down on the front ball (0.43 deg) with the rear ball 0.6 mm in the air, and it rocks between the two balls when it
   accelerates or moves the lift. Better: front ball touching (socket 0.55 mm lower) and rear ball 0.5 mm up as a backstop.
   The robot then sits level, as drawn, and the line sensor holds a constant height. These parts are shared with the
   original robot, so the change belongs on copies of the bridge and saddle for this robot.
2. **Firmware:** ramp the motors to full speed over 0.25 s or more, so the nose does not lift on a hard start. When driving
   with a load, carry it with the lift raised to about +40 deg, and keep it at 100 g or less.
3. **Only if more grip is needed with 100 g loads** (wheels carry 49 % at level reach): move the battery cradle 20 mm back,
   which shifts the CG -5.6 mm. Or add 50 g of ballast at the rear saddle, which shifts it -7.3 mm. Neither is needed for
   stability.

## Caster swap: done (Fred: "Yes, swap them"), saved as version 135

Script `stage12_running_gear/s12_caster_swap.py`, log `s12_caster_swap_log.txt`, fit `s12_caster_swap_fit.txt`.

* This robot now has its own copies (Paste New) of both caster parts:
  `Stage 12 Front caster bridge (lift robot copy: ball touching, 0.5 lower)` and
  `Stage 12 Rear caster saddle (lift robot copy: ball 0.5 up, backstop)`. Fred's `Front caster bridge` and
  `Rear caster saddle` on the original robot are unchanged. The old Stage 12 instances and their ball joints were deleted.
* **Front:** bridge placed 0.5 mm lower and cut where it overlapped the tray copy, which re-seats it on the two pads
  (194.9 mm3, exactly the two 195 mm2 seats x 0.5). The four Ø4.0 insert pockets were deepened 0.5 mm (ceiling back at
  z 19.5), so the inserts and M3x8 screws stay where they were. Ball centre z 6.35, **bottom z 0.00, touching**.
* **Rear:** saddle placed 0.5 mm higher. Its top only touches the frame edge-on, so nothing needed trimming. The flange
  underside was extruded 0.5 mm back down onto the floor (386.9 mm2, 193.5 mm3; pilot holes kept), so the M3x10 screws
  are unchanged. Ball centre z 6.85, **bottom z 0.50, backstop**.
* New `RG Stage 12 casters` (tray copy + both copies) and two new ball joints.
* Checks: no overlap with the tray copy; ball-to-socket clearance 0.20 mm (unchanged); inserts seated with no overlap;
  rear screw thread overlap 12.57 mm3, the same as before; HC-SR04 5.0 mm from the bridge. Lift sweep -50..+40 clear, with
  the closest point now 7.65 mm (link vs the lowered bridge at -50).
* Result: the robot stands level on both wheels and the front ball, the way it is drawn. The rear ball only touches
  when the nose lifts (hard starts), after 0.5 mm. The line sensor now sits at its drawn height. The old nose-down stance
  had it about 0.3 mm lower, so calibrate it on the real robot.
* Fusion notes: proxies of a part copied in the same script are out of date, so the copy landed at the native
  origin (x 0, no offset) and a ball moved the wrong way. Fixed by placing it in a second call. The copy brings about 100
  timeline items with it (the parts' full history).

## Colours and textures (Fred: "Colours and texture"), save "Stage 12f"

Script `stage12_running_gear/s12_colours.py`, renders `renders/stage12_colours_*.png`. RoboCore brand palette, three
filament colours plus black TPU, so a school can print a kit with few spools:

| Colour | Appearance in the doc | Parts |
|---|---|---|
| Navy (brand #1B2A41, shown #243A5C so it reads navy on screen) | `RoboCore PETG navy …`, printed, textured | tray copy (floor, uprights, sonar housing), battery cradle, both caster copies |
| Yellow #F2B01E | `RoboCore PETG yellow …`, printed, textured | lift arms, lift links, both jaws, wheels (override) |
| Cream #F7F1E3 | `RoboCore PETG cream …`, printed, textured | gripper head, upper bridge + carry handle |
| Black TPU | `RoboCore TPU black …`, textured rubber | jaw pads, tyres (override) |
| Brass / chrome / white | Fusion library | heat-set inserts, caster balls, gripper servo horn (overrides) |

* The printed colours are copies of Fusion's "Powder Coat - Rough" (fine bump texture, roughness 0.35), so the parts read
  as a matte FDM surface rather than a glossy plastic. The pads use the "Rubber - Soft" texture.
* Our own components (tray copy, Stage 10/11 parts, caster copies) carry the appearance on their bodies. Parts shared
  with Fred's original robot (wheels, tyres, inserts, balls, servo horn) only get an occurrence override on this robot,
  so the original robot keeps its look. Bought electronics (servos, motors, board, line sensor, HC-SR04) keep their vendor
  colours.
* Not touched: Fred's three loose `Screws M2x4 (gripper horn):1` near the origin are still visible.

## Caster holders shown (Fred: "Add the structures holding the caster wheels"), save "Stage 12g"

The two holder copies from the caster swap were in the model but hidden: `addNewComponentCopy` copied the hidden state of
Fred's originals, which are hidden with the original robot. So the balls looked as if they floated in the colour renders.
Both copies (navy) are now switched on in the lift robot. Nothing else in Stages 10–12 is hidden. Renders:
`renders/stage12_caster_front_close.png`, `stage12_caster_rear_close.png`, `stage12_casters_underside.png`, plus updated
`stage12_colours_front34/rear34.png`.

## Front caster bridge could not be assembled → slides in from the front (save "Stage 12h")

Fred: "But the frame wont have a flat base which we need for 3D printing" / "The front one has no way of fitting in assembly, what do we do?"

* **Print base:** the frame (tray copy) already has one flat base, a single face at z 10.5 (10,605 mm²) across the whole
  footprint. The caster holders and line sensor that hang below it are separate parts screwed on from underneath, each
  printed on its own flat face (bridge and saddle top-face down, as in Stage 09c). Unchanged by this fix.
* **Problem:** the bridge sits on top of the two floor strips and is screwed from below, so it has to go in from above.
  But the sonar housing is part of Fred's frame (one piece) and sits 1 mm over it. On the original robot the housing was a
  separate part, fitted after the bridge. An escape test (move the part 0.2–70 mm along ±x, ±y, ±z against the frame) showed
  the bridge blocked in all six directions. The rear saddle drops in freely from above.
* **Fix:** each floor strip ended in a small locating block at the front (x 36–50, y 83.5–86, z 10.5–24.5). One cut on the
  tray copy removes both blocks (x 35.5–49.0 per side, y 83 to the front, z 14.5–25; 650 mm³). The outer side walls at
  x ≈ 49–51 stay. The bridge now slides in from the front along its two channels, under the housing (1.0 mm gap above the
  span), and is located and locked by the same 4 × M3x8 screws from below. Its y position now comes from the screw holes
  instead of the stops.
* **Checks:** sliding in or out over 0–40 mm touches neither the frame nor the HC-SR04 or line sensor, so the bridge can go
  in after the sonar. In place it seats with zero overlap. The frame base is unchanged (one face, z 10.5). Renders:
  `renders/stage12h_front_slide_in.png`, `stage12h_front_open_low.png`.
* **Assembly order (front):** press the 4 inserts into the bridge ends, slide the bridge in from the front, fit 4 × M3x8
  from below, then snap the ball in from below.
