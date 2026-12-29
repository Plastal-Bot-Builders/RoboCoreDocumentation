# Stage 16: V-wheels inside the frame (V-wheel version, 2026-11-02)

Fred, with four photos of a reference robot: "Instead of them being placed outside with extra components, I would like
for them to be part of the main chassis like the way they've been placed in the reference robot … You can modify the
chassis to accommodate the wheels within the already existing chassis structure."

The rear wells would have cut the ends off the underside branding D. Fred chose "Wheels inside, move text": all four
wheels inside the frame, and the branding re-laid out on this version only.

Fusion doc **RoboCore V3 Robot**, component "RoboCore V3 lift robot - V-wheel version (Stage 15)". Saved as "Stage 16:
V-wheel version - four V-wheels inside the frame …" (timeline 3013). Scripts are in `stage16_wheel_wells/`:
`s16_frame.py` (CadQuery frame edit), `s16_check.py` (offline fit checks, output in `s16_check_out.txt`), `s16_build.py`
(Fusion steps, log in `s16_log.txt`) and `s16_renders.py`. Renders are `renders/stage16_vwheel_{front34,rear34,side,underside,
front_wheel_close,rear_wheel_close,front_wheel_below,underside_branding}.png`.

## What changed

* **The V-wheel version has its own frame now:** "Stage 16 Frame with wheel wells (V-wheel version, PETG)". It is the
  tray copy exported from Fusion, edited in CadQuery and imported back as one solid body (navy, grounded). The lift
  robot keeps the shared tray copy untouched. This copy does not follow later edits to the tray copy; re-run
  `s16_frame.py` on a fresh export to carry such edits over.
* **A fender at each corner.** The wheel runs in a well cut through the floor, between an inner rib and the outer wall,
  under an arched hood (r 13 inside, r 15.5 outside). It is the reference robot's look, with the wheel framed by the
  chassis.
  * The rib holds a **captive M5 nut**: a hex pocket with corners up and down, and a slot open at the bottom so the nut
    goes in from below.
  * The **M5×20 button screw** goes in from outside, with its head on the outer wall. It passes through the wall, a 1 mm
    collar, the wheel's two 625ZZ, the second collar and the rib web, into the nut. Thread engagement is 4.2 to 4.3 mm.
    The collars press only the bearings' inner races.
  * The axle hole is open at the bottom, because the axle sits 1.5 to 2 mm above the bed face. The opening is narrower
    than the screw (4.4 mm front, 3.5 mm rear, against a 5 mm screw), so the screw cannot drop out.
* **Front:** axle at y 71.5, z 12.0, so the wheels touch the floor. Wheels sit at x ±41.8–52.0 and ribs at x ±34.0–40.8,
  2 mm outboard of the lift links (x ±28–32). At the lowest lift pose (−50°) the links pass about 10 mm or more above
  the hoods (worked out from the pivot geometry; not swept in Fusion). The front outer walls move out to x ±55.5 (the
  frame was ±52).
* **Rear:** axle at y −75.5, z 12.5, so the wheels sit 0.5 mm off the floor as backstops. Wheels sit at x ±48.3–58.5,
  behind the motors, with ribs at x ±40.5–47.3.
  * The chamfered corners become square pods reaching y −90.8 (the frame was −84; the Stage 15 beam reached −92).
  * The hoods stop at y −65 to clear the motor ends at −63.9.
  * The first try, at y −73, clashed with a boss on the motor's rear end by 1.6 mm³, so the wheels moved back 2.5 mm.
    They now clear it by about 1.3 mm.
* **Removed:** the front wheel brackets L/R, the rear wheel beam, the 4 M5 washers, the 4 bracket inserts with their
  4 M3×8 screws, and the 2 rear-beam M3×10 screws.
  * The old rear-caster notch and the two rear-beam screw holes are filled in.
  * The old rigid group was replaced by "RG Stage 16 V-wheel version …", which holds the frame plus everything else
    except the lift. The lift stays grounded on its own.
* **Underside branding D, re-laid out on this version only and at the same sizes.** The lockup (38.9 × 10.5 mm) sits
  on top, and "Designed and built in Zambia" and "Plastal-Bot Builders · 2026" (4.6 mm Arial Bold) sit below it.
  Everything is centred between the wells and debossed 0.4 mm. It removes 125.6 mm³, the same marks as before.

## Checks (offline, against parts exported from the V-wheel version)

* The new frame is one solid. Its base is still a single flat bed plane at z 10.5, with nothing below it.
* Wheels, screws and nuts overlap nothing. The wheels and screw heads touch the collars and outer walls (gap 0), and the
  nuts sit with 0.05 mm clearance in the pockets.
* The frame corners clear the motors by 0.39 mm. That is the existing side-wall gap; the new parts are further away.
  Nothing touches the sonar, the line sensor or the Stage 11 back.
* After the move into Fusion, the hardware positions match the offline model to within 0.02 mm.
* Assembly, with the frame upside down:
  1. Drop the nut into the rib slot.
  2. Set the wheel into the well.
  3. Push the M5×20 in from outside and tighten.

  Each part comes out the way it went in.

## Parts change for the V-wheel version

| | Stage 15 | Stage 16 |
|---|---|---|
| Printed | frame (shared) + 2 front brackets 4.75 cm³ each + rear beam 14.8 cm³ | own frame, +11.0 cm³ (fenders 9.1, fills 2.0) |
| Metal parts per robot | 78 | 64 (−4 M5 washers, −4 M3 inserts, −4 M3×8, −2 M3×10) |

That is about 13 cm³ less printed plastic, and roughly 20 g lighter in all.

## Notes

* The floating bearings that show up when the lift robot is hidden in renders are the lift robot's own Stage 13 bearings.
  They are not part of the V-wheel version, so the overview renders are cropped.
* The front fenders widen the nose by 3.5 mm per side. They stay well inside the drive wheels (±76.8).
* The metal-parts PDF and parts document were updated to these counts on 2026-11-02, after Stage 17. They now have separate
  ball-caster and V-wheel columns, the M5 washer row is gone, and a totals row reads 68 / 136 and 64 / 128.
