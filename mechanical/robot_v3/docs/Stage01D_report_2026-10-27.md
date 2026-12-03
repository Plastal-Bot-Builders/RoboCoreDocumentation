# RoboCore V2 — Stage 01D: battery mounting simplified to a screw-mounted cradle (2026-10-27)

**Fusion** "RoboCore V3 Robot": checkpoint before the change = the save "Stage 01D checkpoint: before replacing the
snap-fit cassette…" (**v27**); final = "Stage 01D validated: screw-mounted cradle, blue cells, refined bridge;
presentation views" (**v34**, Fusion reported 33 at save time). Timeline 1176 items, the 7 pre-existing warnings only,
no new ones; all construction sketches hidden. Views: `renders/stage01D_{iso,top,side,under,bay,front,rear_iso,
exploded_iso,exploded_front}.png`; previous snap-fit assembly for comparison: `renders/stage01C_*.png`.

![iso](../renders/stage01D_iso.png)
![top](../renders/stage01D_top.png)
![exploded](../renders/stage01D_exploded_iso.png)

## 1. Removed (superseded snap-fit system)

Components deleted: `Battery cassette`, `Cassette retainer` (×2), `Cells 18650 (reference)`, `Bridge peg` (×4), the
first `Upper bridge`. Tray features deleted (all mine, at the end of the timeline, nothing of Fred's touched): the two
provisional contact blocks with their 6 pockets and 6 reliefs (12.5 cm³ of blocks gone), the 2 × Ø4.9 peg-hole cuts.
The bay opening (x ±29.5, y −61.8..6.8, r 2) and every earlier Stage 01 feature are unchanged.

## 2. Added

**Battery cells (blue, from BatteryHolder3S)**: the three `Battery18650` bodies of the vendor holder model, copied as
base-feature bodies into their own component with their appearance (the originals stay hidden inside the linked holder,
which Fusion does not let me move individually). Native length 65.8: the +y end carries the nipple (0.1 mm inside the
end only the centre is solid), the −y end is dished. Placed on the measured axes (x −19.8 / 0 / 19.8, z 24.7), flat
end at y −60.5, nipple tip at 5.3; all three nipples toward the front — **provisional**: a series pack would alternate
cells, which is an electrical decision for the contact/wiring stage. The vendor's six contact springs stay where they
were (touching the cell ends: 0.07 mm) as the commercial-contact placeholders.

**Battery cradle** (one body, 15.6 cm³ = 20 g PETG solid, ≈ 17 g printed; prints flat on its base):
- a 2 mm base plate flush inside the bay opening (x ±29, y −61.3..6.3, z 11..13, 0.5 mm clearance, chamfered corners
  clearing the r 2 fillets) with three lightening windows under the cells;
- two saddle ribs (y −52..−44 and −4..4, to z 20) carrying the three Ø18.4 scallops (2.3 mm cradles), low side rails
  (to z 16.5), end bars under the cell ends (to z 15.5);
- two **end plates on the floor top** (2 mm, z 14.5..16.5; rear y −73..−60.8, front y 5.4..18.7) with windows, each
  carrying a **2.5 mm contact wall** (z 16.4..33) with three open-top slots at the measured contact positions (7.2 × 1.1,
  rear y −71.7..−69.9, front 15.6..16.7) and windows between the slots for the wiring; footprint of the contact walls
  2 × 54 × 2.5 mm instead of the previous 2 × 56 × 10.2 blocks;
- **four M3 bosses** (Ø7 × 4.6 on the end plates, Ø2.5 pilots 7 deep) at (±10, −67.5) and (±10, 12.5), between the
  contact springs (3 mm from them); twelve 2 × 1.2 mm axial lugs at ±5 from each axis (rear at y −61.7..−60.5 touching
  the flat ends, front at y 5.4..6.6, 0.1 from the nipple-end rims, clear of the contacts).
- Lowest point z 11.0: nothing of the cradle is below the floor; ground clearance stays 10.5 mm everywhere.

**Tray additions**: four Ø3.4 holes through the floor at the boss positions with 90° countersinks from below (Ø6.6, for
flat-head M3 flush with the floor); four Ø3.4 holes through the motor walls at (y −33, z 44.5) and (y −25, z 44.5)
in the solid top band (4.1 mm web to the upper motor bolt hole).

**Upper bridge** (one body, 3.4 cm³ = 4.3 g; prints on its side): a 4 × 8 bar at y −32..−28, z 33..41 between the
walls (x ±34.0, 0.2 clearance) whose underside carries three Ø18.6 scallops 0.3 mm above the cell tops (the cells'
hold-down, independent of the contacts), a 40 × 2.5 cable-tie slot, and 6 × 12 × 15 end pads rising to z 48 with two
Ø2.5 pilots each. The pads sit on the wall inner faces; the screws come from outside, above the motors (motor top z 40.5,
screw axis 44.5).

## 3. Fasteners (not modelled: Fusion's McMaster-Carr insert is an interactive dialog the add-in cannot drive)

| qty | fastener | where | McMaster (verify in the insert dialog) |
|---|---|---|---|
| 4 | M3 × 8 flat head (countersunk), thread-forming into PETG, or 18-8 socket flat head | cradle to floor, from below, flush | 92125A128 (M3 × 8 flat head socket, 18-8) or a "thread-forming screw for plastic" M3 × 8 |
| 4 | M3 × 10 button head | bridge to the motor walls, from outside | 92095A182 (M3 × 10 button head socket, 18-8) |
| 6 | commercial 18650 leaf/coil contacts (Keystone 5209-type) | slots in the contact walls | to be selected with the pack design |

Pilot Ø2.5 × 7 for M3 thread-forming in PETG as in the V2 board mount (Ø1.7 for M2 there); counterbores would replace
the countersinks if pan heads are preferred (2 mm proud under the floor).

## 4. Validation

| check | result |
|---|---|
| interference (all visible parts) | **only the known motor-shaft / wheel-bore touch**; cells ↔ cradle 0.00 (lugs touch the flat ends), cells ↔ springs 0.07, cells ↔ bridge 0.30, bridge ↔ walls 0.20, cradle ↔ tray 0.00 (end plates on the floor), cradle ↔ springs 0.30 |
| bodies | tray 1, cradle 1, bridge 1, cells 3 |
| timeline | 1176 items, 7 baseline warnings, none new; all new features named "Stage 01D …" |
| screw access | floor screws from below through countersinks; bridge screws from outside with 4 mm above the motor tops and the wheels (y ±25) clear of the heads at y −33/−25, x 38..44 |
| retention | cells: scallops (down, sideways), lugs (axial, 0.1 play), bridge scallops (up, 0.3); never by the contacts |
| vertical position | cells kept at the measured axis z 24.7 (no hardware moved): the cradle now sits inside the floor, nothing below it; raising the cells was evaluated and rejected: it would lift the CG (3 × 45 g), push the bridge toward the board (2.5 mm there now) and gain nothing in ground clearance |
| ground clearance | 10.5 mm (floor underside), screw heads flush |
| structure | relative FE (`docs/Stage01D_stiffness_2026-10-27.txt`): bay 1.26 × torsion compliance → with this bridge 0.97 (bending 1.46 unchanged); the cradle is not counted |
| printability | tray floor-down (holes bridge-printed, countersinks are 45° cones from below → print fine as chamfers); cradle base-down (ribs, walls, bosses and lugs vertical, scallops concave, nothing overhangs); bridge on its side (scallops, slot and pads in-plane; pilots along x bridge-printed) |
| assembly | remove the bridge (4 screws), drop the cradle with cells into the opening from above, 4 screws from below, refit the bridge; cells alone: remove the bridge, lift out |

## 5. Comparison with the snap-fit assembly

| | snap-fit (01C) | screw-mounted (01D) |
|---|---|---|
| printed parts for the battery | cassette, 2 retainers, 4 pegs, bridge + 2 contact blocks on the tray = 9 parts | cradle, bridge = 2 parts |
| volume / mass | 27.6 cm³, 35 g | 19.0 cm³, 24 g |
| tray | 97.8 cm³ (with blocks) | 84.9 cm³ |
| height of the battery module | z 9.0 (flange under the floor) to 35.9 | z 11.0 (inside the floor) to 33 |
| mechanism | 4 flexing fingers, barbs, release holes, retainer barbs | 8 standard M3 screws |
| loading | from below | from above, bridge off |
| contact mounting | 10.2 mm blocks on the tray | 2.5 mm walls on the cradle |

## 6. Open concerns

- Electrical: cell orientation (series vs. parallel), the real contacts' tab geometry and the slot sizes, wire exits
  (space exists: 8.5 mm behind the rear wall inside the curb, 7 mm in front of the front wall) and the protection circuit
  are unverified; the springs are placeholders.
- The cells' hold-down depends on the bridge being fitted; without it the cells lift out (inverted robot).
- Thread-forming M3 into 7 mm PETG pilots: adequate for a 150 g pack, but a coupon or inserts if the screws are cycled often.
- The widened bay (x ±29.5) leaves 4.7 mm of floor beside each motor wall; the bridge is structural, keep it on.
- Fasteners are specified, not inserted; part numbers must be checked in the McMaster dialog.
