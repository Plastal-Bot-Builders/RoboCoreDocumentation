# RoboCore — Stage 09: Functional Robotic Arm and Shoulder Assembly (2026-10-28)

Fusion document **RoboCore V3 Robot**. Saves: "Stage 09 implementation checkpoint" (timeline 1657, Fred's edits
verified present) → build 1a/1b/1c (bore, sleeve, placeholders) → build 2 (saddle) → build 3 (joints) → validation →
**"Stage 09 final v2: rigid groups with nested parts included (wrist servo follows the arm); sweep and interference
re-verified"** (timeline 1784). Brief: `Stage 09` (text pasted 2026-10-28); inspection: `Stage09_inspection_2026-10-28.md`.

Status: **done, stopped for review.** The arm is now supported on both uprights, driven by the existing servo, grounded
and jointed in Fusion with limits, and sweeps its range without collision. Everything below marked *CAD* is verified in
the model; items marked *physical* need the printed prototype.

---

## 1. Preservation (brief §1)

| Item | Check at the checkpoint | Result |
|---|---|---|
| Latest saved revision | API version 68 ("Stage 09 checkpoint"), timeline 1657 | worked from it |
| Trimmed rear upright posts | post at x 25.5: y 38.05..43.45 (z 30..38), y 39.2 trim in z 39.5..51.6 | untouched |
| 3.7 mm side ties | tie at (30.5, z 24): y 39.20..42.95 = 3.80 mm | untouched |
| Battery cradle / floor | cradle 27.42 cm³, x ±29, y −63..28.7; floor opening under the battery | untouched |
| Motors, chassis, wheels, interfaces | all occurrence transforms unchanged (no hardware moved) | untouched |
| Shoulder servo position | shaft (64.00, 77.00), case x −18.33..10.17 | untouched |
| Arm geometry | Arm 10.64 cm³, no new cuts (the sleeve pilots in the existing Ø4.2 boss bore) | untouched |
| Tray | 80.93 → 80.917 cm³ (one Ø5.3 bore cut, 12.8 mm³) | one feature |

`BatteryHolder3S` external reference is broken ("referenced component is unavailable"); it was left alone and could not
be put into a rigid group — see §9. The blue cells are a separate visible component and are grouped.

## 2. Implemented geometry changes (brief §10, "list of implemented geometry changes")

| # | Component | Feature(s) | What |
|---|---|---|---|
| 1 | Tray | `Stage 09 cut: right shoulder bore 5.3 (sleeve journal, was 4.9)` | right upright pivot bore Ø4.9 → **Ø5.3**, x 23.55..27.45; wall around it 5.25 mm (boss r 7.9) |
| 2 | **Shoulder sleeve R (printed PETG, Stage 09)** — new, separately editable component (0.18 cm³) | `Sleeve spigot 4.0`, `collar 7.0`, `journal 4.9`, `flange 8.0`, `bore 2.4` | spigot Ø4.0 × 1.2 piloting in the arm cheek's existing Ø4.2 boss bore (x 19.8..21.0); collar Ø7 × 1.5 seated on the boss end (x 21.0..22.5, 1.05 clear of the upright); journal Ø4.9 x 22.5..27.75 running in the Ø5.3 upright bore; flange Ø8 × 1.0 at x 27.75..28.75 (0.31 off the upright's outer face); bore Ø2.4 |
| 3 | Servo bridge | `Stage 09 join: servo saddle pad / rear lip / end stop` | pad x −18..−2, y 46..54, z 62.85..70.6 on the cross bar (0.3 under the MG90S case rim, 0.2 under its label); rear lip y 45.55..47.05 to z 74.1 (0.2 behind the case rear face at y 47.25); end stop x −20..−18.5 (0.2 outside the case end at x −18.3). Bridge 5.44 → **6.61 cm³**. Fred's `Extrude14` trim kept |
| 4 | REF fasteners (placeholders, NOT inserted hardware) — new component, magenta | 6 bodies | 4 × M3 × 8 button head (bridge pads, through the uprights), 2 × M2 × 10 pan head (housing ears) |
| 5 | REF fastener M2x20 placeholder (arm group) — new component, magenta | 1 body | M2 × 20 pan head through the sleeve into the servo spline; the V2 `Screw M2x8 (shoulder horn centre)` reference is **hidden** (archived), not deleted |
| 6 | Assembly | ground + 6 rigid groups + 5 as-built joints | see §4 |

