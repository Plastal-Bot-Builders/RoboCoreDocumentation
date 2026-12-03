# RoboCore V3 robot: flat-pack, snap-fit chassis (started 2026-10-24)

V3 is a new Fusion design, **"RoboCore V3 Robot"** (UniPod Project root). V2 ("RoboCore V2 Robot") stays untouched.
Every bought part was carried over from V2 and sits at its V2 pose (checked body by body against V2's displayed geometry):
RoboCore controller board, HC-SR04, line-sensor board, 3S 18650 holder, 2 x MG90S, 2 x DG01D-E (XRP type), 2 x wheel, 2 x tyre.
Two deliberate moves: the battery holder rests on the tray floor (0.9 mm higher than in V2) and the HC-SR04 stands on the
back plate's ledge (6.5 mm higher), everything else is where V2 put it, so the V2 arm can later drop onto the same shoulder pivot.

The architecture follows the Barigadam "Little Robot" reading in `../robot/reference/barigadam/`: flat plates of one
thickness that print flat, A-frame side trusses with a crossbar, a base tray with a curb and open wheel arches, electronics
zoned tail / mid / nose, an 8 mm grid of pin holes, and a visible structure instead of a shell. Where Barigadam bolts,
RoboCore snaps.

![iso](renders/v3_skeleton_iso.png)
![rear](renders/v3_skeleton_rear_iso.png)

## Parts (all print flat, 4 mm plates, PETG)

| Part | What it is | Joins by | Solid volume |
|---|---|---|---|
| Tray | floor on 10.5 mm clearance with a 10 mm curb, open wheel arches, line-sensor recess + pocket + 2 bosses, 2 caster holes, 12 snap slots, 2 battery snap fingers + 4 ribs, bus pin holes in the rear curb | is the base | 77.1 cm3 |
| Truss R / L | A-frame in the YZ plane at x 29.5..33.5: back leg, vertical front leg, floor chord, mid brace, apex boss with the shoulder pivot hole (64, 77), crossbar peg hole, 5 grid holes | 2 snap tabs into the floor; 1 peg from the crossbar | 7.9 cm3 each |
| Motor plate R / L | YZ plate at x 34.2..38.2 inboard of each motor, 3 windows, 2 bolt holes with captive-nut pockets, 2 board pads on top (M2 pilots) | 2 snap tabs; 2 x M3 x 30 through the motor; the board screws to the pads | 9.7 cm3 each |
| Backplate | XZ plate behind the HC-SR04 at y 60.4..64.4: ledge at z 20.5 and a 2 mm pocket hold the PCB, dropped in from above | 2 snap tabs | 4.3 cm3 |
| Bezel | the face, XZ plate at y 76.6..80.6 with a gable top and two Ø16.6 eyes round the transducers | 2 snap tabs | 6.0 cm3 |
| Crossbar | XZ bar at y 50..54, z 56..68 between the trusses; half-lap slot from the top | 2 pegs into the trusses | 2.5 cm3 |
| Servo plate | YZ plate at x -4..0 carrying the shoulder MG90S (window + its 2 tab screws), cable notch over the sensor pins | half-lap into the crossbar | 3.2 cm3 |
| Caster cup x2 | tube with a flange on the floor top, a lip 0.7 smaller than the 1/2" ball with 4 slits, a Ø5.5 vent | hangs in a Ø16.4 floor hole on its flange (the ground load pushes it up) | 1.4 cm3 each |
| Peg x2 | Ø8 head, Ø4.8 x 10 split shank | friction, truss -> crossbar | 0.2 cm3 |
| Pin | Technic-compatible friction pin for the 8 mm grid (demo, parked beside the robot) | friction | 0.2 cm3 |

Printed weight at the usual 4 mm-plate density (walls + top/bottom nearly fill a 4 mm plate): about 0.7 x solid, so the
set is roughly 118 g; the V2 chassis alone was 125 g. Every part fits the 180 mm bed flat (the tray is 149 x 170 mm).

## Joints

- **Two-finger snap tab** (`SNAP` in `rc3_params.py`, `snap_tab()` in `build_v3.py`): an 11 mm tab split by a 1.8 mm slit
  that runs 8 mm up into the plate; each 4.6 mm finger ends in a 0.5 mm barb that hooks under the floor (tab bottom at
  z 9.3, 1.2 mm below the floor). Slot 11.5 x 4.5 mm. Fingers flex in the plate's own plane, so printed flat they bend
  across the layers, not between them. Strain at full barb deflection ~2 %: fine for PETG, marginal for PLA. Print a coupon.
- **Half-lap** (servo plate x crossbar): slot from the top of the crossbar and from the bottom of the servo plate, meeting at
  z 62, 0.3 mm clearance.
- **Pegs** (crossbar x trusses): Ø4.9 holes at (y 52, z 62) in both trusses and 6.5 mm deep in the crossbar ends; head outside.
- **Board pads**: the four V2 M2 holes land on pads at the top of the motor plates (z 44..52) with Ø1.7 x 6 pilots, so the
  board keeps its V2 height (PCB underside z 52) and fastening.
- **Battery**: two cantilever fingers (6 x 2.4 x 17.7 mm) hook 1.0 mm over the case ends (strain ~1.2 %); four 4 mm ribs
  locate it sideways; the cells' own springs are untouched.
- **Motors**: the DG01D-E has two Ø3.1 through-bores along the shaft axis at y -20 (z 19.1 and 36.9, the TT pattern); M3 x 30
  from outside (head 0.9 mm clear of the wheel hub) into a nut captive in the plate's inner face. The Ø6 cylinders at y 9.7
  on the housing are solid bosses, not bores, so there is no screwless option on the stock housing.
- **Line sensor**: the PCB lies flush with the floor underside in a 1.6 mm recess (sensors 3.4 mm off the ground, as V2); the
  parts on top pass through the pocket; 2 x M3 x 8 self-tapping from below into Ø6 bosses that rise 6 mm above the floor.

## Fasteners (whole robot, arm pending)

| Qty | Fastener | Where |
|---|---|---|
| 4 + 4 | M3 x 30 pan head + M3 nut (captive) | motors to the motor plates |
| 4 | M2 x 6 thread-forming (plastic) | board to the pads (as V2) |
| 2 | M3 x 8 self-tapping | line-sensor board to the floor bosses (as V2) |
| 2 | M2 x 8 pan head (servo-supplied) | shoulder servo tabs to the servo plate |
| 2 + 2 | M2 x 6 pan head + M2 washer | wheels (as V2) |
| 2 | 1/2" ball (glass or steel) | caster cups (as V2) |
| 2 | printed peg | crossbar |

Gone from V2: the dock-tower M3 nuts and bolts, the three thumb screws and nuts of the clips, the bus-clip boss nut.
**For the inventory chat:** +4 M3 x 30, +4 M3 nuts; -2 M3 x 8/10 socket heads, -2 captive M3 nuts, -3 M3 x 8 thumb screws,
-4 M3 nuts (clips + boss); everything else as the V2 table.

## Checks (2026-10-24)

- Interference, every part against its neighbours, vendor models included: **0 clashes** except the known 2.3 mm3 touch of
  each motor's D-shaft tip in the wheel bore (V2 allows the same pair). Log: `renders/v3_interference.log`.
- Bed fit: all parts flat and under 180 mm. Overhangs: the plates have none; the tray's battery hooks overhang 1.0 mm
  (printed upward); the caster cup prints flange-down with a 0.7 mm lip step at the top.
- Clearances worth knowing: truss to motor plate 0.7 mm; board pads to the front pin header 1.4 mm; HC-SR04 pins to the
  backplate top 0.5 mm; the servo plate's notch gives the sensor cable room up to z 60.
- Not yet run: mass / centre of gravity / caster load (the V2 `balance()` needs the V3 part names), antenna distance.

## Open items (Fred decides)

1. **Arm.** Not in V3 yet. Carry the V2 arm (base, boom, yoke web, jaws, wrist MG90S) over onto the trusses' pivot at
   (64, 77), or redesign it as flat plates in the V3 grammar. The wrist servo occurrence (MG90S:2) still floats at its V2 place.
2. **Bus rail.** The curb is 2.5 mm thick, a Technic pin wants 8 mm: thicken the rear straight edges into an 8 mm rail, or
   use short pins / a different accessory mount.
3. **Snap coupon.** Print one snap tab + slot, one caster cup, one battery finger before the first full set (PETG).
4. **Motor plate styling.** Three rounded windows now; a truss pattern echoing the side frames (or the topology optimizer)
   would fit the look.
5. **Caster position** moved to (+-46, -68) from V2's (+-49, -73) so the cup flange clears the curb. Fine for stability,
   but say if you want them back out (then the flange shrinks or the curb gets a notch).

## Regenerating

`fusion/build_v3.py` builds every printed part from `fusion/rc3_params.py` (both are generated code, nothing hand-edited yet;
V2's `rc_lib.py` supplies the helpers). Run `build_v3.main()` from a Fusion script with the V3 document active (see
`main`/`STEPS` for single parts); it deletes and rebuilds the parts and leaves the bought parts alone. The concept sketch is
`concept_layout.py` / `.png`.

Fusion gotcha learned today: moving an occurrence with `transform2` from the API is a *pending position change*; the next
timeline feature reverts it unless `design.snapshots.add()` captures it first. The bought parts were re-placed by matching
their body boxes to V2 (`b_v3_repose*.py` in the session scratchpad) and the position is captured ("Position1/2").

## Arm carried over (2026-10-24, later)

Fred's hand edits in the V3 document since the skeleton: the trusses and the motor plates are **combined into the Tray
body** (Combine1/2), the tray carries his own extrudes, a sweep and mirrors (Extrude45–63, Sweep1, Mirror1–5), and the
board, HC-SR04, wheels, tyres, bezel, back plate, caster cups, pegs and pin are hidden. The crossbar and servo plate were
deleted. **Nothing of his was regenerated**: `main(ALL)` must not run again; only single steps that add new components.

![arm](renders/v3_arm_iso.png)
![shoulder](renders/v3_arm_shoulder.png)

- **The V2 arm is in V3 at its V2 pose**: boom (`Arm`, Fred's topology-optimised plates and yoke web), `Jaw L`, `Jaw R`,
  `Shoulder horn`, `Wrist horn`, the wrist MG90S (already there) and all its screws (M2 x 4 x3, M2 x 5 x2, M2 x 8 x6,
  M3 x 8 idle pivot). Bodies were copied in world coordinates (`TemporaryBRepManager.copy` of the V2 assembly-context
  proxies into base features: `transfer_arm()` in `build_v3.py`), so no re-placing and no joints; they are direct-modelling
  bodies, the parametric arm stays in V2. The shoulder axis is the trusses' pivot (64, 77), as planned.
- **Left pivot: `Shoulder peg`** (printed): Ø8 head outside the left truss, Ø4.8 split shank through the truss's Ø4.9 pivot
  hole, Ø9 spacer collar from the truss's inner face (x -29.5) to 0.2 mm short of the boom plate (x -21.2), Ø5 x 2.8 stub in
  the boom's Ø5.4 bore (the V2 arm base had the same Ø5 pin). Replaces the V2 arm base's left upright.
- **Right side as V2**: the shoulder MG90S drives the boom through its horn (2 x M2 x 5 + the M2 x 8 centre screw).
- **`Servo seat`** (replaces the deleted servo plate): YZ plate at x -4..0, y 40..74.5, z 56..83.4, open-top slot so the
  servo body drops in and its flange rests on the +x face (its 2 x M2 x 8 tab screws), half-lapped into the crossbar. The
  top is flush with the servo (83.4) because the boom's yoke web (x -2.2..-0.2) sweeps over it when the arm goes up.
- **`Crossbar`** rebuilt exactly as before (y 50..54, z 56..68) into the peg holes that survive in Fred's merged trusses at
  (y 52, z 62); the two hidden `Peg (1)` instances already sit there.

**Swing check**: temporary copies of the whole arm group rotated to the V2 floor pose (-35.7 deg) and up pose (+85 deg) were
checked against every lit part (`renders/v3_arm_interference.log` has the home pose). In all three poses the only overlaps
are the modelled ones V2 also allows: horns on servo splines, screws self-tapping into horns, jaw, boom and servo seat.
Nothing touches the tray, trusses, crossbar, servo seat or peg. The V2 open item of **0.3 mm of the shoulder servo body
inside the boom's left plate** is closed on the V3 copy: a 0.55 mm deep relief disc (r 19.5 about the shoulder axis, the
servo's whole swept footprint) on the plate's inner face (`Servo relief` feature in the `Arm` component, 195 mm3) leaves
0.25 mm of air in every pose. V2's parametric arm does not have this relief; port it if V2 is ever printed again.

Fasteners added with the arm (all as V2): 3 x M2 x 4, 2 x M2 x 5, 1 x M2 x 8 (horn centre), 4 x M2 x 8 servo tabs (2 per
servo), 1 x M3 x 8 (idle jaw pivot). New printed parts: Shoulder peg (1), Servo seat (1), Crossbar (1). The two crossbar
pegs (`Peg (1):2/:3`) are shown again; the other parts Fred hid stay hidden.

Decisions taken (2026-10-24, "do what you have to do"): V2 stays the master for the arm's printed parts (`Arm`, jaws are
copies in V3, the relief is the only V3-side change); the wrist cable runs forward over the servo seat and down behind the
crossbar, nothing in the way. Still open: the bus rail thickness, the snap coupon, motor plate styling, balance / CG and
antenna checks for V3.

## Stage 01 (2026-10-26/27): open-frame base, battery bay, cassette, bridge

Incremental redesign of Fred's hand-edited tray toward the red-robot open frame: audit (`docs/Stage0_audit_2026-10-26b.md`),
layout (`docs/Stage01A_layout_2026-10-26.md`, `Stage01A3_bottom_loaded_battery_2026-10-27.md`), cuts S2, S1, S3
(`docs/Stage01B1..3_report_2026-10-27.md`), then the bay, the bottom-loading battery cassette, retainers, the upper
bridge and pegs with the consolidated validation in **`docs/Stage01C_report_2026-10-27.md`**. Geometry source of truth:
`stage01/s1a_layout.py` + `s1a3_layout.py`; process scripts `stage01/s1b*_*.py`, `s1c_*.py`; views `renders/stage01*`.
Stage 01D (2026-10-27): the snap-fit cassette was replaced by a screw-mounted cradle with the blue cell models and a
lower bridge (`docs/Stage01D_report_2026-10-27.md`). Stage 02 (2026-10-27): the motor walls became open side frames
(`docs/Stage02_report_2026-10-27.md`, views `renders/stage02_*`).

## Stage 03 — supporting wheels and ground clearance (2026-10-27)
Two metal ball casters on the chassis centreline: front on a removable **bridge** over the nose prongs (hover 0.5 mm),
rear on a removable **saddle** through a notch at the rear edge (ball at 0). Ground plane = tyre contact = root XY
plane; floor underside 10.5, line sensor 3.4, nothing new below the floor. Caster geometry is PROVISIONAL (N20-type,
not measured) — see `docs/Stage03_report_2026-10-27.md`, scripts in `stage03/`, views `renders/stage03_*.png`.
Four-corner casters were compared and rejected (mass, drag, holes, no stability gain).

## Stage 04 — upright servo supports (2026-10-27)
Both upright plates (4 mm, x ±23.5..27.5, merged in the Tray) turned into triangulated frames: bottom chord, rear post
(closed through the old window), lower diagonal, 9 mm front column, mid tie, rear rail up to a solid pivot island
(Ø4.9 at (64, 77) untouched). New printed **Servo bridge** holds the floating MG90S by its flange (U-slot plate on the
measured flange face, cross bar, 6.5 mm end pads with M3 inserts) on **two new Ø3.4 holes per rail** — the old diagonal
holes were filled by hand just before the stage. Plane-stress model: −10 % upright material, fore-aft compliance 0.19×,
vertical 1.23×. Report `docs/Stage04_report_2026-10-27.md`, scripts `stage04/`, views `renders/stage04_*.png`.

## Stage 05 — electronics mounting and cable management (2026-10-27)
Controller PCB (68 × 60, four M2 holes from `RoboCore_V2.kicad_pcb`) now sits on **four tabs fused to the side frames'
top chords** at z 52 (front tabs 6 mm, rear tabs 3.5 mm over the upper-bridge pads), M2 thread-forming pilots and a
cable-tie slot per tab; the board is shown in the model. Cables run under the board (motors forward to the front JST
sockets, sensors rearward to the rear headers); routing is a proposal (`renders/stage05_routing.png`), not verified
wiring. Report `docs/Stage05_report_2026-10-27.md`, scripts `stage05/`, views `renders/stage05_*.png`.

## Stage 06 — ultrasonic housing and front-end integration (2026-10-27)
New independent component **Ultrasonic housing** (3.5 cm³) built round the imported HC-SR04 (moved to PCB front face
y 74, bottom z 23.5, shown): shell with two Ø16.6 eyes + counterbore bezels, lowered top edge, raised ears that are the
mounting lugs — two **M2 thread-forming screws straight back into new Ø1.7 pilots in the upright front faces** (the
only chassis change); PCB held by the pocket + two M2 keeper screws, open rear, cable-tie slots. 0.5 mm above the
caster bridge, removable by sliding forward. Cable constraint: a straight 1×4 DuPont housing on the upturned header
pins hits the servo-bridge plate — pins must point rearward (or leads soldered). Earlier snap-fit design
(`mech/sensor_housing/`, 2026-10-26) kept as the before. Report `docs/Stage06_report_2026-10-27.md`, scripts
`stage06/`, views `renders/stage06_*.png`, STL `mech/sensor_housing/RoboCore_Ultrasonic_Housing_v2_stage06.stl`.

## Stage 07 — arm module and gripper integration (2026-10-27)
Inspection (`docs/Stage07_inspection_2026-10-27.md`) then integration on "do what you can": shoulder servo moved
+0.71 y / −0.05 z onto the design pivot axis (64, 77), **Servo bridge re-cut** (slot and tab holes follow the servo),
printed split peg replaced by a **5 × 10 dowel pin** (reference body; press fit in the Ø4.9 upright bore, runs in the
arm's Ø5.4 bore), whole V2 arm module shown. Validated: sweep −55..95° clash-free, **ground contact at −49.7°** with
5 mm to the ultrasonic housing, 1.0 mm pinch at the servo bridge at −36°, jaws open ≈ 15° each, horn centre screw
reachable through the right upright bore. Report `docs/Stage07_report_2026-10-27.md`, scripts `stage07/`, views
`renders/stage07_*.png`.

## Stage 07 (DFMA) — design for manufacturing and assembly review (2026-10-27)
Read-only audit of the whole assembly after Stages 01–07: printed-part inventory with overhang analysis, joint
edge-distance probes, member thicknesses, relative voxel torsion/bending model, exploded views, assembly sequence,
fastener/mechanical BOM, categorised findings and prototype readiness: `docs/Stage07_DFMA_report_2026-10-27.md`,
`stage07_dfma/`, views `renders/stage07dfma_*.png`. No geometry changed (checkpoint "Stage 07 DFMA checkpoint").

## Stage 08 — mechanical corrections and prototype preparation (2026-10-27)
Confirmed DFMA defects corrected as one batch (checkpoint "Stage 08 checkpoint"): housing ears to x ±29.5 and 4 mm
keeper lugs; rear board tabs 3.0 mm (1.0 mm to the bridge pads); rear saddle lugs 7 mm with Ø2.5 thread-forming
pilots (no inserts/nuts); shoulder relief +0.3 over the whole cheek ring (0.59 mm to the servo); servo-bridge front
post chamfer 5 mm + 1.5 mm set-back (boom pinch 1.0 → 1.9 mm); jaw top skim at the boom-bar crossing; line-sensor M2
pilots in the bottom chords. Hardware positions unchanged (18 transforms compared). STL exports in `export/ready/` and
`export/provisional/`. Report `docs/Stage08_report_2026-10-27.md`, scripts `stage08/`, views `renders/stage08_*.png`.

## Stage 09 — upright / shoulder inspection (2026-10-28)
Read-only inspection after Fred's post-Stage-08 edits (timeline 1657, checkpoint saved). Report
`docs/Stage09_inspection_2026-10-28.md`: no joints in the assembly, right shoulder carried by the servo alone, servo
cantilevered, bridge screws not modelled, uprights tied only by the floor; proposed Stage 09 build (joints, right-side
sleeve bearing, servo saddle, portal tie, fasteners, cleanup). Views `renders/stage09_*.png`, scripts `stage09/`.

## Stage 09 — functional arm and shoulder assembly (2026-10-28)
Right shoulder sleeve bearing (printed sleeve in a Ø5.3 upright bore, M2 × 20), servo saddle on the bridge, grounded
assembly with rigid groups and as-built joints (shoulder design −45 (floor) .. +95, jaws, wheels), stiffness comparison
(no portal tie: the bolted bridge is the lateral tie), fastener list with magenta NOT-inserted placeholders.
Report `docs/Stage09_report_2026-10-28.md`, views `renders/stage09_*`, scripts `stage09/`, STLs `export/ready/`.

## Stage 09b — hardware pass and motor-plug clearance (2026-10-30)
MR85ZZ bearings in both uprights (dowel pressed in the arm cheek, printed sleeve on the right), M3/M2 heat-set inserts and
ISO-dimension screws modelled (placeholders removed), motor encoder JST plug clearance cut into the cradle's rear corners.
Report `docs/Stage09b_report_2026-10-30.md`, views `renders/stage09b_*`, scripts `stage09b/`.
Hardware STEP library (bearings, dowel, screws, inserts; generated to ISO dimensions, placements in `hardware/README.md`): `hardware/step/`, generator `hardware/tools/gen_hardware.py`.

## Stage 09c — rev 2 style ball casters (2026-10-30)
Half-inch balls in Ø16 printed sockets on the front bridge and rear saddle (rev 2 socket geometry); provisional caster blocks and screws retired. Report `docs/Stage09c_casters_2026-10-30.md`, views `renders/stage09c_*`, scripts `stage09c/`.

## Stage 09d — motor mounts (2026-10-30)
Mounting pads on the side walls close the 3 mm gap to the DG01D-E gearboxes; M3 inserts in the walls and M3 × 25 button heads from the wheel side. Report `docs/Stage09d_motor_mounts_2026-10-30.md`, views `renders/stage09d_*`, scripts `stage09d/`.

## Stage 20 — protection board on the battery cradle (2026-11-17)
A holder on the outer face of the shared cradle's rear end plate (bottom channel on a 45° gusset + two side guides, open at the top) carries the 1S protection board (DW01 + 4 × 8205A; PLACEHOLDER 40 × 8, not measured) in the ball-caster robot, the Stage 18 iteration and the frozen Stage 17. Cells must be wired 1S3P. Fusion versions "Stage 20a" (holder) and "Stage 20b" (board). Report `docs/Stage20_protection_board_2026-11-17.md`, views `renders/stage20_*`, scripts `stage20_protection_board/`, STL `export/provisional/RoboCore_V3_Battery_cradle_Stage20_with_protection_board_holder.stl`.

## Stage 21 — cable plan (2026-11-24, prepared offline)
Every cable of the Stage 18 V-wheel robot with the V2.0 board, pin by pin, routed and length-checked against the exported geometry (C1–C9: two reversed motor leads, battery lead, cell bus, two servos, ultrasonic, crossed line-sensor lead). Fusion builder ready to run when the connection is back. Plan `docs/Stage21_cable_plan_2026-11-24.md`, pictures `renders/stage21_*`, scripts `stage21_cables/`. Same day: the blue metal-gear motors are a drop-in for the red ones; Samsung ICR18650-26F cells; the new holder's contacts go into our cradle (measurements needed).
