# RoboCore V2 — Stage 03: Supporting Wheels and Ground Clearance (2026-10-27)

Fusion document: **RoboCore V3 Robot**. Fusion's API numbers the saves as: checkpoint **37** ("Stage 03 checkpoint: before
the supporting-wheel (caster) work"), build **38**, pad trim **39**, final **40–42** ("Stage 03 final: supporting wheels
validated"; the cloud connection dropped during the final save, so the identical final state was saved three times —
any of 40, 41, 42 is the result). The version list in the Fusion UI may show each number one higher (it did for Stage 02).

Status: **PASS, provisional.** The mounting system is complete and validated against a clearly labelled *provisional*
caster model. No manufacturer drawing or CAD model of Fred's actual metal ball caster units was found on disk, in the
Fusion project folder, or online with certainty, so the caster-specific dimensions (height, footprint, hole pitch) are
parameters that must be confirmed by measuring the real units before the holes are called final (section 9).

---

## 1. Measured assembly (version 37, read-only probes)

| Item | Measured | Note |
|---|---|---|
| Ground reference plane | **z = 0** (root XY plane) | both tyres bottom out at z 0.0..0.1 (tread lugs r 28 at y ±2, groove r 25.9 at y 0); axles at z 28, y 0, x ±68.6 |
| Chassis floor underside / top | z **10.5 / 14.5** | identical at 13 probe points over the whole plate → floor is parallel to the ground |
| Battery cradle lowest point | z **11.0** | base plate flush in the bay |
| Line-sensor TCRT5000 bodies | z **3.4** | three sensors at y 42..52, x 0 / ±16 |
| Motors | z 15.5..40.5 | nothing of the tray or hardware hangs below the floor |
| Rear band (solid floor) | y −62..−83, x ±61 (±50 at the rear corners), 2 mm bumper lip y −83..−82 rising to z 24 | cradle rear plate occupies the top from y −73 forward; free top strip y −82..−73 |
| Nose | crossbar y 53..59 (x ±56), prongs x ±(37..51) y 60..84 with outer curbs x ±(50..52) to z 24+, tip bar y 84..85 | **no floor between the prongs** |
| Existing features reusable | none | V2's ball sockets were filled in V3; the hidden V3 "Caster cup" parts no longer fit the reshaped tray |
| Interference baseline | motor shaft ↔ wheel bore 2.27 mm³ (known) | unchanged by this stage |

## 2. Caster identification

- Disk search: only the V2 loose ½" (12.7 mm) ball + printed socket (`Caster_ball_12.7.step`, component list row
  "2: rear casters, press-fit"). No model of a complete metal caster unit.
