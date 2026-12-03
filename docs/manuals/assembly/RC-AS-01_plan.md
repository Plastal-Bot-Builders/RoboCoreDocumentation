# RC-AS-01 Build guide: plan (draft for Fred, 2026-11-15)

Robot: **RoboCore V3, Stage 18 V-wheel version** (Fred, 2026-11-15), as saved after Stage 19e (Fusion "RoboCore V3 Robot",
version 156; render export `RoboCore_V3_Renders/fusion_export`, 7 Nov). In print the robot is just "RoboCore".

Sources: `mech/robot_v3/docs/Stage18_refinement_2026-11-02.md` (body order), `Stage19_pack_cut_2026-11-03.md` (final
hardware, lift and gripper steps, tools), `V3_lift_robot_bought_parts_2026-11-04.csv`, the export's part list,
`RoboCore/docs/RoboCore_V2_pin_reference.md` and `RoboCore_V2_errata.md` (E-014, E-015).

**Nothing below has been tried on a real Stage 18 robot.** The order comes from CAD and the earlier reports. It must
be checked on a real build, with photos, before printing.

## Format

* A4 landscape booklet (the "A4 landscape · assembly steps" template): 4 steps per page, 2 for the hard steps.
* About 16 pages: cover, before-you-start, parts and 1:1 screw ruler, about 9 pages of steps, wiring, first test, back cover.
* Picture-first, almost wordless. Each step shows:
  * a big line-art picture: new parts drawn dark, parts already fitted drawn pale grey, a straight arrow for where each
    part goes;
  * the parts for that step at 1:1 (screws too), with "× n";
  * at most one short sentence, plus a warning icon only where something can break.
* Pictures are rendered in Blender from the Fusion export, one per step, so a design change means re-running a script
  instead of redrawing. A new `tools/assembly_steps.py` would reuse the existing line-art set-up (`lineart_v3.py`).

## Parts (per robot)

**Printed (PETG unless noted):**
* frame;
* upper bridge with the carry handle;
* battery cradle;
* rear deck (Technic/M4 grid);
* lift arm L and lift arm R;
* lift link L and lift link R;
* gripper head;
* jaw L and jaw R;
* 2 drive wheels;
* 2 tyres (TPU).

**Bought:**
* RoboCore V2 controller;
* 2 DG01D-E motors with encoders;
* 2 MG90S servos;
* HC-SR04P ultrasonic sensor;
* RoboCore line sensor (not ordered yet);
* 4 V-slot wheels (POM, 24 mm);
* 3 × 18650 cells, plus cell contacts;
* XT30 battery lead;
* cables: 2 motor, 4 Dupont, 1 JST-SH 5-pin;
* cable ties.

**Metal:**

| Part | Qty |
|---|---|
| M5×25 button | 4 |
| M5 nut | 4 |
| M3×25 button | 4 |
| M3 heat-set insert | 4 |
| M3×10 button | 17 |
| M3×14 button | 7 |
| M3 nyloc | 7 |
| M2×6 pan | 4 |
| 683ZZ bearing | 10 |

Also: from the servo bags, 4 tab self-tappers and 1 M2.5×4 horn screw. Salvaged: 2 self-tappers, 2 mm × 6.

**Tools:**
* 2.0 mm hex key;
* 3 mm hex key;
* 5.5 mm spanner;
* 8 mm spanner;
* PH0/PH1 screwdriver.

The guide's step order also decides which bag each part goes in (Bags A–D below).

## Kit preparation (workshop, separate sheet RC-KP-01): decided by Fred 2026-11-15

The workshop does everything that needs heat, a drill or fine judgement, checks each kit, and the students' guide
starts after that:
* print the parts (PETG; TPU tyres) and check each against the part list;
* press the 4 M3 heat-set inserts into the motor pads (soldering iron with an insert tip);
* press all 10 × 683ZZ bearings into their pockets: arm L (P1), the P2, H1 and H2 pockets, 2 in jaw L, 1 in jaw R.
  Use a drop of CA if one is loose;
* test-fit arm R's boss in the right upright and open the hole with a 9.5 mm drill turned by hand if it binds. Open
  any small clearance hole with the 3.5 mm drill;
* drill the gripper servo's horn holes to 2 mm (9.0 and 13.0 mm from the centre) and screw the horn to jaw R with the
  2 salvaged self-tappers;
* flash the board test and check the controller; bag the parts as Bags A–D with counted screws (and reversed motor
  cables while kits use V2.0 boards).

## Steps (students)

**Bag A · Chassis and wheels**
1. Front V-wheels (×2): drop the M5 nut into its pocket from inside. Push the M5×25 from outside through the wall,
   wheel and rib into the nut.
2. Rear V-wheels (×2): drop the nut in about 16 mm inboard, slide it out along the floor channel into the tunnel, then fit
   the M5×25 as in step 1.
3. Upper bridge and carry handle: 4 × M3×10 from outside. Warning: **fit the lower pair now**, because the motors cover them later.
4. Motors (×2), drive wheels off: slide each one in, can first, through the side-frame opening. Fix each with 2 × M3×25
   from the wheel side.

