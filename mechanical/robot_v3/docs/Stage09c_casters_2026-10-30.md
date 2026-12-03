# RoboCore — Stage 09c: rev 2 style ball casters (2026-10-30)

Fred: "The caster wheels look different from the ones on the rev2. They need to be worked on." The V3 model carried
two provisional "N20-type" caster blocks (Stage 03 placeholders with screws and nuts); rev 2 used **½-inch steel balls
snapped into Ø16 sockets printed into the chassis** (`mech/robot/fusion/build_robot.py`, `rc_params.py`: BALL_D 12.7,
tube 16, lip 3.7 with a Ø12.0 opening, cavity clearance 0.2, 45° cone, Ø5.5 vent, four slits). The same socket is now
printed into the two V3 carriers. Saves: "Stage 09c build 1/2" → **"Stage 09c final: rev 2 style ball casters …"**
(timeline 1933). Views `renders/stage09c_*`, scripts `stage09c/`.

## What changed

| Part | Features (append-only, named "Stage 09c …") | Result |
|---|---|---|
| Front caster bridge | fill of the two Ø3.4 screw holes and Ø6 nut pockets; Ø16 socket tube from the lip (z 4.2) up into the span; revolved ball cavity r 6.55 + 45° cone + Ø5.5 vent through the span top; two crossing 0.8 mm slits (four spring fingers) | 7.41 → **8.82 cm³**; ball centre z 6.85, bottom **z 0.5 (hover, as Stage 03)** |
| Rear caster saddle | same at (0, −82.5), lip z 3.7 | 2.82 → **4.21 cm³**; ball bottom **z 0.0** (tyre plane) |
| Hardware | 2 × **steel ball Ø12.7 (½")** as STEP (`hardware/step/Ball_steel_12.7_half_inch.step`), placed in the sockets, in RG chassis | the four provisional M3 × 16 screws and four M3 nuts are **deleted**; the provisional caster blocks are hidden in `RG archive` |

Measured (CAD): lip opening 11.90 mm (0.40 mm retention per side, like rev 2's 0.35); ball-to-cavity 0.20 radial; no
interference ball/socket; bridge → housing 0.50, tray 0.00 (seated on the prongs); saddle → cradle 10.5. Socket walls
1.45 mm (Ø16 over the Ø13.1 cavity), fingers 7.3 mm tall.

## Notes

- The front socket's vent opens on the span top under the ultrasonic housing (0.6 mm gap): to push the ball out, take the
  housing (2 × M2) or the bridge (4 × M3) off. The rear vent is open above.
- The front caster keeps the Stage 03 0.5 mm hover so it never pre-loads the drive wheels; the rear ball sits on the
  tyre plane. Both carriers still print top-face-down without supports (the cavity narrows above the equator at a steep
  angle; the lip region is the top of the print).
- Physical: snap-in force and retention of the ball in PETG (rev 2 proved the geometry), lip wear, and whether a 0.5 mm
  hover is right once the real wheels and tyres are on.
