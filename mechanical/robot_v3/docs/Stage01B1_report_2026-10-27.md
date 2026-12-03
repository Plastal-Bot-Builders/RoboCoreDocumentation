# RoboCore V2 — Stage 01B.1 report: first controlled cut, the two S2 side openings (2026-10-27)

**Result**: both S2 openings are cut, the tray is still one connected body, 1 295 mm³ removed (1.2 % of the tray), no new
timeline warnings, no interference change, every checked interface intact. Saved as Fusion version **8** of "RoboCore V3
Robot" (checkpoint before the cut: version **7**). The Stage 01A reference sketch is kept but hidden.

## Pre-cut verification (read-only)

Both S2 profiles (x ±41.5..54, y 3..20, 5 mm gussets, r 2) were probed at every vertex and the centre at three heights
inside the floor (z 10.7, 12.5, 14.3: all solid) and above/below it (z 15, 18, 10.3: all empty) — plain 4 mm floor,
nothing standing on it, nothing under it. Surroundings: motor-wall foot 3.3 mm away (the walls at x ±34.2..38.2 and
their bolt holes / nut pockets at z ≥ 17 untouched), C2 (y −3..3) and C3 (y 20..26) solid, the perimeter band 8 mm wide
(the floor edge at the arches is at x 62, not the 60 assumed in the plan: more margin than planned), truss chords, tie
blocks and line-sensor bosses far away, motor bodies above z 15.5, wheels outside x 62.4. Two findings recorded, neither
a blocker: four pre-existing timeline warnings on the old "Snap slot (8..11)" cuts at the nose (they cut air; from the
generator, before Fred's edits), and 2 mm slits Fred added at the motor-wall feet at y 3..5 and y −41..−39 (above the
floor, not touched).

## What was done in Fusion (append-only)

1. The Stage 01A reference sketch and its plane were hidden; saved as the checkpoint (**v7**).
2. New construction plane "Stage 01B.1 cut plane (z 10, origin offset)" — offset from the origin XY plane only.
3. New root sketch "Stage 01B.1 S2 side openings (cut profile)": 32 curves, two closed profiles, geometry from
   `stage01/s1a_layout.py` (S2 R / S2 L), no projections.
4. One extrude in the Tray component, **"Stage 01B.1 cut: S2 side openings"**: cut, 5 mm from z 10 to 15 (through the
   4 mm floor only), participant body = the Tray body only. Timeline 797 → 800 (the three items at the end).
5. Validation (below), then saved (**v8**); the cut sketch hidden too.

A first attempt hit an API quirk after the feature was made (reading the feature's participant list without rolling
the timeline to it raised an error); my script's safety branch removed the plane, sketch and cut again, so the document
went back to the checkpoint state, and the cut was then redone cleanly. That is the intended behaviour of the process:
a failed step leaves the checkpoint state, nothing half-done.

## Validation

| check | result |
|---|---|
| Tray bodies | 1 (unchanged) |
| faces | 364 → 396 (+32, exactly the faces of the two octagonal openings with their fillets) |
| volume | 108.768 → 107.473 cm³; **removed 1 295 mm³** (expected 1 300: 2 × 162.5 mm² × 4 mm, less the fillets) |
| material removed where intended | S2 R / S2 L centres and inner edges empty; gusset corners kept |
| members around | spine bands, perimeter bands, C2, C3: solid both sides |
| motor interfaces | walls, feet, bolt holes, nut pockets: unchanged |
| trusses and ties | chords, tie blocks, apex region: unchanged |
| line-sensor bosses, nose edge, rear corners, rear band, floor under the holder | unchanged |
| timeline health | 7 non-healthy items before and after (the baseline set above); **no new warnings**; the cut feature healthy |
| interference (visible parts) | unchanged: the single known 2.3 mm³ motor-shaft / wheel-bore touch |
| views | `renders/stage01B1_{top,under,side,iso,closeup}.png` (taken with the reference sketch still visible for comparison) |

## Structural integrity

No structural analysis was run for this cut; it is **not** structurally verified, only geometrically checked. The
geometric argument: S2 takes 162 mm² of plate per side out of the strip between the motor-wall foot and the arch edge,
leaving a 3.3 mm floor strip beside a 37 mm-tall wall (the spine) and an 8 mm band at the arch edge, with the C2 and
C3 crossmembers closing the opening at both ends. The plate's contribution there was shear between the wall and the
perimeter; the crossmembers keep that path. For the bays (B1–B3) the question will matter: I propose to set up the
plate-solver comparison (same material, same constraints at the motor-wall roots, same torsion and bending load cases)
on the v7 baseline before 01B.2, so every later cut gets a before/after number.

## Repeatable process (established with this cut)

pre-check probes → hide reference → save checkpoint → origin-offset plane + named sketch from `s1a_layout.py` + one
named cut limited to z 10..15 on the Tray body → validation (body count, faces, volume vs expected, probes, timeline
health vs baseline, interference) → save → views → report. Scripts: `s1b_precheck.py`, `s1b_cut2.py`, `s1b_validate.py`
(session scratchpad; to be copied into `stage01/` for 01B.2).

**Not done, awaiting your review**: S1, S3, B1, B2, B3.
