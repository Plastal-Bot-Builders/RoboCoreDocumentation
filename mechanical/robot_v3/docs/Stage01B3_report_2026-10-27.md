# RoboCore V2 — Stage 01B.3 report: S3 front-flank openings + bay evaluation (2026-10-27)

Fred's brief calls this iteration "Stage 01B.1 — S3"; in the timeline it is the third cut, so the features are named
**Stage 01B.3** to keep the sequence S2 (01B.1), S1 (01B.2), S3 (01B.3).

**Result**: both S3 openings cut with one appended feature; tray still one body; **2 142 mm³ removed** (expected 2 146);
tray now **101.437 cm³** (108.768 at the start of 01B: −7 331 mm³, −6.7 %); no new timeline warnings; interference
unchanged; every checked interface intact. Versions: checkpoint **v12** (the 01A.3 reference-sketch save, geometry
identical to the pre-cut state), result **v13**; the bay evaluation left the geometry untouched and saved **v14**
(temporary component created and deleted again). The BAY is **not** cut; the cassette is **not** modelled.

## 1. Pre-cut verification

Document "RoboCore V3 Robot" v12, 807 items, tray 103.579 cm³ = the 01B.2 result. The two "STAGE 01A.3" reference
sketches are present and match the layout (bay sketch bbox x ±28, y −60.8..5.8). Both S3 profiles (x ±41.5..55.5,
y 26..48, tapered with the outline, 3 mm gussets, r 2): 21 points each solid in the floor band and empty above (z 15/18/24)
and below; no visible hardware below z 15 over the footprints. Surroundings as expected: the motor walls end at y 33
(S3 starts 3.3 mm outboard of the wall foot and overlaps the wall's y range by 7 mm, with the spine band between),
tie blocks (x ±27..34, y 38..43) 7.5 mm away, truss chords and line-sensor bosses 16 mm away, C3 (y 20..26) solid
below, the prong floor and curbs solid above, the edge band 6.5 mm at y 40 and 9 mm at y 48. One probe expectation of
mine was wrong (the floor reaches the arch flank at x 72.5 at y 33, more material, not less). Dependencies: the cut is
appended after item 806; every projected sketch and face-based plane of Fred's is upstream and untouched.

## 2. What was done (append-only)

Plane "Stage 01B.3 cut plane (z 10, origin offset)", root sketch "Stage 01B.3 S3 front-flank openings (cut profile)"
(40 curves, two profiles from `stage01/s1a_layout.py`, no projections), extrude in the Tray component **"Stage 01B.3
cut: S3 front-flank openings"**, cut 5 mm from z 10 to 15, participant body the Tray only. Timeline 807 → 810. The cut
sketch is hidden; the 01A.3 reference sketches stay visible.

## 3. Validation

| check | result |
|---|---|
| Tray bodies | 1 |
| faces | 428 → 468 (+40, the two tapered openings) |
| volume | 103.579 → 101.437 cm³, removed 2 142 mm³ (expected 2 × 268 × 4 = 2 146 less fillets) |
| intended material | S3 centres and inner edges empty; taper corners kept |
| front region | spine bands, edge bands (y 40 and 46), C3, band above S3, prong floor and curbs: solid |
| sensor mounts | line-sensor bosses both sides solid, recess air empty, nose edge solid; tie blocks, truss chords, apex solid |
| motor interfaces | wall top ends, feet, bolt holes, nut pockets unchanged |
| earlier cuts | S1, S2 open and unchanged; rear band, rear corners, floor under the holder solid |
| timeline | 7 baseline warnings, none new; cut feature healthy |
| interference | unchanged (the known shaft/bore touch) |
| views | `renders/stage01B3_{top,under,side,iso,closeup}.png` |

Printability: a through-cut in the floor, printed face-down; the narrowest remaining strip is the 3.3 mm spine band
beside the wall foot, with the 37 mm wall on top of the spine. No overhangs added.

## 4. Bay evaluation (no cut)

**Temporary fit check in Fusion** (component "TEMP cassette fit check (delete)", built, measured, deleted; views
`renders/stage01B3_cassette_{iso,end}.png`): cassette frame x ±27.6, y −60.3..5.3, z 9..15.7 with two scalloped bars,
ridges and four hooks, three Ø18 × 65 cells on the measured axes. With the commercial holder hidden, the only
interference is with the uncut floor (expected). Clearances: cells to the six contact tips 0.00 (they meet at the tips
by definition of the positions), cassette to the motor-wall inner faces 6.7 mm, to the trusses 32 mm, cell tops z 33.7
against the board underside z 50.5 and the arm/crossbar from z 56; cassette underside z 9.0, 9 mm above the ground.
The hooks land on the spines' floor top at x ±27.6..30, 4.2 mm from the wall feet, free once the commercial holder is gone.

**Tolerance stack, cell length**: unprotected 18650 cells are 65.0 ± 0.3; protected cells (67..69 mm) do not fit the
66.0 mm tip gap and are excluded. Contact tips at 66.0 leave 0.5 per side nominal, 0.2..0.8 with the cell tolerance,
and the printed contact blocks add ±0.2 → **0.0..1.0 mm**. So a rigid 0.3 mm clearance is not sufficient; the custom
contacts must be compliant leaves with ≥ 1.0 mm travel and a 45° lead-in at the bottom so a rising cell end pushes
them aside, and the cassette's axial stop must be its own (lugs at the cell ends), not the contact. Cassette in the
opening: 65.6 in 66.6 → 0.5 per side, 0.3..0.7 with print tolerance: fine for a sliding fit.

**What this means for the BAY opening**: to give the cassette end lugs (1.0 mm) and a 0.5 mm wall at each end while the
contact tips stay at 66.0, the opening should grow to **y −61.8..6.8 (67.6 long)** and the contact blocks start there;
the contacts then overhang the opening's ends by 0.8 mm with their lead-ins. The width x ±28 is right (6.7 mm to the
walls; the hooks need the spine top).

