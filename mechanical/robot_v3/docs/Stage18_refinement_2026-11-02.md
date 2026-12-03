# Stage 18: refinement of the V-wheel version (iteration copy, 2026-11-02 to 11-03)

## Fred's brief

The Stage 18 review asked for:
* enclosed caster (V-wheel) mounts;
* a rear in the front's design language, with a central rear platform that can be added to;
* a lower board.

Fred wanted an evaluation and options before any change, and a separate iteration copy in the same Fusion file. He
approved the plan with "Yes, build it".

He then added the fastener pack rule: "there's no way we are going to buy 3 or 10 screws ... We can only get them in
bulk if we need those specific ones."

## Where it lives

Fusion doc **RoboCore V3 Robot**, root component **"RoboCore V3 – Stage 18 iteration (V-wheel version)"**.
* It sits at world (−451.2, 0, −4.5) mm, beside the untouched Stage 17 V-wheel version.
* Its parts use the V-wheel version's component space (component x = robot xr − 225.6, z = frame z). Every number below
  is in robot frame coordinates.
* All features were appended at the end of the timeline. Fred's own edits were left as they are.

| Version | Content |
|---|---|
| 147 | Stage 18a–18d: iteration copy, frame/bridge rework, rear deck, line sensor from below |
| 148 | Labelled "Stage 18e" by the session that crashed. The reopened timeline held none of its changes, so 18e was redone as 149. |
| 149 | Stage 18e: motor path, rear-nut channels, the other three deck seats, Fred's 3 Nov edits |
| (150) | Stage 18f: Fred's pack rule. Saved locally on 3 Nov 10:35; the 54 MB upload failed on part 10 of 11 (network). |
| (151) | Stage 18g: fixes from the 18f check, saved locally. Fusion uploads 18f and 18g when the network allows. |
| (152) | Stage 18h: fixes from the independent review (see "Independent review") |

* **Scripts and check outputs:** `stage18_refinement/` (see its README).
* **Renders:**
  * `renders/stage18_compare_<view>.png`: Stage 17 on the left, Stage 18g on the right, same orthographic camera.
  * Views: rear, side, top, iso_rear, iso_front, rear_close, side_rear_close, corner_front, corner_rear, underside,
    board_top.
  * The single shots are `renders/stage18_cmp_<view>_{s17,s18}.png`.
  * The lift arm is only posed differently in the two robots.

## What changed

### V-wheel mounts enclosed (option A: body 4.5 mm lower)

The frame, bridge, deck and everything they carry sit 4.5 mm lower. The four V-wheels, both motors and the drive wheels
keep their world height. In frame coordinates the axles therefore rise from z 12.0/12.5 to 16.5 (front) and 17.0
(rear), which encloses the bores.

* **Wheel boxes swept up 4.5 mm** on Fred's faceted profiles (front top z 31.74, rear 32.67).
  * Outer walls are now 4 mm (the old cheek was 2.5 mm).
  * New 1 mm collars at the new axle height; the old collars and bores were cut away first.
* **Axles: M5×25 button head** from outside, head on the outer wall (was M5×20). Bores are Ø5.3.
  * Front nuts sit in hex pockets (8.1 across flats) entered from inside the robot.
  * Rear nuts run in tunnels from inside the rear box.
* **Motor pads raised 4.5 mm** (x ±37.75–40.45, z 40.4–45), with the old insert pockets and nut traps filled. The
  inserts and M3×25 screws moved up with the motors (z 23.6 and 41.4).
* **Line sensor recess filled around the opening**, so the sensor keeps its height above the ground.

### Rear box and expandable deck

* **Side frames extended back to y −84** (x ±34.2–37.8):
  * a 45° end;
  * a motor portal (y −64.5 to −50, z 23.4–41.6);
  * a triangular window;
  * corner fills down to the wheel ribs.
* **Rear face** (y −87 to −84, to z 42): a Warren band of seven triangular windows. The RoboCore Zambia lockup (38.9 ×
  10.5, debossed 0.6) moved here from the handle, and the handle's old lockup was filled.
* **Rear deck**, a separate flat-printed part:
  * 4 mm thick (z 38–42), 68 × 41.8 mm;
  * 21 Ø4.8 holes on an 8 mm Technic/M4 grid;
  * notches for both motors and the XT30 lead;
  * bolted on frame ledges with 4 × M3×10.

### Board 8 mm lower

* **Controller PCB at z 44–45.5** (was 52–53.5), inside the side frames:
  * the front corners sit on new wedges with Ø1.7 pilots;
  * the rear corners sit on new tabs on the bridge.
