# RoboCore balance bot — Fusion build report (2026-11-09)

A small two-wheel self-balancing robot, printed in PETG and TPU, that tests the RoboCore V2 controller under a hard
real-time load. It supersedes the layout in `BalanceBot_concept_2026-11-09.md` (2 × 18650 on top, XRP motors).

Fusion: document **"RoboCore Balance Bot"**, last save **"D2: deck underside trimmed flat"**. Built by the scripts in
`fusion/` (append-only stages, logs in `fusion/logs/`).

![iso](../renders/d2_iso.png)

## 1. Layout as built

| | |
|---|---|
| Overall size | 146 W × 92 D × 126 H mm (W over the tyres, D over the parking legs, H to the XT30 top) |
| Mass (estimate) | 392 g |
| Centre of mass | 70 mm above the ground = **30 mm above the axle**, on the axle line front to back |
| Wheels | Ø80 printed PETG wheel + 10 mm TPU tyre, double-D press fit on the motor shaft; wheel centres x ±68.3, axle z 40 |
| Motors | the red SparkFun DG01D-E gearmotors with encoder (`mech/robot/vendor/sparkfun_DG01D-E`), standing upright, output shaft on the axle |
| Battery | the 3 × 18650 holder from `mech/robot/export/components` (`Battery_holder_3x18650.step`), **flat on its base** on a printed tray, between the motors, right under the controller; cells run front to back |
| Controller | RoboCore V2 on a 3 mm deck at z 106, on 5 mm standoffs; antenna forward, USB-C and XT30 at the back, nothing above the board |
| Parking legs | front and rear; the robot rests on one at about 11° when switched off |

How the parts stack, bottom to top:

1. **Frame** (one printed body): bottom brace, two 4 mm side plates at |x| 31.25–35.25, outboard motor pads, parking legs.
   Each side plate has a window for the motor's encoder cover and plug.
2. **Battery tray**: a 3 mm plate (top at z 66) on four Ø8 posts that stand on the brace. Four corner end stops locate the
   holder front and back and stay clear of its spring tabs. The side plates locate it left and right.
3. **Battery holder**: sits flat on the tray. Gaps: 0.5 mm to the side plates, 4.45 mm to the motors, 20.2 mm under the deck.
4. **Deck**: screwed to four seats on the plate tops; the board on its four standoffs.

| Front | Side |
|---|---|
| ![front](../renders/d2_front.png) | ![side](../renders/d2_side.png) |

| Battery between the motors | Frame and tray without the wheels |
|---|---|
| ![battery](../renders/d2_battery_between_motors.png) | ![frame](../renders/d2_frame_inside.png) |

More views in `renders/d2_*.png`: rear iso, top, motor mount, battery front, board and XT30.

## 2. How the design got here (changes asked for today)

| Stage | Change |
|---|---|
| B1–B4 | First build from the concept: frame, deck, top battery cradle, Ø80 wheels, hardware, joints, checks |
| C1–C2 | **Red DG01D-E motors** replace the XRP motors; **3-cell holder** replaces the 2-cell cradle; encoder cover clearances cut into the plate crossbar and top slot |
| C3–C4 | Battery **lowered between the motors**, right under the controller (holder on its side in a cradle) |
| D1–D2 | Holder **flat on its base** on a tray. The holder is wider lying flat, so each motor and wheel moved out 14.5 mm and the side plates were rebuilt around it. Deck posts removed, deck underside trimmed flat, XT30 now free |

## 3. Checks (Fusion, 2026-11-09)

- **Interference:** none between printed parts, motors, holder, board and wheels. The only overlaps are designed ones:
  screw threads in heat-set inserts, M2 thread-forming screws in the standoffs, and the tyre stretched on the rim.
- **Clearances:** encoder plug envelopes 6.8 mm from the holder and 3.2 mm from the frame; wheel to motor screws 1.7 mm.
- **Joints:** two revolute wheel joints on the axle line (x ±68.3, z 40); chassis and wheels are grouped.
- **Frame and deck** are single bodies.

## 4. Mass, centre of mass and feasibility

