# RoboCore ultrasonic sensor housing — standalone, parametric, snap-fit (2026-10-26)

Brief (Fred): an independent, fully parametric Fusion design of the HC-SR04 housing that snap-fits to the RoboCore chassis
without changing the chassis, with named interface parameters, views, a fit check and an STL. Reference: Fred's sketch
`reference/sketch_IMG_2770.jpg`.

**Result**: Fusion document **"RoboCore Sensor Housing"** (UniPod Project root, parametric, one component `Sensor housing`,
57 user parameters, 117 named timeline items), fit-checked against a temporary copy of the V3 tray with **0 clashes**,
STL at `RoboCore_Sensor_Housing.stl`. The V3 document was only read, never changed.

![fit](renders/housing_fit_iso.png)
![rear](renders/housing_fit_rear.png)

## 1. What the chassis offers (measured on the V3 tray, 2026-10-26)

There is no front wall. Between the two nose prongs the tray floor ends at robot y 60 as a plain **4 mm plate edge**
(z 10.5..14.5, 72 mm clear between the prong curbs at x ±36). Behind that edge are the two **6 × 5 mm floor openings** at
x ±22..28, y 54.5..59.5 (from the V3 generator, kept by Fred), then the line-sensor pocket. In front of the edge the truss
front legs stand at x ±29.5..33.5 with their front faces at y 68.3..69.8 (z ≥ 23.6; the legs' front-bottom corner is
chamfered from (y 60, z 14.5) to (68.3, 23.6)). The prongs reach y 86 with 10 mm curbs. The shoulder servo, crossbar and
arm are all above z 56 or behind y 54. Pictures: `renders/nose_iso.png`, `renders/nose_inside.png`.

So the housing hangs on the floor edge and nestles between the truss legs, its face 7 mm behind the prong tips.

## 2. Sketch reading (`concept_housing.png`)

Front: a wide mask, two circular transducer openings with raised rings, raised upper corners (the ears, each with a small
window), angular shoulders (sides flare from the ears to the widest point, then taper to a narrower bottom). Side views:
hooks at the back, "snap fit on the front" at the bottom feet, "snap fit down" with a 45° tilt against the chassis.
Kept: the silhouette, the eyes with bezels, the ears with windows, the tilt-in installation. Changed: the long top hook of
the sketch assumed a tall wall; with a plate edge the hooks are short and low, and the lock is a pair of fingers over the
floor top.

## 3. Mechanism (no screws, no chassis change)

