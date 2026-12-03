# RoboCore V2 redesign — Stage 0 audit, re-run (2026-10-26, later; read-only)

Second pass on request. **The assembly changed between the two runs** (timeline 760 → 795, Fred's features Extrude66–79,
Chamfer2, Fillet1–8, Mirror6–7, Sketch22–28, Plane13–15, snapshot Position3), so this report supersedes
`Stage0_audit_2026-10-26.md`. Assembly: Fusion document **"RoboCore V3 Robot"** (the robot Fred calls RoboCore V2), saved,
795 items, 38 root occurrences, no joints, 3 position snapshots. A new empty document "Untitled" is also open. Nothing was
created, deleted, moved or modified: queries, point probes, one interference analysis and camera views only.
Views: `renders/audit_2026-10-26b_{iso,rear_iso,side,top,under,front}.png`; tray cross-sections at seven heights:
`docs/Stage0_tray_sections_2026-10-26b.txt`.

## 1. What is in the assembly now

### Hardware (robot frame: x right, y forward, z up, ground z 0)

| part | position (mm) | how it is held today |
|---|---|---|
| DG01D-E motors ×2 | x ±31.6..68.1, y −63.9..16, z 15.5..40.5, axle y 0 / z 28 | the Ø3.1 bores at y −20 (z 19.1, 36.9) line up with Ø3.4 holes + nut pockets in the motor walls (verified); 4 × M3×30 not modelled |
| wheels + tyres | wheel x ±62.4..76.8, tyre Ø56 | pressed on the D-shafts (the usual 2.3 mm³ shaft/bore touch is the only interference) |
| battery holder 3S | x ±30.8, y −71.2..16.2, **case z 16.9..33.0** | **floating**: raised 2.4 mm since the last audit (snapshot Position3); nothing under it (probed at z 15.5 across the footprint), the snap fingers and side ribs are gone |
| controller board | x ±34, y ±30, PCB underside z 52 | hidden, **no mount** (pads gone) |
| line sensor | PCB flush with the floor underside, sensors to z 3.4 | in the floor recess + pocket; the two Ø6 screw bosses at (±25.8, 40.1) are **now solid posts inside the truss chords** (no Ø2.5 pilot found at z 16..21) |
| HC-SR04 | x ±22.5, y 62.6..80.6 | hidden, no mount; the nose that the standalone housing was designed for has changed (see §5) |
| shoulder MG90S | x −18.3..14.2, y 41.7..74, z 70.8..83.2, output on the pivot axis (64, 77) | **floating**; servo seat, crossbar, shoulder peg hidden and no longer matching the trusses |
| wrist MG90S | y 119..151, z 83..117 | floating; the arm (boom, jaws, horns, screws) hidden |
| casters | — | **none**: the Ø16.4 floor holes were filled; no skid or ball below the floor (probed); the robot has no third ground contact in the model |

### Printed structure: one body, `Tray` (364 faces, **108.8 cm³ = 138 g solid PETG**, x ±72.5, y −84..86, z 10.5..85)

- **Floor**: 4 mm plate z 10.5..14.5, now a plain plate everywhere except the line-sensor recess/pocket: **no** caster holes,
  **no** nose openings, **no** orphan slots, **no** battery fingers or ribs (all removed or filled since the last audit).
  About 16 500 mm² → **66 cm³, 60 % of the body**. Front edge at y 60 between the prongs, now **rounded (Fillet8)**.
- **Curbs**: 10 × 2.5 mm along the rear, rear sides (bus holes filled), prongs' outer edge (x 50..52) and front. The prongs'
  **inner curbs are gone** (nothing at x 36..38.5, y 60..86 above the floor). Arch flanks trimmed from x 81 to 72.5 and
  filleted (Fillet3–7); a chamfer (Chamfer2) on the rear.
- **Motor walls** ×2: unchanged, x ±34.2..38.2, y −50..33, z 14.5..52, three windows z 24..40, bolt holes + nut pockets;
  two new small cut-outs at the floor line (y −41..−39 and 3..5 at z 18).
