# RoboCore V2 — Stage 01A.3: battery inserted from the bottom (2026-10-27, for review; no cuts)

Fred's requirement after 01A.2: **the cells go in from below**. That rules out anything of the chassis under the cells,
so the 01A.2 combs on C1/C2 and the rails between the cells cannot exist. What survives from 01A.2: the measured cell
and contact positions (unchanged), the two contact end blocks, the side openings. In Fusion the 01A.2 reference
sketches were replaced by two "STAGE 01A.3 …" reference sketches (timeline 807, tray volume unchanged 103.579 cm³,
saved). Plan and sections: `stage01/Stage01A3_bottom_loaded_layout.png`; geometry `stage01/s1a3_layout.py`; Fusion views
`renders/stage01A3_refsketch_{top,under}.png`.

![plan](../stage01/Stage01A3_bottom_loaded_layout.png)

## 1. The constraint and what it forces

Three Ø18 cells at 19.8 mm pitch leave 1.8 mm between neighbours. Loading them individually from below would need a
window per cell (≥ 18.6 wide) with retention ribs between the windows: 1.2 mm of floor, impossible to print or to
hold anything. Spreading the cells to a usable pitch (≥ 22) would push the outer windows into the spines under the motor
walls. So the cells are not loaded one by one through the floor; **they are loaded in a cassette** that goes up into
one bay opening from below. The cassette is where the scallops, ridges and retention live.

## 2. Revised floor layout

- **BAY opening** x ±28, y −60.8..5.8 (56 × 66.6, 5 mm gussets, r 2): the cells (65 long, y −60.5..5.5) pass with
  0.3 mm to the contact tips; the end blocks start exactly at the opening's ends.
- **C1 and C2 stop at the spines**: they remain as y −52..−46 and y −3..3 from x ±28 to ±54 (they still bound S1 and
  S2 and tie each spine to the perimeter), but no longer cross the bay. The 01A.2 rails are gone.
- **Rear contact block** x ±28, y −81.5..−60.8 (merged with the rear band, 20.7 deep) and **front contact block**
  x ±28, y 5.8..26 (merged with C3): the only members that tie the two spines across the bay. Both carry the custom
  contacts in slots above the floor, wiring behind them.
- S1, S2 (cut), S3 (proposed) unchanged.
- Openings total 5 516 mm² → 22 cm³, **20 % of the tray** (01A 22 %, 01A.2 13 %).

## 3. Cassette (separate printed part, prints flat, bottom-loaded)

- Frame 55.2 × 65.6 (x ±27.6, y −60.3..5.3), 0.4 mm clearance in the opening, two side rails x ±24..27.6 and **two
  scalloped bars** at y −52..−44 and −4..4 (the 01A.2 combs, now on the cassette): three Ø18.4 scallops centred at
  z 24.7, low guide ridges between the cells, outer ridges to z 31 with lips that keep the cells in the cassette while
  it is handled. The bars are 5.2 mm deep below the scallop bottoms (z 10.5..15.7), with 1.2 mm under each cell's
  centreline as before.
- **Snap hooks** at the four bar ends (x ±26, y −48 and 0): ramped hooks that flex inward passing the opening's long
  edges and spring out over the floor top on the spines; a flange on the cassette's underside bears on the floor's
  underside, so the cassette is clamped on the 4 mm plate. Release from below through two finger slots in the frame
  (press the hooks inward, drop the cassette).
- Loading sequence: cells into the cassette outside the robot (past the ridge lips), cassette up into the bay, hooks
  click, the chassis contacts press on the cell ends (the contacts are on the chassis, not on the cassette, so no wire
  moves with the battery). Reverse to service.
- Insulation and wiring unchanged from 01A.2 (contacts in plastic blocks, cells separated by ridges, wires behind the
  rear block inside the curb).
- **Optional upper bridge** (purple): a separate flat part x ±38.2, y −31.5..−23.5, z 34..40, pegged into the motor
  walls, with scallops on its underside over the cell tops. It locates the cells from above and, more usefully, ties
  the two motor walls at mid-height (torsion). Not needed for the loading; proposed because the bay has no crossmember.

## 4. Structure

With C1/C2 out of the bay the floor is a 56 × 66.6 frame between the two contact blocks; the spines (with the 37 mm
motor walls) carry bending as before. Torsion is the open question: the installed cassette, hooked to both spines at
four points, acts as a removable crossmember, and the bridge adds a second tie between the walls. If that is not
convincing on the before/after plate check, the fallback is to keep **one** narrow crossmember at y −27.5 and load the
cells through two half-bays (two cassettes) — more parts, less open.

## 5. Checks against the current assembly

Cells and contacts untouched; motor walls, trusses, tie blocks, line-sensor bosses, nose, servos not involved; S1/S2
cuts and S3 unchanged; the opening stays inside x ±28, 6.2 mm from the motor-wall feet; the bay's long edges are the
spines, so the hooks land on solid floor. The commercial holder occupies the cassette's place and is removed in the
battery stage, not now.

**Status: waiting for Fred's review of the bottom-loading concept. No cut made; the 01A.3 sketches stay visible and
will be hidden before any 01B cut.**
