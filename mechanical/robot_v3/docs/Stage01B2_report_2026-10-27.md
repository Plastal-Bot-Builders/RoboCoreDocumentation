# RoboCore V2 — Stage 01B.2 report: S1 side openings (2026-10-27)

**Result**: both S1 openings (x ±41.5..54, y −46..−3, 12.5 × 43 with 5 mm gussets and r 2 fillets) are cut with one
appended feature; the tray is still one body; **3 894 mm³ removed** (expected 3 900); no new timeline warnings; no
interference change; every checked interface intact. Fusion versions: checkpoint = the approved 01B.1 state (**v9**,
the save that hid the sketches), result **v10** (Fusion reported "9" at save time, the number lags by one).
Cumulative since the start of 01B: 108.768 → 103.579 cm³, −5 189 mm³, −4.8 %.

## Pre-cut verification (read-only, both sides)

17 points per profile (vertices, edge midpoints, centre) solid at z 10.7 / 12.5 / 14.3 and empty at z 15 / 18 / 24
and 10.3: plain floor, nothing standing on it. Surroundings: spine band beside the motor-wall foot solid, the wall solid
between its windows at y −20 (bolt-hole row), bolt holes and nut pockets empty as they must be, Fred's 2 mm wall slit at
y −41..−39 empty and the wall beside it solid, C1 (y −52..−46) and C2 (y −3..3) solid, the floor solid out to the arch
edge at x 62 (8 mm band), the rear corner islands solid, the S2 openings open. Motor bodies over the S1 footprint: lowest
point z 15.5, above the floor. Timeline: the 7 baseline warnings, nothing else. Printability: through-cut in the floor,
face-down print unchanged, the remaining strips are 3.3 mm beside a 37 mm wall and 8 mm at the arch edge, both ends
closed by 6 mm crossmembers.

## What was done (append-only)

Plane "Stage 01B.2 cut plane (z 10, origin offset)", root sketch "Stage 01B.2 S1 side openings (cut profile)" (32
curves, two profiles from `stage01/s1a_layout.py`, no projections), one extrude in the Tray component **"Stage 01B.2
cut: S1 side openings"**, cut 5 mm from z 10 to 15, participant body the Tray only. Timeline 800 → 803. Sketch hidden
after the cut. The process scripts are now in `stage01/` (`s1b2_precheck.py`, `s1b2_cut.py`).

## Validation

| check | result |
|---|---|
| Tray bodies | 1 |
| faces | 396 → 428 (+32, the two openings) |
| volume | 107.473 → 103.579 cm³, removed 3 894 mm³ (expected 2 × 488 × 4 = 3 900 less fillets) |
| intended material | S1 R / S1 L centres and inner edges empty, gusset corners kept |
| members | spine bands, perimeter bands, C1, C2, C3 solid both sides |
| motor interfaces | walls, feet, bolt holes, nut pockets unchanged |
| trusses, ties, line-sensor bosses, nose edge, rear corners, rear band, floor under the holder | unchanged |
| earlier cut | S2 L/R still open, untouched |
| timeline health | 7 non-healthy items before and after (baseline), none new, cut feature healthy |
| interference | unchanged, the single known shaft/bore touch |
| views | `renders/stage01B2_{top,under,side,iso,closeup}.png` |

## Structural note

Not analysed, geometrically checked only. S1 is the biggest side opening (43 long); what remains between the wall and
the arch edge on each side is the 3.3 mm strip at the wall foot (part of the 13.5 mm spine carrying the wall) and the
8 mm edge band, tied at y −52..−46, −3..3 and 20..26 by the crossmembers. With S1 and S2 cut, the side strips are now
a ladder of their own between C1, C2 and C3. Nothing changed for the bays or the trusses.

**Stopped. Next groups S3, B1, B2, B3 await your review.**
