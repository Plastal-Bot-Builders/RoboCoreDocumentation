# RoboCore V2 — Stage 07 (DFMA): Design for Manufacturing and Assembly Review (2026-10-27)

Fusion document **RoboCore V3 Robot**, state after Stages 01–06 and the arm integration (reported as "Stage 07" earlier
today). Checkpoint **"Stage 07 DFMA checkpoint: before the manufacturing and assembly review"** (timeline 1515).
**No geometry was changed in this review.** Evidence comes from read-only probes (`stage07_dfma/s8_inventory.py`,
results in `s8_inventory_results.txt`), the earlier stage validations, and a relative voxel stiffness model
(`s8_fe.py`, `s8_fe_results.txt`). Views: `renders/stage07dfma_*.png` (exploded assembly, finding close-ups).

**Short answer to the final objective**: the assembly is one small Critical fix away from a first mechanical prototype
of the chassis, carriers, board mount and arm. The ultrasonic housing's ear counterbores break through the ears and must
be widened before printing it. The batteries, casters and contacts remain *unverified hardware*: they are mechanically
provisional and must be measured before their mounts are final. Details in sections 12–13.

---

## 1. Printed components (all PETG; volumes are solid CAD volume, printed mass ≈ 70–90 % of solid)

| # | Component | Volume / solid mass | Box (mm) | Print orientation | Bed face | Bridging | Overhang > 45° | Min wall | Interfaces / fasteners | Weak regions |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | **Tray** (chassis: floor, side frames, uprights, nose, board tabs — one body) | 82.69 cm³ / 105 g | 145 × 170 × 74.5 | floor down | 10 236 mm² | 1 457 mm² (chord undersides over the bays, ≤ 21 mm spans; mid ties; board tabs 7 mm) | 810 mm² (opening fillets, pivot caps) | 4 mm plates (walls 3.95, uprights 3.95), chords 6 / 8, mid tie 4, rear post 5.5, bumper lip 2.45, rear board tabs 3.5 | motors 4 × M3 × 30 + nuts; cradle 4 × M3; bridge 4 × M3; caster carriers 6 × M3; servo bridge 4 × M3; board 4 × M2; housing 2 × M2; line sensor 2 × M2; dowel 5 × 10 | rear band at the caster notch (26 mm bite from the lip), upright M2 pilots (1.1 mm walls), rear board tabs (3.5 mm) |
| P2 | **Battery cradle** | 15.63 / 19.9 g | 58 × 92 × 22 | base plate down | 2 089 | **1 119** — the end plates stand on the floor top 1.5 mm above the base plate's bottom: they float 1.5 mm above the bed and need support | 0 | 2 mm plate, 2.5 contact walls, Ø7 bosses | 4 × M3 × 8 flat head from below into Ø2.5 pilots | end-plate windows, contact-wall slots |
| P3 | **Upper bridge** | 3.38 / 4.3 g | 68 × 12 × 15 | bar bottom down | 267 | 264 (pad overhangs beyond the bar, scallop arches) | 0 | 4 mm | 4 × M3 × 10 from outside into Ø2.5 pilots | pad-to-bar necks |
| P4 | **Front caster bridge** | 7.13 / 9.1 g | 98 × 20 × 6.5 | flat top down | 1 394 | 38 | 0 | 4.5 span, 6.5 pads | 4 × M3 × 8 into M3 inserts; 2 × M3 caster screws + nuts | provisional caster seat |
| P5 | **Rear caster saddle** | 2.64 / 3.3 g | 43 × 18 × 6.5 | flat top down | 502 | 38 | 0 | 5 span, **0.95 mm walls round the insert holes** | 2 × M3 × 8 into inserts; 2 × M3 caster screws + nuts | insert lugs |
| P6 | **Servo bridge** | 5.49 / 7.0 g | 47 × 36 × 26.5 | flat bottom down | 471 | 68 | 55 (pad corners) | 4 plate, 6.5 pads, 1.34 wall behind the rear tab pilot | 4 × M3 × 10 into inserts; 2 × M2 × 6 servo tabs | the two posts beside the slot |
| P7 | **Ultrasonic housing** | 3.49 / 4.4 g | 55 × 7.3 × 30.5 | front face down | 580 | 189 | 98 | 1.8 bottom, 2.0 top, 2.4 sides, **ear screw-hole wall 0.75, counterbore wall −0.15 (breaks out), keeper lug wall 0.60** | 2 × M2 × 12 into the uprights; 2 × M2 × 4 + washer keepers | ears, keeper lugs |
| P8 | **Arm** (V2 part) | 10.79 / 13.7 g | 44 × 96 × 32.5 | per the V2 print files (no large flat face: bed 18 mm² on its side) | — | 1 962 | 168 | V2 | dowel + horn; wrist servo pocket; 2 × M2 × 5, M2 × 8 | shoulder relief disc 0.2 mm from the servo |
| P9/P10 | **Jaw L / Jaw R** (V2 parts) | 1.06 / 1.37 | 17 × 41 × 13 | per V2 files | — | 250 / 303 | 26 | V2 | M3 × 8 idle pivot, 3 × M2 × 4 horn | tails (0.1 mm to the boom at 15° open) |

