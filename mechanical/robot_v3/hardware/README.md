# RoboCore V3 hardware library (STEP)

STEP models of every purchased fastener, insert and bearing used in the "RoboCore V3 Robot" Fusion document, so the
assembly can be rebuilt or shared without the McMaster-Carr insert dialog. The files are generated to the ISO /
catalogue dimensions by `tools/gen_hardware.py` (CadQuery, run with
`uv run --no-project --python 3.12 --with cadquery python -I gen_hardware.py step`). They are dimensionally correct
stand-ins: cosmetic threads are not modelled, the bearing is a shielded ring pair without balls, and the inserts carry a
representative knurl. If you later download a vendor model (TraceParts, Misumi, Accu, Ruthex, SKF/NSK/NMB), it can
replace the file of the same name one-for-one; the Fusion placements are listed below.

Each part is modelled with its axis along +Z and its seating / entry face at z = 0: screws have the head at z 0..k and the
shank at z 0..−L; inserts have the body at z 0..−L; the bearing and the dowel run z 0..width.

| File | Standard / size | Used (qty) | Placement in the robot (world mm; +Z of the file → axis given) |
|---|---|---|---|
| `Bearing_MR85ZZ_5x8x2.5.step` | miniature ball bearing MR85-2Z, 5 × 8 × 2.5 | 2 | +Z→+X; origins (24.95, 64, 77) right and (−27.45, 64, 77) left, in the Ø8.1 pockets of the uprights |
| `Dowel_ISO2338_5m6x10.step` | ISO 2338 dowel 5 m6 × 10, steel | 1 | +Z→+X; origin (−28.5, 64, 77); pressed in the arm's left cheek, runs in the left bearing |
| `Screw_ISO7045_M2x20_pan.step` | ISO 7045 pan head M2 × 20 | 1 | +Z→+X; origin (28.75, 64, 77); through the printed sleeve and the arm cheek into the MG90S spline |
| `Screw_ISO7380_M3x8_button.step` | ISO 7380-1 button head M3 × 8 | 4 | +Z→+X at (27.45, 47.5, 56) and (27.45, 51, 62); +Z→−X at (−27.45, 47.5, 56) and (−27.45, 51, 62); uprights → bridge pad inserts |
| `Screw_ISO7045_M2x6_pan.step` | ISO 7045 pan head M2 × 6 | 2 | +Z→−X at (0, 44.51, 76.95) and (0, 72.51, 76.95); servo tabs → plate inserts |
| `Screw_ISO7045_M2x10_pan.step` | ISO 7045 pan head M2 × 10 (thread-forming in the Ø1.7 pilots) | 2 | +Z→+Y at (±25.5, 74.0, 49.0); housing ears → upright front posts |
| `Insert_heatset_M3_OD4.0_L5.0.step` | brass heat-set insert M3, Ø4.0 × 5.0 (for a Ø4.0 pocket) | 4 | +Z→+X at (23.5, 47.5, 56), (23.5, 51, 62); +Z→−X at (−23.5, …); bridge pads |
| `Insert_heatset_M2_OD3.2_L3.0.step` | brass heat-set insert M2, Ø3.2 × 3.0 (for a Ø3.2 × 3.2 pocket) | 2 | +Z→−X at (2.75, 44.51, 76.95) and (2.75, 72.51, 76.95); bridge plate |

Unchanged V2 reference screws (boom-to-horn M2 × 5 ×2, wrist tabs M2 × 8 ×2, gripper horn M2 × 4 ×3, idle jaw M3 × 8)
remain as the V2 reference bodies in the document.

## Where to buy (besides McMaster-Carr)

BMG (Bearing Man Group) in Zambia for bearings, M3 screws and 5 mm dowel / silver-steel rod; RS South Africa
(za.rs-online.com: SMR85ZZS bearing, M3 brass inserts); Seweb / Desertcart ZA (Ruthex inserts); AliExpress (all items,
3–6 weeks); Adafruit (M3 insert packs, screw kits); RobotShop / Hobbyking (MR85ZZ as RC spares). Local hardware stores
cover M3; M2 × 20 and M2 × 6 are easiest from AliExpress or electronics suppliers.

## Where to get vendor CAD models

TraceParts (free account) and CADENAS 3Dfindit host most ISO fasteners and inserts; Misumi (account) has bearings, dowels
and screws with STEP; Ruthex, igus, SKF/NSK/NMB publish STEP on their product pages; Accu (accu.co.uk) offers CAD
downloads on fastener pages. GrabCAD has community libraries (account). Always check the datasheet dimensions against
the downloaded model before swapping.

## Second pass (2026-10-30): the remaining interfaces

Found by scanning every screw-sized hole and pilot in the model (`stage09b/s13_holes_results.txt`) and matching the
coaxial ones across parts.

