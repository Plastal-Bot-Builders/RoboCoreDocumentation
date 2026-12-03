# RoboCore V2 — Stage 02: motor walls redesigned as open side frames (2026-10-27)

**Fusion** "RoboCore V3 Robot": checkpoint "Stage 02 checkpoint: before the side-frame redesign of the motor walls"
(**v35**); final "Stage 02 final: side frames validated" (**v37**, Fusion reported 35 at save time, one intermediate
save in between). Timeline 1234 items, the 7 pre-existing warnings only; construction sketches hidden.
Views: `renders/stage02_{iso,side_R,side_L,top,motor_R,inside_R,frame_R,rear_iso}.png`; before: `renders/stage01D_*.png`.

![iso](../renders/stage02_iso.png)
![inside](../renders/stage02_inside_R.png)
![motor](../renders/stage02_motor_R.png)

## 1. What the walls were

Two 4 mm plates (x ±34.2..38.2, y −50..33, z 14.5..52) rooted in the floor spines, each with three rounded windows
(z 24..40 at y −46..−27, −13..9, 13..29), the motor bolt line at y −20 (Ø3.4 through holes at z 19.1 and 36.9 with hex
nut pockets on the inner face), the two bridge screw holes at z 44.5 (y −33, −25), Fred's 2 mm slits at the feet
(y −41..−39 and 3..5), and at the front a low extension to y 42 (z 21..27) meeting the tie block that joins the truss.
In side view they read as panels with holes.

## 2. What they are now (append-only on the Tray body; both sides identical, 24 features named "Stage 02 …")

Members per side, all 4 mm plate:
- **bottom chord** z 14.5..21, full length, rooted in the spine (Fred's foot slits kept inside it);
- **top chord** z 46..52, full length, thickened to a **bridge island** z 41..52 at y −38..−20 round the bridge screws;
- **rear post** y −50..−45 (widened from 3 to 5 mm with a joined strip), **bolt post** = the untouched 14 mm web
  y −27..−13 carrying both motor bolts and nut pockets, **front post** y 29..33 with the low extension and the tie block
  to the truss, untouched;
- **rear diagonal**, 5 mm wide, from the rear post foot (y −45, z 21) up to the bolt post top (y −27, z 46);
- **front inverted-V**: two 5 mm diagonals from the bottom chord at y −13 and y 29 up to a common apex under the top
  chord at y 8, z 46, replacing the 4 mm web between the old front windows.
Removed: the plate bands between the windows and the chords (z 21..24.5 and 39.5..46, except under the bridge
island), the 4 mm mid web (y 9..13; it came free when the bands were cut and was removed as two detached pieces).
Openings per side: a rear-top triangle, a rear-bottom triangle, and three front triangles (two at the posts, one under the
apex), all defined by the members, nothing decorative.

Everything else untouched: motors, bolt holes and nut pockets, shafts, wheels, trusses and their Ø3 holes, tie blocks,
servos, bridge and its holes, battery cradle and cells, floor, perimeter.

## 3. Validation

| check | result |
|---|---|
| motor mounting | bolt holes at (−20, 19.1) and (−20, 36.9) open through both walls, nut pockets intact; the 14 mm post round them unchanged |
| wheels / shafts | nothing added outboard of the walls; interference unchanged (the known shaft/bore touch only) |
| servo / truss interfaces | front post, low extension, tie blocks, trusses and apex holes probed solid and unchanged |
| bridge | island z 41..52 round both Ø3.4 holes, holes open; the rear diagonal passes under it |
| chassis continuity | tray one body; the bottom chords root in the spines; symmetry of both frames checked on a 2 mm grid |
| fastener access | motor bolts from outside as before, now with open frame above and below the bolt post; bridge screws from outside above the motors |
| wiring | the motor connectors at the rear (y −58..−53, x 31.6..35.5 inboard) sit below the rear post foot; the open bays leave 20..40 mm windows for cables |
| printability | floor-down as before: chords horizontal (top chord spans 18 and 21 mm between supports, as the old band did), posts vertical, diagonals at 50–53°; minimum member 4 × 5 mm |
| timeline | 1234 items, 7 baseline warnings, none new |
| tray volume | 84.899 → 84.023 cm³ (−0.88 cm³ net: bands and mid web out, diagonals and post strip in) |

## 4. Stiffness and mass, old wall vs new frame (2D plane-stress model, `stage01/s2_wall_fe.py`, results in
`docs/Stage02_wall_stiffness_2026-10-27.txt`)

1 mm Q4 elements, same E, ν and thickness, bottom 1.5 mm fixed in the floor, loads at the two motor bolt holes.

| case | compliance new / old |
|---|---|
| A vertical (motor weight, bumps) | 0.98 |
| B fore-aft (drive reaction) | 0.76 |
| C torque pair about the shaft | 0.67 |
| material per wall | 8.76 → 8.25 cm³ (−6 %) |

The diagonals make the frame stiffer in-plane than the windowed plate (24 % in fore-aft, 33 % in torque) with 6 % less
material; vertical stiffness is unchanged because both have the same depth and chords. Out-of-plane behaviour was not
modelled: the plate had more area against lateral buckling of the top chord; the bridge island, the bolt post and the
bridge itself brace the top chord, and the chord is 6 mm tall. A printed wall pushed sideways by hand is the physical
check I would do first.

## 5. Mass

Per wall −0.5 cm³ (−0.6 g). The walls were already 59 % open before; Stage 02 changes their architecture more than
their mass: 2 × 8.25 cm³ of frame against the 84.0 cm³ tray.

## 6. Comparison with the previous frames

Before: panels with three rounded rectangular windows, continuous bands above and below, a 4 mm web mid-span.
After: chords, three posts and three diagonals forming five triangular openings per side; the motor cans and encoder
boards are visible through the frame from inside and above; the bridge island and the bolt post read as the two
mounting islands they are; the inverted-V repeats the trusses' leg angles.

## 7. Open risks

- Out-of-plane stiffness of the 6 mm top chord between the island and the front post (span 21 mm each side of the V apex):
  not analysed; check on the print.
- The openings' internal corners are sharp (no fillets): at 4 mm wall and these spans this is acceptable for PETG; r 1
  fillets can be added later as cosmetic features if wanted.
- Fred's foot slits remain in the bottom chord (their purpose was not recorded); they reduce the chord locally to z 20..21.
- Not touched in this stage, per the brief: the trusses themselves, the servo mounts, the sensor housing, casters, the board mount.
