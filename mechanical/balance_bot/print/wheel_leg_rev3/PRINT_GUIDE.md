# Wheel-leg bot rev 3: print guide (2026-11-24)

This guide describes an earlier design of the robot. The current files for the body and the wheels are in [`wheel_leg_v91_body_and_wheels`](../wheel_leg_v91_body_and_wheels/README.md).

Everything you need to print one robot on the **Bambu Lab A1 mini**: 0.4 mm nozzle, Textured PEI plate, Generic PETG and
Generic TPU. These are the printer and filament presets saved in your Bambu Studio.

| Total | Value |
|---|---|
| Print time | **11 h 44 min**, on 5 plates |
| PETG | **226 g** |
| TPU (tyres) | **22 g** |

![all plates](preview/all_plates.png)

## Read this first

1. **Print plate 0 (fit test, 23 min) before anything else.** It shows which 683ZZ pocket, which insert hole and the
   wheel-hub D-bore your printer and PETG give. See "Using the fit test" below.
2. **The tail skid has been corrected.** The one in Fusion has two faults:
   - the M3 insert pockets touch the tail's side faces (0 mm wall), so the inserts would burst out;
   - the screw-tip clearance holes open into the triangular window, with only 0.44 mm of wall at the sloped front.

   The printed tail is about 2 mm wider on each side (28 mm instead of 24). Its front edge sits 1.75 mm further forward,
   and the window has moved 2.5 mm down the tail. The tip and the two screws are unchanged, so it still parks the same
   way and fits the same holes. Every wall is now 1.54 mm or more, and it weighs about 1.4 g more. Fusion has not been
   changed yet (see "Still to do").
3. **The files come from the final rev 3 design of 12 Nov:** body with the RoboCore bays (R3w), tail R3z, organic legs
   (R3n). Fusion could not be reached today. Every high-resolution file was checked against the final-state export of
   that day: volumes agree within 0.03 %, and the sizes are identical.

## The plates

| Plate | Parts | Time | Filament | Settings |
|---|---|---|---|---|
| **0 Fit test (print first)** | 683ZZ pocket bar, M3 insert block, wheel-hub D-bore | 23 min | 6.6 g PETG | 3 walls, 30 % gyroid |
| **1 Body** | body frame, deck, tail skid (fixed) | 4 h 58 min | 117.5 g PETG | 3 walls, 20 % gyroid |
| **2 Legs** | leg plate R + L, crank ×2, rocker ×2 | 2 h 21 min | 47.9 g PETG | **4 walls, 40 %** gyroid (bearings and inserts) |
| **3 Wheels + tray** | wheel ×2, battery tray | 2 h 17 min | 54.1 g PETG | 4 walls, 30 % gyroid, **supports: build plate only** |
| **4 Tyres** | tyre ×2 | 1 h 45 min | 22.3 g **TPU** | 3 walls, 20 % gyroid, Generic TPU preset |

**Settings on every plate:**
- 0.20 mm layers ("0.20mm Standard @BBL A1M");
- 5 top and 4 bottom layers;
- gyroid infill;
- Textured PEI plate.

**Supports:** only the wheels need them, as a 1.1–2.2 mm pad under the web and hub that pulls out from underneath. No
other part needs supports. The slicer confirms it: support material is generated only on plate 3.

### Two ways to print

- **Ready to print:** open `sliced/Plate_N_…_A1mini.gcode.3mf` in Bambu Studio and press **Print plate**. These are
  already sliced with the settings above.
- **Your own settings:** open `plates/Plate_N_….3mf` (the parts are already laid out). Pick the A1 mini and your
  filament, set the walls, infill and supports from the table, then slice.

`stl/` holds one STL per part, already in its print orientation, if you want to arrange parts yourself.

## Parts and how they sit on the plate

| # | Part | Qty | Material | On the plate |
|---|---|---|---|---|
| 01 | Body frame | 1 | PETG | standing on its floor, open top up; the bay recesses and the 23 mm servo-window tops bridge |
| 02 | Tail skid (FIXED) | 1 | PETG | lying on its side: the load runs along the layers |
| 03 | Deck | 1 | PETG | flat, underside down |
| 04 | Battery tray | 1 | PETG | flat |
| 05 / 06 | Leg plate R / L | 1 + 1 | PETG | flat on the inner face (knee bosses with their 1 mm bearing lips on the bed), motor box up |
| 07 | Crank (horn disc) | 2 | PETG | flat, inner face (servo-horn recess) down; the filleted face and the 4.6 mm standoff on top |
| 08 | Rocker | 2 | PETG | flat, inner face down |
| 09 | Wheel 80 | 2 | PETG | outer face down, hub bore up, supports from the plate |
| 10 | Tyre 80 | 2 | TPU | flat |

