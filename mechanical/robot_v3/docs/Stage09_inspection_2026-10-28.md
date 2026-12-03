# RoboCore V2 — Stage 09: Upright / shoulder inspection (2026-10-28)

Read-only. Fusion document **RoboCore V3 Robot**, timeline **1657** (Stage 08 final was 1544; the 113 items after it
are Fred's hand edits). Fred's unsaved edits were saved first as **"Stage 09 checkpoint: Fred's edits after Stage 08
(timeline 1657), before the shoulder inspection"** (API version 68). No geometry was changed; the timeline marker was
rolled back to 1544 for the before/after maps and restored.

Brief: *"fix the upright structure that is holding the robotic arm … some parts are not connected and I wonder how the
arm is supposed to function … inspect from different angles … establish the course of action … the arm keeps its
overall structure and look but is built around the supporting structure … maintain my changes unless they conflict."*

## 1. Fred's changes since Stage 08 (all preserved; features 1544–1656)

| Where | What (from the feature faces) |
|---|---|
| Floor | `Extrude193` fills the floor to one plate x ±71.4, y −83.5..85.5; `Extrude195/196` cut a new opening under the battery (x ±29.3 / ±11.2, y −51.6..16.6 / −58.8..23.8) |
| Battery cradle | 63 features (`Extrude58–120`): rebuilt 15.6 → **27.4 cm³**, x ±29, y −63..28.7, z 11..33; cells moved +10 mm to y −50.5..15.3 |
| Side frames | `Extrude205/207/208` + `Mirror11`: walls rebuilt as 3.6 mm plates x ±(34.2..37.8), y −50..32.6, z 14.5..52, with the truss windows (maps in `stage09/s10_diff_results.txt`) |
| Uprights | `Extrude192/199`, `Mirror8`, `Extrude206`, `Mirror10`: the rear posts trimmed from y 37.9 to **39.2**, and the two short ties to the side frames trimmed from 6 to **3.7 mm** (y 39.2..42.9); everything else of the Stage 04 uprights is identical before/after |
| Other | front caster bridge +1 mm join (`Extrude15`); servo bridge small trim (`Extrude14`, 5.49 → 5.44 cm³); ultrasonic housing bottom cut (`Extrude19`, z 21.5..25.5); upper bridge **hidden**; `RoboCore_V2` PCB subtree **hidden**; `Plane6` shown |
| Tray volume | 82.62 → 80.93 cm³ |

The `BatteryHolder3S` external reference is **broken** ("referenced component is unavailable") — a cloud/link problem,
not geometry; the blue cells are a separate visible component and are fine.

## 2. What the views and probes show (ranked)

Views `renders/stage09_{iso,rear_iso,side_R,side_L,front,top,shoulder_R,shoulder_L,shoulder_front,shoulder_R_front,shoulder_L_front,uprights_rear}.png`.

1. **The assembly has no joints at all** — 0 joints, 0 as-built joints, 0 rigid groups across 122 components; every part is
   held only by its transform and the `Position6` snapshot. In Fusion nothing is connected to anything: the arm cannot be
   rotated about its shoulder, the servo is not attached to its bridge, the bridge not to the tray. This is the literal
   "how is it supposed to function" problem and it is model-side only.
2. **Right shoulder is carried by the servo alone.** Arm right cheek x 15.7..19.7, right upright inner face x 23.55 →
   **3.85 mm of air**; the upright's Ø5.0 bore is empty (it is only the driver hole for the horn's M2 centre screw,
   whose Ø3.8 head sits at x 19.6..20.3). The arm's right side hangs on the horn (2.6 mm spline engagement) and the servo's
   output bearing takes the arm's weight and side loads. Works, but it reads as disconnected and it is the weakest link.
3. **Shoulder servo cantilevered.** Held by its two M2 tab screws on the 4 mm bridge plate (x 2.75..6.75); body
   hangs 21 mm to −x, ends 5.25 mm short of the left upright, 7.8 mm above the cross bar; nothing under or beside it.
4. **Servo bridge looks loose.** Its pads stand 0.05 mm inside the uprights and the four M3 × 10 screws are not in the
   model, so the bridge appears to float between the uprights (same for the two housing ear screws).