**Checklist from the brief**: (1) cells positioned and retained in the cassette: scallops + ridges + lips, yes;
(2) enters from below without collision: yes, nothing below the floor and 6.7 mm to the walls; (3) contacts do not
obstruct: only with compliant lead-in leaves, see above; (4) clearances with tolerances: 0.0..1.0 at the cell ends →
compliant contacts required; (5) positive retention: four hooks + flange; (6) accessible: finger slots from below;
(7) support independent of the contacts: scallops and end lugs; (8) insulation and protection: contacts in plastic
blocks, cells separated by ridges, protection circuitry out of scope.

**Rigidity** (relative FE, `stage01/s1b3_torsion.py`, 4 mm voxels, floor + curbs + motor walls, trusses and fillets
left out, rear band fixed, loads at the prong tips; E and ν identical in all states; results are ratios only):

    solid plate (before 01B)                   elements  1792 nodes  3846 connected parts 1 | torsion compliance 1.000 x baseline | bending 1.000 x baseline
    current: S1 + S2 + S3                      elements  1666 nodes  3706 connected parts 1 | torsion compliance 1.129 x baseline | bending 1.162 x baseline
    + BAY (01A.3)                              elements  1444 nodes  3320 connected parts 1 | torsion compliance 1.248 x baseline | bending 1.452 x baseline
    + BAY + one crossmember y -31.5..-23.5     elements  1476 nodes  3406 connected parts 1 | torsion compliance 1.233 x baseline | bending 1.450 x baseline
    + BAY + upper bridge between the walls (z 34..42) elements  1516 nodes  3473 connected parts 1 | torsion compliance 1.047 x baseline | bending 1.437 x baseline

The three side openings cost 13 % in torsion and 16 % in bending compliance of the base; the bay adds another 11 %
torsion / 25 % bending. A single floor crossmember through the bay buys almost nothing back (the plate's torsion
stiffness is in its shear field, which one bar does not restore). The upper bridge between the motor walls, by
contrast, works in the model (last row). The cassette is not counted as structure. Recommendation: cut the bay, keep
the floor free of crossmembers, and adopt the upper bridge as the bay's structural tie (a separate pegged part, so the
cassette still loads from below).

## 5. Recommendations for Stage 01B.2 (next, after Fred's review)

1. Cut the **BAY** with the lengthened opening y −61.8..6.8, x ±28, 5 mm gussets, r 2 (one appended feature, same
   process); update `s1a3_layout.py` and the reference sketch first.
2. Treat the **upper bridge** as approved-in-principle for the following stage (it decides the torsion number).
3. The commercial holder stays in the model until the cassette stage; the contact positions stay as the reference.
4. Cassette detailing (next after the bay): end lugs, compliant contact leaves with lead-ins, hook geometry, finger slots.

**Stopped. Waiting for review.**