| Item | Mass |
|---|---|
| 3 × 18650 cells (46 g each, assumed) | 138 g |
| Wheels + tyres (PETG 60 %, TPU 100 %) | 64 g |
| Red gearmotors (2 × 31 g, assumed) | 62 g |
| Frame, tray, deck (PETG 60 %) | 54 g |
| V2 board (assumed) | 26 g |
| Holder + springs | 18 g |
| Fasteners, wires, strap | 29 g |
| **Total** | **392 g** |

| Quantity | Value | Basis |
|---|---|---|
| Centre of mass | 30 mm above the axle | Fusion physical properties + assumed masses above |
| Inertia about the axle | ~8.3 × 10⁻⁴ kg·m² | same |
| Fall time constant | ~85 ms | inverted pendulum |
| Torque to hold a 15° lean | 0.015 N·m per motor, about 10 % of the 0.15 N·m stall torque | m·g·L·sin 15° / 2 |
| Stall current | ~0.75 A at 6 V, below the 1.0 A driver trip | DG01D-E data |
| Top speed | ~0.5 m/s (~120 rpm loaded at the 5.1 V boost output, Ø80 wheel) | v = n·π·D |
| Runtime | roughly 9 h on 3 × 2600 mAh at ~3 W average | estimate |

The low battery puts the centre of mass only 30 mm above the axle. The robot therefore falls a little faster than the
concept (85 ms instead of 92 ms) but has a large torque margin. A 400 Hz loop still gives about 34 samples per time
constant. If tuning turns out to be hard, raising the deck is the simplest way to slow the fall.

## 5. Parts list

**Printed** (`export/`, STL in mm):

| File | Qty | Material | Suggested orientation |
|---|---|---|---|
| `BalanceBot_Frame.stl` | 1 | PETG | upside down on the four deck seats, with a brim; let the slicer support the small ledges under the seats and pads |
| `BalanceBot_Battery_tray_flat.stl` | 1 | PETG | plate on the bed, posts up |
| `BalanceBot_Deck.stl` | 1 | PETG | plate on the bed, standoffs up |
| `BalanceBot_Wheel_80_x2.stl` | 2 | PETG | flat face down |
| `BalanceBot_Tyre_80_TPU_x2.stl` | 2 | TPU | flat |

Roughly 90 g PETG and 30 g TPU. The orientations have not been checked in a slicer yet.

**Fasteners**, all from the allowed V3 packs:

| Qty | Part | Where |
|---|---|---|
| 4 + 4 | M3 × 25 button head + M3 insert 4 × 5 | motor gearboxes to the frame pads, from the wheel side |
| 4 + 4 | M3 × 10 button head + M3 insert | deck to the plate tops |
| 4 + 4 | M3 × 10 button head + M3 insert | tray posts to the brace, from below |
| 4 | M2 × 6 pan head, thread-forming | board to the deck standoffs |

**Re-used:** V2 controller, two red DG01D-E motors with their encoder cables, the 3 × 18650 holder.

**To buy:** 3 × 18650 cells, a 1S protection board, and a female XT30 pigtail.

## 6. Open items before the first run

1. **Wire the holder 1S3P (all three cells in parallel).** The V2 board takes a single Li-ion cell. A holder wired in
   series gives 11.1 V and would damage the board's input. Add a 1S protection board, because the V2 board has none.
2. **E-015 blocks the motors.** The motor sockets J301/J302 are back to front for these motor cables. The robot cannot
   drive or read its wheels until the reversed cable is confirmed.
3. **Hold the holder down.** It is boxed in on all sides but can lift up to 20 mm under the deck in a fall. Use a strap,
   a cable tie or double-sided foam tape until a strap slot is added.
4. **Shaft press fit.** The motor shaft flats measure 3.68 mm and the wheel bore flats 3.70 mm. Print one wheel first
   and adjust the bore if it slips.
5. **Weigh the real parts.** Motor, board and cell masses are assumptions; update the budget after weighing.
6. **Slicer check** of the frame orientation.

## 7. Files

- `fusion/bb_common.py`: shared constants and helpers (frame dimensions, board holes, pairwise interference check).
- `fusion/d1_flat_battery.py`: the current layout (frame, tray, motors, holder, hardware, joints).
- `fusion/d2_check.py`: interference scan, mass budget, views and STL export. Rerun it after any change.
- Earlier stages kept for the record: `b1_frame.py` … `c4_check.py`.
- `renders/d2_*.png`: current views. `b4_*`, `c2_*`, `c4_*` show the earlier layouts.
