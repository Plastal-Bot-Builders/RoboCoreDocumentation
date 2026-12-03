# Stage 17: skeleton frame and open wheel wells (V-wheel version, 2026-11-02)

Fred: "I would like for the frame to have some sort of skeletel strucutre, just like the reference image. The top of the
wheels can be left open for easy access to the wheels"

Fusion doc **RoboCore V3 Robot**, V-wheel version. The Stage 16 frame was replaced by "Stage 17 Frame skeleton with open
wheel wells (V-wheel version, PETG)", which is navy and grounded, with the rigid group "RG Stage 17 …". Saved as
"Stage 17: V-wheel version - skeleton floor … and open-top wheel wells" (timeline 3013).

Scripts are in `stage16_wheel_wells/`:
* `s17_map.py`: floor sections, output `s17_map.json` and `s17_map.png`.
* `s17_skeleton.py`: truss plan, output `s17_windows.json` and `s17_plan.png`.
* `s17_frame.py`: builds the frame.
* `s17_check.py`: checks, output `s17_check_out.txt`.
* `s17_build.py`: the Fusion swap, log in `s17_log.txt`.

Renders are `renders/stage17_frame_{top,bottom,side,iso}.png` (frame only),
`renders/stage17_vwheel_{front34,rear34,side,underside,front_wheel_close,rear_wheel_close,front_wheel_below,
underside_branding}.png`, and the "before" set `renders/stage17_before_frame_*.png`.

## What changed

* **Open-top wheel wells.** The arched hoods are gone. Between the rib and the outer wall, everything above the axle
  within 13 mm of it is removed, so each wheel can be reached from above.
  * The rib and outer wall stay as D-shaped side plates up to z 27.5.
  * The low arch feet in front of and behind each wheel stay as ties.
  * The 1 mm bearing collars were added back after the opening cut.
* **Skeleton floor.** On each side, the solid strip with the three octagon windows (x ±38.5–56.5, y −58.5 to 51) is
  now a Warren truss. It has 3.5 mm diagonal struts between a 5 mm outer rail and the inner frame rail, with
  triangular windows (corners rounded r 1.5). That matches the triangles on the side frames and the open look of the
  reference robot.
  * Struts bridge the old octagon windows.
  * The motors show through the triangles from below.
* **Kept solid on purpose:**
  * the battery cradle's end tabs and its four screw points (the front and rear bands), and the strips the cradle
    walls sit against;
  * the front cross band (y 52–62);
  * the rear branding plate;
  * a 2.5 mm margin round everything rising from the floor (side frames, line-sensor bosses, motor mount), 3 mm round
    screw holes, and margins round the wheel wells.
* Printed volume is 109.1 cm³, 7.1 cm³ (about 7 g) lighter than Stage 16:
  * hoods −4.0 cm³
  * windows −5.6 cm³
  * struts +2.5 cm³

## Checks (offline, on the frame in memory)

* One solid. The base is still a single flat bed plane at z 10.5, with nothing below it.
* Wheels, screws and nuts overlap nothing. They touch only the collars and walls, as in Stage 16. The corners keep
  their 0.39 mm motor gap.
* The struts are 14.55 mm tall at most. The motors start at z 15.5, so there is 0.95 mm under them.
* In Fusion the frame lands at xr ±72.48, y −90.81 to 86.01, z 10.49 to 85.51, at 109.07 cm³, and the timeline is
  healthy.

## Notes and gotchas

* **The build runs the Stage 16 geometry in memory** (`s16_frame.build_frame()`). A CadQuery STEP re-import of the
  Stage 16 frame gave inverted results on any cut (volume −22 mm³, 2 solids). Intersections on it were still correct,
  so the Stage 16 checks stand; they were re-run in memory and gave identical results.
* **Do every boolean on this frame (~5,800 faces) as one fuzzy operation.** Cut all windows as one compound and fuse
  all struts as one compound, with `tol=1e-4`. One cut per window ran away to 44 GB of memory and had to be killed.
  Struts overlap the existing floor by 0.4 mm rather than meeting it edge to edge.
* The front band and rear band stay solid because the battery cradle and the branding need them. Asked whether to
  open them up too, Fred chose "Keep as is" (2026-11-02), so Stage 17 is the final skeleton for this version.

## Fred's hand edit of the wheel boxes (2026-11-02, afternoon)

Fred edited the Stage 17 frame by hand in Fusion. It is 54 features at timeline 3013–3066, sketched on the frame's faces
and not saved yet at 16:00, so the doc was still version 146. The edits now live only in the Fusion timeline:
re-running `s17_frame.py` would lose them. Later stages must start from this frame, exported as
`frame_fred_native.step` (component space = robot xr − 225.6).

* **Faceted side plates:** the round D-shaped side plates of all four wells (rib and outer wall) became faceted.
  * Front profile: flat top at z 27.24, 30° facets, and a 60° facet down to the nose.
  * Rear profile: flat top at z 28.17.
* **Front wells closed at the back:** a full-height wall at y 56.2–58.45 (to z 24.5), from the rib to the outer wall.
* **Rear end walls:** raised slightly. The wheels are still open at the top.
* **Volume:** 109.07 → 109.63 cm³. The corners add 0.6 cm³; the rest of the frame changes by less than 0.1 cm³.
* **Offline checks** (`scratchpad fred_edit/check`):
  * still one solid, flat base at z 10.5;
  * wheels, M5 screws and nuts touch only the collars and walls, as before;
  * the tread clears the new end walls by 1.0 mm at the front and back of every wheel;
  * the motor gap is still 0.39 mm.
* **Views:** `renders/stage17_fred_edit_before_after.png`. A review of the corners, rear and board followed as
  `renders/stage18_review_*.png`.