Separately printable: P2–P10. Integrated into the chassis (not separable): side frames, uprights, nose prongs, board
tabs, caster notch. Print bed: the tray needs ≥ 150 × 175 mm (fits 180 × 180). Everything prints without supports except
the cradle's floating end plates (P2) and whatever the V2 arm files already require.

## 2. Main chassis — structure

Measured members: floor 4 mm (z 10.5..14.5); side-frame plates 3.95, top chord 6, bottom chord 8, bolt web 14 (y −27..−13);
upright plates 3.95, front column 9, mid tie 4, rear post 5.5, rail ≈ 10–12; nose prongs 14 wide; rear bumper lip 2.45.
Continuity: one body, left/right symmetric on a 1–2 mm grid, 7 pre-existing timeline warnings only.

Relative voxel model (4 mm hex8, isotropic linear, bolted parts **not** included — so the upper bridge, which is the
designed torsion tie, is absent):

| Load case | Compliance, current open frame ÷ floor-filled reference |
|---|---|
| Torsion (couple at the right motor mount, left mount fixed) | **1.74** |
| Nose bending (motor mounts fixed, load on the prong tips) | 1.19 |
| Arm pivot fore-aft (motor mounts fixed, +y at the pivot caps) | 1.06 |

Reading: removing the battery bay and the side openings cost most of the floor's torsional stiffness; the Stage 01C
model showed the upper bridge bringing bay torsion back to 0.96 of the pre-bay value, so the bridge is structural, not
optional — it must be fitted whenever the robot drives. Earlier 2D plane-stress results: motor walls fore-aft 0.76 /
torque 0.67 (Stage 02), uprights fore-aft 0.19 / vertical 1.23 (Stage 04).

Limitations (stated plainly): 4 mm voxels are one element across the plates, PETG is modelled isotropic and linear, FDM
layer anisotropy (floor-down print → the uprights and frames are built from stacked layers, weakest across layers at
their roots) is not modelled, no fasteners, no contact, unit loads only. These are *relative* numbers; the chassis is not
"verified" by this or by the interference checks. A first print and a hand twist test remain necessary.

Layer-orientation risks (floor-down print): the uprights' roots at the floor (y 38..68) and the side-frame posts are
loaded in bending across layers; the rail M3 holes and upright M2 pilots are horizontal holes in stacked layers (fine for
thread-forming M2/M3 at these loads). Stress concentrations: the triangular openings are filleted r 1.5; the side-frame
openings are sharp (Stage 02) — Optional.

## 3. Fasteners and screwed interfaces (every joint)