Not implemented, with reason: the **portal tie** (§5 of the brief) — the structural comparison (§6 below) shows the
bolted servo bridge already provides the lateral stiffness and the tie would add 5 % on top; no material added.

## 3. Right shoulder bearing (brief §3) — verification

| Check | Result (CAD) |
|---|---|
| 1 True shoulder axis | servo shaft, horn, both upright bores, arm bores, dowel, sleeve and screw placeholder all have cylinder axes at **(y 64.000, z 77.000)**, direction x (servo shaft 64.004/76.996 = 0.006 mm off, as imported) |
| 2 Right upright bore and wall | Ø5.3 through 3.9 mm (x 23.55..27.45); pivot boss r 7.9 → 5.25 mm wall; post joins the boss at 225–270° |
| 3 Radial support surfaces | journal Ø4.9 × 3.9 mm long in the Ø5.3 bore (contact length = upright thickness); flange Ø8 outside; the arm's right cheek is located by the spigot in its Ø4.2 bore and clamped by the collar on the boss end face (contact 0.000) |
| 4 Fit and running clearance | journal/bore **0.20 mm radial** nominal (PETG: bore prints ≈ 0.1 small, journal ≈ 0.05 large → ≈ 0.05–0.1 actual; ream the bore to 5.2 if tight — *physical*); spigot/boss 0.10 radial (pilot, clamped) |
| 5 Screw retention and axial clearance | M2 × 20 head on the flange (0.000), shank 0.20 in the cheek's Ø2.4 hole, 0.10 in the horn hub, 0.03 to the spline bore; flange 0.31 mm from the upright → the stack sleeve–cheek–horn is clamped onto the spline shoulder and nothing clamps the upright; tip at x 8.75 = 5.4 mm into the modelled 6.0 mm spline tap (*physical: confirm the real MG90S tap depth; use M2 × 16 only if the tap is shallower, giving 1.4 mm — not recommended*) |
| 6 Rotates with | the **arm** (clamped to the cheek); the upright bore is the stationary race. Left side is the mirror class: stationary dowel in the upright, arm cheek bore Ø5.4 running on it (0.20 radial) |
| 7 Loading / binding | load path arm → cheek → spigot/collar → journal → upright (no bending through the servo shaft; the spline now only transmits torque and axial clamp). Printed PETG on PETG at < 1 N radial (arm ≈ 50 g at 150 mm → 0.075 Nm → < 2 N per bearing) — *physical*: smooth rotation after a drop of dry lubricant; upgrade path is an MR85ZZ (5 × 8 × 2.5) ball bearing in a Ø8 × 2.5 pocket on the same axis |
| 8 Horn compatibility | unchanged V2 horn (Ø4.9 spline bore, Ø2.2 hub hole, 2 × M2 × 5 to the boom); the longer centre screw replaces the M2 × 8 |

Assembly: horn onto the arm (2 × M2 × 5) → arm between the uprights, shifted +x → push −x onto the spline and the
left dowel → sleeve through the right upright bore (flange outside) → M2 × 20 through the sleeve into the spline.
Service: remove the M2 × 20 and the sleeve from outside; nothing else moves.

## 4. Assembly joints (brief §2) — verified summary