- **Trusses** ×2: **rebuilt as 3 mm plates at x ±24..27** (were 4 mm at ±29.5..33.5): chord y 37.5..65 at z 20, plate y 38..68.5
  at z 40, apex to z 85; **pivot hole now Ø3 at (64, 77)** and **peg hole Ø3 at (52, 62)** (both were Ø4.9), grid holes kept.
  Each truss is **tied to its motor wall by a 5 × 10 × 6 mm block** at y 38..43, z 21..27 (x 27..34): the plates no longer
  stand alone.

### Timeline facts

795 items. Fred's new features since the first audit: Extrude66–68 (cuts), Chamfer2, Extrude69 (cut), **Plane13 (at an
angle) + Extrude71 (join)**, **Plane14 offset from a tray face**, Sketch24 with **20 projected edges** + Extrude72 (join),
Extrude73/74 (cuts), Extrude75 (join), Sketch25 with **14 projected edges** + Extrude76 (cut), Extrude77 (join), Mirror6,
Fillet1, Extrude78 (join), **Plane15 (at an angle) + Extrude79 (join) + Mirror7**, Fillet2–8. Together with the earlier
six projected sketches and Plane11 this makes **eight sketches and two planes that reference tray faces/edges as they
existed at their point in the timeline**. Ten of the new cuts/joins report no sketch through the API (face- or
hole-based), and the two angled planes reference something the API returns as None.

## 2. What must be preserved

1. Bought-part positions: motors (bores at y −20), wheels, line sensor, shoulder servo pose and the pivot axis (64, 77),
   wrist servo / arm pose. The battery holder's x/y footprint; its z is in question (see §3).