5. **Uprights are plates tied only by the floor.** Each upright is a 3.9 mm plate on the 4 mm floor; its link to the side
   frame is two stubs 3.7 (y) × 4.5 (z) mm at z 21.75..26.25 and 39.5..44.25 spanning the 6.8 mm gap (x 27.45..34.25).
   Between the two uprights the only ties are the floor and the bolted cross bar at z 54..63. They can splay.
6. Left shoulder is sound: Ø5 dowel pressed in the upright (3.1 mm³ fit), running in the 1.9 mm cheek (x −20.9..−19.0),
   2.65 mm to the upright.
7. Housekeeping that adds to the "disconnected" look: empty components `Truss R/L`, `Motor plate R/L`; eleven obsolete
   hidden parts (`Backplate`, `Bezel`, `Caster cup` ×2, `Peg (1)` ×2, `Pin (1)`, `Crossbar (1)`, `Shoulder peg`,
   `Servo seat`); `Upper bridge` hidden (the PCB rear tabs rest on it); the controller PCB hidden; `Plane6` visible.
8. Interference (pairwise, visible parts, self-overlaps of the imported servo/motor/caster models subtracted): nothing new
   from Fred's edits — only the known dowel press fit, thread-forming pilots, V2 screw artefacts and the wheel/tyre
   overlap. Cradle ↔ cells, cradle ↔ floor, side walls ↔ motors are clear.

## 3. Proposed course of action (Stage 09 build — for approval before any geometry changes)

A. **Joints** (makes the model work): ground `Tray`; rigid joints bridge→tray, servo→bridge, horn→servo, pin→tray,
   housing→tray, caster bridge/saddle→tray, cradle→tray, wrist servo→arm, wrist horn→wrist servo, jaw R→wrist horn;
   **revolute** arm→tray about the pivot axis (y 64, z 77, x-axis) with limits −50..+95°; revolute jaw L about the idle
   M3 pivot (±15°). The arm can then be dragged and the limits checked in Fusion.
B. **Second shoulder bearing on the right** (recommended "B5"): replace the horn's M2 × 8 centre screw by **M2 × 16 +
   a Ø5 × 8.2 spacer sleeve** (Ø2.2 bore, Ø8 × 1 flange outside) running in the right upright bore opened to Ø5.2. Load
   path cheek → sleeve → upright; the screw only clamps. Arm, servo and bridge stay where they are; the right side gets
   the same Ø5 pin look as the left. (Alternative "B3": mount the servo through the right upright and delete the bridge —
   simpler BOM, but the arm shifts 4.3 mm off-centre and the servo hangs outside the upright; not recommended.)
C. **Servo saddle**: append a saddle to the servo bridge rising from the cross bar under the servo body (y 50..60, to
   z 70.6, 0.2 mm clearance) — append-only JOIN so Fred's `Extrude14` trim survives.
D. **Portal tie between the uprights**: a bar x ±23.55, y 39.2..43.4, z 30..38 joining the two rear posts (floor + posts +
   tie = closed frame, no splay). Clear of the HC-SR04 cable envelope (z 40..45), the line-sensor connector (z ≤ 16.4,
   y ≤ 37.4), the cradle (y ≤ 28.7) and the PCB (y ≤ 31). ≈ 1.6 cm³. The two trimmed stubs stay as Fred cut them.
E. **Fasteners shown**: 4 × M3 × 10 (bridge), 2 × M2 × 12 (housing ears), M2 × 16 + sleeve (shoulder) — either Fred inserts
   them from McMaster-Carr (UI only) or I place labelled `REF` placeholders; the rule "no hardware modelled from scratch"
   is kept either way.
F. **Cleanup** (only with Fred's OK): delete the four empty components and the eleven obsolete hidden parts, hide `Plane6`,
   re-show the upper bridge and the PCB unless hidden on purpose, re-link `BatteryHolder3S`.
G. **Validation + exports**: sweep −55..95°, interference, probes, views; re-export tray and bridge STLs.

Decisions needed: B5 vs B3; tie D yes/no; E (McMaster by Fred or REF placeholders); cleanup list F; whether the upper
bridge and the PCB are hidden on purpose.

## 4. Files

Scripts `stage09/`: `s10_inspect.py`, `s10_inspect2.py` (checkpoint save + views), `s10_diff.py` (before/after maps),
`s10_data.py` (joints, ties, screw, interference); results `s10_*_results.txt`.