Grounded: `Tray:1`. Rigid groups (6): **RG chassis** (241 occurrences incl. nested: tray, servo bridge, ultrasonic
housing + HC-SR04, line sensor, caster bridge and saddle, cradle and cells, caster references, dowel, upper bridge,
controller PCB subtree, both motors, shoulder servo incl. its shaft body, servo-tab screw refs, fastener placeholders);
**RG arm** (18: arm, shoulder horn, boom-to-horn screws, sleeve, M2 × 20 placeholder, wrist-tab screws, idle M3,
wrist servo incl. its shaft); **RG gripper driven** (jaw L, wrist horn, gripper horn screws); **RG wheel left/right**
(wheel + tyre); **RG archive** (15 obsolete or empty components, hidden and grounded: Truss R/L, Motor plate R/L,
Backplate, Bezel, Caster cups, Pegs, Pin, Crossbar, Shoulder peg, Servo seat, old M2 × 8 horn screw).

| As-built joint | Between | Axis (from the model) | Limits | Check |
|---|---|---|---|---|
| **Shoulder revolute** | Tray → Arm (RG arm) | arm left cheek bore, x-axis through (64, 77) | joint −95..**+45** = design **+95 (up) .. −45 (floor)**; positive joint angle = nose down | arm, wrist servo, jaws and sleeve move together; tray and servo case stay (CAD) |
| Wrist revolute | Arm → Jaw L (RG gripper driven) | wrist horn hub, axis (0, 0.22, −0.98) through (−9, 142.8, 84.6) | 0..+15° (opens +) | jaw L + horn rotate |
| Idle jaw revolute | Arm → Jaw R | M3 idle screw axis through (9, 142.8, 85.0) | −15..0° (opens −) | jaw R rotates; at 0 the jaws touch (0.35 mm) |
| Wheel revolute L / R | motor → wheel (+ tyre) | wheel bore r 2.75, x-axis at (y 0, z 28) | none | bbox unchanged through 90° |

Degrees of freedom: 5 (shoulder, two jaws, two wheels). Nothing floats: every root occurrence is grounded, grouped or
jointed except the broken `BatteryHolder3S` reference. No joint reports a conflict; motion is driven by `rotationValue`
with no residual. **Servo shaft representation:** the imported MG90S models have a shaft body (`axe`) but it is not an
independent kinematic part; it stays rigid with its case. The actuator's rotation is represented by the shoulder
revolute between the tray and the arm (the horn is rigid with the arm and sits on the spline, contact 0.00); the same
for the wrist servo and the jaw-L joint. The V2 gear mesh between the two jaws cannot be represented as a motion link
through the API, so the two jaw joints are independent (couple them by hand in the Joint Motion Link dialog if wanted).

## 5. Servo saddle (brief §4)

Measured first: case rim bottom z 70.9 (label to 70.8), rear face y 47.25, end face x −18.3, flange on the plate
at 0.08. The saddle (pad + rear lip + end stop, 1.17 cm³ appended to the bridge) supports the case bottom and its rear
and outer faces with 0.2–0.3 mm clearance (no interference fit): downward and lateral loads on the case now go into
the cross bar instead of only through the two M2 tab screws; upward loads still go through the tab flange (as in any
servo mount). Interference bridge/case 0.000 mm³; cable exit (y 69.4..73.4 at x −13, z 75..79) untouched; the servo
still lifts out through the plate's U-slot (+15 mm: 5.4 clear). Tab screws: the rear one has a straight Ø4 driver path
(0.85 to the lip); the front one's straight path grazes the left pivot boss by 0.8 mm → fit the servo to the bridge
**before** the bridge goes between the uprights (4 × M3 from outside), which is the natural order anyway.

## 6. Upright connectivity (brief §5) — structural comparison, no geometry added

2 mm voxel hex8 FE of the forward tray region (x ±40, y 20..90, z 10..86), fixed at the y = 20 cut face, loads at
the two pivot bosses; relative stiffness, isotropic (`stage09/s11_fe.py`, `s11_fe_results.txt`):

| Variant | splay (±x) | twist (±y) | fore-aft (+y both) |
|---|---|---|---|
| uprights as they are | 1.00 | 1.00 | 1.00 |
| + portal tie y 38..43.5, z 31..37 (2.3 cm³ at voxel size) | 1.32 | 1.36 | 1.23 |
| + servo bridge bonded at its pads (upper bound of the bolted part) | **9.31** | 2.09 | 1.41 |
| + bridge + tie | 9.76 | 2.25 | 1.45 |

