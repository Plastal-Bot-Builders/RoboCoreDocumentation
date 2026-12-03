# Stage 14: where the branding can go on the lift robot (proposal, 2026-11-01)

Fred: "Find suitable places where we can add our logo's and branding". Nothing has been engraved yet; this proposes
the places.

**How the zones were found** (`stage14_branding/`): every large flat face on the printed parts was surveyed
(`s14_faces.py`). For each candidate, the largest clean rectangle on the face itself was measured, so windows, holes and
pockets are excluded, with a 1 mm margin (`s14_zones.py` → `s14_zones.json`). A line-of-sight test along the face
normal checks whether another part hides it. Renders were taken with the lift level, and the zone corners were projected
onto them (`s14_render.py`, `s14_annotate.py`; Fusion reports view coordinates in Retina pixels, ×2).
Views: `renders/stage14_branding_front34.png`, `_rear34.png`, `_underside.png`.

**Marks available** (`RoboCore_Event_Branding/assets/`): the RoboCore wordmark with the gear "o" (word alone about
5 : 1; lockup with "— Zambia —" about 3 : 1), the Geared Ring icon, and the Plastal-Bot Builders mascot plus wordmark
(2.9 : 1, finer detail, at least about 15 mm tall). Wording: "Designed and built in Zambia" (never "made").

## Recommended zones (pink = main, blue = optional)

| | Zone | Part, colour | Clean area | Seen from | Suggested mark | Method |
|---|---|---|---|---|---|---|
| **A** | Sonar brow, the sloped face above the eyes | frame (tray copy), navy | 52.8 × 7.8 mm, 34° slope | front, above | "RoboCore" word with the gear o, about 40 × 7 mm | deboss 0.6 mm |
| **B** | Carry handle, rear face, lower bar | upper bridge + handle, cream | 54 × 13 mm | rear, carry grip | RoboCore lockup with "— Zambia —", about 40 × 13 mm | deboss 0.6 mm (bed face when the handle prints flat) |
| **C** | Front tower, rear slope (behind the lift servo, over the board) | frame, navy | 40 × 14 mm, faces up and back | above (how a class sees it), rear | Geared Ring 12 mm + "RoboCore" 26 × 5 mm, or the Plastal-Bot logo 38 × 13 mm | deboss 0.6 mm |
| **D** | Underside, rear strip (between the battery window and the rear caster) | frame, navy, print-bed face | 120.5 × 13 mm | below | 2 lines of 5 mm text: "RoboCore V3 · Designed and built in Zambia" / "Plastal-Bot Builders · plastalbotbuilders.com · 2026" | deboss 0.4 mm into the bed face; the flat base stays flat |
| E | Battery cradle, rear wall | cradle, navy | 54 × 17 mm (bottom ~5 mm hidden by the frame's rear rail) | rear | Plastal-Bot Builders, about 34 × 11 mm in the upper part | deboss 0.6 mm |
| F | Jaw outer faces (both) | jaws, yellow | jaw face 35 × 28 mm (truss pockets now) | sides, front 3/4 | Geared Ring Ø14–16 mm replacing one truss pocket per jaw | deboss 1.2 mm (pocket depth, so strength is unchanged) |
| G | Rear caster saddle, rear face | saddle, navy | 17 × 8.5 mm | rear, low | small Geared Ring 7 mm or "V3" | deboss 0.4 mm |

Suggested set: **A + B + C + D** (front, rear, top, underside), plus **F** if the gripper should carry the icon. Use
either B or E for the rear, or put RoboCore on B and Plastal-Bot on E.

## Not suitable (measured)

Front bumper strip under the sonar (2.5 mm tall), between the sonar eyes (4 mm wide), the head's front cheeks (2 mm),
the upright side faces (3 mm between the truss windows), the handle top (3 mm), the wheel hubs (spoked; a printed hub
cap with the Geared Ring could be added later), and the head side plates (behind the lift arms).

## Print and contrast notes

* Deboss rather than emboss on all of these, so no part gains overhangs and the frame keeps its flat base. Minimum
  stroke 0.8 mm (two perimeters with a 0.4 mm nozzle) and letters at least about 5 mm tall. The gear's small highlight
  strokes in the wordmark will vanish below about 10 mm height, which is fine.
* Contrast: plain deboss reads by shadow. Filling the letters with a paint marker (yellow on navy, navy on cream) is
  cheap and much stronger. The handle (B) prints flat, so it could also take a two-colour emboss with a filament change
  at the letter layer.
* Partner mark: if UniPod / UNDP support should appear on the robot, put it as text on the underside (D) and only with
  their approval of the wording.

## Done: A, B, C, D engraved (Fred: "A, B, C, D"), saved as "Stage 14: branding debossed …"

Tools were built by `stage14_branding/s14_make_tools.py` (CadQuery; it parses the brand SVGs with even-odd fill per path,
merges the letters with the gear and inner ring, and drops the highlights and backgrounds). They were placed and cut by
`s14_engrave.py` (import at the root, place on the zone frame: X = reading direction, Y = up, Z = outward normal; then
combine-cut). Renders: `renders/stage14_engraved_{A_brow,B_handle,C_slope,D_underside,front34,rear34}.png`.

| | Where | Mark (size) | Depth | Removed |
|---|---|---|---|---|
| A | sonar brow (tray copy) | "RoboCore" with gear o, 39.1 × 6.4 mm, reads from the front | 0.6 mm | 68.0 mm³ |
| B | handle rear face (upper bridge copy) | RoboCore lockup with "— Zambia —", 42.6 × 11.5 mm | 0.6 mm | 109.2 mm³ |
| C | front tower rear slope (tray copy) | Geared Ring 15.2 × 8.5 + "RoboCore" 23.2 × 3.8, 39.9 mm overall | 0.6 mm | 66.8 mm³ |
| D | underside rear strip (tray copy, bed face) | lockup 38.9 × 10.5 + "Designed and built in Zambia" / "Plastal-Bot Builders · 2026" in Arial Bold 4.6 mm | 0.4 mm | 125.9 mm³ |

Each removed volume equals the mark's area × depth, so every letter landed fully on its face. The frame keeps its single
flat base. The four tool components (`Stage 14 branding tool A–D … consumed`) stay in the root, empty and hidden; they
hold the import features the cuts reference, so don't delete them.

Notes:
* The CadQuery export makes each letter a separate solid, so the first pass cut only one piece per mark. A second
  combine (the remaining 7/16/10/69 pieces) completed them; the timeline has two cuts per mark.
* D's small text (Arial Bold 4.6 mm, strokes about 0.6 mm) is near the FDM limit on the bed face. Check the first
  layer; if it closes up, deepen to 0.6 mm or enlarge the text.
* To print in colour later: fill the debossed letters with a paint marker (yellow on navy, navy on cream).
