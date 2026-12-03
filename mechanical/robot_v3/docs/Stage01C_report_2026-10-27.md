# RoboCore V2 — Stage 01C report: open-frame base, battery bay, cassette and upper bridge (2026-10-27)

**Fusion**: "RoboCore V3 Robot" (UniPod Project). Checkpoint before this stage **v14/v15** (v15 = "Stage 01C checkpoint:
before the bay cut"). Final saved revision: the save "Stage 01C validated: bay, cassette, retainers, bridge, pegs; views
taken; sketches hidden" — Fusion reported **v25 at the moment of saving, so it appears as v26** in the version list
(the API number lags by one; the cassette rebuild just before it is v25). Timeline 1198 items, the same 7 pre-existing
warnings as the baseline, no new ones. All reference and cut sketches are hidden.

![final](../renders/stage01C_final_iso.png)
![exploded](../renders/stage01C_exploded_iso.png)

## 1. What was built

**Tray (chassis body, appended features only)**
- `Stage 01B.4 cut: battery BAY` (x ±28, y −61.8..6.8, gussets) and **`Stage 01B.4b cut: battery BAY widened to x ±29.5,
  r 2 corners`**. The approved ±28 opening could not pass the cells: three Ø18 cells at 19.8 pitch are 57.6 wide and the
  cassette carries them up through the floor, and the 5 mm corner gussets sat where the outer cells' ends are. Widening
  by 1.5 mm per side leaves 4.7 mm of floor between the opening and each 37 mm motor wall (the spines), moves no
  hardware, and keeps the contact blocks. Corners are r 2 fillets without gussets (the cell corners at (±28.8, −60.5)
  pass inside the fillet circles).
- `Stage 01C contact block rear/front (provisional)`: x ±28, y −72..−61.8 and 6.8..17, z 14.5..33.5, with three
  open-top through-pockets (8.4 wide, z 16.3..34) round the measured contact springs. The vendor springs stay as the
  contact references (0.95 mm from the cassette, touching the cell ends by definition); the holder's case and its
  mispositioned cell bodies are hidden, not deleted.
- `Stage 01C cut: bridge peg holes L/R`: two Ø4.9 holes per motor wall at y −33 / −25, z 44.5 (4.1 mm web to the upper
  motor bolt hole at y −20, z 36.9; the nut pockets end at z 40.2).

**Battery cassette** (one body, 10.2 cm³, prints flat on its flange): flange ring x ±31.5, y −64.5..9.5, z 9..10.5 under
the floor; inside the opening (0.3 clearance per side) two scalloped bars (y −52..−44 and −4..4, z 9..18, three Ø18.4
scallops centred at z 24.7, 2.3 mm cradle), side and end rails, 4.5 mm corner chamfers clearing the r 2 fillets, six end
lugs per end at ±5 from each cell axis (axial stop on the cell rim, 0.95 mm from the springs); four **snap fingers** in
the flange plane (2 × 1.5 × 18 mm strips with a hook post rising to z 17 and a 1.2 mm barb that clicks over the floor
top at x ±29.5: 0.9 mm overlap, finger deflection 1.2 mm, tip strain about 1.1 %), Ø2.5 release holes at the finger tips
(tool release from below); two slots per bar for the retainer legs with a notch for their barbs.

**Cassette retainer ×2** (1.0 cm³ each, print flat on the side): a 56 × 6 × 2 strip over the three cells at z 33.9 with
two legs between the cells (1.2 thick in the 1.8 mm gap) into the bar slots, barbs in +y into the notches. The cells are
held down by the strips, sideways by the scallops and the legs, axially by the lugs: never by the contacts.

**Cells 18650 (reference)**: three Ø18 × 65.0 flat-top cylinders at the measured positions, as a separate component.

**Upper bridge** (2.1 cm³, prints flat on the web): a 4 mm web 7 tall, y −32..−28, z 41..48, spanning the motor walls
(x ±34.0, 0.2 clearance), with 14 mm end pads carrying two Ø4.9 holes each; **Bridge peg ×4** (Ø5.0 split shank 9 long,
Ø7 head, friction in the Ø4.9 holes, inserted from inside the walls). It ties the walls 7.3 mm above the cell tops,
10.8 above the retainers, 2.5 below the hidden board, 1.5 above the motor tops (the pegs' outer ends); the cassette
never reaches it.

## 2. Validation

| check | result |
|---|---|
| bodies | tray 1, cassette 1, bridge 1, retainer 1, peg 1, cells 3 |
| timeline | 1198 items; 7 non-healthy = the pre-existing baseline; none new |
| interference, seated | cells ↔ springs 0.69 mm³ ×3 (contact preload at the tips, by position); pegs ↔ walls 2.7 and ↔ bridge 4.7 mm³ (the Ø5.0/Ø4.9 friction fit); cassette ↔ tray 2.8 mm³ = a single 3 µm skin along the rail ring (tolerance artifact; all probes show 0.3 mm air); the known motor-shaft/wheel-bore touch |
| cassette passing the floor (−4 mm) | only the designed barb overlap and the spring preload; cells clear the opening and its corners |
| aligned below (−30 mm) / removed (−70 mm) | 0 interference; 9.5 / 49.5 mm to the tray |
| clearances | cassette to motor walls 4.3 (barbs) / 6.7 (bars); cassette to springs 0.95; bridge to cells 7.3, to retainers 10.8, to the hidden board 2.5; ground clearance under the cassette flange 9.0 (floor 10.5) |
| hardware positions | motors, wheels, trusses (Ø3 holes), servos, line sensor, contacts: unchanged (probed each stage) |
| tray volume | 108.768 (start of 01B) → 101.437 (after S1–S3) → 97.823 cm³ now (−10.9 cm³, −10 %) |

**Tolerance notes**: unprotected flat-top 18650s are 65.0 ± 0.3 (button-top and protected cells, 66.5–69, do not fit the
66.0 mm contact gap and are excluded); the gap to the contact tips is 0.0..1.0 mm with the printed blocks' ± 0.2, so
the final contacts must be compliant leaves with ≥ 1 mm travel and a lead-in — the vendor springs modelled here have
that travel; cassette-in-opening 0.3 per side nominal (0.1..0.5 printed); barb engagement 0.9 (0.7..1.1).

## 3. Structural comparison (relative FE, `stage01/s1b3_torsion.py`, results in `docs/Stage01C_stiffness_2026-10-27.txt`)

4 mm voxel hex8 model of floor + curbs + motor walls, same E and ν, rear band fixed, loads at the prong tips. Ratios to
the solid floor: side openings S1–S3 → torsion 1.13 / bending 1.16; + bay → **1.26 / 1.48**; + one floor crossmember →
1.23 / 1.45 (no help); **+ upper bridge → 0.96 / 1.46** (torsion better than the solid plate, bending unchanged). The
cassette is not counted as structure. Limitations: no trusses, fillets, windows or contact blocks in the model, curbs
one voxel wide, loads idealised; the numbers rank options, they are not stresses. Physical validation needed: the twist
of a printed tray with and without the bridge under a hand load, the snap-finger coupon (10 cycles), the barb retention
under a 2 kg pull, cell retention with the robot inverted.

## 4. Printability

| part | orientation | notes |
|---|---|---|
| Tray | floor down, as before | the new cuts add no overhangs; contact blocks have vertical walls and open-top pockets; the peg holes are horizontal Ø4.9 (bridge-printed, expect ~4.7: the split pegs take it) |
| Cassette | flange down | all features vertical or in-plane; scallops concave; the barbs' 1.2 mm undersides are short flat overhangs; fingers are in-plane strips (layers along the bend); 0.4 nozzle → 2.0 mm strips = 5 perimeters |
| Retainer ×2 | lying on its side | U-shape in one plane; the 0.8 barbs are small out-of-plane bumps |
| Bridge | web flat | pads in-plane, holes along x bridge-printed |
| Pegs ×4 | head down | 0.6 chamfer tips |

Assembly: cassette from below (cells in, retainers clicked on, lift, click); bridge dropped between the walls, four pegs
pushed in from the inside; nothing needs the robot opened from above except the bridge.

## 5. Mass and volume

Solid PETG at 1.27 g/cm³: tray 124 g (printed with 3 walls / 25 % infill about 90 g), cassette 13 g (about 11 g),
retainers 1.3 g each, bridge 2.7 g, pegs 0.3 g each. New printed parts total 13.3 cm³ against the 10.9 cm³ removed from
the tray and the 14.9 cm³ vendor holder case that is no longer needed.

## 6. Open risks (none blocking)

1. Finger strain about 1.1 % and 0.9 mm barb overlap: a coupon decides whether to go to 0.7 mm overlap or 2.4 mm strips.
2. The contact arrangement is provisional (vendor springs in provisional blocks); the final leaves, insulation details,
   wiring exits and the protection circuit are a separate stage and may change the block pockets.
3. The widened bay leaves 4.7 mm of floor beside each motor wall; the walls carry the spines, but the bridge is now
   part of the structure (do not run the robot without it).
4. The 2.8 mm³ cassette/tray sliver: a modelling artifact; a 0.5 mm clearance variant is a one-line change if printing
   shows the 0.3 fit is tight.
5. The hidden board sits 2.5 mm above the bridge; its mounting (removed pads) is a later stage and must respect that.
6. The arm, crossbar, servo seat and sensor housing remain hidden; the bridge at y −34..−26 does not affect them.

Not done, per the brief: caster mounting and servo support redesign.