The bridge's cross bar at z 54..63 is the effective lateral tie because it works near the pivot height; the low tie
adds 32 % alone and 5 % with the bridge. With E ≈ 2 GPa the splay compliance with the bridge is ≈ 0.02 mm/N (0.18
without); the twist case with a 6 N boss force pair (2 N side load at the gripper) gives ≈ 0.1 mm relative motion.
Conclusion: keep the four M3 × 8 preloaded (inserts in the pads) — that connection is the lateral structure; no tie
added, Fred's trimmed posts and 3.7 mm ties untouched. Continuity probes (post, rail, front post, ties, side chord,
both sides) all solid. *Physical*: check splay by hand with and without the bridge fitted.

## 7. Validation (brief §8)

**Joint-driven sweep** (design −45 … +95 in 5° steps, `stage09/s11_sweep2.json`; min distances, arm group vs chassis):
servo bridge ≥ **2.97** (at −45; 3.41 elsewhere, 3.14 at +95), ultrasonic housing ≥ 5.25 → 7.39 at the new limit,
HC-SR04 ≥ 11.25, caster bridge ≥ 30.6, fastener placeholders ≥ 9.94, shoulder servo case/shaft 0.00 (horn on the
spline, by design), tray 0.20 and dowel 0.20 (bearing clearances, by design), cradle / cells / PCB / line sensor / upper
bridge > 6 mm everywhere. **Floor contact: the jaw R tips reach z = 0 at design −45.5°** (0.59 mm up at −45, −0.12 at
−45.5, −6.3 at −50). The provisional −50° limit is therefore not reachable on a flat floor; the limit is set at
**−45.0°** (joint +45). The earlier Stage 07/08 copy-rotation estimate (−49.7°) is superseded by this joint-driven
measurement. Reach at the floor pose: jaw tips y 155.6.

**Interference at design +95, 0, −45** (arm group plus every chassis body whose box overlaps it): no arm-to-chassis
contact beyond the designed ones. All pairs: V2 reference screws in their holes (arm/M3 3.47; horn/M2 × 5 2.56 × 2;
wrist tab screws/case 1.84 + 3.99; jaw L and wrist horn/M2 × 4 1.86 × 2 + 2.56 × 2; wrist shaft/horn 2.83, /screw
0.43), horn/shaft 0.05, dowel press fit 3.11, servo self-overlap 94.29, caster reference self-overlap 560.77; at −45
also the M3 placeholder heads touching the rail chamfer (0.73 × 2) and the pad hole edge (0.62) — placeholder geometry,
real screws have clearance.

**Gripper**: at 0/0 the jaws touch (0.35 gap as modelled), 0.50 to the boom (Stage 08 skims) at every angle, wrist servo
0.95; open (+15/−15) outer spread 31 → 48.6 mm, tips y 177.8; at the floor pose the open jaws are 0.1–0.2 mm below the
plane (tip chamfer), closed 0.6 above. Jaw limits set 0..+15 / −15..0 — *physical*: the real V2 linkage sets the range.

**Bearing**: see §3 — coaxial, clearances as designed, screw head and flange clear of everything (screw to tray 1.46),
load path into both uprights (left dowel, right sleeve).

**Servo mount**: supported (§5), screws engaged in the plate pilots (V2 refs), removable (+z lift).

**Chassis**: continuity and bridge connection verified (§6); no new supports.

## 8. Fasteners (brief §6) — none inserted from a library (McMaster insert is UI-only); placeholders are magenta and named "NOT inserted"