- Fusion project folder "UniPod": no caster file.
- Web (published figures only, none verified against Fred's units):

| Family | Ball | Height (mount face → ball bottom) | Holes | Weight | Source |
|---|---|---|---|---|---|
| "N20"/16 mm metal ball caster (Adafruit 3949 type) | 12 mm | 16 mm (one seller: 15) | 2 × Ø4, pitch ≈10.5 (another seller: 15) | 8 g | adafruit.com/product/3949, electropeak, sigmanortec: housing 22 × 16 |
| Stamped-steel "Ball Caster Metal" CY12A | 12 mm | 15.2 | 2 × Ø4, pitch 35 | 29 g | grobotronics |
| DFRobot FIT0007 | 15 mm | 20 | 2 × Ø4, pitch 40 | 37 g | dfrobot / thepihut |
| Pololu 953 (ABS housing, metal ball) | 12.7 mm | 13.5 (+ spacers) | 2 × #2, pitch 14.7 | 9 g | pololu.com/product/953 |

- **Provisional reference used in the model**: N20-type, block 22 × 16 × 11 mm, ball Ø12, total height **16.0**,
  two Ø4 holes on a **15 mm** pitch along the long axis. Modelled as components
  "Caster REF front/rear (PROVISIONAL N20-type, not measured)" (grey block + ball) and as Fusion user parameters
  `CASTER_BASE_X/BASE_Y/BODY_H/BALL_D/H/HOLE_D/PITCH`. Both carriers are generated from these values by
  `stage03/s3_build.py`.

## 3. Two casters on the centreline (recommended)

Positions: front caster at (0, **73**) under the span of a bridge over the nose prongs; rear caster at (0, **−82.5**)
hanging through a notch at the rear edge. Wheel axle at y 0, so the support lengths are 73 (front) and 82.5 (rear).

Mass model (`stage03/s3_balance.py`; API centroids, masses estimated):

| Case | Mass | CG (x, y, z) | Rests on | Caster load | Wheels carry |
|---|---|---|---|---|---|
| Driving, arm off | 467 g | (0, −8.4, 27.9) | rear caster | 48 g (10 %) | 90 % |
| Arm forward + 20 g payload | 512 g | (0, +4.5, 33.3) | front caster | 32 g (6 %) | 94 % |
| Arm stowed up + payload | 512 g | (0, −1.3, 38.6) | rear caster | 8 g (2 %) | 98 % |

- The CG sits only 8 mm behind the axle. Without a front support the robot nose-dives when braking harder than
  0.30 g (0.03 g with the arm stowed) until the line sensor (3.4 mm clearance) touches the floor → a **front support is
  required** whenever the arm is fitted or hard braking is expected. The front caster is set to **hover 0.5 mm**
  (`CASTER_FRONT_HOVER`) so it never pre-loads the drive wheels; the rear caster sits at 0.
- Both casters on the centreline means the only rocking axis is the wheel axle: the drive wheels can never be
  unloaded by an uneven floor. A 2 mm step under one caster pitches the body 0.74° and rolls it 0°.
- Traction: ≥ 90 % of the weight stays on the driven wheels in all cases.

## 4. Four casters at the corners — comparison

| Criterion | 2 casters, centreline (built) | 4 casters, corners |
|---|---|---|
| Static stability | 4 contact points, CG 45 mm+ inside the support polygon both ways | same polygon width; no gain, the wheels already define roll stability |
| Load distribution | rear 48 g / front 0..32 g, wheels ≥ 90 % | rear pair 27 g each; same wheel share |
| Turning resistance | 2 balls, both on the spin axis line → minimum scrub | 4 balls off-axis → double the rolling/scrub drag on the spot |
| Ground-contact consistency | rocks only about the wheel axle; a drive wheel can never lift | a step under one corner rolls the body 1.3–1.4°; CG margin before a wheel unloads ≈ 55–60 mm (safe but non-zero) |
| Chassis clearance | unchanged 10.5 mm floor; carriers sit on top | front pair under the prongs would need prong windows (14 mm wide prongs cannot take a 16 mm block) or hang below the floor |
| Mounting complexity | 2 printed carriers, 6 chassis holes, 1 notch | 4 carriers, 2 rear windows, prong modification; 10–12 holes |
| Material | carriers 8.8 + 3.3 g, casters 2 × 8 g | ≈ 2× carriers, 4 casters (32 g N20 / 116 g CY12A-type) |
| Access / maintenance | 4 + 2 screws from below, parts drop off the robot | 8–16 screws, rear pair sits under the motor encoder ends |

Recommendation: **two casters on the centreline**. The four-corner layout copies the look of the reference robot but
buys nothing for RoboCore's geometry (the wheels are already outboard of everything) and costs mass, drag, holes and
access. Fred has exactly two units.

## 5. What was built (all append-only, named "Stage 03 …")

Tray (Fred's hand-edited body, cuts only):
- `Stage 03 cut: front bridge M3 holes in the prongs (4x d3.4)` at (±44, 67) and (±44, 79).
- `Stage 03 cut: rear saddle M3 holes in the rear band (2x d3.4)` at (±17, −78.5).
- `Stage 03 cut: rear caster notch through the floor and the rear lip (PROVISIONAL width)`: x ±13, from the rear edge
  forward to y −73.5 (the cradle plate's rear edge is y −73), z 9..26 → removes 26 mm of the bumper lip at the centre.
- Tray volume 84.023 → **82.067 cm³**. Left/right symmetry on a 2 mm grid: true. Timeline warnings 7 (= baseline).

New components:
- **Front caster bridge** (6.95 cm³, 8.8 g PETG): two pads on top of the prongs (x ±(38..49), y 63..83, z 14.5..21,
  trimmed clear of the prong curbs and of the inclined truss legs), a span between them whose underside at z 16.5 is the
  caster seat (block top = `CASTER_H` + hover), two lightening windows, 4 × Ø4.0 × 5 heat-set-insert holes from below,
  2 × Ø3.4 caster screw holes with M3 hex nut pockets (5.7 AF × 2.6) on top. Prints flat on its top face.
- **Rear caster saddle** (2.64 cm³, 3.3 g): two lugs on the floor top behind the cradle (x ±(12.5..21.5),
  y −81.5..−75.5) with 2 insert holes from below, a span over the notch (x ±12.5, y −91.5..−73.5) whose underside at
  z 16.0 is the seat, caster holes + nut pockets as above. Overhangs the rear edge by 8.5 mm (the 16 mm block cannot
  sit between the cradle plate at y −73 and the rear edge at y −83).
- **Caster REF front / rear**: provisional reference bodies (block + ball), grey, two bodies each; not merged.
- `Ground reference plane (z 0 = tyre contact, Stage 03)`: root construction plane, hidden; shown in the side view.
- User parameters: 7 × `CASTER_*`, `CASTER_FRONT_Y`, `CASTER_REAR_Y`, `CASTER_FRONT_HOVER`, `GROUND_Z`.

Assembly / removal: 4 + 2 M3 screws from below through the chassis into the carriers' inserts; the caster bolts to its
carrier with 2 screws from below (heads under the block ends) into nuts dropped in the top pockets, or from above if the
block is M3-tapped. Removing six screws turns the robot into a two-wheel balancer (Gypul mode) with nothing left under
the chassis but six holes and the notch.

## 6. Ground clearance (robot resting on tyres + rear caster, floor level)

| Point | Height above ground |
|---|---|
| Tyres | 0.0 |
| Rear caster ball / front caster ball | 0.0 / 0.5 (hover) |
| Rear / front caster block undersides | 5.0 / 5.5 |
| Line-sensor TCRT5000 bodies | 3.4 (unchanged) |
| Chassis floor underside, everywhere | 10.5 (unchanged, no new part below it) |
| Battery cradle | 11.0 (unchanged) |
| Motor side frames | 15.5+ (unchanged) |
| Carriers (bridge, saddle) | 14.5 (on top of the floor) |
| Caster screw heads under the block ends (not modelled) | ≈ 3..5 — use low-profile/countersunk heads, or screws from above if the block is tapped |

The casters cannot lift the drive wheels: both tyre contacts remain at z 0 with the rear ball at 0 and the front ball
0.5 above the ground. Pitch when the robot leans onto the front caster: 0.5 / 155.5 = 0.18°.

## 7. Interference and printability

- `checks.interference()` on the visible assembly: only the known motor shaft ↔ wheel bore touch (2.27 mm³). Two clashes
  found and fixed during the stage: bridge pads vs the prong curbs (146 mm³, pads narrowed to x ±49) and the span's
  front edge vs the forward-leaning truss legs (16 mm³, span notched at x ±(22..31), y < 67.5).
- Min distances: rear block ↔ tray 1.0 mm, rear block ↔ cradle 1.5 mm, saddle ↔ cradle 0.5 mm, carriers rest on the
  floor/prongs (0.0 by design).
- Printability: both carriers print flat on their top faces with no overhangs; insert holes are vertical blind holes;
  nut pockets are 2.6 mm recesses on the bed side. Minimum wall 3 mm (bridge rails 4 mm). PETG.
- The tray notch leaves a 0.5 mm sliver of floor between the notch and the cradle plate edge (y −73.5..−73); harmless,
  but the slicer will show it. If the real caster is shorter in y, move `CASTER_REAR_Y` forward and the sliver grows.

## 8. Component and fastener specification (not modelled from scratch; McMaster/Fusion insert is a UI dialog)

| Qty | Item | Where |
|---|---|---|
| 2 | Metal ball caster unit (Fred's; provisional N20-type) | front bridge, rear saddle |
| 6 | M3 × 8 button head (e.g. McMaster 92095A180, verify) | chassis → carriers, from below |
| 6 | M3 heat-set insert, short, for Ø4.0 holes (Fred's inventory) | carrier pads/lugs |
| 4 | M3 × 10 button head (92095A182) or low-profile/countersunk M3 × 10 | caster → carrier, from below |
| 4 | M3 hex nut (90592A085) | carrier top pockets (omit if the block is tapped) |

## 9. Unresolved concerns (for Fred)

1. **Measure the two real caster units** (ball Ø, total height mount-face→ball-bottom, footprint, hole Ø and pitch,
   tapped or through) and re-run `stage03/s3_build.py` after deleting the Stage 03 timeline items (they are the last
   items, nothing depends on them). Sensitivities: height sets both span heights; footprint sets the notch width and the
   saddle overhang; pitch sets the four Ø3.4 holes and nut pockets. A unit shorter than 10.5 mm would allow a plain
   under-floor rear mount with no notch at all (`H ≤ 10.5`).
2. The rear saddle overhangs the chassis by 8.5 mm and the bumper lip loses 26 mm at the centre — inherent while the
   rear caster is on the centreline behind the battery cradle. Alternative if that is not acceptable: rear corners
   (±42, −72) through windows, which gives up the single rear support.
3. Mass estimates (board 25 g, wiring 15 g, tray 100 g) drive the CG; the CG is close enough to the axle that the
   front caster will carry load during braking and with the arm — expected and allowed for.
4. Ultrasonic housing (separate doc) still needs its re-fit to the current nose; the bridge keeps y 60..63 on the
   crossbar free for it and occupies the prong tops from y 63.
5. Fasteners stay unmodelled; insert them from the McMaster-Carr dialog in Fusion if you want them in the assembly.

## 10. Files

- Report: this file. Views: `renders/stage03_{iso,rear_iso,under,under_iso,top,side_ground,front_low,front_mount,front_mount_under,rear_mount,rear_mount_under}.png`
- Scripts (run through a script add-in with `fmcp.py`): `stage03/s3_inspect2.py`, `s3_floor.py`, `s3_cg.py`, `s3_nose.py`
  (read-only audit), `s3_checkpoint.py`, `s3_build.py` (geometry, parametric), `s3_fix.py`, `s3_trim.py`, `s3_trim2.py`
  (clash fixes), `s3_validate.py`, `s3_save.py`, `s3_balance.py` (+ `s3_balance_results.txt`, `s3_validate_results.txt`).
- Lesson recorded: an uncaught exception in a script run through the add-in reverts the document to its last saved state
  (lost one build); scripts now wrap everything in try/except and save after each build step. The add-in reports
  traceback line numbers offset by +26.
