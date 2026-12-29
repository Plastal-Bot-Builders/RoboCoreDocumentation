# Stage 19: pack cut (scripts, logs, checks)

The report is `../docs/Stage19_pack_cut_2026-11-03.md`. Fusion doc **RoboCore V3 Robot**:

* versions "Stage 19a" to "Stage 19e" are saved, as Data Panel versions 152 to 156;
* all five are uploaded: 19a to 19d by 05:03 on 4 Nov, 19e at 13:46 (`checks/fusion_DocumentSaved_lines.txt`);
* 19e was run on 4 Nov at 11:18. Fusion's script endpoint had stopped answering at about 10:05, and Fusion had to be
  restarted first.

## Coordinates

Robot frame in mm (xr, y, z). Front is +y (the gripper end), left is −x, z is up. The robots sit side by side in the
design:

| Robot | Robot coordinates from world |
|---|---|
| Ball-caster lift robot | xr = world x + 225.6 |
| Stage 15/17 V-wheel | xr = world x + 451.2 |
| Stage 18 iteration | xr = world x + 676.8, z = world z + 4.5 |

Fusion's internal unit is cm.

## Files

| File | What it is |
|---|---|
| `pc_design.py` → `pc_features.json` | The 75 frame and part features, in robot coordinates, by group: `join`/`cut` = 19a/19c (51); `join_d`, `cut_d`, `cut_e`, `cut_f` = 19d (20); `cut_g` = 19e (4). |
| `pc_fusion_lib.py` | Fusion builder, exec'd by the runners. Lands features in any target through the occurrence's world transform, and holds the hardware steps. Read its docstrings: `step_hw_lift_place_and_remove` records what went wrong in 19b. |
| `runners/run_19*.py` | The Fusion scripts exactly as run, in order: 19a, 19a2, 19a_save, 19b_add, 19b_place, 19b_inspect, 19b_fix…fix3, 19b_health, 19b_rgfix…rgfix5, 19b_replace, 19b_diag, 19b_undrag, 19b_ctxplace, 19b_health2, 19b_recompute, 19b_regroup, 19b_save2, 19c_save, 19d, 19e (P2 relief), 19e_dedup2 (removed the accidental repeat), 19f (servo-boss relief), 19d_save; then run_19g (version 19e), run_19g_health (read-only timeline warning list) and run_19g_save. `run_19c.py` is in the folder root. |
| `verify/` | The independent review of 4 Nov: verifiers F1–F7, the coverage critic (`critic/c1_static.py` is the static part-vs-part check), the recount (`counts/`), and `postfix/` (relief tests and the servo's way in: `drop_path2.py` before 19e, `drop_path3.py` after it). `v19e/` is the review after 19e: `wayin`/`wayin2` (the servo's drop, slide and left margin), `bridge` (the 4 upper-bridge screws), `regress` (only the cut regions changed), `critic`/`critic2` (what 19e could break). The first four agents lost their connection; their scripts ran to the end and `wayin2`/`critic2` re-ran the open parts. BREP caches are left out. |
| `pc_export_after.py` | Fusion, read-only: exports the parts of both robots and dumps every fastener occurrence (`pc_hw_dump.json`) |
| `pc_hw_build.py` | Builds `pc_hw.json` / `pc_hw_s18.json` (check input) and `pc_counts.json` (metal parts per robot). Set `PC_ROBOT=bc` or `s18`. |
| `pc_check.py` | Offline check, run as `PC_ROBOT=bc|s18 uv run --offline --no-project --python 3.12 --with cadquery python -u -I pc_check.py 1 3`. Section 1 checks fasteners (head / shank / pilot core) and bearings; section 3 sweeps the lift −50..+40° and the jaws −20..+15° against the 0.3 mm clearance. Hardware booleans run in two orientations (see Gotchas). |
| `checks/` | After 19e: `check_{bc,s18}_{1,3}.txt`, `static_c1.txt`, `drop_path3_{bc,s18}.txt` (the servo's way in), `timeline_health_after_19e.txt`, the hardware build outputs and `pc_export_after_log.txt`. Also the Fusion run logs and `fusion_DocumentSaved_lines.txt` (save times, Data Panel versions, uploads). The 19d outputs are in `checks/19d/`. |
| `step_after/`, `step_after_s18/` | Native STEP of the parts Stage 19 changed, after 19e. To regenerate every part (links, jaws, servos and so on), run `pc_export_after.py` in Fusion again. |
| `pc_transforms.json` + the `pc_survey*` files | the survey before the change (3 Nov 16:49) |

## Gotchas found here

* **Per-robot positions.** The shared lift (and Stage 11) is instanced in three robots, and each robot keeps its own
  context positions. Moving a nested occurrence through one robot's proxy places it only in that robot. Give the part
  its position in every robot, relative to its part there (item_ctx = ref_ctx · ref_bc⁻¹ · item_bc), capture once, and
  only then add rigid groups. Otherwise the groups drag the other robots' parts.
* **Editing rigid groups.** `RigidGroup.setOccurrences` only works with the timeline rolled to before the group
  (`rollTo(True)`). `rg.occurrences` returns the expanded member list, so pass the top-level members with
  `includeChildren=True`.
* **Root chassis group.** The root group "RG Stage 10 chassis" pins the lift servo and its old tab and P2 screws to the
  tray. An old occurrence in it snaps back if you move it.
* **Positions.** Moving an occurrence through its proxy and capturing works for new occurrences. Read positions back
  after the capture, not before.
* **Script harness.** Every Fusion script must define its own `run()`. One export runner without it re-ran the previous
  script's `run()`. That repeated the P2 relief cut, a no-op whose six duplicate timeline items were deleted again.
* **Script endpoint wedged.** On 4 Nov at about 10:05 Fusion's script endpoint (127.0.0.1:27182) accepted connections and
  dropped them (curl exit 52, empty reply) while Fusion sat idle. Only a Fusion restart fixed it, and the design
  reopened at version 155 (19d) with nothing lost. After the restart, this session's user-scope "fusion" server stayed
  failed; the desktop "Autodesk Fusion" connector worked from its second call.
* **Long script calls.** A call that runs past the script timeout ("Request timed out") keeps running in Fusion. Have every
  runner write its own log file, and wait for the file rather than re-running the script.
* **Writing files from Fusion scripts.** Timeline item names hold non-ASCII ("–", "Ø"), so open log files with
  `encoding='utf-8'`. Otherwise the write fails after the file is created, leaving it empty (the first
  `run_19g_health` try).
* **Uploads.** The upload that keeps failing in Job Status ("Cannot reserve", empty hub id) is an unrelated 1.1 MB file
  queued since 2 August. This design's saves upload normally; check "Upload successful" in the application log.
* **OpenCascade seam.** A boolean Common of a round screw against a part can come back empty, depending on where the
  screw's seam lies. A coplanar face (a cut starting exactly on an existing face) can do the same.
  * `pc_check.inter2` runs each hardware boolean in two orientations.
  * For "is there material here" questions, use a point classifier or BRepExtrema distances
    (`verify/postfix/drop_path2.py`).

## Fusion repair history of Stage 19

**1. The drag.** The new hardware was first placed only through the ball-caster robot, so the Stage 17 and Stage 18
robots showed it at its component origin. Lift-level rigid groups (hardware + part) then dragged the Stage 17 and Stage 18
lifts about 219 mm sideways. Fixed in 19b:

1. Removed the four Stage 19 groups and Position51, the capture made while the drag was active.
2. Set the position of all 15 new parts in each robot, relative to their part there, and captured it as Position52.
3. Re-added the groups, and checked that nothing moved: zero relative error, part boxes within 0.06 mm.
4. Compared the ball-caster parts with the 16:49 pre-change exports: all match (0.00000).

**2. Rigid groups repaired.** Seven older groups had lost members with the deleted parts ("Rigid group operands are
missing"): Stage 10 chassis, arms, head and jaw R; Stage 12 chassis; Stage 17; Stage 18.

* They were redefined with `setOccurrences`, first with explicit lists and include-children off (rgfix3), then back to
  their top-level members with include-children on (rgfix4).
* The member counts are unchanged: 17, 2, 20, 3, 246, 274 and 240.
* The groups whose names listed removed parts were renamed.

**3. Position captures deleted:** Position20, 45 and 50 (empty) and Position51.

**4. The yellow warning.** "Can't resolve some component positions because there are conflicts with assembly
relationships" appeared right after the group redefinitions (first in `checks/run_19b_rgfix4_log.txt`; not in
`run_19b_health_log.txt` before them). It is on the jaw-gear motion link (2331) and on Position21–23, 29–44, 46–49, 52 and
53. A roll-back before 2331 and recompute did not clear it. The kinematics are consistent in all three robots.

**5. The 9 mm puzzle.** The lift occurrence's own transform reports +9 mm in x, but children are not placed with it in
the ball-caster context. Re-creating hardware at "component" positions computed from that transform therefore came out
9 mm off (`runners/run_19b_replace.py`, undone).