| Joint | Fastener | Qty | Hole / engagement | Edge distance (probed) | Head clearance / access | Status |
|---|---|---|---|---|---|---|
| Motors → side-frame bolt webs | M3 × 30 button head + M3 nut in the wall pockets (imported V2/XRP hardware) | 4 + 4 | Ø3.4 through the 14 mm web, nut pockets | — | heads outside the walls, nuts inboard at (y −20, z 19 / 37); nuts must be placed before the cells and bridge are fitted | verified geometry (Stage 02 kept the web and pockets) |
| Battery cradle → floor | M3 × 8 flat head (90° countersunk from below) | 4 | Ø3.4 + 1.6 chamfer; thread-forming into Ø2.5 pilots, 5 mm | boss Ø7 | heads flush under the floor | verified |
| Upper bridge → walls | M3 × 10 button head | 4 | Ø3.4 wall holes at (y −33/−25, z 44.5); Ø2.5 pilots in the pads, 6 mm | — | heads outside the walls, 4 mm above the motor bodies, 23 mm inside the wheels | verified |
| Front caster bridge → prongs | M3 × 8 button head from below | 4 | Ø3.4 prong holes; M3 inserts Ø4 × 5 in the pads | 2.0 / 3.0 mm (y), 3.0 / 4.0 (x) | heads under the prongs z 8.5 | verified (carrier); caster seat provisional |
| Rear caster saddle → rear band | M3 × 8 from below | 2 | Ø3.4; inserts Ø4 × 5 | **0.95 / 0.95 mm** lug walls | heads under the rear band | lug walls too thin (Important) |
| Casters → carriers | M3 × 10 + M3 nut in the top pockets | 2 × 2 | Ø3.4, pitch 15 (provisional) | — | from below through the block | provisional |
| Servo bridge → uprights | M3 × 10 button head from outside | 4 | Ø3.4 rail holes at (47.5, 56) (51, 62); inserts Ø4 × 5 in the 6.5 mm pads | rail walls 4.7 / 3.4 and 3.7 / 8.3 | heads outside the uprights, clear of the arm cheeks | verified |
| Shoulder servo → servo bridge | M2 × 6 thread-forming from −x | 2 | Ø1.7 pilots, 4 mm | post walls 3.6 / **1.34** | heads at x −2..0, reachable between the uprights before the board is in | verified, one wall marginal |
| Controller → board tabs | M2 × 6 thread-forming from above | 4 | Ø1.7; front tabs 6 mm, rear tabs 3.5 mm | inner walls 2.1 (front) / 1.55 (rear) | heads on the PCB; pins 1.4 mm clear of the tabs | verified |
| Line sensor → floor recess | M2 (size to confirm) from below | 2 | floor slots 2 × 4.5 vs sensor holes Ø3.2 | — | from below | mismatch (Important) |
| Ultrasonic housing → uprights | M2 × 12 thread-forming from the front | 2 | Ø1.7 × 6 pilots in the 4 mm plate (walls 1.10 / 1.10); ear holes Ø2.4, counterbore Ø4.2 × 2.5 | ear outer wall **0.75 (hole), −0.15 (counterbore: breaks out)** | heads recessed in the ears | **Critical** (ear geometry) |
| HC-SR04 → housing keepers | M2 × 4 pan + Ø5 washer from above | 2 | Ø1.7 pilots, 2.6 mm | lug walls **0.60 / 1.50** | through the open rear | Important |
| Arm pivot, left | dowel pin 5 m6 × 10 (ISO 2338), pressed from outside | 1 | Ø4.9 printed bore (≈0.1 interference), runs in the arm's Ø5.4 bore | — | flush outside; 0.2 mm short of the servo body | verified geometry; interference fit to test |
| Arm → shoulder horn / horn → servo | M2 × 5 ×2, M2 × 8 centre (V2) | 3 | horn Ø1.2 / Ø2.2 | — | centre screw through the right upright's Ø4.9 bore with a Ø4.5 driver | verified access |
| Wrist servo, gripper horn, idle jaw | M2 × 8 ×2, M2 × 4 ×3, M3 × 8 (V2) | 6 | V2 | — | V2 | as V2 |
| Heat-set inserts | M3 for Ø4.0 holes, 5 mm | 10 | caster bridge 4, saddle 2, servo bridge 4 | — | pressed before assembly | inventory item |
| Cable ties | 2.5 mm | ≈ 8 | board tabs 4, housing 2, boom 2 | — | — | — |

Fastener BOM is section 11.

## 4. Battery subsystem

- Mechanics (Stage 01D): cradle 2 mm plate flush in the bay, saddle ribs, end plates on the floor top, 4 × M3; cells
  retained axially by the vendor springs in the contact-wall slots and vertically by the upper bridge's hold-down
  scallops; cells 0.00 to the cradle, 1.1 mm under the bridge scallops; cells tilt out past the board with the bridge off
  (≥ 21 mm). The cradle is PETG → insulating; the nearest metal is the bridge screws' heads outside the walls.
