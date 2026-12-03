# RC-AS-01 test build plan (2026-11-15)

**Goal:** build one RoboCore (Stage 18 V-wheel version) by following the draft build guide
(`RC-AS-01_build_guide_draft.pdf`) exactly as printed. Note every place where the guide is wrong, unclear or missing
something, settle the magenta draft tags, take reference photos, and turn the result into rev B of the guide and the
kit-prep sheet RC-KP-01.

**Not the goal:** improving the design during the build. Write a design problem down, work around it if you can, and
send it to the Mechanical-Design chat afterwards.

## 1. What must be ready

Status from the notes as of 15 Nov. Please correct anything that has changed.

| Item | Per robot | Status | Action |
|---|---|---|---|
| RoboCore V2 controller | 1 | on hand (V2-01, V2-02; both rev 2.0, so E-015 applies). Production kits get V2.1 | use the board that passed bring-up |
| Gearmotors with encoders | 2 | XRP-type from China (Fred's choice); 4 bought from Marvelous C, paid 14 Nov | **before plugging in, check the cable and pin order against the board (E-015)**; check the shaft fits the printed wheel |
| MG90S servos | 2 | 4 bought | check each bag has 2 tab screws and 1 M2.5 horn screw |
| HC-SR04P ultrasonic | 1 | bought (prototypes; our own board comes later) | check it is the 3.3 V "P" version |
| 18650 cells | 3 | 6 bought | same brand and type, charged to the same voltage |
| XT30 battery lead, jumper wires, heat shrink | 1 / 4 | bought | |
| PETG, plus TPU for the tyres | — | filament bought | check there is TPU |
| **Screws, nuts, inserts, bearings:** M3×10 ×17, M3×14 ×7, M3×25 ×4, M3 nyloc ×7, M3 insert ×4, 683ZZ ×10 | packs | **not ordered** (Marvelous C quote, 2 Nov) | **order now: this blocks almost every step** |
| **M5×25 button + M5 nut** | 4 + 4 | **not ordered** | order a pack of each |
| **V-slot wheels, POM 24 mm with 2 × 625ZZ** | 4 | **not sourced** | **order now: steps 1–2** |
| **Reversed 6-pin JST-SH cables** (E-015) | 2 | AliExpress cart, not checked out; Alibaba sample offered | order, or re-pin two cables by hand (errata E-015) |
| Line sensor | 1 | prototypes: a bought 3-channel TCRT5000 module, in an RFQ, not ordered. Our own board comes later | order; check its fit on the mount at the dry fit |
| 18650 contacts: 3 spring, 3 flat | 1 set | in an RFQ | order, or take them from a 3 × 18650 parallel holder |
| JST-SH 5-pin cable, 10–15 cm | 1 | longer JST-SH cables weren't supplied | order |
| M2×6 pan ×4; 2 mm self-tappers about 6 mm ×2 | — | to be salvaged | check you have them |
| Cable ties, 2.5 mm | 10 | probably on hand | |

**Tools:**
* builder: 2.0 mm and 3 mm hex keys; 5.5 mm and 8 mm spanners; PH0/PH1 screwdriver;
* workshop: soldering iron with an M3 insert tip, calipers, drills (2.0, 3.5 and a 9.5 mm turned by hand), multimeter;
* recording: a phone on a stand, a plain light background, a timer.

## 2. Print the parts

* **Source:** Fusion "RoboCore V3 Robot", **version 156 (Stage 19e) or later**. Older prints miss Stage 19 changes.
  * The Stage 18 frame is already exported: `mech/robot_v3/stage19_pack_cut/step_after_s18/frame18_native.step`.
  * Export the rest from Fusion. **Fred decided (15 Nov): the Mechanical-Design chat makes the print files.** Paste
    in `~/RoboCoreProjects/Handoff_to_Mechanical-Design_print_files_2026-11-15.md`. Output goes to
    `mech/robot_v3/export/stage18_test_build/`.
* **Parts:**
  * PETG: frame, upper bridge with handle, battery cradle, rear deck, lift arm L and R, lift link L and R, gripper head,
    jaw L and R, 2 drive wheels;
  * TPU: 2 tyres.
* **Before printing the frame:** measure the real heat-set insert. The motor-pad pockets are drawn at Ø3.9; size them
  from the insert's datasheet. If they need to change, that's a Mechanical-chat edit.
* Print everything flat, as designed, with no supports; the frame prints floor-down.
* Write down the print time and grams for each part. They feed the kit cost and lead time.

## 3. Dry fit: now, with the parts you have

Once the frame and bridge are printed, before any screws arrive, push the bought parts into place by hand:
* motors through the side openings;
* both servos into their seats;
* the HC-SR04 into its pockets;
* the controller onto its supports;
* the cells in the cradle.

Photograph each fit and note anything tight or loose. This finds fit problems 1–2 weeks earlier, and it already
answers part of draft tags 5 and 7.

## 4. Kit preparation (tests the workshop sheet RC-KP-01)

Time each job:
* [ ] press 4 heat-set inserts into the motor pads;
* [ ] press 10 × 683ZZ: arm L (P1, H1), arm R (H1), links (P2, H2), jaw L ×2, jaw R ×1;
* [ ] test-fit arm R's boss in the right upright; open the hole with the 9.5 mm drill only if it binds;
* [ ] drill the gripper horn's holes to 2 mm (9.0 and 13.0 mm from the centre); screw the horn to jaw R;
* [ ] open any small clearance hole with the 3.5 mm drill (battery-cradle floor holes, Ø3.4);
* [ ] flash the board test and check the controller;
* [ ] check each reversed motor cable with the meter: the motor coil must read between pins 1 and 2 at the board end;
* [ ] pack Bags A–D with counted screws, as on page 3 of the guide.

## 5. Build session

* **People:**
  * the builder: a student, or for the first build someone who hasn't seen the CAD. They use only the printed guide and
    the kit, and say aloud what they're unsure of;
  * a teacher (from build 2 on), helping only where a student in class would get help, especially at the "Teacher check" steps;
  * the recorder: Fred. Times each step, writes notes, takes photos, and helps only when the builder is stuck. Each
    time he helps, he writes down what he said.
* Print the guide at 100 % on A4. First check the page 3 ruler against a real ruler.
* **For every step, record:**
  * start and end time;
  * whether it worked as drawn: yes / with trouble / no;
  * what was unclear;
  * the fix;
  * the tools used;
  * a photo from the same angle as the picture, plus a close-up of anything tight.

### Checks per step

| Step | What to find out |
|---|---|
| 1–2 V-wheels | Does the front nut go in "from inside", and from which side exactly? Can the rear nut really slide along the floor channel into the tunnel? Do the wheels spin freely between the collars? |
| 3 Upper bridge | Can the hex key reach the two lower screws? Do the front screws thread in properly (Stage 19e pilots)? |
| 4 Motors | Do they slide in round end first without forcing? Do the M3×25 bite in the inserts? Is the screw head clear of the wheel? |
| 5 Battery cradle | **Draft tag:** where the contacts and the XT30 lead go, and which way round. Solder or crimp? Can cells be changed later without taking parts off? Do the 4 screws pull the cradle down? |
| 6 Line sensor | Fit, and height above the floor (sensor or module). |
| 7 Ultrasonic | **Draft tag:** what holds it. Pins bent or leads soldered? The cable route past the servo bridge. |
| 8 Controller | Do the M2×6 bite? Can you reach the USB-C, switch, XT30 and buttons afterwards? |
| 9 Rear deck | Do all 4 screws reach the ledges? |
| 10 Drive wheels | Tyre fit. Are the wheels tight on the shafts? Do they clear the frame? |
| 11 Jaws | Can the jaws be meshed as mirror images first time? Do the two lower stubs hold (only about 3 mm of thread)? |
| 12, 14 Servos | **Draft tag:** how did you centre them without an IDE example? Write down what you used. Does the lift servo go in "3 mm left, then slide right"? Can you reach the front tab screw? |
| 15 Right arm | The arm angle at servo centre. **Write it down for the firmware.** |
| 16–17 Pivots | Do all 7 pivots swing freely with the nylocs tight? Move the lift by hand: does anything rub? Note the angle at floor contact (expected about −44°). |
| 18 Wiring | Are the cables long enough? Route and tie them. **Draft tag:** which servo is on which port (for the firmware). Are the motor cables reversed? |
| 19 Test | **Draft tag:** what the board test covers. Check both wheels forward, encoder counts, lift and gripper, sonar, line sensor, battery voltage, and charging over USB-C. |

### Overall

* total time, and the time per bag;
* screws left over or missing, against the bag counts;
* tools actually used;
* steps that needed two pairs of hands;
* steps a 12-year-old couldn't do alone.

## 6. Photos for the guide and the parts page

* Each step: one photo from the same angle as its picture, on a plain light background, plus close-ups of tight spots.
  Name them `S05_cradle_01.jpg`.
* Each bag's parts laid out flat before you start, for the parts page and a bag check sheet.
* The finished robot: front-left three-quarter view, right side, top, underneath.

## 7. Passed when

* the robot is complete and every check in step 19 passes;
* no part needed cutting or drilling beyond the workshop jobs;
* every draft tag has an answer;
* the build time is written down. A target for students can be set after the second build.

## 8. Afterwards

1. **Guide rev B:** fix the words and order, replace the draft tags, add photos where a picture wasn't clear enough, and
   re-render any changed steps (`assembly_steps.py`, then the plugin).
2. **Design issues:** send them as one list to the Mechanical-Design chat.
3. **Software:**
   * the IDE gets a "Servo centre" example;
   * the firmware gets the lift floor limit (about −44°), the arm angle at servo centre and the servo ports.
4. **Kit prep sheet RC-KP-01:** finish it with the real times.
5. **Purchase list:** update it with the real counts and leftovers.
6. **Second test build:** a student with only the guide and the kit, a teacher helping as in class. This is the real case.

## 9. Order of work

1. **Now:**
   * order the missing parts: screw and bearing packs, M5 screws and nuts, V-wheels, reversed cables, contacts,
     JST-SH cable;
   * decide on the line sensor;
   * export and print the parts.
2. **While the parts ship:** the dry fit (section 3); check the insert size.
3. **When everything is in:** kit prep (about half a day), then the build session (half a day). Draft rev B within
   two days of the build.