| element | what it does | sizes |
|---|---|---|
| **Fixed hooks** (2) | necks drop through the bottom wall, legs run back under the floor, lips rise 1.5 mm into the two floor openings. Carry the weight on the floor underside, resist pull-forward on the openings' rear walls. | 5 wide, 2 thick, at x ±25 |
| **Latch fingers** (2, flexible) | beams on the ledge run back over the floor top with a ramped nub; lifting over the edge as the housing rotates in, then bearing on the floor top. This blocks the nose-up rotation that would unhook the lips. | 6 wide, 1.6 thick, 13 mm free, at x ±12 (solid floor beside the openings); ~1.7 % strain at 1.2 mm lift |
| **Wings** (2) | low pads to the prong curbs: sideways location | 7.2 wide, z 0..3.8 (under the legs' chamfer) |
| **Side ribs + lugs** (2 + 2) | ribs 0.3 mm from the legs' inner faces, lugs 0.5 mm in front of the legs' front faces: pitch and yaw stiffness with a 15..30 mm lever | ribs z 14..26; lugs 6 wide |
| **PCB retention** (independent of the snap) | the PCB stands on a ledge, is bracketed by side upstands in its own plane, stopped forward by two edge strips on the face, and held back by two clips (tabs in the side walls with a 1 mm lip over the bare bottom 4.5 mm of the PCB's side edges, 45° lead-in). The cans sit flush in Ø16.6 eyes; the header body sits behind the PCB and its pins rise through a slot in the top edge, so the cable plugs on from above, between the truss legs. | clip tabs 15 mm free, ~1.3 % strain |

**Install**: hold the housing nose-up, push the two lips up into the floor openings from below, rotate the nose down: the
finger nubs ride over the floor edge and drop onto the floor top, the lugs come to rest in front of the truss legs, the
wings between the prong curbs. **Remove**: lift the two finger tips (reachable from above, between the legs, behind the
housing), rotate nose-up, lift the lips out. Print face down (open rear, hooks, fingers, wings and lugs all point up; no
supports). Solid volume 16.2 cm3 = 20.5 g PETG solid, about 14 g printed.

## 4. Parameters (`fusion/housing_params.py`, all Fusion user parameters)

- **sensor**: PCB 45 × 20 × 1.6, cans Ø16 × 12 at 26 mm pitch, header width, pin rise 6.6 above the PCB top, back-side depth
  4.6 (measured on the model: the back of the HC-SR04 carries the header body and ICs out to |x| 21).
- **housing**: width 57, bottom 46, shoulder z 8, side z 26, top edge 34, ears 10 wide to z 40 with 5 × 4 windows, wall 2.4,
  depth 19, eyes Ø16.6 at z 20 with 1 mm bezels, PCB bottom at z 10, clip lip 1.0, clip height 4.5 at 2.75 above the PCB bottom.
- **interface (measured)**: chassis_wall_thickness 4.0 · chassis_mount_width 50 · chassis_mount_height 4.0 · chassis_slot_width
  6.0 · chassis_slot_height 5.0 · chassis_slot_setback 5.5 · chassis_bay_width 72 · chassis_bay_depth 26 · chassis_leg_x 29.5 ·
  chassis_leg_t 4.0 · chassis_leg_front_y 9.8 · chassis_leg_z0 13.1 · chassis_leg_chamfer 9.1 · chassis_curb_z 14.0 ·
  chassis_interface_clearance 0.3 · housing_mount_offset 0 · snap_hook_engagement 1.5 · snap_hook_thickness 2.0 · latch_t 1.6 ·
  latch_w 6 · latch_x 12 · latch_len 13 · foot_w 5 · wing_h 3.8 · rib_z1 26.

Housing frame: x across, y forward with the rear plane at y 0 (sits 0.3 mm in front of the floor edge, robot y 60.3),
z up with 0 at the floor underside (robot z 10.5). Nothing on the chassis side was invented; the two placeholders left are
the fits (0.3 mm clearances, 1.5 mm engagement), to be confirmed on a print.

## 5. Fit check and compatibility

Done inside the housing document with temporary copies of the V3 tray body and the HC-SR04 (removed afterwards; the V3
document untouched): **0 interference pairs**. Minimum distances: housing to tray 0.00 mm at the hook lips (they bear on
the openings' rear walls by design), housing to sensor 0.10 mm (PCB in its pocket). Clearances by construction: sides to
the truss legs 1.0, ribs 0.3, wings 0.3, rear plane 0.3, finger nubs 0.3 above the floor top, lugs 0.5 ahead of the legs,
face 7 mm behind the prong tips. The arm's jaws in the floor pose pass in front of y 120, well clear. The connector plugs
on from above through the header slot; the cable runs back over the floor between the truss legs. Log: `renders/housing_fit.log`.

For V3 to adopt it: hide the floating `Bezel`/`Backplate` (already hidden) and move the HC-SR04 occurrence 2.8 mm forward
(PCB back face from y 62.6 to 65.7) so it sits where the housing holds it. That is a component position, not a chassis change.

## 6. Deliverables

1. independent parametric design: **"RoboCore Sensor Housing"** (own document, own component, own parameters, own history)
2. editable timeline: 117 items, every feature and sketch named (the 36 construction planes keep Fusion's default names)
3. named dimensions: 57 user parameters; the body depth, the eye diameters and the bezel height are live expressions in the
   model, the rest is placed from the parameters by the generator (`fusion/build_housing.py`, rerun to regenerate after a
   parameter change: `import build_housing; build_housing.main()` from a Fusion script with the document open)
4. views: `renders/housing_front.png`, `housing_rear.png`, `housing_side.png`, `housing_iso.png`, `housing_rear_iso.png`;
   fit: `housing_fit_iso.png`, `housing_fit_front.png`, `housing_fit_rear.png`, `housing_fit_under.png`
5. snap-fit description: section 3
6. compatibility assessment: section 5
7. STL: `RoboCore_Sensor_Housing.stl` (high refinement, housing frame; print face down)

Known gaps: the front vertical-edge chamfer feature did not take (the edge filter found no edges); only three dimensions
are live Fusion expressions, the others need the generator rerun; the snap fits (0.3 mm clearances, 1.5 mm engagement,
finger and clip strains) want one printed coupon before trusting them.