- **Cell dimensions are CAD references** (vendor `Battery18650`: Ø18.0 × 65.8). Real unprotected 18650 cells are
  65.0 ± 0.5 × ≤ 18.4; *protected* cells are 67–70 mm long and will **not** fit (the axial stack had 0..1 mm margin at
  the spring tips in Stage 01B.3). Measure the purchased cells before printing the cradle; a cell 0.5 mm shorter means the
  springs must take up 0.5 mm.
- Contacts: the six vendor `BatteryCaseSpring` bodies are placeholders at the right positions; no contact plates, leads,
  series links or polarity scheme are modelled (all three cells point the same way, so a 3S string needs two cross-links
  at the ends). Not an electrical design.
- Protection: no fuse, BMS or reverse-polarity feature exists mechanically. Do not finalise wiring from this model.

## 5. Caster mounting (Stage 03, provisional)

Required from the real units: ball Ø, total height mounting-face→ball-bottom, housing footprint, mounting-hole Ø and
pitch, tapped or through, load rating. The carriers absorb height (front hover 0.5 mm, rear 0) and pitch; the rear notch
width (26 mm) and saddle overhang (8.5 mm) depend on the footprint. Ground clearance 10.5 mm floor, 3.4 line sensor,
balls 0 / 0.5, tyres 0: the casters cannot lift the drive wheels (rocking axis = wheel axle). Holes, screws and contact
geometry stay open until the units are measured.

## 6. Servo and mechanical motion (Stages 04, 07)

Sweep −55..+95° clash-free; ground contact at −49.7°; servo span 145° of 180°. Real-world clearances to watch:
the arm's shoulder relief disc is **0.2 mm** from the servo body (nominal; ±0.2 print tolerance can make it rub →
Important), the boom passes the servo-bridge posts with **1.0 mm** at −36° (Important: 1 mm chamfer on the posts), cheek
to upright 2.5 (fine), jaw tails 0.1 mm from the boom at 15° open (the opening limit). Pivot regions: Ø4.9 bores in 4 mm
plates with ≥ 7 mm of cap around them (fine); the dowel press fit should be checked on a print (drill 4.9 → ream to
4.95 if too tight). Cable: the wrist lead must run along the boom and loop at the shoulder with slack for 145°.

## 7. Electronics mounting (Stage 05)

Holes aligned (four pilots open under the PCB holes), board resting on the tabs (0.00), header pins 1.4 mm from the tabs,
USB-C envelope clear, XT30 and all headers top-entry, arm ≥ 35 mm from the PCB, cells tilt out under the board. The
**0.2 mm** between the rear tabs' undersides and the upper-bridge pads is too small for printed parts (±0.2): a tall
bridge will push on the tabs → Important: make the rear tabs 3.0 mm (underside at z 49.0; M2 engagement stays 3 mm) or
lower the bridge pads 0.5 mm. Isolation: PETG tabs, no metal within 3.6 mm of the underside pins. Cable paths are
mechanical proposals; connector families differ (JST-PH on the motors vs JST-SH on the board).

## 8. Ultrasonic housing (Stage 06)

- **Ears**: the Ø4.2 counterbores break out of the ears' outer faces by 0.15 mm and the Ø2.4 screw holes leave 0.75 mm.
  Correction: ears to x ±29.5 (counterbore wall 1.9, hole wall 2.8); nothing else changes (pilots stay at x ±25.5).
  `s6_build2.py`: EAR x 27.5 → 29.5. Critical, housing only.
- **Keeper lugs**: 0.60 mm wall round the Ø1.7 pilots → lugs x ±(18.5..22.5) (wall 1.15). Important, housing only.
- **Connector**: the imported model has a right-angle header whose pins turn *up*; the common HC-SR04 ships with a straight
  header pointing *back*. (a) If yours is the straight-back type, a standard 1×4 DuPont housing points rearward and clears
  the servo-bridge plate by 8.8 mm — no issue. (b) If it is the upturned type, use a 1×4 crimp housing with a 90° wire
  exit, or a 4-way flat cable soldered to a low-profile 1×4 receptacle, or a right-angle-to-straight header swap. Bending
  the existing pins is not the default. Check the purchased sensor first.