| File | Standard / size | Qty | Placement (world mm; file +Z → axis) |
|---|---|---|---|
| `Insert_heatset_M3_OD4.0_L5.0.step` | M3 insert Ø4 × 5 | 4 | +Z→−Z, entry at (±44, 67, 14.5) and (±44, 79, 14.5): front caster bridge pads, pockets open to the floor side |
| `Screw_ISO7380_M3x8_button.step` | ISO 7380 M3 × 8 | 4 | +Z→−Z, head seat at (±44, 67 / 79, 10.5): floor → caster bridge inserts, from below |
| `Screw_ISO7380_M3x10_button.step` | ISO 7380 M3 × 10, thread-forming | 6 | +Z→−Z, head seat z 10.5 at (±17, −78.5) rear saddle pilots Ø2.5 and at (±10, −57.5), (±10, 22.5) battery cradle pilots Ø2.5 (through the Ø2.5 floor holes), from below |
| `Screw_ISO7045_M2x6_pan.step` | ISO 7045 M2 × 6, thread-forming | 2 | +Z→+Z, head on the PCB top z 53.5 at (−30.5, 26.6) and (30.6, 26.2): controller PCB front tabs (Ø1.7 × 6 pilots) |
| `Screw_ISO7045_M2x4_pan.step` | ISO 7045 M2 × 4, thread-forming | 2 | +Z→+Z at (−30.9, −26.8, 53.5) and (30.9, −26.9, 53.5): controller PCB rear tabs (Ø1.7 × 3 pilots over the upper bridge pads) |
| `Screw_ISO7045_M2x8_pan.step` | ISO 7045 M2 × 8, thread-forming | 2 | +Z→−Z, head seat z 10.5 at (±25.5, 40.1): line-sensor PCB → floor pilots, from below |
| `Screw_ISO7045_M3x16_pan.step` | ISO 7045 M3 × 16 — PROVISIONAL | 4 | +Z→−Z, head seat at (±7.5, 73, 5.5) and (±7.5, −82.5, 5.0): casters → bridge / saddle, from below |
| `Nut_ISO4032_M3.step` | ISO 4032 M3 nut — PROVISIONAL | 4 | +Z→+Z at (±7.5, 73, 18.4) and (±7.5, −82.5, 18.4): in the round pockets of the bridge span / saddle |

Not fitted, with reason: the ultrasonic housing's PCB keeper lugs are only 1.4 mm thick after the housing rework (pilots
z 21.9..23.3), so no standard M2 screw can engage without protruding under the housing; the upper bridge's four Ø2.5
pilots (x ±(28..33.5) at y −33 / −25, z 44.5) have no matching holes in the rebuilt side-wall plates; the HC-SR04's own
Ø1.5 corner holes are unused (the PCB is held by the housing pocket); the wheel hubs keep their V2 geometry.

## Casters (2026-10-30, Stage 09c)

| File | Standard / size | Qty | Placement |
|---|---|---|---|
| `Ball_steel_12.7_half_inch.step` | ½-inch (12.7 mm) chrome-steel ball (bearing ball, G100 or better) | 2 | ball bottom at (0, 73, 0.5) in the front bridge socket and (0, −82.5, 0.0) in the rear saddle socket; snapped in from below |

The provisional caster screws (M3 × 16) and nuts listed above are no longer used; the sockets are printed into the carriers.

## Motor mounts (2026-10-30, Stage 09d)

| File | Standard / size | Qty | Placement |
|---|---|---|---|
| `Screw_ISO7380_M3x25_button.step` | ISO 7380-1 M3 × 25 | 4 | +Z→+X at (59.4, −20, 19.1) and (59.4, −20, 36.9) right; +Z→−X at (−59.4, …) left: head on the gearbox outer face (under the wheel), shank through the gearbox into the wall inserts |
| `Insert_heatset_M3_OD4.0_L5.0.step` | M3 insert Ø4 × 5 | 4 | +Z→+X entry at (40.45, −20, 19.1 / 36.9) right, +Z→−X at (−40.45, …) left: pockets through the 2.65 mm mounting pads into the walls |

## Protection board (2026-11-17, Stage 20)

| File | What | Qty | Placement |
|---|---|---|---|
| `Protection_board_1S_DW01_4x8205A_PLACEHOLDER.step` (+ `_boxes.json`, the same boxes for Fusion) | 1S Li-ion protection board, DW01 + 4 × 8205A, B−/B+ nickel tabs and P−/P+ pads on the underside. **PLACEHOLDER 40 × 8 × 1.0, not measured** | 1 per robot | standing in the cradle rear holder: centre (0, −65.5, 25) robot mm, board x → robot +x, board y → robot −z, component side (+z) → robot +y (toward the cradle) |

Generator `tools/gen_protection_board.py`: change L, W, T and the tab/pad positions once the real board is measured, then re-run.
