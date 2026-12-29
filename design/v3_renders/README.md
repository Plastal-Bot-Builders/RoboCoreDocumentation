# RoboCore V3 renders

Every picture of the robot in the RoboCore publications comes from here: the website, the event branding, the IDE app
and its Figma design, RoboCore Play, the IDE launch video, the A4 posters, the docs repo, the UniPod report and the box.
The robot shown is the V3 robot, **Stage 18 V-wheel version** (Fred's choice, 7 Nov 2026), with the lift level.
In text the robot is just "RoboCore"; the board is the "RoboCore V2 controller".

## Redo everything after the robot changes

1. **Export from Fusion (read-only).** With "RoboCore V3 Robot" open, run `tools/fusion_export_s18.py` through the Fusion
   script tool with `readOnly: true`. It takes about a minute and writes `fusion_export/index.json` and `meshes.bin`.
   It never changes the design, so Fred's unsaved edits are safe. It turns on the motors, wheels and tyres even when they
   are hidden in his working state.
2. **Render.** `tools/render_all.sh` renders the colour set (about 40 minutes). Then:
   - `tools/render_kit_box.sh`: kit pictures and the box (needs the box from step 5).
   - `Blender -b --python $PWD/tools/lineart_v3.py -- iso_fl,iso_fr,left,right,front,back,top $PWD/renders/lineart 2400 2.4 0 robot_lineart`
   - `tools/lineart_parts.sh`
3. **Finish.**
   - `python3 tools/finish.py [prefix ...]`: shadows, crops and web copies.
   - `python3 tools/finish_lineart.py`: navy and cream drawings.
   - `python3 tools/arm_motion.py`: the lift-range picture.
4. **Publish.** `python3 tools/publish_assets.py --site <website worktree> --ide <robocore-ide worktree>`.
   - Then rebuild the Figma pages:
     - IDE design: RoboCore IDE Design Builder.
     - Play: RoboCore Play Builder.
     - Event branding: Event Branding Builder.
   - The website's 3D model:
     - `Blender -b --python $PWD/tools/export_glb.py -- $PWD/renders/robocore_v3_full.glb`
     - then the site's `scripts/robocore/glb_web.py`.
   - Launch video: `npx hyperframes render ...` in `videos/robocore-ide-launch`.
   - Posters: `python3 tools/posters.py --no-export` in RoboCore_V2.
5. **Box.** `python3 make_box_v3.py` in `RoboCore_V2/mech/robot/packaging`. Its drawings are in `art_v3/` (publish_assets `box`).
   The insert pocket comes from `tools/silhouette_top.py` + `tools/footprint.py` (top view with the lift at -44 degrees, +3 mm).

## Tools

| File | What it does |
|---|---|
| `tools/fusion_export_s18.py` | read-only Fusion export: one mesh per body, one matrix per instance, the effective appearance |
| `tools/scene.py` | Blender scene: brand PETG materials, the KiCad board (`board_materials.py`, from the board renders), lift posing |
| `tools/render_v3.py` | studio renders (the event set-up), `ONLY` / `ONLY_MAT` part filters, `FRAME_POSES` |
| `tools/lineart_v3.py` | Freestyle line drawings (`ONLY` for single parts) |
| `tools/finish.py`, `finish_lineart.py`, `arm_motion.py` | finishing |
| `tools/export_glb.py` | web model source: hidden and tiny parts out, flat faces dissolved, board and screws thinned |
| `tools/publish_assets.py` | copies everything to each publication at the size it expects |
| `cards/share.html`, `tile.html` | the website's share card and project tile (headless Chrome, 1200 x 630 / 1200 x 750) |

**Lift.** The lift is a parallel four-bar. The pivots come from the link and arm shapes. The link angle equals the joint
angle: −44° puts the jaws on the floor, 0° is level (the angle the publications use), +40° is the top. The Fusion export
was made at +27.1°.

**Board.** It comes from KiCad (`board.glb` in `RoboCore_V2/tools/blender/.cache`), because the Fusion import gives
most board parts a default steel appearance.

**Names.** Occurrence names can contain "/", so stored paths are joined with " >> ".