- **Impact protection**: the cans stand 9.5 mm proud of the face and 1 mm ahead of the prong tips; the prong curbs end
  at z 24, below the cans. Optional: extend the ears' outer blocks (|x| 22..27.5, outside the cans' acoustic cone) forward
  to y 87 as two bumper posts; no obstruction of the ±15° beam.
- M2 interface, PCB retention (pocket + keepers), assembly (slide in from the rear, keepers, cable, two ear screws from
  the front, removal by sliding forward) verified in Stage 06.

## 9. Assembly sequence (bottom-up) and maintenance

1. Print the tray floor-down; press the 10 M3 inserts (caster bridge 4, saddle 2, servo bridge 4).
2. Motors: into the side-frame bolt webs, 2 × M3 × 30 each from outside, nuts into the inner pockets (do this before
   the cells and bridge; the pockets are inboard).
3. Line sensor into the floor recess, 2 × M2 from below (before the casters stand the robot up).
4. Battery cradle: 4 × M3 × 8 flat head from below.
5. Casters: bolt each caster to its carrier (2 × M3 + nuts), then the front bridge (4 × M3 from below) and the rear
   saddle (2 × M3 from below).
6. Shoulder servo into the servo bridge's slot (2 × M2 from −x), then the bridge between the uprights (4 × M3 from
   outside into the pads).
7. Ultrasonic housing: sensor in from the rear, two keepers, cable; housing to the uprights (2 × M2 from the front).
   Route its cable under the board area now.
8. Cells (tilt in from above), then the upper bridge (4 × M3 from outside). Route motor and sensor cables under the
   board area.
9. Controller board onto the four tabs (4 × M2 from above); plug everything.
10. Arm: horn on the right cheek (2 × M2 × 5), yoke between the uprights, dowel pressed from outside the left upright,
    M2 × 8 centre screw through the right upright's bore; wrist servo lead along the boom.
11. Wheels pressed on the D-shafts (any time after step 2).

Maintenance without dismantling: cells (bridge off, 4 screws), board (4 screws), casters (carriers from below, housing
stays), housing (2 + 2 screws), arm (pin + centre screw). Needs more: shoulder servo (arm off first, then lift out of
the slot), motors (wheels off; nut pockets are inboard — likely cells and bridge out). Exploded views:
`renders/stage07dfma_exploded_{iso,side,front}.png`.

## 10. Unresolved hardware dimensions

| Item | What is unverified | Blocks |
|---|---|---|
| Ball casters (2) | height, footprint, holes, tapped/through, load | caster carriers, rear notch width, saddle lugs |
| 18650 cells (3) | length (protected vs unprotected), diameter | cradle length, spring compression |
| Battery contacts | contact plate/lead design, series links, polarity | contact walls' slots, wiring |
| HC-SR04 header style | straight-back vs upturned right-angle | cable connector choice |
| Line-sensor screws | the floor slots are 2 mm wide, the PCB holes Ø3.2 | screw size (M2 + washer or open slots to Ø3.2) |
| Motor cable | JST-PH (motor) → JST-SH (board) adapter length | cable only |
| Print tolerances | insert hole Ø4.0 for Fred's inserts; Ø1.7 pilots for M2 thread-forming; dowel Ø4.9 bore | first print |

## 11. Mechanical bill of materials

**Printed (10 parts)**: Tray; Battery cradle; Upper bridge; Front caster bridge; Rear caster saddle; Servo bridge;
Ultrasonic housing; Arm; Jaw L; Jaw R. (Obsolete, delete from the document: Shoulder peg, Servo seat, Crossbar,
Peg ×2, Caster cup ×2, Backplate, Bezel, Motor plates.)

