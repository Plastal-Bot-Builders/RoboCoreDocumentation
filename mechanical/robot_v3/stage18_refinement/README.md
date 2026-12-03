# Stage 18 refinement: scripts and check outputs

This folder holds the scripts behind `docs/Stage18_refinement_2026-11-02.md`. They work on the Fusion doc "RoboCore V3
Robot", component "RoboCore V3 – Stage 18 iteration (V-wheel version)".

## Coordinates

Everything is in robot frame millimetres (xr, y, z), which are the Stage 17 world positions.
* The iteration occurrence sits at world (−451.2, 0, −4.5) mm.
* Its frame, bridge and deck components use the V-wheel component space:
  * component x = xr − 225.6;
  * component z = frame z;
  * world x = xr − 676.8.

## Workflow

1. `s18_design.py` writes `s18_features.json` and a review plot. It is pure Python plus shapely.
   * Each feature is a planar profile (plane YZ, XZ or XY) extruded between two offsets.
   * Features are grouped: cut1…cut9, join, join2, join3, wedgeA/B, bridge_*, deck_*.
2. In Fusion, small MCP runner scripts exec `s18_fusion_lib.py` as UTF-8 and call one step at a time.
   * `step_tools(group, comp)` builds one sketch and new-body extrude per feature (mirror twins share a sketch).
   * `step_combine(comp, 'join'|'cut', filter, name)` merges the tools of a group with a single combine. The frame has
     about 7,700 faces, so booleans are batched.
   * Also `step_bridge`, `step_deck`, `step_fasteners_add` + `step_fasteners_place_and_remove` (two separate calls),
     `step_move_fasteners`, and `step_save`.
   * Every feature is appended at the end of the timeline. Fred's own features are never edited.
3. `s18_check_f.py` is the offline check on the STEP exports in `step/`.
   * Run it with `S18_TAG=18g uv run --offline --no-project --python 3.12 --with cadquery python -u -I s18_check_f.py
     [sections]`, where sections are 1a 1b 1c 2 3 4 5.
   * Each screw is split into head, shank and pilot core. A head may touch nothing. A shank may overlap only the part it
     threads into, by about the thread ring, and the core must sit inside the pilot.
   * `s18_check.py` is the older 18d version. It counted any screw overlap as expected, which hid the deck screw head
     clash.
4. `diag_f.py`, `diag_f2.py`, `diag_f3.py` and `sect_motor_path.py` locate what the check flagged.
5. `check_g2_heads.py` re-checks the deck screw heads after cut9.
6. `s18_renders.py` takes the comparison shots in Fusion; `s18_pair.py` pairs them into `renders/stage18_compare_*.png`.

## Outputs

* **Check outputs:**
  * `check_18d_out.txt`
  * `check_18f_out_part1.txt` and `check_18f_out_part2.txt`
  * `check_18g_out.txt`, run on the 18g export before the tiny cut9
  * `check_18g_heads_after_cut9.txt`
  * `diag_f*_out.txt`
* **STEP (component space, so add 225.6 to x):**
  * `step/frame18g_native.step`: final, after cut9
  * `step/bridge18g_native.step` and `step/deck18g_native.step`
  * `step/frame17_fred_native.step`: the Stage 17 frame with Fred's hand-faceted wheel boxes. It exists only in Fusion
    otherwise.
* **Earlier helpers:**
  * `s18_precheck*.py`, `sect.py`, `secgeo.py`, `plot_*.py`, `symcheck.py`, `probe2.py`
  * `make_m5x25.py` and `make_tool_R.py` (the M5×25 screw and the rear-face lockup tool)
* **External inputs:**
  * `../stage16_wheel_wells/s16_load.py` and its transforms (part positions)
  * `../stage15_vwheels/s15_make_parts.py` (V-wheel, M5 screw and nut)
  * `../hardware/step/` (screws, inserts)