**PETG colours:** the design shows an orange body, dark legs, orange wheels and black tyres. That isn't needed to work.

## Using the fit test (plate 0)

Pick the size that fits best on each piece. The dots on each piece mark its size: one dot is the smallest, three the
largest.

| Piece | Sizes (1 / 2 / 3 dots) | Good fit | If none fits |
|---|---|---|---|
| 683ZZ pockets | Ø6.9 / 7.0 / 7.1, 3 mm deep, 1 mm lip under it (as in the leg plates) | bearing pushes in by thumb or a light vice squeeze and doesn't fall out | tell me which: the pockets in the leg plates and rockers are 7.0 |
| M3 insert holes | Ø3.9 / 4.0 / 4.1, 5.5 deep | insert goes in with the soldering iron (about 220 °C) and sits flush without a ring of plastic pushed up | the parts use 4.0 |
| Wheel hub | the wheel's own D-bore (3.72 flats × 5.48 round) | the motor shaft presses in firmly; the wheel shouldn't spin on the flat | too tight: run a 3.7 mm drill through once. Too loose: a drop of CA glue |

The parts use **7.0** pockets and **4.0** insert holes. If your printer needs another size, I can change them before you
print plates 2 and 3.

## After printing

**Heat-set inserts, M3 4 × 5 (14):**

| Where | Count | For |
|---|---|---|
| Crank and rocker knee ends | 4, one per link, from the inner face | the M3×10 knee axles |
| Leg plate motor pads | 4, two per leg plate | the motor's M3×25 |
| Top corners of the body walls | 4 | the deck's M3×10 |
| Tail skid, top face | 2 | M3×10 from inside the body, through the floor |

**Bearings, 683ZZ 3 × 7 × 3 (6):**
- 4 in the leg plate knee bosses, pushed in from the motor side onto the 1 mm lip;
- 2 in the rocker hubs (the O2 pivot), with the screw head sunk flush.

**Nuts:** 2 × M3 in the hex traps inside the body side walls (the O2 stub axles).

**Tyres:** stretch them over the rims, between the two lips.

**Wheels:** pull the support pad out from under the web and hub. Then press each wheel onto its motor shaft, using the
hub test to judge the fit.

**Thin features that are meant to be thin** (they print fine with Bambu Studio's default "Arachne" walls):
- the 4.6 mm standoff rings on the cranks, rockers and the body's O2 stub axles (0.7 mm walls round the M3 hole);
- the 1 mm bearing lips in the leg plates;
- the 0.75 mm tyre lips on the wheels.
- the servo-tab M2 pilot holes in the body leave a 0.3–0.45 mm skin on the outside of the wall. Don't over-tighten those
  4 M2×6 screws; if the skin pops, it's only cosmetic.

## Bought parts for one robot

| Group | Parts |
|---|---|
| Bearings | 6 × 683ZZ |
| M3 screws | 10 × M3×10 button, 2 × M3×14 button, 4 × M3×25 button |
| Other M3 | 2 × M3 nut, 14 × M3 heat-set insert 4×5 |
| M2 screws | 12 × M2×6 pan (4 horn, 4 servo tab, 4 board) |
| Servo kit screws | 2 × MG90S kit horn screw |
| Electronics and motors | 2 × MG90S, 2 × DG01D-E motors, the 3 × 18650 holder, the RoboCore V2 board |

## Still to do

- **Fusion:** put the tail fix into "RoboCore Wheel-Leg Bot v2.1" (`r3z_skid_tail.py`):
  - `HALF_W` 14;
  - front profile points +1.75 mm in y;
  - window corners (−45.51, 27.87), (−51.31, 14.37), (−44.31, 22.87).
  
  Then re-export the tail. A STEP of the fixed tail is in `step/Tail_skid_fixed_body_coords.step`.
- **Option, if you'd rather have no supports at all:** fill the 2.2 mm recess on the wheel's outer face so the whole face
  is flat. It adds about 3.6 cm³ per wheel and keeps the 5 holes.

## How these files were made (`tools/`)

| Script | What it does |
|---|---|
| `parts.py` | the part list and source meshes |
| `inventory.py` | checks each source against the final-state export |
| `orient.py` / `overhangs.py` | finds the print orientation and the overhang regions |
| `walls.py` | wall-thickness check |
| `tail_rebuild.py`, `tail_fix2d.py` | the tail replica and its fix |
| `make_print_set.py` | oriented STLs, fit test, plates, `manifest.json` |
| `flatten_preset.py` + `slice_all.py` | Bambu Studio CLI slicing |
| `sheet.py` | the previews |

The checks were run with `uv run --no-project --python 3.12 --with trimesh …`; each script's header gives its exact
command.