**Purchased mechanical / electromechanical** (V = verified in CAD, P = provisional):
DG01D-E motors with encoder ×2 (V) · wheels ×2 + tyres ×2 (V, press on D-shaft) · MG90S servos ×2 (V) · HC-SR04 (V model,
header style P) · RoboCore line-sensor PCB (V) · RoboCore V2 controller PCB (V) · 18650 cells ×3 (P: length) · battery
contact springs/plates ×6 (P) · ball casters ×2 (P) · dowel pin 5 m6 × 10 ISO 2338 ×1 (standard; select at McMaster) ·
M3 heat-set inserts for Ø4.0 holes ×10 (Fred's inventory) · cable ties 2.5 mm ×8.

**Fasteners** (ISO/DIN designations; McMaster families given, exact numbers to be picked in the dialog):
M3 × 30 button head ×4 + M3 hex nut ×4 (motors; imported hardware) · M3 × 8 countersunk flat head ×4 (cradle; ISO 10642 /
McMaster 92125A family) · M3 × 10 button head ×8 (upper bridge 4, servo bridge 4; ISO 7380 / 92095A) · M3 × 8 button
head ×6 (caster bridge 4, saddle 2) · M3 × 10 + M3 nut ×4 (casters, P) · M2 × 6 thread-forming for plastic ×6 (servo tabs
2, board 4; 96817A family) · M2 × 12 thread-forming ×2 (housing ears) · M2 × 4 pan head + Ø5 washer ×2 (sensor keepers) ·
M2 × 5 ×2, M2 × 8 ×3, M2 × 4 ×3, M3 × 8 ×1 (arm, V2 references) · M2 (size TBC) ×2 (line sensor).

## 12. Findings, ranked

**Critical** (prevents reliable assembly or operation)
1. *Ultrasonic housing ears* — counterbores break out of the ears' outer faces (probe: wall −0.15 mm; `stage07dfma_find_ear.png`). Correction: ears to x ±29.5; housing only, pilots unchanged.

**Important** (fix before final manufacturing; early testing possible)
2. *Rear caster saddle* — 0.95 mm walls round the Ø4 insert holes. Correction: lugs y −82..−75 with the holes at y −78 (walls ≥ 1.5), or M3 nuts in top pockets instead of inserts; saddle only (and provisional anyway).
3. *Housing keeper lugs* — 0.60 mm wall; lugs 4 mm wide inward; housing only.
4. *Board rear tabs vs upper-bridge pads* — 0.2 mm nominal gap. Correction: rear tabs 3.0 mm (z 49..52); tray only, board unchanged.
5. *Battery cradle print* — end plates float 1.5 mm above the bed: print with support under the end plates (feet are impossible: the floor top is there); documentation.
6. *Cells / contacts / casters unverified* — measure before printing the cradle and carriers (section 10).
7. *Arm shoulder relief* 0.2 mm nominal to the servo body — widen to 0.5 (V2 arm copy) or accept light contact; arm only.
8. *Servo-bridge posts* — 1.0 mm to the boom at −36°: 1 mm chamfer on the posts' front-top corners; servo bridge only.
9. *Line-sensor screws* — 2 mm floor slots vs Ø3.2 PCB holes: choose M2 + washers or open the slots; tray floor.
10. *Upper bridge is structural* — torsion compliance 1.74× without it; never run without it; user guide.
11. *HC-SR04 connector* — decide per the purchased header style (section 8); no geometry change if straight-back.

**Optional**
12. Fillets on the side-frame openings (sharp corners, Stage 02).
13. Transducer bumper posts (section 8).
14. Delete the obsolete hidden V3 parts; archive the 2026-10-26 snap-fit housing document.
15. Material: 3 mm instead of 4 mm for the upright mid tie and rear post would save ~1 g each; not recommended before a print.

Every correction above stays inside the named component except item 4 (tray tabs) and item 9 (tray floor), which do
not touch any other approved part.

## 13. Readiness for the first physical prototype

- **Print now**: tray, upper bridge, servo bridge, front caster bridge (with a provisional caster seat), arm/jaws (V2
  files). These are geometrically clean, support-free (tray, bridges) and all their joints are verified.
- **Fix first, then print**: ultrasonic housing (items 1, 3), rear saddle (2), battery cradle (5, and cell length).
- **Measure first**: casters, cells, contacts, sensor header.
- **Structural caveat**: stiffness numbers are relative models; the first chassis print needs a hand torsion test with and
  without the upper bridge and a drop of the robot onto its casters before any trust is placed in the open frame.

Conclusion: after the one Critical ear fix the robot can be printed and assembled as a mechanical prototype; the three
provisional hardware items (casters, cells, contacts) are the real gap between this model and a driving robot.
