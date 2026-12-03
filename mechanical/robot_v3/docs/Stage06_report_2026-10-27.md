# RoboCore V2 — Stage 06: Ultrasonic Sensor Housing and Front-End Integration (2026-10-27)

Fusion document **RoboCore V3 Robot**. Saves: "Stage 06 checkpoint: before the ultrasonic housing and front-end
integration" (timeline 1441) → build (foot-on-crossbar version, abandoned) → build v2 (ear-mounted) →
**"Stage 06 final: ultrasonic housing validated (ears screwed to the upright front faces, 2x M2; sensor at y 74 / z 23.5;
STL exported)"** (timeline 1505). The earlier standalone design "RoboCore Sensor Housing" (own document, 2026-10-26,
snap-fit) is untouched and serves as the before.

Status: **PASS.** New independent component **Ultrasonic housing** (one body, 3.49 cm³ ≈ 4.4 g PETG), the imported
HC-SR04 moved into it and shown, one small chassis interface added (two Ø1.7 pilots in the upright front faces).

---

## 1. Measured (Fusion, not screenshots)

| Item | Measurement (robot frame, mm) |
|---|---|
| Nose | crossbar y 53.25..59.75 (top z 14.5) at |x| ≤ 24; prongs x ±(37..51), y 60..84, curbs x ±(50..52); tip bars y 84..85, z 14.5..24 |
| Front caster bridge (Stage 03) | pads z 14.5..21 on the prongs, span z 16.5..**21.0** at y 64..82 across x ±49 with lightening windows x ±(15..30), y 68..78; caster block below, z 5.5..16.5; its four M3 screws come from below |
| Uprights (Stage 04) | front faces at x ±(23.5..27.5): y 68.5 (z 24..30), 68.75 (32..36), 69.0 (38..44), **69.25 (46..52)**; solid ≥ 9 mm behind the face at z 49 |
| Servo bridge (Stage 04) | plate x 2.75..6.75, y 40..76, bottom z **54.1**; cross bar y 46..54, z 54..63 |
| Line sensor | PCB y 29.1..53.1, z 10.5..12, in the floor recess — no conflict with anything at the nose |
| HC-SR04 (imported, was hidden) | PCB **44.0 × 19.5 × 1.6** (x ±22, z 20.5..40.0 in the old pose), cans **Ø16, 12 long, 26 mm pitch**, centres at the PCB mid-height; corner holes Ø1.5 at (±20.5, 1.7 from the edges); **right-angle header**: pins leave the back face horizontally at 18 above the bottom edge, run 4 mm back, then rise 8 mm (tips 7 above the top edge); front-side crystal Ø4 at the bottom centre; back-side parts to 4.4 mm behind the PCB, bare at the bottom corners |
| Sensor pose change | moved **+5.4 y, +3.0 z** (orientation unchanged): PCB front face y 74.0, back 72.4, bottom z 23.5, top 43.0, can faces y 86.0 (1 mm ahead of the prong tips), can axes at (±13, 33.5) |

## 2. Why the mount changed during the stage

The first build put a foot on the crossbar with two M3 screws from below and a neck over the caster bridge. Validation
showed it **could not be removed with the caster bridge fitted**: the heel occupied the 4.5 mm gap behind the span,
extraction needed 7 mm of lift, and the servo-bridge plate sits only 2.1 mm above the ears. It also touched the floor
by 0.1 mm. That build and its two crossbar holes were deleted (tray back to 82.603 cm³) and the design moved to the
sketch's own idea: the raised ears are the mounting lugs.

## 3. The housing (component `Ultrasonic housing`, all features named)

- **Shell** x ±24.9, y 69.75..76.5, z 21.5..45.8 (walls 2.4 side, 2.5 front, 1.8 bottom, 2.0 top), open rear.
  Bottom face 0.5 mm above the caster bridge span; rear plane 0.5 mm ahead of the upright faces.