**Bag B · Power and sensors**
5. Battery cradle: cell contacts and XT30 lead (not modelled yet: to be worked out on the first real build). Then the
   cells: watch the + and − marks. Fix it with 4 × M3×10 from below.
6. Line sensor, from below: 2 × M3×10.
7. Ultrasonic sensor into its pockets at the front. Bend its pins back or use soldered leads; the cable passes the
   servo bridge. How it is held still needs checking.

**Bag C · Controller and back**
8. Controller onto the front wedges and the rear tabs: 4 × M2×6.
9. Rear deck: 4 × M3×10 into the ledges.
10. Tyres onto the drive wheels, then press the wheels onto the motor shafts.

**Bag D · Lift and gripper** (bearings and the jaw R horn are already fitted)
11. Jaws into the gripper head with the gears meshed as mirror images (pads 30 mm apart). Two M3×10 from below: stop
    as soon as they touch. One M3×10 from the top.
12. Centre the gripper servo first (see "Servo centring"). Drop it onto the horn spline; 2 tab self-tappers.
13. Left shoulder (P1): arm L on the upright; M3×14 from outside, nyloc inside. It must swing freely.
14. Lift servo, centred: lower it in about 3 mm left of its place, slide it right into the hole; 2 tab self-tappers.
    Bend the cable aside.
15. Arm R onto the spline, with the arm level. Fit the M2.5×4 horn screw.
16. Lift links, and the head on the arms: M3×14 + nyloc at P2, H1 and H2, both sides (6 pivots). Each must swing freely.

**Wiring and first test**
17. Plug in, on the controller:
    * motors to MOTOR 1 / MOTOR 2, **with the reversed cables (E-015, V2.0 boards)**;
    * lift servo and gripper servo to SERVO 1 and SERVO 2 (to be confirmed with the firmware);
    * ultrasonic to ULTRASONIC;
    * line sensor to LINE;
    * battery to the XT30.
    Then cable ties.
18. First test:
    * switch ON and check the lights;
    * run the IDE's "RoboCore V2 board test";
    * check that both wheels turn the right way and the encoders count;
    * check the lift range (floor limit about −44°), the gripper, the sonar and the line sensor.

**Servo centring** (one inset, used by steps 14 and 17): plug the servo into the controller and run a "Servo centre"
example. The IDE doesn't have one yet: it would be a small change ("Servo sweep" exists).

## Decisions for Fred

1. ~~What arrives built?~~ **Decided 2026-11-15: the workshop pre-fits** (see Kit preparation).
2. ~~Who builds?~~ **Decided:** students alone, with teachers helping (see below).
3. ~~Motor cables~~ **Decided:** V2.1 in production; reversed cables only for the V2.0 prototypes.
4. ~~Line sensor~~ **Decided:** our own boards later; the prototypes use bought modules.
5. **Test build:** can one Stage 18 robot be built from these steps first, with photos? That would settle step 6
   (contacts and lead), step 8 (how the sonar is held) and step 19 (cable routing).
6. ~~Motor model~~ **Decided:** XRP-type motors from China.

## Picture style test (2026-11-15)

`RC-AS-01_bagA_style_test.png` shows steps 1–4 (Bag A), rendered by `RoboCore_V3_Renders/tools/assembly_steps.py`
(Blender, about 3 s per step) with preview arrows from `tools/assembly_preview.py`.
* New parts: navy outline with a light yellow fill. Parts already fitted: pale grey lines.
* Each part is pulled out along the way it goes in.
* Steps done from below are drawn with the frame turned over on the table; the Figma page adds a "turn over" icon.
* The real arrows will be vectors in Figma, placed from `step_NN.json`.

## Built 2026-11-15: draft in Figma

* 19 steps: the old step 16 is now 16 (links) and 17 (gripper on the lift); wiring is 18, the first test 19.
* 17 step pictures rendered.
* Layout: Figma "RoboCore Docs 02 — Build guide", 9 pages, PDF `RC-AS-01_build_guide_draft.pdf`.
* Arrows are drawn for the main parts only, not for bearings or for the parts already fitted inside the gripper.
* Still open: decisions 2–6 above, and a real test build to replace the draft tags.

## Decisions, Fred 2026-11-15 (evening)

* **Who builds:** students build alone, with teachers helping. The guide speaks to the student; "Teacher check" tags mark
  the steps a teacher should look at before the student goes on (battery, servo centring, the finished lift, wiring,
  first test).
* **Boards:** production kits get the corrected V2.1 controller. The prototype test builds use the V2.0 boards we have,
  so they need the reversed motor cables (E-015). The guide marks that note "prototype only".
* **Sensors:** our own ultrasonic and line-tracker boards come later. The prototypes use the bought HC-SR04P and a bought
  3-channel TCRT5000 module. The line-sensor mount was drawn for our own board, so check the module's fit at the dry fit.
* **Motors:** XRP-type gearmotors with encoders, ordered from China (cheaper than SparkFun). Before the first plug-in,
  check their cable and pin order against the board: E-015 came from exactly this kind of pin-1 difference.
