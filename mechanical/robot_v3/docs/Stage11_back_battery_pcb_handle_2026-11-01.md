# RoboCore — Stage 11: back of the tray copy filled — battery, controller PCB, upper bridge + carry handle (2026-11-01)

Fred chose option 1 for the empty back: "copy the battery cradle with cells, the controller PCB and the upper bridge
onto the tray copy, check they still fit, and add a carry handle to the bridge." Scripts `stage11_back/s11_back.py`
(steps k1–k4), fit check `stage11_back/s11_fit.py` → `s11_fit_results.txt`. Final save **"Stage 11 final: battery
cradle + cells, controller PCB on re-added tabs, upper bridge with carry handle (tray copy)"** (timeline 2673, no
warnings). Parent component "Stage 11 Back: battery, controller PCB, upper bridge (tray copy)". View
`renders/stage11_back_filled_handle.png`.

## Placement

Pure translation by xr = x − 225.6 from the original V3 assembly (the tray copy is mirror-symmetric; a PCB must not be
mirrored). Printed parts are independent copies ("Paste New") so the copy can change without touching the original:

| Part | How | Position |
|---|---|---|
| Battery cradle | Paste New → "Stage 11 Battery cradle (tray copy, PETG)" | x ±29, y −63..28.7, z 11..33 |
| Battery cells (blue 18650 ×3) | instance | y −50.5..15.3, z 15.7..33.7 |
| Controller PCB (RoboCore_V2, KiCad) | instance | x −34..35.5, y ±30, z 50.5..64.3 |
| Upper bridge | Paste New → "Stage 11 Upper bridge + carry handle (tray copy, PETG)" | x ±34, y −39..−24, z 33..82 |
| Screws | 4 × M3×10 button (cradle, from below), 2 × M2×6 + 2 × M2×4 (PCB), 4 × M3×10 button (bridge, from outside) | as the original |

## Fit check findings and fixes

| Finding | Fix (append-only on the tray copy unless noted) |
|---|---|
| The copy had **no controller-board tabs** (the four tabs on the side-frame top chords were gone), so the PCB screws reached nothing | tabs re-added as on the original (front x ±27.5..34.7, y 18..31, z 46..52; rear x ±28.5..34.7, y −31.3..−22.3, z 49..52) + Ø1.7 pilots at the PCB holes (−30.5, 26.65) (30.6, 26.25) (−30.95, −26.8) (30.85, −26.95) |
| **Upper bridge not fixed**: its front pilots (y −25.1, z 44.5) faced solid wall with no hole; its rear pilots (y −33) landed on a 2 mm slot in the side frame | slot patched locally (x ±34.2..37.8, y −35..−31, z 43.5..46.5); Ø3.4 holes through both side frames on both pilot axes; 4 × M3×10 button from outside |
| Cradle screws: button heads sit in floor countersinks made for flat heads (8.6 mm³ each) | none — identical in the original design (flat-head screws were the intended part) |
| Everything else | no clash: cells, cradle, PCB, bridge vs the tray copy, the Stage 10 lift parts and each other |

## Carry handle (on the bridge copy)

Arch plate behind the PCB: y −35.5..−31.5, x ±31, z 34..82, chamfered corners; opening x ±22, z 49..72 for the hand,
the USB-C cable (port at the PCB rear edge, x ±4.5, z 53–57) and the XT30 lead; chamfered 8 × 10 mm grip bar on top
(y −39..−31, z 72..82, x ±22). Bridge 3.38 → 12.13 cm³, one body. Clearances: PCB 1.5 mm, rear board tabs 0.2 mm,
cells 0.3 mm (hold-down), side frames 3.2 mm; the rear pilots were re-drilled where the plate joined the pads.
Printing: lay the arch plate flat (bridge bar standing up).

Assembly note: fit the bridge screws before the motors (the screw heads sit 1 mm from the gearbox faces).
The handle sits behind the robot's CG, so the robot hangs slightly nose-down when carried.