- **Eyes** Ø16.6 at (±13, 33.5) with Ø19.4 × 0.8 counterbore bezels (the sketch's rings, printable face-down).
- **Ears / lugs** x ±(17..27.5), z 45.8..52, with a 2.5 mm chamfered inner corner and a lowered top edge between them;
  their rear faces reach back to y 69.25 onto the upright front faces (the shell behind stays 0.5 clear).
  **2 × M2 × 12 thread-forming screws** through Ø2.4 holes with Ø4.2 × 2.5 counterbores (the "openings in the ears")
  into **new Ø1.7 × 6 pilots in the uprights at (±25.5, z 49)** — the only chassis change
  ("Stage 06 cut: housing M2 pilots in the upright front faces").
- **PCB retention** (independent of the chassis screws): pocket x ±22.5, z 23.3..43.8, front wall stop at y 74.0; two
  keeper lugs at the bottom rear corners (x ±21) with Ø1.7 pilots for **M2 × 4 pan-head + washer** from above, the
  head overlapping the PCB's bare back-face corner. The cans pass the eyes with 0.3 mm; nothing squeezes them.
- Front-wall **crystal slot** (x ±5.5, z 23.4..28.6) and **header-tail relief** (x ±5.5, z 40.2..43.8, 1.5 deep).
- Two **cable-tie slots** in the top wall (x ±(5.4..7)); lower corner chamfers 4 mm; front vertical edges r 1.5.
- User parameters `ush_*` record the driving values (face, rear, PCB, eyes, ears, pilots); the geometry itself is built by
  `stage06/s6_build2.py` (re-run to regenerate).
- Export: `mech/sensor_housing/RoboCore_Ultrasonic_Housing_v2_stage06.stl` (the component alone).

Not carried over from the sketch: the small feet on the lower edge (they were the snap hooks; a screw mount gives them
no job) and raised bezels (counterbored instead so the face prints flat).

## 4. Validation

| Check | Result |
|---|---|
| Transducer alignment | both eyes clear within r 8 and solid at r 10.2; cans inside the eyes; can faces y 86.0 |
| PCB retention | PCB in its pocket (min distance 0.00 = resting), top clear 0.8, keeper lugs/pilots in place |
| Connector access | header pins exposed behind the open rear; **a straight 1×4 DuPont housing on the upturned pins overlaps the servo-bridge plate** (envelope x ±5.1, z 43..57 vs the plate at x ≥ 2.75, z ≥ 54.1: contact) → the pins must point rearward (bend the upturned 8 mm back, or solder leads): that envelope (x ±5.1, y 54..68.4, z 40..45) clears the servo bridge by 8.8, the housing by 1.35, the line sensor by 28 |
| Housing ↔ chassis | lugs on the upright faces (0.05), caster bridge 0.50, servo bridge 8.2, line sensor 19, sensor ↔ servo bridge 3.9, ↔ caster bridge 2.5, ↔ tray 3.1 |
| Fastener access | ear screws from the front (counterbored heads visible), keeper screws from above through the open rear |
| Caster / bridge | 0.5 mm above the span; the bridge's screws and lift-off path untouched (the housing comes off first by sliding forward: +3/+8/+15 mm keep ≥ 0.5 to the bridge and ≥ 8 to the servo bridge) |
| Line sensor, ground clearance | unchanged (nothing below z 21.5 at the nose) |
| Servo / arm | hidden arm swept −35.7..85°: ≥ 11.1 mm to the housing, ≥ 17.2 to the sensor, ≥ 23 to the rearward cable |
| Interference | only the known motor-shaft / wheel-bore touch (after extending the tail relief by 0.8 mm) |
| Chassis | tray 82.603 → 82.577 cm³ (the two pilots); one body; 7 timeline warnings (= baseline) |

## 5. Before / after

| | 2026-10-26 design (`mech/sensor_housing/`, `renders/stage06_before_*.png`) | Stage 06 |
|---|---|---|
| Fit | hooks into floor openings that no longer exist; 57 wide between truss legs that moved; sat on the floor edge | hangs on the Stage 04 uprights, 0.5 above the Stage 03 caster bridge |
| Attachment | 2 fixed hooks + 2 flexible latch fingers + wings + ribs (snap) | 2 × M2 screws into the uprights, slide-forward removal |
| PCB retention | flexible side clips | pocket + 2 keeper screws |
| Volume | 16.2 cm³ | 3.49 cm³ |
| Face | ears with windows, raised bezels, feet | ears with counterbored screws, counterbored bezels, no feet |

## 6. Printability and assembly

Print **face-down** (front face on the bed): 7.25 mm tall, no overhangs (ears, lugs and keeper lugs all grow
straight up; the eyes, slot, counterbores and screw holes are vertical openings), no supports. Assembly: slide the
HC-SR04 in from the rear until the cans seat in the eyes, fit the two keeper screws from above, bend or route the
header pins rearward, plug the cable, tie it to the top-wall slots, offer the housing to the nose and drive the two
ear screws into the uprights. Removal is the reverse; the caster bridge and servo bridge stay in place.

## 7. Fasteners (not modelled; McMaster insert is a UI dialog)

| Qty | Item | Where |
|---|---|---|
| 2 | M2 × 12 thread-forming pan head for plastic (verify, e.g. McMaster 96817A?) | ears → upright front faces |
| 2 | M2 × 4 pan head + M2 washer (Ø5) | PCB keepers |
| 2 | 2.5 mm cable ties | top-wall slots |

## 8. Unresolved

1. **Cable exit**: a standard straight DuPont housing cannot be used on the upturned header pins (it hits the servo-bridge
   plate); the pins need to be bent rearward or the leads soldered. Alternatively the whole sensor could shift 3.5 mm
   to −x, which was rejected to keep the face symmetric.
2. Two new Ø1.7 pilots in the upright front faces (chassis interface change) — confirm or delete the feature.
3. Real HC-SR04 boards vary slightly (hole size, header style); the pocket has 0.5 mm per side and 0.8 mm on top.
4. The cans stand 9.5 mm proud of the face and 1 mm ahead of the prong tips: they are the robot's foremost point; the
   prong curbs protect them laterally only.
5. The old "RoboCore Sensor Housing" document is obsolete for this chassis; keep for reference or archive.

## 9. Files

- Views: `renders/stage06_{iso,front,side,front_closeup,mount_under,rear_closeup,top,exploded,housing_iso,housing_rear_iso,housing_front,housing_side}.png`; before: `renders/stage06_before_housing_front.png`, `stage06_before_housing_fit_iso.png`.
- Scripts `stage06/`: `s6_sensor.py`, `s6_probe.py` (read-only measurements, results `s6_sensor_measurements.txt`, `s6_probe_results.txt`), `s6_build.py` (abandoned foot version), `s6_build2.py` (final), `s6_fix.py`, `s6_validate.py` (+ `s6_validate_results.txt`).
- STL: `mech/sensor_housing/RoboCore_Ultrasonic_Housing_v2_stage06.stl`.
