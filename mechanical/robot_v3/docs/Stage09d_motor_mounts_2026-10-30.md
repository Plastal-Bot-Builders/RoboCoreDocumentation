# RoboCore — Stage 09d: motors attached to the side walls (2026-10-30)

Fred: "The motors are not attached to the frame." Findings (CAD, `stage09d/s15_motor_inspect_results.txt`,
`s15_motor_probe_results.txt`): the DG01D-E gearboxes carry two Ø3.1 through-holes along x at (y −20, z 19.1) and
(y −20, z 36.9), 17.8 mm apart; the rebuilt 3.6 mm side-wall plates still have the matching Ø3.4 holes (open through);
but the gearbox inner faces sit at x ±40.5..40.7 while the wall outer faces are at x ±37.8 — a **3 mm air gap**, and no
screws existed. Saves: "Stage 09d build 1/2" → **"Stage 09d final v3: motor mounts; all caster-bridge inserts
restored"** (timeline 2006). Views `renders/stage09d_*`, scripts `stage09d/`.

## What was built (append-only, named "Stage 09d …")

| Part | Feature | Result |
|---|---|---|
| Tray (both walls) | **mounting pad** x ±(37.8..40.45), y −28..−12, z 14.5..40.5 joined to the wall and floor (clear of the small motor boss at y −31.5) | the gearbox face bears on the pad with 0.22 mm nominal clearance (0.02 to the nearest motor feature); tray 81.15 → **83.21 cm³** |
| Tray | **M3 heat-set insert pockets Ø4 × 5** from the pad face inward on the existing hole axes (x ±(35.45..40.45)); the remaining 1.25 mm of wall keeps the Ø3.4 hole | 4 pockets |
| Hardware | 4 × **heat-set insert M3 Ø4 × 5** in the pockets; 4 × **M3 × 25 button head ISO 7380** (new STEP size) driven from the wheel side through the gearbox holes into the inserts | head x ±(59.4..60.9) under the wheel hub (**1.48 mm** to the wheel face, so the screws go in before the wheel is pressed on); 18.7 through the gearbox, 0.25 gap, 5 mm in the insert, tip 1 mm beyond it still inside the wall (0.5 to the inner face); thread overlap 10.8 mm³ = full engagement |

Load path: motor torque and weight → gearbox face on the pad (16 × 26 mm) → wall → floor; the two screws clamp it,
as on the rev 2 chassis. Interference checks: pad/motor 0; screw/gearbox hole 0.6 mm³ (hole Ø3.08 vs shank Ø3.0 at the
hole chamfers, negligible); screws clear the wheels; inserts seated.

Housekeeping: a first placement pass pointed the screws inward; corrected. Two placement passes briefly moved the
caster-bridge inserts; all four are back at (±44, 67 / 79, z 14.5..19.5) and verified seated (bridge 0.00).

## Physical validation

Real DG01D-E hole spacing and position (17.8 mm, y −20 taken from the vendor model), the gearbox face flatness on the
pad, and the 1.5 mm head-to-wheel clearance with the real wheel hub.