| Qty | Hardware (standard) | Where | Length / engagement | Model status |
|---|---|---|---|---|
| 1 | **M2 × 20 pan head, ISO 7045** (replaces the V2 M2 × 8) | through the printed sleeve and the arm cheek and horn into the MG90S spline thread | head on the flange at x 28.75; tip x 8.75; 5.4 mm in the 6.0 mm modelled tap (*confirm on the real servo*) | placeholder |
| 1 | Dowel ISO 2338 5 m6 × 10 (steel) | left pivot, pressed in the upright | 3.9 in the upright, 2.45 in the cheek | V2 reference body (Stage 07) |
| 4 | **M3 × 8 button head** (was M3 × 10) + 4 × M3 heat-set insert Ø4 × 5 | uprights → bridge pads, from outside | 3.9 through the upright + 4.1 in the 5 mm insert pocket (M3 × 10 would bottom 1 mm early) | placeholders |
| 2 | M2 × 8 pan head | servo tabs → bridge plate, from −x (fit before the bridge goes on) | 2.65 tab + 4 plate + 1.25 protruding, clear | V2 references (in their V2 position) |
| 2 | **M2 × 10 pan head** (was M2 × 12) thread-forming | housing ears → upright pilots Ø1.7 × 6, from the front | 4.75 ear + 5.25 in the 6 mm pilot (M2 × 12 would bottom 1.25 mm early) | placeholders |
| 2 | M2 × 4 pan + washer | housing PCB keepers | Stage 06 | not placed |
| 4 + 2 | M3 (caster bridge, from below), M3 × 8 (rear saddle pilots) | Stage 03 / 08 | unchanged | not placed |
| 2 + 2 + 3 + 1 | M2 × 5 boom-to-horn, M2 × 8 wrist tabs, M2 × 4 gripper horn, M3 × 8 idle pivot | arm module | V2 | V2 references |

Mounting geometry is complete for all of these (holes, pilots, counterbores, insert pockets exist); the hardware itself
is not inserted — do not read the placeholders as mechanically complete joints.

## 9. Visibility and housekeeping (brief §7)

Upper bridge and controller PCB subtree **shown** (both untouched); Fred's `Plane6` and all sketches hidden only
while the views were taken, then restored. Nothing deleted: obsolete parts stay hidden in `RG archive`. The old M2 × 8
horn-centre reference was hidden (replaced by the M2 × 20 placeholder). `BatteryHolder3S`: broken cloud reference,
documented here, not repaired, not replaced (the visible cells are the separate `Battery cells` component).

## 10. Remaining issues requiring physical validation

1. Sleeve journal fit in the printed Ø5.3 bore (target 0.05–0.1 mm running clearance; ream if tight) and the spigot's
   fit in the cheek's Ø4.2 boss bore.
2. Real MG90S spline tap depth vs the M2 × 20 (5.4 mm engagement assumed); torque of the centre screw on a printed
   flange (do not crush the collar).
3. Servo saddle clearances (0.2–0.3) against the actual servo case and label thickness.
4. Floor contact angle on the real wheels/casters (model: −45.5° with the tyres and casters at z 0); set the firmware
   limit from the prototype.
5. Gripper range and the V2 jaw coupling (modelled as independent joints with ±15°).
6. Upright splay with/without the bridge (model: bridge gives ≈ 9× in splay when its screws are preloaded).
7. Still provisional from earlier stages: casters, cell length and contacts, HC-SR04 header style, print tolerances.

## 11. Files

Views `renders/stage09_{iso,rear_iso,front,top,pivot_L,pivot_L_axis,bearing_R,bearing_R_axis,bearing_R_front,front_axis,saddle,saddle_below,saddle_rear,upright_conn_R,upright_conn_inside,bridge_pads,gripper_open}.png`,
poses `stage09_pose_{floor,down25,up45,up95}_{side,iso}.png`. Scripts `stage09/`: `s11_check.py` (checkpoint +
measurements), `s11_bearing.py`, `s11_saddle*.py`, `s11_vox.py` + `s11_fe.py` (stiffness comparison), `s11_joints*.py`,
`s11_validate*.py`, `s11_fix.py`, `s11_views.py`, `s11_regroup.py`, `s11_export.py`; results `s11_*_results.txt`,
`s11_sweep2.json`. STL: `export/ready/RoboCore_V2_Tray.stl`, `Servo_bridge.stl` (updated), `Shoulder_sleeve_R_printed.stl` (new).
