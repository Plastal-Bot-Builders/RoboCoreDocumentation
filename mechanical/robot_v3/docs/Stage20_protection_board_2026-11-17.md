# Stage 20: protection board on the battery cradle (2026-11-17)

Fred sent a photo of the 1S Li-ion protection board that will go on the robot (DW01 controller, 4 × 8205A MOSFETs, B−/B+
nickel tabs, P−/P+ pads) and asked to fit it, "especially the battery cradle". He did not have the board with him, so the
board model is a **placeholder** (40 × 8 × 1.0 mm PCB, read from the photo against the standard chip sizes). On the
question of which robot gets it, Fred answered "both" (the ball-caster robot and the Stage 18 V-wheel robot).

## What was built (Fusion "RoboCore V3 Robot")

| Version | What |
|---|---|
| **Stage 20a** | Holder joined to the outer face of the cradle's rear end plate (2 append-only sketches + joins, timeline 3713–3716) |
| **Stage 20b** | Placeholder board placed in the holder, in every robot that uses the cradle (timeline 3717–3720) |

**Shared part.** Both robots use the same component, "Stage 11 Battery cradle (tray copy, PETG)". So the holder appears in
the ball-caster robot, the Stage 18 iteration **and** the frozen Stage 17 comparison model. Fred's original "Battery
cradle" at the origin is untouched.

**Holder (+889 mm³ of PETG; the cradle is still one body, 27.44 cm³):**
- Bottom channel on a 45° gusset. The board stands on z 21.0 and the gusset starts 1 mm above the floor top.
- Two side guides at x ±(18.8…22.0), up to z 29.0.
- PCB slot y −64.5…−65.8 (1.3 mm for a 1.0 mm board plus tab). Behind it is a 1.5 mm standoff (rests y −62.7…−64.5); in
  front, 1.5 mm lips overlap the board edge by 1.2 mm.
- The slot is open at the top and at both outer ends, so the board slides **down** into it and its nickel tabs stick out
  sideways through the guides.
- Everything grows up from the gusset, so the cradle still prints base-down with no extra supports.

**Board orientation.** Component side faces the cradle, with 0.4 mm between the chips and the plate. The B−/B+ tabs and the
P−/P+ pads face out, where they can be soldered.

**Board position (robot mm).** x −20…20, y −65.8…−63.4, z 21…29. Checked equal in all three robots.

## Checks

Offline (CadQuery, from Fusion exports, after Fred's 108 newer hand edits on the Stage 18 frame and deck):

| Check | Result |
|---|---|
| Board vs holder / cradle | 0 overlap; chips 0.40 mm from the plate |
| Ball-caster tray copy | 0 overlap, 0.7 mm (floor top under the gusset) |
| Ball-caster rear caster saddle | 0 overlap, 6.2 mm |
| Stage 18 frame | 0 overlap, 0.7 mm |
| Stage 18 rear deck | 0 overlap, 9.0 mm |
| Install path (cradle drops in from above; deck bolts on afterwards) | sweep x ±22.2, y −67.5…−62.6, z 15.2…90: clear in both robots |

In Fusion:
- The holder added +888.9 mm³, the same as the offline model.
- All Stage 20 timeline items are healthy, and no position change is pending.

## Assembly and wiring

1. On the bench (cradle out of the robot), slide the board down into the guides: component side toward the cradle, tabs
   pointing sideways. Hold it with a dab of hot glue or a strip of Kapton at the top edge. Once its leads are soldered,
   they also stop it sliding sideways.
2. Wire the three cells **in parallel (1S3P)**. All the − ends are at the rear contacts, all the + ends at the front.
   - Rear contacts bused together → **B−** tab.
   - Front contacts bused together → **B+** (a short wire along the cradle side).
   - **P−/P+** → the controller's battery input, through the switch / XT30.
   
   In series (11.1 V) this board would not work and the controller would be damaged.
3. Drop the cradle into the bay from above and fit its four M3 × 10 screws from below, as before. In the Stage 18 robot,
   bolt the rear deck on afterwards.

This board only protects the cells. It is **not a charger**: charging needs a charger module (e.g. a USB-C TP4056 type) or
an external 1S charger.

## When Fred measures the real board

1. Change `L, W, T` and the tab/pad positions in `hardware/tools/gen_protection_board.py`, then re-run it. It writes the
   STEP and `…_boxes.json`.
2. If the size differs, change the holder numbers in `stage20_protection_board/p20_features.json` and re-run `p20_check.py`.
3. In Fusion, add append-only cuts/joins on the cradle. Rebuild the board bodies with `p20_build.step_board_bodies` after
   deleting the old base feature.

Unknowns: the real board's length, width and thickness; which side the tabs and pads are on; where the cell contacts' bus
wires come out (the custom contacts are not designed yet).

## Fusion lessons from this stage

- **`importManager.importToTarget` imports into the ACTIVE document, whatever the target.** While another session had
  "Obward Arm - modular NEMA14" in front, the board landed there as Group2. I removed it at once (only my 9 items; that
  session's own new items 126–127 were kept) and did not save that file. The board bodies are now built from the box
  list with `TemporaryBRepManager` + a base feature, which works in a background document. All Stage 20 steps find
  "RoboCore V3 Robot" by name, not through `activeProduct`.
- **The Stage 11 cradle's native transform is the identity.** It sits at its robot positions only through per-context
  positions. A new occurrence has none, so its native transform must already be the context pose:
  native = inv(parent world) × wanted world.
- **`addExistingComponent` inside the shifted Stage 18 iteration stored M · P instead of P · M.** The board came out
  0 / −4.5 / +4.5 mm off. Fix: pass M′ = P · M · P⁻¹.
- **`design.snapshots.add()` fails in this design now** ("Position55 / Compute Failed // VCS_JOINT_FAILURE"). Avoid any
  move that needs a capture; create occurrences at their final transform instead.
- **Three broken external references** make `rootComponent.allOccurrences` and `occurrence.component` throw. Walk the
  occurrences with try/except instead.

## Files

| What | Where |
|---|---|
| Scripts | `stage20_protection_board/`: `p20_inspect.py`, `p20_export.py`, `p20_geom.py`, `p20_region.py`, `p20_check.py`, `p20_build.py` (Fusion steps), `p20_render.py` |
| Feature data | `stage20_protection_board/p20_features.json` |
| Logs | `stage20_protection_board/logs/` |
| Board model | `hardware/step/Protection_board_1S_DW01_4x8205A_PLACEHOLDER.step` + `_boxes.json`, generator `hardware/tools/gen_protection_board.py` |
| Cradle STL | `export/provisional/RoboCore_V3_Battery_cradle_Stage20_with_protection_board_holder.stl` |
| Views | `renders/stage20_holder_iso.png`, `renders/stage20_holder_section.png` |
