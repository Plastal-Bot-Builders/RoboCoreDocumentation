# RoboCore V2 — Stage 01A.2: floor openings revised round the battery (2026-10-27, for review; no cuts)

Starting point: version 10 (S1 and S2 cut, approved). Added to the document: one origin-offset plane and **two reference
sketches** named "STAGE 01A.2 revised cell windows W1-W3 — REFERENCE ONLY, no cut" and "STAGE 01A.2 battery regions
(combs, rails, contact blocks, cells, contacts) — REFERENCE ONLY" (timeline 803 → 806, tray volume unchanged 103.579 cm³,
saved). Nothing else touched; the contacts were not moved. Plan and sections: `stage01/Stage01A2_battery_layout.png`;
geometry `stage01/s1a2_layout.py`; Fusion views `renders/stage01A2_refsketch_{top,iso}.png`.

![plan](../stage01/Stage01A2_battery_layout.png)

## 1. Battery geometry, measured in the model

| item | measurement |
|---|---|
| contact plates (the golden springs) | six, 6.6 wide, z 17.4..32.1 (centre **24.7**), at x **−19.8 / 0 / +19.8**; rear row y −71.2..−60.5, front row y 5.5..16.2 |
| cells (18650, Ø18 × 65) | three, axes along y at x −19.8 / 0 / +19.8, **axis z 24.7** (the contact centre), between the contact tips **y −60.5 and 5.5** (66 mm); cell body y −60.5..5.5, z 15.7..33.7; the hidden cell bodies in the vendor model are mispositioned and were ignored |
| commercial holder | case x ±30.8, y −66.8..11.7, z 16.9..33; **no floor under the cells**: partitions at x ±9..10.5 (z 20.5..32) and outer walls x ±25..30.7 (z 25..32), end walls at the contact rows; floating 2.4 mm above the floor |
| floor under the battery | solid 4 mm plate z 10.5..14.5 (the cell bottoms sit 1.2 mm above it) |
| contact-to-cell | each contact is centred on its cell axis in x and z; rear and front contacts are mirror pairs |
| space around the cells | 1.8 mm between neighbouring cells, 8.2 mm from the outer cells to the spines (x ±28), 4.5 mm from the cell tops to the hidden board's underside (z 52 is far above; the arm and crossbar start at z 56) |

## 2. Why B1, B2, B3 had to change

B1 (y −70..−52) ran under the rear contact row and the wiring behind it; B3 (y 3..20) under the front contact row; B2
(56 × 43) left the cells floating over one open bay with nothing to carry supports. The contacts need solid floor to
mount on; the cells need defined support surfaces that stand on members, not over gaps.

## 3. Revised layout

Solid (gold on the plan = battery mounting regions; the frame members are unchanged from 01A):
- **Rear contact block** x ±28, y −73..−58, merged with the rear band: carries the three rear contacts in slots, the
  wiring behind them, insulation between cells and contacts. B1 is dropped.
- **Front contact block** x ±28, y 3..18, merged with C3 (y 20..26): the front contacts. B3 is dropped.
- **C1 widened to y −53..−45 and C2 to y −4..4** (8 mm): each carries a **comb**, a transverse block x ±31 with three
  Ø18.4 scallops centred at z 24.7 (1.2 mm of plastic under each cell at the centreline, thickening outward), two low
  guide ridges between the cells (1.6 mm wide, to z 23.5) and two outer ridges (x ±28.5..31, to z 31.5) with a catch
  for a snap-on retainer bar. The combs stand on the crossmembers: nothing suspended.
- **Two rails x ±8..12 from C1 to C2** under the gaps between cells: they tie the combs together, carry the guide
  ridges' line, and split the bay so each cell has its own window.

Openings (blue): S1, S2, S3 as approved; B2 replaced by **W1/W2/W3**, x −28..−12 / −8..8 / 12..28, y −45..−4, 16 × 41
each with the usual 5 mm gussets and r 2 fillets, 606 mm² each. Each window shows one cell from below over 41 of its
65 mm; the cell's flanks rest on the scallops at C1 and C2, not on the window edges.

Totals: 3 655 mm² of openings (01A had 6 055) → 14.6 cm³, **13 % of the tray** instead of 22 %. The difference is the
battery system's foundation; it is not lost to a plate, it is the end blocks, combs and rails.

## 4. Integrated battery mounting concept (geometry only, not modelled yet)

- **Support**: scallops on the two combs, 65 mm cell on four lines of contact (two per comb) plus the end blocks.
- **Lateral location**: guide ridges between cells and outer ridges; 0.2 mm clearance per side.
- **Retention**: a snap-on retainer bar per comb, clipping onto the outer ridges' catches, pressing lightly on the three
  cell tops (z 33.9). Serviceable: unclip two bars, lift the cells. The contacts never carry the cells.
- **Contacts**: purpose-made plates (e.g. 0.3 mm nickel or phosphor-bronze leaf) in vertical slots in the end blocks at
  x −19.8 / 0 / 19.8, the same 6.6 mm footprint and z 17.4..32.1 as the measured springs, with a tab exiting behind the
  block; a shallow pocket in each block front for the plate's base so it cannot shift. Not specified further now.
- **Insulation**: contacts sit in plastic blocks 5 mm from the spines; neighbouring cells are separated by the ridges;
  no metal of the chassis nearby (the motors are outboard of the spines).
- **Wiring**: behind the rear block (y −81.5..−73, 8 mm, inside the curb) and in front of the front block toward the
  board; two 4 × 8 wire slots through the rear block to the underside are an option, left out until the pack wiring is
  decided.
- **Printing**: all of it prints with the tray, floor-down; scallops are concave tops (no overhang), ridges are
  vertical, the catches are 45° chamfers; the retainer bars print flat as separate parts.
- **Rigidity**: the combs and rails add two more crossmember-like bands and two longitudinal ribs to the bay, which
  partly gives back the stiffness the windows take.

Open points that do not block the floor: whether to raise the cells 1.5 mm (2.7 mm minimum under the scallops instead
of 1.2); the retainer-bar design; the wire route; cell interconnection and protection (explicitly out of scope).

## 5. Checks against the current assembly

- Contacts untouched; cell positions kept as the reference.
- Motor walls, trusses, tie blocks, line-sensor bosses, nose, servos: not involved; the revised bay stays inside x ±28.
- S1/S2 cuts unaffected; S3 unchanged.
- The commercial holder occupies the same space as the future combs and blocks: it will be removed in the battery
  stage, not now.
- The windows are 16 wide under 18 mm cells, so nothing rests on an opening edge; W1/W3 outer edges at x ±28 are 2 mm
  inboard of the measured outer ridges, leaving a solid lip under them.

**Status: waiting for Fred's review. No cut made; the 01A.2 sketches stay visible for inspection and will be hidden
before any 01B cut.**
