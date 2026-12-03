# RoboCore technical-reference posters (A4 landscape)

`RoboCore_posters_A4.pdf` — 30 pages, one poster per page, made by `tools/posters.py`. Page previews are in `preview/page_NN.png`.

| Pages | Content |
|---|---|
| 1–4 | **V2 controller:** board overview (top render, main parts), connectors + expansion headers + GPIO map (bottom render), 3D views, copper layers at 1 : 1 with the stack-up |
| 5–13 | **V2 schematic**, one sheet per page. MCU is printed in 2 parts and Power in 4 so the text stays readable (each part overlaps its neighbours by 4 %; the scale is in the page header) |
| 14–16 | **Sensor boards:** line sensor + ultrasonic renders and pinouts, then their schematics |
| 17–21 | **Robot** (called just "RoboCore"; the V-wheel version with the lift and gripper): overview + key facts, front / side / top / rear views at 1 : 2.5 with two isometric views, lift and gripper (range −44° to +40°), frame and printed parts (line drawings), fasteners and assembly order |
| 22–30 | **V1 controller:** board page, then its four schematic sheets (root in 4 parts, ESP32 connection in 2) |

## Printing
- A4 **landscape**, scale **100 %** (no "fit to page"), margins off or minimal: every page has its own 7–8 mm margin. The copper-layer plots are 1 : 1 only at 100 %.
- Vector throughout except the renders, so A3 prints are fine too (schematics then read even better).

## Rebuilding
```
python3 tools/posters.py --no-export     # pages + PDF + previews from docs/posters/src (about 1 minute)
python3 tools/posters.py                 # also re-export the sources with kicad-cli first (renders take ~10 minutes)
```
Needs Google Chrome (headless print), Pillow, numpy, scipy and PyMuPDF.

- `src/renders/`: kicad-cli 3D renders with a transparent background (`pcb render --background transparent`); the script drops the ray-traced floor shadow (semi-transparent pixels) and crops them.
- `src/sch_*/`: schematic sheets as SVG (`sch export svg --exclude-drawing-sheet`); each is cropped to its content and inlined, so the PDF keeps them as vectors.
- `src/layers/`: V2 copper and silkscreen plots (`pcb export svg --page-size-mode 2`).
- `src_robot/v3/`: the robot pictures, copied from `~/RoboCoreProjects/RoboCore_V3_Renders/renders` (`full/` Blender renders and `lineart/final/` navy line drawings). They are already transparent, so no background removal runs on them; the orthographic views are only cropped to the robot's bounding box (so the views page prints at one scale) and the top view is turned so the front points right. Re-copied when the source is newer. The old rev 5 pictures in `src_robot/` (grey studio removed) are no longer used.
- Page text (tables, facts) lives in `tools/posters.py`; the sources of truth are `docs/RoboCore_V2_spec.md`, `docs/RoboCore_Sensors.md`, `mech/robot_v3/docs/Stage18_refinement_2026-11-02.md`, `mech/robot_v3/docs/Stage19_pack_cut_2026-11-03.md` and `../RoboCore/review/RoboCore_V1_summary_2026-10-01.md`.
