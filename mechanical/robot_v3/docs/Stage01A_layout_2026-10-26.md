# RoboCore — Stage 01A: proposed open-frame floor layout (2026-10-26, for review; no cuts made)

Starting point: the assembly as audited in `Stage0_audit_2026-10-26b.md` (unchanged since: 795 items, tray 108.8 cm³).
What was added to the document: **one origin-offset construction plane (z 14.6) and one root sketch named "STAGE 01A floor
openings — REFERENCE ONLY, no cut (delete before 01B)"** holding the nine opening outlines (timeline 795 → 797, tray volume
unchanged, saved). Nothing else was touched. Geometry lives in `stage01/s1a_layout.py`; the plan is `stage01/Stage01A_layout.png`;
Fusion views `renders/stage01A_refsketch_{top,iso}.png`.

![plan](../stage01/Stage01A_layout.png)

## 1. Architecture: a ladder of two spines, four crossmembers and islands

The floor stops being a plate and becomes the members below. Every member has a job; the openings are what is left
between them. Widths: perimeter 6, crossmembers 6, spines 13.5 (the 4 mm motor wall plus 3 mm either side), tie zones 10.

| member | extent (mm) | purpose |
|---|---|---|
| **L spines** (2) | x ±28..41.5, y −70 → 53, continuing as the truss-chord roots and tie zones (x ±21..41.5, y 35..45) to the nose band | the main longitudinal load path: root of each motor wall, carries motor and wheel loads fore-aft, continues under the truss chords to the nose so front and rear are joined on both sides |
| **C0 rear band + corner islands** | y −81.5..−70 full width; corners x ±36..56 solid down to y −52 | rear bumper under the rear curb; solid corners for two or four ball casters later (no holes now) |
| **C1 crossmember** | y −52..−46, x ±54 | ties the rear ends of the motor walls (walls end at y −50) and the corner islands |
| **C2 crossmember** | y −3..3, x ±54 | on the axle line: where the wheel loads enter, it keeps the two walls parallel |
| **C3 crossmember** | y 20..26, x ±54 | front of the bay, merges into the nose island; the natural front edge of a future battery cradle |
| **N nose island** | x ±31, y 26..60, plus the prongs | line-sensor recess, pocket and bosses; the floor's front edge (y 53..60 band) that the sensor housing clips onto |
| **perimeter rail** | 6 mm inside every floor edge | keeps the curbs and arch edges continuous |

## 2. Openings (blue): what gets removed in 01B, nothing else

| opening | position | size | area |
|---|---|---|---|
| B1 rear bay | x ±28, y −70..−52 | 56 × 18 | 958 mm² |
| B2 mid bay | x ±28, y −46..−3 | 56 × 43 | 2358 |
| B3 front bay | x ±28, y 3..20 | 56 × 17 | 902 |
| S1 L/R under the motor cans | x ±41.5..54, y −46..−3 | 12.5 × 43 | 488 each |
| S2 L/R under the gearboxes | x ±41.5..54, y 3..20 | 12.5 × 17 | 162 each |
| S3 L/R front flanks, tapered with the outline | x ±41.5..55.5, y 26..48 | ~13 × 22 | 268 each |

Every square corner carries a 5 mm 45° gusset and the remaining vertices an r 2 fillet, so the bays read as octagons
like the tray's own chamfered outline, and no member meets another at a sharp internal corner. Total 6 055 mm² →
**24.2 cm³, 31 g solid, 22 % of the tray**. A more conservative variant keeps a fourth crossmember through B2 at
y −26..−20 (−15 %), which I would add only if the torsion check asks for it.

## 3. Reinforced regions and what stays solid

Perimeter rail; rear band and all four corners; both spines over the full length; the tie zones with the truss chords,
the tie blocks and the line-sensor bosses inside them; the nose island with its recess and the housing edge; the three
crossmembers. Nothing retained is an island: every kept region connects to a spine, a crossmember or the perimeter on at
least two sides.

## 4. How this differs from the six-window proposal

- Openings are bounded by purposeful members (spines on the motor walls, crossmembers at the wall ends, the axle and
  the bay front) instead of being holes placed in a plate; the bays are 56 wide between the spines, not 48 with a
  second pair of rails.
- No separate rails under the temporary battery holder and no fingers: the bays stay clear for a chassis-integrated
  holder later; the holder (floating today) is only a footprint reference, and the crossmembers C1/C2/C3 are where a
  future cradle would land.
- The rear corners are left solid for casters instead of being windowed; the front flank openings follow the tapered
  outline; gussets and fillets replace plain rectangles.
- Material: 22 % instead of 18 %, but every removal sits inside a member frame.

## 5. Hardware and dependency check (against the current tray)

- Motor walls (x ±34.2..38.2, y −50..33), their bolt holes and nut pockets (z ≥ 17): inside the spines, untouched.
- Truss chords (x ±24..27, y 37.5..65), tie blocks (x ±27..37, y 38..43), apex, Ø3 holes: inside the tie zones and spines.
- Line-sensor recess (x ±30, y 29..53), pocket (x ±23.5, y 29.5..53), bosses (±25.8, 40.1): inside the nose island.
  Note from the audit: the boss pilots now stop at the floor top (2.4 mm of thread into the chord); a later stage decides.
- Floor front edge y 60 and the band y 53..60: kept for the sensor housing re-fit.
- Battery holder (temporary, z 16.9, floating): nothing of its retention exists; the layout does not restrict its future
  placement (bays clear, crossmembers available). The temporary part would rest on C1, C2, C3 and the spine edges if lowered.
- Casters: none in the model; the corner islands (x ±36..56, y −81.5..−52) stay solid; no holes made.
- Two small motor-wall cut-outs at the floor line (y −41..−39 and 3..5, z 18): above the floor, not affected.
- Fusion dependencies: the 01B cut will be a new sketch on the same origin-offset plane and one extrude-cut limited to
  z 10..15 with the Tray as the only participant body, appended at the end of the timeline. None of Fred's eight
  projected sketches or the two face-based planes are upstream-edited. The reference sketch itself references only the
  origin XY plane.

## 6. Manufacturing

Prints floor-down as before, no supports. Member widths ≥ 6 mm (≥ 3 perimeters at 0.45), crossmembers 6 × 4 beams,
spines 13.5 × 4 with the 37 mm wall on top. First-layer area drops from 16 500 to about 10 400 mm² (still generous; brim
not needed). Gussets and r 2 fillets keep every internal corner away from a stress riser. Nothing changes for assembly;
the motors still bolt through the walls, the line sensor still screws from below.

## 7. Risks

- Base torsion drops (plate → frame). Mitigation in 01B: cut B2 last and run a before/after torsion comparison with the
  2.5D plate solver; the fallback is the fourth crossmember.
- The temporary holder has no support either way; a later stage defines the cradle (the layout keeps the bays free).
- The line-sensor boss pilots are shallow (audit finding), independent of this stage.
- The reference sketch is a timeline item; it must be deleted (or kept hidden) before 01B so the cut sketch is the only
  new reference.

**Status: waiting for Fred's review of the proportions and opening shapes. No material has been removed.**
