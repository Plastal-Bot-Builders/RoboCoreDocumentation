# Stage 19: pack cut — fasteners only from whole packs, the servo bags and 2 salvaged screws (2026-11-03 to 11-04)

Fred: "there's no way we are going to buy 3 or 10 screws ... We can only get them in bulk if we need those specific
ones." The supplier sells whole packs only. Both robots that matter now use only the packs on the V3 list, plus the
screws that come in every MG90S bag and 2 salvaged 2 mm self-tappers for the gripper horn:

* the **ball-caster lift robot**, which Fred builds first;
* the **Stage 18 V-wheel iteration**.

**Gone from both:** MR85ZZ, the Ø5 dowel, M3×8, M3×40, the M3 hex nut, M2×4, M2×8, M2×10 and the DIN 9021 washer. A
recount straight from the Fusion design confirms it.

## In short, for the ball-caster robot

* **Buy:** the 7 pack items and the ½" steel balls in "Metal parts per robot". The servo-bag screws, the 2 salvaged
  self-tappers and the motor magnets are not bought.
* **Print:** the 7 changed parts in "Before you print", from Stage 19e or later. Check the insert-hole size first.
* **Decide:** Decision 2 below (the yellow warning; recommended: leave it). Decision 1 is settled: Stage 17 stays
  frozen.