* **Bridge rework:**
  * pads cut away under the PCB;
  * the handle opening taken down to z 41 for the USB-C plug and the XT30 lead;
  * a switch notch in the right side frame.
* **USB-C plug envelope** (12.4 × 6.5): clears the frame by 23.8 mm, the bridge by 2.6 mm and the deck by 1.6 mm.

### Line sensor in from below

* The floor is opened to the sensor PCB outline (x ±30.3, y 28.85–53.35).
* The sensor goes in from below and seats on the notched upright posts.
* The TCRT sensors sit 3.2 mm above the ground.

### Assembly fixes found by the offline checks

* **cut3:** opens the floor so the line sensor fits at all. It was trapped behind the posts.
* **cut4:** lowers the arch foot beside the motor to z 19.5 (x ±59.4–64.7, y −65.65 to −32) and removes the rear facet
  run-out, so the motor slides in. It also cuts floor channels (z 12.25) that guide the rear M5 nuts into their tunnels.
* **cut8 (18g):** the motor slide-out test still hit the frame from 8 mm of travel on. The cause was a tapered fin
  behind the drive wheel, just outboard of the cut4 strip (x 64.7–72.5, y −35.2 to −32.0, up to z 24.5). The motor
  gearbox (bottom z 20.0) and its can ran into it. The fin is now 9 mm tall (top z 19.5), and the motor slides fully in
  and out (`plots/s18f_motor_path_sections.png`).

### Fred's pack rule (18f) and the fixes from its check (18g)

**Deck.**
* Screws are now M3×10 (were M3×8). The ledges are 4 mm deeper (sloped underside to z 25.05 at the side frame), with
  Ø2.5 pilots to z 29.7, giving 7.6 mm of thread.
* The 18f check splits every screw into head and shank. The deck screw heads (Ø5.7 at xr ±31.75) reached x 34.6 and cut
  0.41 mm³ into the side frames (x 34.2) at all four corners.
  * 18d already had this; it counted any screw overlap with the part it threads into as expected.
* **cut6/cut9:** a Ø6.2 relief round each seat in the side frames. Its floor is 0.7 mm below the seat (z 39.5), so the
  head always lands on the deck. The heads now clear the frame by 0.25 mm.

**Line sensor.**
* Screws are now M3×10 thread-forming from below (were M2×8/M2×10), through the sensor PCB holes.
* The board model's holes are Ø3.2 at **xr ±25.8**, not ±25.5. The old M2 had the slack to hide 0.3 mm; an M3 does not,
  and it sat 0.75 mm³ into the board.
* **join3/cut7:** the old pilots are filled, and Ø6 bosses with Ø2.5 pilots to z 25.3 are cut at ±25.8 (8.3 mm of
  thread). The screws are re-centred on the holes.
* The PCB still met a 0.7 mm sliver of each upright post (x 22.3–23.0, 3.46 mm³). The 18d check had seen it but not
  located it. The M3 heads under the board touched the same sliver. **cut6** widens the post notch to x 21.5; the heads
  now clear by 1.5 mm.

**Controller PCB.**
* The rear corners are now M2×6 (were M2×4), with bridge-tab pilots Ø1.7 that are 5.1 mm deep (4.4 mm of thread). The
  front corners stay M2×6.
* All four screws are centred on the board holes, which sit exactly on the pilots (they were 0.05–0.07 mm off).

**Removed from this version:** 4 × M3×8, 2 × M2×10, 2 × M2×4. The other robots kept theirs; the counts were checked
before and after.

## Fred's edits on 3 Nov (kept as they are)

| Part | Feature | Change |
|---|---|---|
| Bridge | Extrude11 | rear face 0.5 mm thicker (to y −36.0) |
| Frame | Chamfer1 | 2 mm vertical chamfers on the rear-box corners (x ±32.2–34.2, y −84) |
| Frame | Extrude93 | top front of the side frames at y 25–32.6 |
| Deck | Chamfer1 | matching 2 mm rear corner chamfers |
| Deck | Extrude3 | front-right screw seat as a square step open to the edge and the motor notch (x 28.65–34, y −50.3 to −44.5, floor z 40.2), because the round counterbore broke through both edges |
| Deck | Extrude4, Chamfer2 | XT30 notch narrowed to x −15.5 to −5.5, with chamfered corners |
| Deck | Extrude5, Extrude6 | motor notches 2 mm narrower (inner faces at x ±25.5) |

The other three deck seats follow Fred's square step (deck_cut3). The deck still clears the motors by 0.23 mm.

## Hardware in the Stage 18 version

These are bought parts outside the shared lift and gripper, per robot:

| Part | Qty | Where |
|---|---|---|
| ISO 7380 M5×25 button | 4 | V-wheel axles |
| ISO 4032 M5 nut | 4 | V-wheel axles, captive |
| ISO 7380 M3×25 button | 4 | motors to the wall inserts |
| M3 heat-set insert 4 × 5 | 4 | motor pads |
| ISO 7380 M3×10 button | 14 | bridge 4, deck 4, line sensor 2, battery cradle 4 |
| ISO 7045 M2×6 pan | 4 | controller PCB |

That is 34 metal parts. They are in addition to the bought assemblies: 4 V-wheel sets (POM wheel, 2 × 625ZZ, spacer)
and 2 DG01D-E motors (with their own case screws). Everything is on Fred's allowed list.

The shared Stage 10 lift and gripper is unchanged in this stage. It still carries:
* 683ZZ ×9 and MR85ZZ ×1;
* a Ø5 dowel;
* 6 nylocs and 1 plain M3 nut;
* M3×14 ×6, M3×40 ×1 and M3×8 ×1;
* M2×6 ×6, M2×10 ×1 and M2×4 ×1;
* a DIN 9021 washer.

The pack-cutting stage removes the parts that aren't allowed.

## Checks on 18g (offline, CadQuery on the Fusion exports; `stage18_refinement/check_18g_out.txt`)

* **Parts.** One solid each: the frame is 128.04 cm³ (Stage 17: 109.63), the bridge 10.82 and the deck 8.27. Nothing
  sits below the bed plane z 10.5, and the bed contact is 9,847 mm² (Stage 17: 9,159). The deck prints flat on its
  2,113 mm² underside.
* **Fasteners.**
  * Every head is clear and every pilot is aligned.
  * Thread engagement: bridge 6.0 mm, deck 7.6, line sensor 8.3, PCB 4.4, cradle 5.8.
  * The remaining overlaps predate Stage 18 and were already on record:
    * **Motor M3×25 vs the gearbox model:** heads 0.17 mm³, shanks 0.46 mm³ (Stage 09d noted 0.6 mm³ at the hole
      chamfers).
    * **Battery-cradle screws vs the floor:** 8.6 mm³ each. Stage 11 noted these are button heads in countersinks made
      for flat heads.
  * The M2×6 heads sit 0.01 mm into the PCB model's top (the board is 1.51 thick), which is contact.
* **Bought parts.**
  * The line sensor clears the frame. Only the heat-set inserts overlap, as expected (2.5 mm³: OD 4.0 in a 3.9
    pocket).
  * Frame, bridge and deck don't overlap one another.
* **Clearances (mm):**

  | Pair | Gap |
  |---|---|
  | V-wheels | touch only the collars and walls |
  | Motor to frame | 0.21 |
  | Deck to motors | 0.23 |
  | Deck ledge to cradle | 1.39 |
  | Deck ledge to motor | 0.52 |
  | Cells to frame | 1.79 |
  | Bridge M3×10 (z 38.5) to motor | 0.73 |
  | Bridge to motor | 4.16 |

* **Assembly paths** (overlap after the move; 0 means free):
  * The motor slides out along +x by 2–45 mm, free of the frame and of the rear V-wheel set.
  * The front M5 nuts come out of their pockets and lift away.
  * Rear M5 nuts: drop the nut about 16 mm inboard of its final spot, behind the battery cradle, with or without the
    cradle fitted. Then slide it out along the floor channel into its tunnel. A straight drop at the channel is blocked
    by the deeper deck ledge.
  * The deck and the bridge (PCB off) lift straight off.
  * The line sensor drops out downwards.
  * With its axle out, each V-wheel lifts out.
  * With the cradle off, the cells drop out.
* **Mass and balance:** 588 g → 622 g (+34 g). The centre of gravity moves from 12.7 to 9.5 mm ahead of the drive axle,
  and from 34.9 to 31.2 mm above the ground, so it is lower and still ahead of the axle.

## Independent review (3 Nov) and the 18h fixes

Independent agents reviewed 18g against the files: fasteners, printability, assembly, and the check itself plus the
renders. They used shapely sections only, no CAD kernel. A second agent then tried to refute each serious finding. The
assembly and check-logic reviews could not run because the network dropped twice (ENOTFOUND).