2. Tray interfaces: motor-wall bolt holes and nut pockets; the truss pivot and peg holes (Ø3 now; the hidden crossbar,
   pegs and shoulder peg were made for Ø4.9 and for trusses at ±29.5 — they must be re-made, not reused); the
   truss-to-wall blocks; the line-sensor recess and pocket; the floor top at 14.5 and underside at 10.5; the floor's front
   edge band y 53..60 (the housing's mounting edge, to be re-fitted); the prongs' outer curbs.
3. Clearances: truss inner faces at ±24 (the boom's plates pass at 3 mm each side, the servo at 5.7 and 9.8 mm; the sensor
   housing at 57 mm wide **no longer passes**); motor tops z 40.5; 10.5 mm ground clearance; the arm's swing volume above
   z 56 between y 42 and 100.
4. Print rules: flat, support-free, 180 mm bed, PETG; the tray prints floor-down.

## 3. Structure assessment

- The **floor plate is the mass** (60 %), the motor walls + floor box section the stiffness, the curbs the perimeter.
- The **trusses are better than last time**: thinner, closer together, and each tied to its motor wall at the chord. The
  tie is a single 6 mm-tall block; fore-aft rocking of the apex (arm reaction) is still carried by the chord-leg-brace
  triangle only. A second tie higher up, or a gusset from the wall top (z 52) to the truss, would complete it. Later stage.
- **Undefined at the moment**: how the battery holder is supported (floating 2.4 mm, no retention), how the line sensor
  is fastened (bosses solid), where the third ground contact is (casters removed), how the board is mounted, how the
  shoulder servo is held. These are not Stage 1 items, but Stage 1 must not pre-empt them.
- Where an open frame fits without moving hardware: the floor under the battery bay and under the motor cans, the rear
  corners (if the casters come back there, keep islands), later the curbs and motor walls.

## 4. The red robot reference (Barigadam, `mech/robot/reference/barigadam/`)

Unchanged from the first audit: exposed electronics on islands, perimeter rails and ribs instead of a plate, triangulated
side frames carrying the arm, mounting islands per part, open compartments, modular add-ons. Apply: ladder floor (Stage 1),
deck island for the board, second truss tie / gusset, curbs → rail + posts, motor walls → trusses. Do not copy its
dimensions, N20 motors, single cell or bolted joints.

## 5. Dependencies and risks

- **Append-only rule** (stronger now): eight projected sketches and two face-based planes sit in the tray's history. Any
  edit upstream of them, any reorder, or any regenerator run can invalidate them. New work goes at the end of the timeline
  on planes offset from the origin planes, with explicit sketch geometry (no projections of tray edges).
- **Hidden parts that no longer fit**: crossbar (58.6 long, Ø4.8 pegs → trusses now 48 apart with Ø3 holes), shoulder
  peg (Ø4.8 shank, 8.3 collar → Ø3 hole, 3 mm gap), servo seat (half-laps into the crossbar), bezel/back plate (no floor
  under them), caster cups (holes filled). They are reference material now; re-make when their stage comes.
- **Standalone sensor housing** (`mech/sensor_housing`): its hooks need the two nose openings (filled), its wings the
  prongs' inner curbs (removed), its width 57 the truss legs at ±29.5 (now ±24). The chassis-interface parameters must be
  re-measured and the housing regenerated (that is what the parameters are for); the clip-on-the-floor-edge idea still
  holds, the edge is now rounded (r ≈ 2).
- **Line sensor**: solid bosses → no pilot for the M3 self-tappers; decide pilots or another retention before printing.
- Unknowns: what Extrude66–69, 73–75, 77, 78 cut/joined (no sketch readable); what the angled Plane13/15 reference; why
  the holder was raised 2.4 mm (intentional platform or a slip while moving things).

## 6. Stage 1 proposal — ladder-frame floor (append-only cut), updated for the current tray

**Feature**: one new sketch "Stage 1 floor windows" on a plane offset 10 mm from the origin XY plane, one extrude-cut of
5 mm (z 10..15, through the floor only), appended at the end of the timeline. No existing feature edited.

**Preserve (solid bands)**: perimeter band 6 mm inside every curb (|x| ≥ 53.5 on the sides, y ≤ −75.5 at the rear, the
prongs); motor-wall bands x ±31..41, y −53..36; **truss chord + tie bands x ±21..41, y 35..70** (chords, blocks, the
line-sensor bosses inside them); the nose island y 26..60 (line-sensor recess/pocket, the housing's edge band); **two
longitudinal rails x ±24..31 under the battery case sides and three cross ribs y −70..−64, y −32..−26, y 8..14** (the future
holder support: if the holder is to sit 2.4 mm up, these rails are where a later stage adds the platform); **rear corner
islands x ±36..56, y −80..−58** kept solid for whatever caster comes back.

**Remove (windows, corners r 3)**: W1 x −24..24, y −64..−32; W2 x −24..24, y −26..8 (under the battery bay); W3/W4 x
±41..53.5, y −30..26 (under the motor cans); W5/W6 x ±41..53.5, y −56..−38 (behind the motors, in front of the corner
islands). About 4 900 mm² → **~20 cm³, 25 g solid, 18 % of the tray**.

**Improvement**: the base becomes rails + ribs + islands; cells and motor cans visible from below; mass −18 % with the
stiffness members untouched; every hardware position and tray interface unchanged.

**Risks**: base torsion drops (plate shear → frame); fallback a diagonal rib in W1/W2 (+3 g). The battery holder is
unsupported today anyway; Stage 1 does not fix that but leaves the rails for it. First-layer area −30 %. The housing's
edge band is kept, so the sensor re-fit is not pre-empted.

**Visual difference**: ladder frame from below, light under the motors from the side; unchanged silhouette from above.

**Validation**: interference re-check (must stay at the one shaft/bore touch); probes of every preserved band and interface
(bolt holes, nut pockets, truss ties, bosses, nose edge, recess); battery-footprint check against the rails; optional
before/after torsion comparison of the floor with the 2.5D plate solver; before/after renders (under, side, iso); tray
volume before/after; Fred's review before Stage 2.

**Decisions that would help before Stage 1 is cut** (not blocking): the holder's final height and retention concept;
whether the casters return to the rear corners; whether the Ø3 pivot means an M3 axle (so the next arm stage matches).

**Later stages, one at a time**: holder platform/retention; board deck island; second truss tie or gusset; caster islands;
curbs → rails + posts; motor walls → trusses; re-make crossbar/servo seat/shoulder peg for the Ø3 holes and 48 mm span;
re-fit the sensor housing to the new nose.