* **At the bench:**
  * measure and drill the gripper horn;
  * test-fit arm R in its hole before the servo goes in;
  * hold the lift servo 3 to 3.5 mm left as you lower it in (not Stage 10's 2.7 mm);
  * stop the lower jaw stubs as soon as their heads touch the counterbore floor.
* **Checks:** after Stage 19e, everything the checks cover passes in both robots; the few close spots are listed under
  "Checks". Held 3 to 3.5 mm left, the lift servo goes in without touching the frame.

## Decisions for Fred

Stage 19e, the last step, was applied and saved on 4 Nov after the Fusion restart (Data Panel version 156, uploaded at
13:46). Its two fixes are in "What changed". It was Decision 1 in the earlier version of this report, so the old
Decisions 2 and 3 are now Decisions 1 and 2.

**Decision 1: Stage 17. Decided by Fred on 4 Nov: keep it as a frozen comparison model; don't print or build from it.
Build V-wheel robots from Stage 18.** Through the shared lift and Stage 11 it already shows the Stage 19 hardware, but its own frame was
left untouched, as asked, and no longer fits:

* P1 left would pinch arm L;
* the 8 mm servo-bag screws stick out 1.2 mm past its 4 mm posts;
* its P2-right screw still hits the strut;
* it still uses M2×8 and M5×20, which are not pack items.

Making it buildable would mean three things:

* running the 19c–19e frame features on its frame;
* moving its line sensor from 2 × M2×8 to M3×10, as 19a did on the tray copy;
* moving its V-wheel axles from M5×20 to the pack's M5×25.

None of this is planned: Stage 17 stays as it is.

**Decision 2: the yellow timeline warning. Recommended: leave it for now.** It changes no part shape, no export and no
count, so it does not affect printing or the parts list. Details are under "Fusion notes".

* Don't use "Revert to Stage 18h": it throws away all of Stage 19.
* The first time you drag the lift or the jaws in the ball-caster robot, look at the Stage 17 and Stage 18 lifts before
  and after. They must not move, and the jaws must stay in the head. If anything moves, undo (Cmd+Z).
* Version 156 (Stage 19e) finished uploading at 13:46 on 4 Nov. Before you try clearing the warning (edit the jaw-gear
  motion link, item 2331, and the Stage 10 rigid groups), check that 156 shows in the Data Panel: it is the safe version
  to go back to.

## Words used here

* **Directions:** front is +y (the gripper end); left is −x; z is up. **x, y, z** are robot coordinates in mm (the
  scripts call x "xr").
* **P1, P2, H1, H2:** the lift's pivots.
  * P1: the arm on the frame (the lift-servo axis).
  * P2: the link on the frame, below P1.
  * H1: the arm to the gripper head.
  * H2: the link to the gripper head.
  * L and R are left and right.
* **Tray copy:** the ball-caster robot's frame (Fusion component "Ultrasonic housing(Mirror)").
* **Stub:** a short screw used as an axle (the jaw pivots).
* **Pilot:** the small hole a thread-forming screw or self-tapper cuts its own thread into.
* **Boss:** a raised round pad. **Counterbore:** a wider, shallow recess for a screw head. **Web:** a thin wall.
* **Proud:** sticking out past the surface.
* **Plain bearing:** a pin turning in a hole, with no balls (P1 right: arm R's boss in the frame).
* **Servo bag:** the small bag of horns and screws that comes with each MG90S.

## Allowed parts

| Part | Source |
|---|---|
| ISO 7380 M3×10, M3×14, M3×25 button | packs |
| ISO 7045 M2×6 pan | pack |
| ISO 10511 M3 nyloc | pack |
| M3 heat-set insert 4 × 5 | pack |
| 683ZZ bearing 3 × 7 × 3 | pack |
| ISO 7380 M5×25 + ISO 4032 M5 nut | packs (V-wheel axles, Stage 18 only) |
| Servo bag: 2 tab self-tappers 2.0 × 8 + 1 horn screw M2.5 × 4 | comes with each MG90S |
| 2 mm self-tapper, about 6 mm (gripper horn, 2 per robot) | salvaged, not bought |
| ½" (12.7 mm) steel ball (ball-caster, 2) and V-slot wheel sets (Stage 18, 4) | bought separately, not from the fastener packs |

## Before you print (ball-caster robot)

Print or reprint these 7 parts. Everything else is unchanged: links, jaw L, pads, battery cradle and rear-ball saddle.

| Part | Fusion component | What changed |
|---|---|---|
| Frame (tray copy) | Ultrasonic housing(Mirror) | P1-left boss and hole; longer lift-servo posts with new pilots; P2-right and servo-boss reliefs; the servo's way in past the post at y 72.5 (19e); line-sensor pilots; battery-cradle clearance holes |
| Arm L | Stage 10 Lift arm L (driven, PETG) | 683ZZ pocket |
| Arm R | Stage 10 Lift arm R (driven, PETG) | counterbore and hole for the servo-bag horn screw |
| Gripper head | Stage 10 Gripper head (PETG) | pilots and shallow counterbores for the 3 jaw stubs; gripper-servo bosses and pilots |
| Jaw R | Stage 10 Jaw R (PETG; gear m1.25 z16, horn-driven) | horn-screw pilots Ø1.7 |
| Front caster bridge | Stage 12 Front caster bridge (lift robot copy: ball touching, 0.5 lower) | Ø3.4 holes in the cap above the inserts |
| Upper bridge | Stage 11 Upper bridge + carry handle (tray copy, PETG) | tip room for the PCB rear screws; the two front pilots opened through the 0.5 mm skin, on the screw axis (19e) |

* **Insert holes.** The ball-caster insert holes (front caster bridge, motor walls) are drawn at the knurl diameter,
  Ø4.0. The Stage 18 motor-pad pockets are Ø3.9. Size the real holes from the insert's datasheet before printing the
  frame and the caster bridge. These 8 inserts carry the motors and the front caster.
* **STEP files.** The 7 changed parts, as they are after 19e, are in `stage19_pack_cut/step_after/`; the Stage 18
  frame is in `step_after_s18/`. The other parts did not change: export them from Fusion.
* **Already printed a frame from 19d (Data Panel version 155), or an upper bridge from 19a to 19d (versions 152 to
  155)?** Fix it at the bench instead of reprinting:
  * upper bridge: at each end, take the front hole (the one nearer the front face, away from the carry handle). Run a
    2.5 mm drill through it by hand, right through the 6 mm pad. That opens the 0.5 mm skin at its mouth, so the screw
    can go in; the drill follows the old pilot.
  * frame: on the post at y 72.5, only the end with the round relief in it (about 2.5 mm long, nearest the right
    upright) stands about 0.7 mm proud of the rest of its face toward the servo. File just that end back, above and
    below the relief, until it is flush with the rest of the face. Do it before fitting the servo. Don't file the rest
    of the face: the tab-screw hole is only 1.4 mm behind it.
  * A frame or bridge printed earlier than that misses other Stage 19 changes: reprint it.

## Metal parts per robot

Counted from every hardware occurrence in the design after 19e (`pc_counts.json`; 19d and 19e changed no counts). An
independent recount gives the same numbers. These tables feed the Purchase list (Claude Doc ECvfAHmqheU8rpgV46oFq9).

### Ball-caster lift robot

**Buy (61 parts):**

| Part | Qty | Where |
|---|---|---|
| ISO 7380 M3×10 button | 19 | 3 jaw stubs; 4 upper bridge to the side frames; 4 battery cradle + 2 rear-ball saddle (from below, thread-forming); 2 line sensor; 4 front caster bridge (into inserts) |
| ISO 7380 M3×14 button | 7 | lift pivots P1 left, P2 L/R, H1 L/R, H2 L/R |
| ISO 7380 M3×25 button | 4 | motor gearboxes to the wall inserts |
| ISO 10511 M3 nyloc | 7 | on the 7 pivot screws |
| M3 heat-set insert 4 × 5 | 8 | 4 motor wall pads, 4 front caster bridge |
| ISO 7045 M2×6 pan | 4 | controller PCB corners |
| 683ZZ bearing | 10 | P1 left, P2 L/R, H1 L/R, H2 L/R, jaw L × 2, jaw R |
| ½" (12.7 mm) steel ball | 2 | ball casters (bought separately) |

**Don't buy (9 parts):**

| Part | Qty | Where it comes from |
|---|---|---|
| Servo-bag tab self-tapper 2.0 × 8 | 4 | 2 from each MG90S bag, for the servo tabs |
| Servo-bag horn screw M2.5 × 4 | 1 | the lift servo's bag, for arm R; the gripper servo's one is a spare |
| 2 mm self-tapper, about 6 mm long | 2 | salvaged, for the gripper horn. Not longer than 7 mm (the pilots are blind). If you have none, 2 × M2×6 from the pack fit the same holes; the check modelled these screws as M2×6. |
| Encoder magnet | 2 | inside the DG01D-E motors |

Check the servo bags when the servos arrive: each should hold 2 tab screws and 1 horn screw.

### Stage 18 V-wheel iteration

**Buy (61 parts + 4 wheel sets):** ISO 7380 M3×10 × 17, used for:

* 3 jaw stubs;
* 4 bridge to the side frames;
* 4 deck;
* 2 line sensor;
* 4 battery cradle.

| Part | Qty | Where |
|---|---|---|
| ISO 7380 M3×14 button | 7 | lift pivots |
| ISO 7380 M3×25 button | 4 | motors |
| ISO 10511 M3 nyloc | 7 | lift pivots |
| M3 heat-set insert 4 × 5 | 4 | motor wall pads |
| ISO 7045 M2×6 pan | 4 | controller PCB |
| 683ZZ bearing | 10 | lift and jaws, as above |
| ISO 7380 M5×25 button | 4 | V-wheel axles |
| ISO 4032 M5 nut | 4 | V-wheel axles, captive in the frame ribs |
| V-slot wheel POM 24 mm (2 × 625ZZ inside, bought assembly) | 4 | V-wheels |

**Don't buy:** as for the ball-caster: servo-bag screws 4 + 1, 2 salvaged self-tappers and 2 encoder magnets.

## Assembly

Only the joints that Stage 19 changed are listed here. Steps 1–4 are the shared lift and apply to both robots; step 5 is
the ball-caster body. Everything else follows the earlier orders:

* the lift in Stage 10 (rev 4);
* the back in Stage 11;
* the caster bridge in Stage 12;
* the Stage 18 body in the Stage 18 report.

**Tools:**

* 2.0 mm hex key, for every M3 button head;
* 5.5 mm open spanner, for the M3 nylocs;
* small Phillips screwdriver, PH0/PH1, for the M2 pan heads and the servo-bag screws;
* calipers;
* drills:
  * 2.0 mm, for the horn holes;
  * 3.5 mm, only if a clearance hole printed small;
  * 2.5 mm, only for an upper bridge printed from 19a to 19d (see "Before you print");
* a 9.5 mm drill turned by hand, for the P1-right hole, only if it is tight;
* a small flat file, only for a frame printed from 19d (see "Before you print");
* a sharp craft knife, to trim the lips at the upper-bridge front holes;
* soldering iron with an insert tip, for the heat-set inserts;
* a servo tester or the controller, to set the servos to mid-travel;
* for Stage 18 also: a 3 mm hex key and an 8 mm spanner (M5).

1. **P1 left:** press the 683ZZ into arm L's outer pocket. The pocket is drawn Ø7.1, 0.05 mm bigger than the bearing
   all round; printed holes come out a little small, so it is usually a light press fit, as at the other pivots. If it
   is loose, use a drop of CA (Stage 13). Put the M3×14 in from outside, through the bearing, the Ø5 boss and the
   upright, and fit the nyloc inside.

   **How tight, at all 7 bearing pivots (P1 left, P2, H1, H2):**
   * The screw head clamps the bearing's inner ring against the Ø5 boss, and the arm or link turns on the outer ring.
   * Tighten firmly with the hex key while the spanner holds the nyloc, then swing the part by hand: it must move freely.
   * This replaces Stage 10's "snug, not clamped" at P2.
   * At P2 the spanner fits on the nyloc from few directions; on the right side, only with its handle pointing forward.
     Hold the nut there and turn the screw from outside.
2. **Lift servo** (Stage 10 rev 4 order: servo first, then arm R):
   1. **Test-fit arm R first.** Before the servo goes in, push arm R's Ø9 boss into the right upright's Ø9.4 hole from
      outside and turn it. It must turn freely. The hole is horizontal when the frame prints floor-down and often comes
      out tight. If the boss binds, open the hole with a 9.5 mm drill turned by hand.
   2. **Fit the servo.** Lower it into its cradle held 3 to 3.5 mm left of its place, then slide it right until the
      spline enters the Ø9.4 hole and the tabs stop against the plate. Stage 10 says 2.7 mm, but at 2.7 the spline's end
      passes the right upright's inner face with only 0.03 mm to spare; at 3 to 3.5 mm everything clears by at least
      0.3 mm. Don't hold it further left than about 13 mm once the left pivot's nyloc is fitted.
   3. **Tab screws.** Fit the 2 servo-bag self-tappers through the tabs into the posts. The one at y 72.5, nearer the
      robot's front, has only 11.3 mm of straight room, because the cable comes out right behind it. Bend the cable
      aside while you drive it; with the cable straight, even a stubby screwdriver won't fit. Stop when it is snug: the
      wall between that pilot and the servo's output boss is only 1.2 mm.
3. **Arm R:** set the servo to mid-travel (90°). The metal spline cuts its own teeth in arm R's printed socket, so the
   arm's angle is fixed the moment you press. Hold the arm about level, about −5°, the middle of the −50…+40° lift
   range. That keeps the whole range inside the servo's travel; note the angle for the firmware. Press the arm on from
   outside, then fit the servo-bag M2.5×4 horn screw in the counterbore. It gets about 2.8 mm of thread in the spline.
4. **Jaws:**
   1. **Horn and bearings, before the jaws go in the head.** The horn screws can't be reached once jaw R is in.
      * Take the one-arm horn from the gripper servo's bag. The horn in Fusion is a simplified SG90 copy (Stage 10), so
        measure the real one with calipers.
      * Jaw R's two Ø1.7 pilots are on one line, 9.0 and 13.0 mm from the spline centre (4.0 mm apart). Drill the
        horn's holes at those distances out to 2 mm. If it has no holes there, drill two new 2 mm holes in the arm at
        9.0 and 13.0 mm from the centre.
      * Screw the horn to jaw R with the 2 salvaged 2 mm self-tappers, about 6 mm long and not longer than 7 mm. If a
        screw bites in the horn, open that horn hole a little, so the screw pulls the horn down onto the jaw.
      * Press 2 × 683ZZ into jaw L (one in each end of the hub) and 1 × 683ZZ into the bottom of jaw R's hub.
   2. **Jaws into the head.** Mesh the jaw gears so the two jaws are mirror images (pads 30 mm apart, as in Fusion),
      and put them in the head.
      * Drive the two lower stubs (M3×10) up from below with the hex key. Stop as soon as the screw head touches the
        floor of its counterbore: these two have only about 3 mm of thread in plastic and strip easily. The screw heads
        then stick out about 0.8 mm below the gripper head's underside, as designed.
      * Fit the jaw L upper stub from the top (6 mm of thread).
   3. **Gripper servo.** Set it to mid-travel (90°), keep the pads 30 mm apart, and drop it in from above onto the horn
      spline. Fit its 2 servo-bag self-tappers into the bosses. The one at y 133.2, nearer the lift arms, has only
      11.3 mm of straight room because of the cable: bend the cable aside.
   4. **After the first test runs,** check the two lower stubs. They point head down, so a loose one would drop out.
5. **Ball-caster body** (only what changed in Stage 19; the rest is as in Stages 11 and 12):
   1. **Upper bridge, before the motors.** Its screw heads end up 1 mm from the gearboxes (Stage 11). Fit it with
      4 × M3×10 from outside. Tighten the two front screws gently: their thread runs out along the pad's front face.
      If the thin lips of the slot at the hole's mouth bulge, trim them flush.
   2. **Front caster bridge:**
      1. Press its 4 inserts in.
      2. Slide it in from the front.
      3. Fit 4 × M3×10 up from below, through the floor, into the inserts. The tips end in the Ø3.4 holes in the 1 mm
         cap above the inserts, as intended.
      4. Snap the ½" ball in from below.
   3. **Line sensor:** 2 × M3×10 up from below, through the sensor board's holes and the floor's Ø3.4 holes, into the
      posts.
   4. **Battery cradle:** 4 × M3×10 up from below. The floor holes are now Ø3.4 clearance, so each screw should pass
      the floor freely and pull the cradle down. If one bites in the floor, the hole printed small: open it with the
      3.5 mm drill. Otherwise the screw can't clamp, which is the old Stage 18 fault.
   5. **Controller PCB:** the rear corners now take M2×6, like the front ones.

## What changed

| Joint / place | Before | After | Parts changed |
|---|---|---|---|
| P1 left (arm L on the upright) | MR85ZZ in the upright; Ø5 dowel pressed into arm L | Now the same as P2. A 683ZZ sits in a Ø7.1 × 3 pocket from arm L's outer face, with the web opened to Ø5.6. A Ø5.0 boss on the upright reaches the inner ring. The M3×14 goes in from outside, with the nyloc inside at x −23.5. The upright's MR85ZZ pocket and Ø5.3 bore are filled, then cut Ø3.4. | arm L (shared), tray copy, Stage 18 frame |
| Jaw L axle | M3×40 through the head; M3 hex nut in the top plate | Two M3×10 stubs. The lower one goes in from below into a Ø2.5 pilot in the bottom plate. 19d made its counterbore only 0.75 mm deep, so the head stands about 0.77 mm proud and the screw gets about 3 mm of thread instead of 1.9. The upper one goes in from the top, with a Ø6.2 counterbore to z 117.5 and 6 mm of thread in the tube. The nut pocket and the bore are filled. | head (shared) |
| Jaw R stub | M3×8 | M3×10 into a Ø2.5 pilot in the bottom plate, with the same 0.75 mm counterbore and about 3 mm of thread | head |
| Lift arm R on the servo spline | M2×10 + DIN 9021 washer | Servo-bag horn screw M2.5×4 in a Ø5.2 counterbore, through a Ø2.8 hole in the 1 mm web. The old M2×10 was too thin for the servo's M2.5 hole and never gripped, so this is a real fix, not just a pack swap. | arm R (shared) |
| Servo tabs, lift and gripper | 4 × M2×6 | The servo-bag self-tappers 2.0×8, in Ø1.7 pilots at least 6 mm deep, on the servo's 28.0 mm hole pitch. 19d re-centred them: 19a (tray copy and head) and 19c (Stage 18 frame) had cut the pilots, and 19b had placed the screws, at 27.8 mm. The lift-servo posts are extended from x 18.8 to 21.2; the underside is 45° so they print without support. The post at y 72.5 gets a Ø13 relief about P1 (19d) to clear the servo's output boss in place, about the radius of the old post's own relief, leaving 0.5 mm to the boss. On the way in (dropped 2.7 mm left, Stage 10's order) the boss also passed through that post's extension above the relief, so 19e trims the extension's first 0.9 mm (the cut runs over y 69.5–70.5): it now starts at y 70.5, in line with the relief's edge, and leaves 1.2 mm of wall between the tab pilot and the boss. The gripper servo gets D-shaped bosses under the 3 mm top plate, kept out of the servo pocket. | tray copy, Stage 18 frame, head |
| P2 right (lift links on the frame) | M3×14 + nyloc, unchanged | 19d: Ø4 tip relief in the merged lift-servo cradle strut, x 17.4..18.9. Before it, the screw's last 0.75 mm hit the strut, so the nyloc could not clamp the 683ZZ. This predates Stage 19 but not Stage 10: Stage 10 rev 4 cut a Ø7 tip relief here, and a later strip filled it again. The review found the clash in every frame it tested (tray copy, Stage 17, Stage 18); 19d fixes the first and the last. | tray copy, Stage 18 frame |
| Gripper horn to jaw R | 2 × M2×6 | Fred drills the horn holes to 2 mm and fits 2 salvaged 2 mm self-tappers. The jaw pilots open from Ø1.5 to Ø1.7. | jaw R (shared) |
| Gripper horn centre screw | M2×4 (optional since Stage 13) | removed | — |
| Front caster bridge (ball-caster) | 4 × M3×8 into the inserts | 4 × M3×10, with a Ø3.4 hole through the 1 mm cap above each insert for the tip | caster bridge |
| Controller PCB rear corners (ball-caster) | 2 × M2×4 | 2 × M2×6 like the front corners, with Ø2.2 tip room in the bridge pads | upper bridge (shared with Stage 17) |
| Upper bridge front screws (ball-caster) | The front screw at each end (y −25.1) met a 0.5 mm skin over its pilot, and the pilot was 0.1 mm off the screw axis, so the screw would stop 6 mm short (since Stage 01D/11) | 19e: Ø2.5 pilot on the screw axis through the whole pad, at both ends. The part is shared with Stage 17. | upper bridge |
| Line sensor (ball-caster) | 2 × M2×8 at x ±25.5 | 2 × M3×10 from below at the board's real holes (±25.8): floor hole Ø3.4, post pilot Ø2.5 to z 21.1, old pilots filled | tray copy |
| Battery cradle (ball-caster) | The 4 M3×10 threaded into the floor's Ø2.5 holes as well as the cradle, so they could not clamp (found in the Stage 18 review) | Ø3.4 clearance through the floor | tray copy |

## Checks

The check outputs in `stage19_pack_cut/checks/` are after 19e: offline in CadQuery, on fresh Fusion exports of both
robots. Against the 19d run, the only result that changed is the upper bridge's front screws. The first review in
`stage19_pack_cut/verify/` ran before 19d. Its bearing figures below, and the tool-access figures in "Assembly" (the
11.3 mm screwdriver room, the spanner at P2), come from that model. 19d moved those joints by less than 0.1 mm or changed
them only at the screw tips (the P2-right relief), and 19e trimmed only the far side of the post at y 72.5, away from
the screwdriver, so the figures still hold.

1. **Every fastener, bearing, nut and insert.** For each screw, the head, the shank and the pilot core are checked
   separately. That covers 68 parts in the ball-caster robot (lift, back, running gear) and the 34 lift parts in
   Stage 18.
2. **Motion:**
   * lift at −50, −25, 0, +20 and +40°; jaws at −20 and +15° at the current lift pose;
   * every moving part and its hardware, against the frame and against each other, at 0.3 mm;
   * a reviewer also swept every 2.5°.
3. **Static, at the assembled pose:** in the ball-caster robot, every part pair, including frame-to-frame contacts that
   the motion check skips. In Stage 18, the frame against the lift servo, arms and links.
4. **A second, independent review:**
   * each of the 7 problems the first check flagged was re-tested on its own;
   * a reviewer looked for anything the checks had missed;
   * the parts were recounted straight from Fusion;
   * then the report was audited number by number and read from the builder's side. That read found the servo's way
     in (19e).
5. **After 19e, a third review** (`verify/v19e/`), each part on its own scripts:
   * the servo's way in, in both robots: the drop, the slide, and how far left it may be held;
   * the four upper-bridge screws, before and after;
   * a regression check: 19e removed exactly what its four cuts describe and nothing else; every other part is the
     same, and no fastener moved;
   * a critic looking for what 19e could break: walls, holes, print support, slivers, stiffness. It found nothing
     broken; its notes are under "Notes".

### Results for the Stage 19 parts

The results apply to both robots unless marked.

| Joint / part | Result |
|---|---|
| P1 left 683ZZ | The inner ring touches only the M3×14 head and the Ø5 boss; the outer ring only arm L. 0.05 mm radial in the Ø7.1 pocket. The head is 0.106 mm from the outer ring, the same as at the other six pivots. |
| P1 left M3×14 + nyloc | clear; the tip ends 1.5 mm past the nyloc |
| Lower jaw stubs | 2.9 mm of thread (1.9 before 19d); cores clear |
| Upper jaw L stub | 6.1 mm of thread |
| Servo-bag horn screw (arm R) | About 2.8 mm in the servo spline's M2.5 thread: 2.77 mm from the spline top (x 26.17) to the tip, 2.57 mm of it at full diameter. The servo model has the real thread. |
| Servo-bag tab screws | 4.3 mm (lift servo) and 4.4 mm (gripper servo), on the hole axes, with no contact with the servo model |
| Salvaged horn screws | 4.4 mm in jaw R; they pass the horn, whose holes Fred drills to 2 mm |
| Caster bridge M3×10 (ball-caster) | into the inserts; the tips clear the cap holes |
| PCB rear M2×6 (ball-caster) | 3.0 mm in the tabs; the tips are clear in the pad room |
| Line sensor M3×10 (ball-caster) | 5.8 mm of thread; core clear |
| Battery cradle M3×10 (ball-caster) | clear of the floor (Ø3.4), so they now clamp the cradle |
| P2 right M3×14 | clear after the 19d relief |
| Upper bridge front M3×10 (ball-caster) | After 19e: 4.5 mm of thread, core clear. 75 % of the thread ring is in the pad; the rest runs out along its front face, as before. Before 19e the check counted 6.2 mm, but the 0.5 mm skin blocked the core (F2). |
| Lift servo on its way in | After 19e, nothing touches in either robot, from 25 mm above the seat through the slide into place. The output boss clears the trimmed post by 0.50 mm and the old post face by 0.31 mm. The tightest spot is older: at Stage 10's 2.7 mm offset, the spline's end passes the right upright's inner face at 0.03 mm, hence "hold it 3 to 3.5 mm left" (0.3 mm or more). Before 19e the boss ran into the post from about 1.5 to 10 mm above its seat. |
| Motion | No overlap anywhere. At least 0.3 mm at every pose in both robots, with two exceptions, both as before Stage 19: the P1-right plain bearing (arm R's Ø9.0 boss runs in the Ø9.4 hole at the designed 0.20 mm radial, Stage 10 rev 4), and, in Stage 18 only, the frame against links L and R at 0.30 mm at every pose, a hair under the limit. The fine sweep shows at least 0.5 mm away from the pivots. |
| Static | Only three modelling contacts, unchanged from before Stage 19: arm R's socket on the servo spline (press fit), the gripper servo's tab flange 0.02 mm into the head's top plate, and the horn spline. The last two were checked in the ball-caster robot only, since the head is shared. |
| Ground | At lift −50° (the ball-caster's firmware limit, Stage 10) the heads of the two lower jaw stubs are the lowest point of the gripper, 1.68 mm above the ground. In Stage 18 they are 1.89 mm above the ground at its recommended limit of −44° (Stage 18 notes). Keep both limits. |

### What the review found

| Finding | Verdict | What was done |
|---|---|---|
| F1: the P2-right M3×14 tip hits the merged lift-servo cradle strut, so the nyloc cannot clamp the 683ZZ | real; pre-existing (a later strip refilled the Stage 10 rev 4 relief), in all three frames | fixed in 19d (Ø4 tip relief) in the ball-caster and Stage 18 frames |
| F2: in the upper bridge, the front M3×10 at each end (y −25.1, the hole nearer the bridge's front face) meets a 0.5 mm skin over its pilot, and the pilot is 0.1 mm off the screw axis | real; since Stage 01D/11, ball-caster (the same part is in Stage 17) | fixed in 19e (Ø2.5 pilot on the screw axis) |
| F3: the Stage 18 front tab screw "does not engage" | false alarm from the checking software | checker fixed |
| F4: the horn screw is only 0.5 mm in the spline | false alarm: the servo model has a real M2.5 thread; the screw gets about 2.8 mm | — |
| F5: lower jaw stubs have only 1.9 mm of thread and point head down | real; Stage 19 | fixed in 19d (3 mm of thread) |
| F6: tab pilots and screws at 27.8 mm pitch; the servo has 28.0 | real; Stage 19 (0.05–0.15 mm) | fixed in 19d |
| F7: arm R is 0.20 mm from the frame | the designed plain bearing | the checker allows it but prints it at every pose |
| Coverage reviewer: the post extension at y 72.5 went 0.40 mm into the servo's output boss in place, so the servo would not seat | real; Stage 19 | fixed in 19d (Ø13 relief) |
| Builder's read: on its way in (dropped 2.7 mm left), the servo's output boss hits that same post above the relief | real; Stage 19 (confirmed offline) | fixed in 19e (the extension's first 0.9 mm trimmed) |
| Recount of the metal parts per robot | the counts are confirmed for all three robots; no forbidden part in the ball-caster or Stage 18 robot (Stage 17 keeps its 2 × M2×8 and 4 × M5×20, which are not pack items) | — |

## Where it lives

Fusion doc **RoboCore V3 Robot**. Every Stage 19 save is in the cloud as its own Data Panel version. The earlier version of
this report said they were on this Mac only; Fusion's log says otherwise. It shows "Upload successful" for each save:
19a to 19d by 05:03 on 4 Nov, 19e at 13:46, and the Stage 18 saves of 3 Nov (versions 149 to 151) too. The upload that
keeps failing in Job Status ("Cannot reserve", empty hub id, since 2 August) is a different, 1.1 MB file, not this design.

The times are Fusion's own log lines (`checks/fusion_DocumentSaved_lines.txt`). The runner names don't follow the version
names: `run_19e` and `run_19f` were parts of 19d, and version 19e is `run_19g` (its log is `checks/run_19g_log.txt`, its
save `checks/run_19g_save_log.txt`).

| Data Panel version | Saved (uploaded) | Content |
|---|---|---|
| 152, Stage 19a | 3 Nov 20:16 (21:29) | geometry: shared lift parts, tray copy, front caster bridge, upper bridge |
| 153, Stage 19b | 4 Nov 02:48 (02:49) | hardware placed and removed, in all three robots that use the shared lift; rigid groups updated |
| 154, Stage 19c | 4 Nov 02:54 (02:56) | the same frame features on the Stage 18 frame |
| 155, Stage 19d | 4 Nov 04:59 (05:03) | review fixes: lower jaw stubs get 3 mm of thread; tab pilots on the servo's 28.0 mm pitch; Ø13 servo-boss relief; P2-right tip relief |
| 156, Stage 19e | 4 Nov 13:23 (13:46) | the servo's way in: the post extension at y 72.5 trimmed by 0.9 mm, in the tray copy and the Stage 18 frame; the upper bridge's front pilots on the screw axis, through the skin |

Scripts, Fusion runners, logs, check outputs and the review are in `mech/robot_v3/stage19_pack_cut/`. Its README also
holds the Fusion repair history of this stage.

## Notes

* **Stage 17** (Decision 1), in detail:
  * **P1 left.** Arm L now carries a 683ZZ, but the Stage 17 frame still has the MR85ZZ pocket and Ø5.3 bore and no Ø5
    boss. The bearing's inner ring has nothing behind it: the upright's face is 1.5 mm away, and inside its Ø8.1 pocket
    and Ø5.3 bore there is no material up to the nyloc at x −23.5.
  * **Lift-servo posts.** They are still 4 mm long with the old pilots. The 8 mm screws stick out 1.2 mm; since 19d they
    sit about 0.05 mm off the old pilots (y 44.5 / 72.5). Its posts were never extended, so it needs no boss relief.
  * **P2 right.** The tip clash (F1) is in its frame too.
  * **Stage 11.** Through the shared part, its controller PCB rear corners are now on M2×6 as well.
* **Notes from the 19e review.** Nothing is broken; these are for the builder and for V2.
  * **Lift-servo front tab pilot.** At its thinnest, the wall between the pilot and the servo's output boss is still
    1.2 mm from the pilot and 1.05 mm from the screw's thread, as after 19d. It is now a flat 1.2 mm plate over the post's full height, where the
    screw's last 1.3 mm of thread sits, so it supports the thread a little less than before (hence "stop when it is
    snug").
  * **Upper-bridge front pilots.** The screw axis is only 1.1 mm from the pad's front face, so the pilot breaks out
    through that face as a slot. The slot is 1.5 mm wide (since Stage 01D/11), or 1.19 mm at the mouth, which since 19e
    reaches the pad's end face with thin lips. About a quarter of the thread has no plastic in front of it. A V2 fix:
    move these two screws back from the face, or thicken the pad's front.
  * **Tab pilot's blind end.** It stops 0.1 mm short of the post's end face. A slicer will open it into a through hole,
    which is harmless: the screw tip ends 1.2 mm before that face.
  * **Printing.** No face that 19e made or trimmed needs support. The steps it left are under 0.2 mm, below one line
    width.
  * **Stage 17.** The upper bridge with the new pilots is also in the Stage 15/17 V-wheel lift robot, which these
    checks don't cover. The Stage 18 iteration has its own upper bridge (Fusion component "Stage 18 Upper bridge +
    carry handle"), so 19e's pilots are not in it.
* **Jaw pads.** They export as empty STEP files, probably because their bodies are hidden. A reviewer rebuilt them from
  the Stage 10 script: they are 7.2 mm apart at +15° and touch nothing else.
* **Not exported or checked here:**
  * the thread of the 4 battery-cradle and 2 rear-ball-saddle screws: neither part is exported, so the check only shows
    that these screws pass the floor (Stage 18 measured 5.8 mm in the same cradle);
  * the sonar, PCBs and cells, which are unchanged;
  * Stage 18's body hardware outside the lift, checked in 18g/18h and unchanged.
* **Fusion notes, short version.** The shared lift (and Stage 11) appears in three robots, and each keeps its own part
  positions. The ball-caster and Stage 18 lifts are at +27.08°; Stage 17's is lowered to −33.6°.
  * All new hardware is placed in all three robots and tied to its part with rigid groups, so it follows the lift and
    jaws when you drag them.
  * A first attempt dragged the Stage 17 and Stage 18 lifts 219 mm sideways. It was undone in 19b, and the ball-caster
    parts are exactly where they were before Stage 19.
  * **The yellow warning** ("Can't resolve some component positions because there are conflicts with assembly
    relationships") sits on the lift's jaw-gear motion link (item 2331) and on Position21–23, 29–44, 46–49, 52 and 53.
    It first shows in the logs right after the old rigid groups were redefined during the 19b repairs, between the 19a
    save (3 Nov 20:16) and the 19b save (4 Nov 02:48) (`checks/run_19b_rgfix4_log.txt`). The health check just before that did not have it, and rolling back before item
    2331 and recomputing did not clear it. So the group repairs are the likely cause, even though each group kept its
    members. The Fusion restart on 4 Nov did not clear it either, and 19e added no warning: after 19e the timeline has
    the same 31 warning items and no errors (`checks/timeline_health_after_19e.txt`).
  * The Snap slot (8–11) and Extrude27 warnings are older and unrelated.
  * The full history (groups repaired, position captures deleted, the harness gotchas) is in the README.