| Finding | Severity | Fix (18h) |
|---|---|---|
| Line-sensor PCB seat (post undersides, z 16.3) hung over the opened floor: about 70 mm² per side, 5.8 mm above the bed, held at one end only. It would sag when printed without supports, which breaks the project rule "everything flat, no supports", and it sets the sensor height. | high, confirmed | join5: a rib along each post seat to a riser on the floor in front of the opening turns it into a ~25 mm bridge. The right rib stays at x ≥ 25.0 because two small parts sit on the board's top side at x 21.4–24.8. |
| Right motor's upper insert pocket (z 41.4) had a 0.65 mm roof under the switch notch floor, so pressing the insert could bulge or crack it | medium, confirmed | join4: notch floor raised to z 45 over the insert, clear of the switch (it ends at xr 35.48); roof now 1.65 mm |
| Lower bridge screw hole (Ø3.4 at y −33, z 38.5) sat in a 5 mm truss diagonal: 0.44 mm to the window, head over the window | medium | join4 + cut10: Ø8 pad through each side frame, hole re-cut |
| Lower bridge screws are behind the gearboxes once the motors are in | medium, confirmed | assembly order below; removing the bridge later means taking the motors out. The battery (from below) and the PCB (from above) don't need the bridge off. |
| The switch notch left the right side frame's top chord a 16.65 mm cantilever | medium | join5: a vertical web behind the notch (y −11.9 to −10.4) makes it a bridge again |
| M5 nut pockets and tunnels were 8.1 across flats for an 8.0 nut: 0.05 mm a side, and printed horizontal holes come out undersize | medium | cut10: 8.4 across flats |
| Battery cradle screws threaded into the floor's Ø2.5 holes (since Stage 01D) as well as the cradle, so they could not clamp | low, pre-existing | cut10: Ø3.4 clearance through the floor. The ball-caster tray copy has the same holes; fixed in the pack-cutting stage. |
| First-layer slivers (0.4 / 0.2 mm) at the ends of the floor opening | low | cut10: trimmed |

**Left as they are, all low:**
* **Deck:** the front deck-ledge pilot walls are 1.15 mm. The deck screw holes are 0.55 mm from the deck edge, and the
  side frames hold the deck if that sliver chips. The front deck screw heads are about 0.2–0.36 mm from the motor can.
* **Bridge:** the upper bridge pilot wall is 1.35 mm.
* **Bridges in the print:** the Warren rear face has two windows that bridge 12–14 mm, and the motor portal roof
  bridges 14.5 mm with 0.70 mm to the can.
* **M5 axle bores:** Ø5.3, horizontal, with no teardrop. Drill them to Ø5.3 after printing.
* **Fin near Fred's Extrude93:** cut1 left a 0.5 mm fin at x ±34.2–34.7, y 25–31. Fred, please check whether your
  Extrude93 removes it.
* **What the check can't see:** walls, head bearing and tool access. The next check should add a wall pass, a
  tool-path sweep and an overhang test.

## Assembly order

1. Press the 4 heat-set inserts into the motor pads.
2. Fit the V-wheels:
   * Front: put each nut into its pocket from inside.
   * Rear: drop each nut in about 16 mm inboard, slide it out along the floor channel into the tunnel.
   * Then push each M5×25 from outside through the wall, collar, wheel, collar and rib into its nut.
3. Upper bridge: 4 × M3×10 from outside. **The lower pair (z 38.5) must go in before the motors**; afterwards the
   gearbox sits in front of them.
4. Motors (drive wheels off): slide each one in along −x, can first through the side-frame portal. Fix it with 2 ×
   M3×25 from the wheel side into the inserts.
5. Battery cradle with the cells: 4 × M3×10 from below.
6. Line sensor from below: 2 × M3×10 through its holes into the bosses.
7. Controller PCB onto the front wedges and the rear bridge tabs: 4 × M2×6.
8. Rear deck: 4 × M3×10 into the ledges.
9. Drive wheels: press-fit on the motor shafts.
10. The lift and gripper as before.

## Notes

* **Firmware:** the lift floor limit should move from −50° to about −44°. The body is 4.5 mm lower, so at −50° the jaws
  would reach 4.5 mm below the old floor pose. This comes from the link geometry and has not been swept in Fusion.
* **Timeline warnings:** removing the old screws leaves two warnings. "RG Stage 18 iteration …" reports missing operands
  (the deleted screws), and "Position45" is an empty snapshot. Geometry is unaffected. Clearing them means editing early
  timeline items and recomputing about 250 features, so they were left.
* **Future option:** a sensor PCB narrower than the gap between the upright posts (about 44 mm instead of 60) could go
  in from above, with no floor opening.
* **Upload:** the 18f and 18g saves sit in Fusion's upload queue (Q folder). Keep Fusion open until both show up as
  versions 150 and 151. If the Job Status shows a failed upload, Retry resends it.
