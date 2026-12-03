# RoboCore Docs

User and instruction manuals for RoboCore. Every document is designed in Figma first, then exported to print PDF.

**Figma:** "RoboCore Docs 01 — Template + Quick Start" (Fred's Drafts): https://www.figma.com/design/jhYjLcrLKLDwdDy2pu9LbG

| Page | What |
|---|---|
| 00 System | Foundations (colour/space/radius variables, 9 "Docs/…" text styles, print and wording rules) and the local components: Step, Need item, Section heading, Label tag, Status light, IDE block, Callout (Tip/Safety/Note), QR codes + QR block, Doc footer, Logo, Cover header, 1:1 screw ruler, 12 icons |
| 01 Templates | A5 card front/back, A5 booklet page, A4 portrait page, A4 landscape assembly-steps page |
| 02 Quick Start | RC-QS-01 rev A, front + back, plus a magenta "not printed" notes frame |

**Starting a new manual:** duplicate the Figma file (the Starter plan has no shared libraries and allows only 3 pages per
file), keep 00 System and 01 Templates, and use page 3 for the new document.

## Document IDs

`RC-<type>-<nn>`, revision letter, date in the footer. QS = quick start, AS = assembly/build guide, CT = controller guide,
IDE = IDE manual, BR = block reference, MS = mission cards, TG = teacher's guide, TS = troubleshooting and spares. Each document names the board, robot and
IDE versions it covers.

## Files

- `quick_start/content.md`: the Quick Start words, with the sources each fact was checked against and the open checks.
- `quick_start/RC-QS-01_front.pdf`, `RC-QS-01_back.pdf`: vector PDFs at A5 trim size (no bleed yet). `*_preview.png`: 2.5× previews.
- `assets/`: QR codes (`qr_*_fill.svg`, filled paths) and the cropped V2 board render used on the back.
- `figma/state.json`: node IDs of pages, variables, styles and components.
- `figma-plugin/`: the local "RoboCore Docs Builder" dev plugin that builds 01 Templates (once) and rebuilds 02 Quick Start.

## Rebuilding the Quick Start in Figma

The claude.ai Figma connector stops at the Starter plan's tool-call limit, so the pages are built by a local plugin:

1. `python3 figma-plugin/serve.py 8771` (serves `assets/`, saves exports to `figma-plugin/out/`).
2. In Figma desktop, with this file open: Plugins → Development → RoboCore Docs Builder. (First time: Import plugin from
   manifest → `figma-plugin/manifest.json`.)
3. It takes about 6 seconds and writes `out/report.json` (overflow check per side), PNG previews, PDFs and template PNGs.

## Before RC-QS-01 goes to print

1. Confirm the Blink example really blinks the colour light on a real V2 (bring-up: "ran; Fred to confirm").
2. www.plastalbotbuilders.com/robocore/start does not exist yet (the box points there too).
3. Confirm the Board Setup → RoboCore V2 → Connect wording in the 1.0.2 Mac app.
4. Decide the age marking and battery wording (rules for selling in Zambia).
5. Add 3 mm bleed to the navy band for the printer.

## Build guide RC-AS-01 (draft, 2026-11-15)

**Figma:** "RoboCore Docs 02 — Build guide" in Fred's Drafts. It's a duplicate of the docs file; page "02 Build guide"
has 9 A4 landscape pages:
1. cover;
2. before you start;
3. parts with 1:1 screws;
4–7. steps 1–16;
8. step 17 and wiring;
9. first test.

* `assembly/RC-AS-01_build_guide_draft.pdf`: the 9 pages, vector, A4 landscape. `assembly/RC-AS-01_overview.png`: all
  pages on one sheet.
* `assembly/RC-AS-01_plan.md`: step list, kit preparation (workshop) and the open decisions.
* Step pictures: `RoboCore_V3_Renders/tools/assembly_steps.py` (Blender, steps and part moves defined at the top),
  previews with `tools/assembly_preview.py`; copied to `assets/assembly/` (PNG + JSON with arrow positions).
* The same plugin builds it: in a file whose name contains "Build guide" (or that has a page "02 Build guide"), Plugins →
  Development → RoboCore Docs Builder rebuilds the guide pages instead of the Quick Start. Start `serve.py` first. Keep
  Figma frontmost: a menu press while Figma is in the background does nothing.
* Draft tags (magenta) mark what a real build must settle: battery contacts and lead, how the ultrasonic sensor is held,
  servo ports, the missing IDE "Servo centre" example, what the board test covers.

## Controller guide RC-CT-01 + pinout card RC-CT-02 (2026-11-15)

**Figma:** "RoboCore Docs 03 — Controller guide" in Fred's Drafts, page "02 Controller guide":
* 12 A5 booklet pages:
  1. cover;
  2. meet your controller;
  3. board tour, with 20 numbered parts;
  4. power;
  5. lights and buttons;
  6. motors;
  7. servos;
  8. sensors;
  9. expansion headers;
  10. programming;
  11. every pin;
  12. troubleshooting and care;
* the A5 landscape pinout card, front and back.

* `controller/RC-CT-01_controller_guide.pdf`, `controller/RC-CT-02_pinout_card.pdf`, plus PNG previews.
* Facts: `RoboCore/docs/RoboCore_V2_pin_reference.md` (V2.0 as built, V2.1 differences), `RoboCore_V2_spec.md`,
  `RoboCore_V2_errata.md`. Part positions come from `robocore-controller-top-parts.json`. If a pin changes, update the
  pin reference first, then the words in `figma-plugin/code.js` (`buildController`).
* Same plugin: in a file whose name contains "Controller", it builds this guide.
* Barlow has no ⚠ glyph, so "(!)" marks a pin with no resistor in front of the ESP32. JetBrains Mono joins "==", so
  avoid it in code shown to students.

## IDE manual RC-IDE-01 (draft, 2026-11-16)

**Figma:** "RoboCore Docs 04 — IDE manual" in Fred's Drafts, page "02 IDE manual". Ten A4 landscape pages:
1. cover;
2. install, with a which-file table;
3. Home;
4. first program;
5. blocks;
6. C++;
7. connect and upload;
8. Serial Monitor;
9. Cog;
10. settings, shortcuts and help.

* `ide/RC-IDE-01_ide_manual_draft.pdf` and `ide/RC-IDE-01_overview.png`.
* **Screenshots** (`assets/ide/*.png`):
  * taken from the installed **1.0.2** Mac app in the Paper theme with `screencapture -l <window id>`, then switched
    back to Navy;
  * Fred's name was masked on Home and in Settings; the unmasked originals are not kept here;
  * callout positions and legends are in `assets/ide/callouts.json`, in raw 2996 × 1616 coordinates.
* **Draft tags:**
  * screens from 1.0.2, so check against 1.0.12 (released 2026-11-15, not installed: no data at the time);
  * the Windows install wording;
  * what works on Android.
* The same plugin builds it: in a file whose name contains "IDE manual", it builds this manual.

## Safety, care and warranty leaflet RC-SF-01 (draft, 2026-11-16)

* **Figma:** in "RoboCore Docs 01 — Template + Quick Start", page "02 Quick Start", to the right of the Quick Start card
  (x 1400). It holds "Safety · front", "Safety · back" and a magenta notes frame. Both A5 cards go in the box.
* `safety/RC-SF-01_safety_leaflet_draft.pdf` and a preview PNG.
* **Building it:** the plugin's Quick Start mode builds the Quick Start card and this leaflet together.
* **Before printing:**
  1. Decide the age marking.
  2. Check ZICTA type approval for Wi-Fi/Bluetooth, and whether ZCSA rules apply.
  3. Settle the warranty terms (the 6 months is a proposal).
  4. Have the battery text reviewed.
  5. Add no certification marks unless the product is certified.

## Mission cards RC-MS-01 (draft, 2026-11-16)

* **Figma:** "RoboCore Docs 05 — Mission cards" in Fred's Drafts, page "02 Mission cards". It has an overview card and
  12 A5 mission cards in three levels:
  * Starter (yellow): 1 Traffic light, 2 Doorbell, 3 Drive a square, 4 Lift and grab;
  * Explorer (teal): 5 Keep your distance, 6 Stop before the wall, 7 Obstacle avoider, 8 Tilt alarm;
  * Challenger (navy): 9 Line follower, 10 Measure it, 11 Count the bumps, 12 Delivery robot.
* `missions/RC-MS-01_mission_cards_draft.pdf` (13 pages) and an overview PNG.
* **Source of the words:** block words, menus (LED colours, notes, melodies, directions) and category colours come from
  `robocore-ide/web/robocore_editors.js` on main. Edit the missions in `figma-plugin/code.js` (`MISSIONS`).
* **Draft:** mission 4's servo ports (lift on SERVO 1, gripper on SERVO 2) wait on the firmware. None of the programs
  has been tried on a robot yet.

## Kit preparation sheet RC-KP-01 (workshop, draft, 2026-11-16)

* **Figma:** in "RoboCore Docs 01 — Template + Quick Start". Its page is now called "02 Box cards and kit prep": "Kit
  prep · page 1/2" sit at x 2800, beside the Quick Start card and the safety leaflet.
* `kitprep/RC-KP-01_kit_preparation_draft.pdf` (2 × A4) and a preview PNG.
* **Page 1:** fill-in fields, tools, and 10 jobs, each with a tick box and initials. The jobs: parts check, 4 inserts,
  10 bearings, shoulder hole, clearance holes, gripper horn, board test, reversed motor cables, cells, packing.
* **Page 2:** Bags A–D plus "Also in the box", with the screw-total check.
* **Draft:** times per job, and spare screws per kit.
* The plugin's Quick Start mode builds the Quick Start card, the safety leaflet and this sheet together.

## Teacher's guide RC-TG-01 (draft, 2026-11-16)

* **Figma:** "RoboCore Docs 06 — Teacher's guide" in Fred's Drafts (a copy of the Quick Start file), page "02 Teacher's
  guide". The plugin runs `buildTeacher()` when the file name contains "Teacher".
* `teacher/RC-TG-01_teachers_guide_draft.pdf`: 16 A5 portrait pages (prints as a folded A4 booklet), plus an overview PNG.
* **Pages:** 1 cover · 2 about the course · 3 getting ready (the documents, before the first session) · 4 a 12-session
  course · 5 running a session (roles, 80-minute plan, the room) · 6 coaching · 7 kits and batteries · 8 safety, with
  "five rules for the wall" · 9 computers and Cog · 10–11 mission guide (time, what it teaches, what goes wrong, the
  showcase) · 12–13 assessment (4 skills × 4 levels, evidence, record of levels) · 14 quick troubleshooting · 15 kit
  sign-out form · 16 session plan and help.
* **Pictures:** `assets/teacher/` holds covers of the other documents, mission card 1 and kit prep page 2, rendered from
  their PDFs with pymupdf. Render them again when those documents change.
* **Draft:** age range and curriculum links (no Zambian curriculum codes invented), session length and count, mission
  times, how the rubric fits a school's marking scheme. The battery and Cog wording follows the safety leaflet and the
  IDE manual.

## Troubleshooting and spares RC-TS-01 (draft, 2026-11-16)

* **Figma:** "RoboCore Docs 07 — Troubleshooting & spares" in Fred's Drafts, a copy of the teacher's guide file, page
  "02 Troubleshooting". The plugin runs `buildTroubleshooting()` when the file name contains "Troubleshooting".
* `troubleshooting/RC-TS-01_troubleshooting_and_spares_draft.pdf`: 12 A5 portrait pages (prints as a folded A4
  booklet), plus `RC-TS-01_overview.png`.
* **Pages:**
  1. cover;
  2. find the fault (6 steps) and what each status light means;
  3–7. fault tables for power and charging, connecting and uploading, motors and wheels, servos (lift and gripper),
     and sensors, each with the board picture and numbered dots on the parts it talks about;
  8. build problems, and who fixes what (students, teacher, workshop);
  9. the IDE board test, and checking a REV 2.0 motor cable;
  10. care schedule and parts that wear out;
  11. spare parts with pictures, printed and bought;
  12. screws, a spares box for 10 kits, ordering and help.
* **Facts:**
  * `RoboCore/docs/RoboCore_V2_errata.md`: E-005 unkeyed sensor sockets, E-014 motors need the battery, E-015
    reversed motor cables on REV 2.0;
  * `RoboCore_V2_bring-up.md`: the lights;
  * the IDE's "RoboCore V2 board test" example (Part 1 runs alone, Part 2 starts on USER);
  * `eco_v21.py`: the back of the board reads REV 2.0 or REV 2.1;
  * the build plan and kit prep sheet: parts, bags and screws.
* **Pictures:**
  * `assets/board_top_crop.png`, with dots from the controller guide's `PART` map;
  * `assets/parts/`;
  * `assets/troubleshooting/examples_boardtest.png`, a crop of the 1.0.2 Examples screen.
* **Draft tags:**
  * full charge time;
  * servo ports, which wait on the firmware;
  * the spares-box contents;
  * prices, delivery times and warranty terms.
* **Not checked on hardware:** the "Off means" column of the lights table is worked out from the circuit, not tested
  on a board. The fault fixes for the robot come from the CAD and the build plan, not from a real Stage 18 build.
