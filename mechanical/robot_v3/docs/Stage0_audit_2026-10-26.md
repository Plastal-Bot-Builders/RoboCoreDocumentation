# RoboCore V2 redesign — Stage 0: existing design audit (2026-10-26, read-only)

**Assembly audited**: the Fusion document **"RoboCore V3 Robot"** (UniPod Project), saved, 760 timeline items, 38 root
occurrences, no joints, two position snapshots. This is the robot Fred calls "RoboCore V2" (the product); the Fusion
document name carries the V3 label from the flat-pack rebuild of 2026-10-24. The older "RoboCore V2 Robot" document is not
open and was not touched. Nothing was created, deleted, moved or modified; the only Fusion calls were queries, point
probes, an interference analysis and camera views. Views: `renders/audit_2026-10-26_{iso,rear_iso,side,top,under,front}.png`;
solid cross-sections of the tray at seven heights: `docs/Stage0_tray_sections_2026-10-26.txt`.

## 1. What is in the assembly

### Hardware (visible unless noted), robot frame: x right, y forward, z up, ground z 0

| part | position (mm) | how it is held today |
|---|---|---|
| DG01D-E motors ×2 | x ±31.6..68.1, y −63.9..16, z 15.5..40.5; axle at y 0, z 28; shaft outward | bolt bores (Ø3.1 at y −20, z 19.1 / 36.9) line up with Ø3.4 holes and captive-nut pockets in the inboard motor walls (verified by probe); the 4 × M3×30 are not modelled |
| wheels + tyres ×2 | wheel x ±62.4..76.8, Ø50; tyre to Ø56, ground contact z 0 | pressed on the D-shafts (the usual 2.3 mm³ shaft/bore touch is the only interference in the assembly) |
| battery holder 3S | x ±30.8, y −71.2..16.2, case z 14.5..30.6 (cells hidden) | rests on the floor top, between four 4 mm ribs at x ±31..32.6 and two pairs of snap fingers at y −69.6 and 12 (verified solid) |
| controller board | x ±34, y ±30, PCB underside z 52 | **hidden, no mount**: the board pads on the motor-wall tops were removed (probe at (31, 26, 48) is empty) |
| line sensor | PCB flush with the floor underside (z 10.5..12), sensors to z 3.4 | in the floor recess + pocket, two Ø6 bosses with Ø2.5 pilots at (±25.8, 40.1) (verified); 2 × M3×8 not modelled |
| HC-SR04 | x ±22.5, y 62.6..80.6, z 20.5..47.1 | **hidden, no mount in this document**: the old V3 bezel/back plate are hidden and float (there is no floor under them); the new standalone housing ("RoboCore Sensor Housing", clips on the floor's front edge) is in its own document |
| shoulder MG90S | x −18.3..14.2, y 41.7..74, z 70.8..83.2, output at (64, 77) on the truss pivot axis | **floating**: servo seat, crossbar and shoulder peg exist but are hidden |
| wrist MG90S | x −15.2..−2.8, y 119..151, z 83..117 | **floating**: the arm it sits on (boom, jaws, horns, screws) is hidden |
| casters | Ø16.4 holes at (±46, −68) | cups hidden |

### Printed structure: one body, `Tray` (423 faces, 107.6 cm³ = 137 g solid PETG, about 95 g printed)

Fred combined the two trusses and the two motor plates into the tray (Combine1/2) and edited on top (Extrude45–65,
Sweep1, Mirror1–5). Members, read from the sections and the face list:

- **Floor**: 4 mm plate, z 10.5..14.5, outline 149 × 170 with open wheel arches, 15 900 mm² = **63 cm³, 59 % of the body**.
  Carries: the line-sensor recess and pocket, the caster holes, the two nose openings (±22..28, y 54.5..59.5), the battery
  ribs and fingers, the (now filled) snap slots, and **two orphan 11.5 × 4.5 slots at x ±29.25..33.75, y 12.25..23.75**
  left by the removed truss back feet (open holes, verified empty).
- **Curbs**: 10 mm × 2.5 mm, z 14.5..24.5, along the rear, the rear sides (bus holes filled by Extrude64/65), the prongs and
  the prong fronts. The sides between y ±32 are the arches (no curb).
- **Motor walls** ×2: x ±34.2..38.2, y −50..33, z 14.5..52, three rounded windows each (z 24..40), bolt holes + nut pockets.
  Joined to the floor through their former snap tabs. Top edges plain (pads removed).
- **Trusses** ×2: x ±29.5..33.5, now y 36..72 (the back leg to the rear foot at y 18 was removed): floor chord y 36..64
  (z 14.5..26.5), vertical front leg y 60..68 with the front-bottom corner chamfered (y 60→68.3, z 14.5→23.6), mid brace
  from the leg up-back to y ~46 at z ~59, Ø16 apex boss with the **Ø4.9 pivot at (64, 77)**, a Ø4.9 peg hole at (52, 62)
  (crossbar) and four Ø4.9 grid holes. **0.7 mm air between truss and motor wall all the way down** (probe): the two
  plates are not connected, each stands on the floor alone.
- **Nose**: the floor ends at y 60 as a plate edge between the prongs (72 mm clear); prongs x ±36..52 to y 86 with curbs.

### Timeline facts that matter

760 items: 180 construction planes, 118 features on the Tray, the rest are the (consumed) truss/plate/cup/peg histories,
inserted bought parts, 36 base-feature bodies of the arm copies, 2 snapshots. Fred's own features (24) are at [618]–[681]
and [758]–[759]. Six of his sketches (Sketch10, 11, 16, 18, 20, 21) contain **21–31 projected edges each**, taken from the
tray body as it was at that point, and **Plane11 is offset from a tray face**. Everything generated earlier sits on planes
offset from the origin planes with no projections. Extrude50–55, 57, 58, 60, 61 report no sketch (face- or hole-based
cuts); their references could not be read through the API.

## 2. What must be preserved

1. Every bought-part position above: motors (and their bolt bores at y −20), wheels, battery holder, line sensor (recess
   depth, bosses), shoulder servo pose and the pivot axis (64, 77), wrist servo / arm pose (the arm fits the pivot and the
   servo horn exactly, verified in three poses on 2026-10-24).
2. Mechanical interfaces in the tray: motor-wall bolt holes and nut pockets; the Ø4.9 pivot and peg holes in the trusses
   (the hidden crossbar, pegs and shoulder peg depend on them); the battery ribs and fingers; the line-sensor recess,
   pocket and bosses; the caster holes; the **floor front edge at y 60 with the two nose openings** (the new sensor
   housing clips onto exactly that); the floor top at z 14.5 and underside at 10.5 (the housing's fingers and hooks).
3. Clearances: truss inner faces at ±29.5 (the housing passes at 1 mm, the arm's boom at 8.5 mm), motor top z 40.5 to
   anything above, 10.5 mm ground clearance under the floor (the housing hooks take 2 mm of it), the arm's swing volume
   (nothing between y 42 and 100 above z 56 except the crossbar at y 50..54).
4. Print rules: everything flat, no supports, 180 mm bed, chamfers not fillets, PETG.

## 3. Structure assessment

- The **floor plate is the mass**, not the stiffness. Bending stiffness along the robot comes from the two 37 mm motor
  walls (box section with the floor); the curbs stiffen the perimeter. The plate contributes shear/torsion and is where
  an open frame can start.
- The **motor walls** are already perforated and doing real work (motors, box section). Keep as panels for now; a truss
  pattern can come later.
- The **trusses** lost their long back diagonal. What remains is a closed chord–leg–brace triangle, still triangulated,
  but its base on the floor shrank from 50 mm to 28 mm and the apex now sits over the front leg. With the arm's reaction
  (shoulder torque + weight) the weak direction is fore-aft rocking; the hidden crossbar ties left to right, not fore to
  aft. The 0.7 mm gap to the motor wall is wasted: a short gusset or a widened chord would tie the truss to the wall. Not
  Stage 1.
- **Loose ends** to clean when their stage comes: the two orphan foot slots, the unmounted board (pads gone), the floating
  servos, the hidden arm hardware, the floating old bezel/back plate, hidden cups/pegs/pin.
- Where an open frame fits without moving hardware: the floor under the battery bay (x ±24, y −64..8) and under the motor
  cans (x ±41..53.5), the rear corners outside the caster islands, later the curbs (rail + posts) and the motor walls.

## 4. The red robot reference (Barigadam Little Robot, `mech/robot/reference/barigadam/`)

Principles, and what applies here:

| principle in the reference | applies to RoboCore? |
|---|---|
| **Exposed electronics** on open islands, cables visible | yes: the board on a deck island between the motor-wall tops; the line sensor already shows from below |
| **Structural rails**: a base tray whose strength is in perimeter rails and ribs, not a plate | yes, Stage 1: floor → ladder frame inside the existing outline |
| **Triangulated side frames** carrying the arm pivot | already the concept; restore a real diagonal (or a gusset to the motor wall) in a later stage |
| **Mounting islands** per part (motor pockets, sensor cubes, battery cradle) | yes: battery ribs/fingers, line-sensor island, caster islands already are islands; keep them as the ribs of the ladder |
| **Open compartments** (the cell visible, the deck module plugged in) | yes: windows under the battery and motors; the control deck as a plug-on island later |
| **Modular construction** (bolt-on arm, sensor modules, deck) | RoboCore's version is snap/peg: housing, pegs, crossbar; keep |
| Not applicable | the reference's dimensions, N20 motors, single-cell layout, bolted joints, its 4-bolt hub wheels |

## 5. Dependencies and risks

- Any **edit of an upstream feature** of the tray (the Floor sketch, the curb, the plates, the combines) will recompute all
  118 downstream tray features; the six projected sketches and Plane11 reference faces/edges that exist at their point in
  the timeline. If a referenced edge disappears those sketches lose references and Fred's features go yellow/red. **Rule
  for every stage: append new features at the end of the timeline, on planes offset from the origin planes, never edit or
  reorder upstream features, never re-run the generator.**
- The bought parts are placed by captured snapshots; nothing moves if the tray changes. The hidden arm parts are base
  bodies with no references.
- Unknowns the API could not resolve: what Extrude50–55/57/58/60/61 reference (face-based cuts, likely the leg chamfers,
  pad removals and slot fills); the exact sketch planes of Fred's six projected sketches ("?" in the audit); whether Fred
  intends to keep the orphan foot slots.
- Printing: the tray prints floor-down; opening the floor reduces first-layer area (adhesion) but adds no overhangs.

## 6. Stage 1 proposal — open the floor into a ladder frame (append-only cut)

**Component / feature**: the `Tray` body; one new sketch "Stage 1 floor windows" on a plane offset 10 mm from the origin XY
plane (z 10, under the floor), one new extrude-cut of 5 mm through the floor only (z 10..15; nothing else lives in that
band inside the windows), appended at the end of the timeline. No existing feature is edited.

**Geometry preserved (bands of floor left solid)**: the perimeter band 6 mm inside every curb (|x| ≥ 53.5, y ≤ −75.5, the
prongs); the motor-wall bands x ±31..41 for y −50..33 (includes the orphan slots as they are); the truss chord bands x
±26.5..36.5, y 33..70; two longitudinal rails under the battery case sides x ±24..31, y −76..16; three cross ribs y
−70..−64 (rear fingers), y −32..−26, y 8..14 (front fingers); the whole nose island y 26..60 (line-sensor recess, bosses,
nose openings, the floor edge the housing clips on); the caster islands (8 mm ring round each Ø16.4 hole); the arch edges.

**Geometry removed**: five windows through the floor:
- W1 x −24..24, y −64..−32 and W2 x −24..24, y −26..8 (under the battery case floor, 48 × 32 and 48 × 34);
- W3/W4 x ±41..53.5, y −30..26 (under the motor cans, 12.5 × 56);
- W5/W6 x ±41..53.5, y −58..−38 (behind the motors, in front of the caster islands, 12.5 × 20).
Corners rounded r 3 (printable, no stress risers). About 5 100 mm² → **20 cm³, 26 g solid, 19 % of the tray**.

**Intended improvement**: the first real open-frame element: the base becomes rails + ribs + islands; the cells show
through the floor, the motor cans too; mass down ~19 % with the stiffness-carrying members (curbs, motor walls, rails)
untouched; every hardware position and interface unchanged.

**Foreseeable risks**: torsional stiffness of the base drops (plate shear → frame); the box section floor + motor walls
keeps bending stiffness, but twist between the rear curb and the nose will be more felt — if the twist test says so, the
fallback is a diagonal rib in W1/W2 (still printable, +3 g). The battery holder goes from full-face support to two
rails and three ribs (the case is a rigid box; the cells press on the holder floor, not on ours). First-layer adhesion
drops by the window area (still 10 800 mm²). The two orphan slots stay as they are until Fred decides.

**Expected visual difference**: from below, a ladder frame instead of a plate (cells and motor cans visible); from the
side, light through the floor under the motors; from above with the holder in place, only the side windows beside the
motors show. The silhouette, the curbs, the walls and the trusses look the same.

**Validation**: (1) interference check after the cut (must stay at the single shaft/bore touch); (2) probes that every
preserved band and interface is still solid (bolt holes, fingers, ribs, bosses, nose edge, slots); (3) battery support
check (case rim over the rails/ribs); (4) a before/after torsion comparison of the floor plate with the 2.5D plate solver
from the topology work (optional, numbers in the report); (5) before/after renders from below, side and iso; (6) tray
volume before/after; (7) Fred's review and approval before Stage 2.

**Not in Stage 1** (candidates for later stages, one at a time): board deck island on the motor walls; truss–wall gusset
or back diagonal; curbs → rail + posts; motor walls → trusses; orphan slot cleanup; re-showing the crossbar, servo seat,
shoulder peg and arm; adopting the sensor housing (move the HC-SR04 2.8 mm forward).
