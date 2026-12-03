# Stage 21: cable plan for the Stage 18 V-wheel robot, V2.0 board (2026-11-24)

Fred: "We need to model the cables to see how every thing connects".

Decisions:
- Fusion's connection was stuck, so this was prepared **offline**: the wiring plan plus a Fusion script, ready to run.
- **V2.0 board**, the ones we have.
- The **new holder's contacts go into our printed cradle**.
- **Stage 18 V-wheel robot first.**

![wiring diagram](../renders/stage21_wiring_diagram.png)

![routes](../renders/stage21_harness_views.png)

## Parts update (the same day)

**Motors: the blue metal-gear DG01D-E (SparkFun ROB-16413) is a drop-in.** SparkFun's drawings for it and for the red
XRP motor (ROB-24053) are identical:
- 79.95 mm long;
- mounting holes Ø3.08;
- shaft Ø5.40 with 3.70 mm flats;
- 18.75 mm gearbox;
- the same 26 × 22 mm encoder board with the pins G, H1, H2, V, M+, M−.

The chassis doesn't change. It is slower, though: 90 rpm at 4.5 V against 140 rpm, so the speed settings in the firmware
need checking. Errata E-015 already records that the motors on the bench are ROB-16413.

**Cells: Samsung ICR18650-26F** (Samsung's sheet):
- Ø18.40 mm max, 65.00 mm long max, 47.0 g max;
- 2600 mAh;
- 5.2 A maximum discharge.

The cells in the CAD are the 65.8 mm vendor model, so the cradle redesign uses 65.0. A genuine 26F weighs about 46–47 g;
much lighter ones are fakes.

**New holder: a 3 × 18650 holder with pins for a circuit board.**
- Rolled C-shaped spring contacts at one end, flat contacts at the other.
- Each contact's pin comes out through the floor, so the cells can be wired in parallel.
- The contacts go into our cradle. **To design the pockets, these measurements are needed** (calipers, or a photo with a
  ruler):
  1. **C-spring contact:** strip width, height and thickness; how far it sticks out from its wall when free, and with a
     cell fitted; how it's held in the holder (slot or tab size); pin length and diameter.
  2. **Flat contact:** width, height and thickness; any dimple; how it's held; the pin.
  3. **Holder:** the inside length between the two contact faces, with no cell fitted and with one fitted.

**From order 261117DJ/JGD** (on the way):
- the 3-channel TCRT5000 module (67 × 27 × 10 mm, pins VCC, L, C, R, GND, with a 5-wire DuPont lead);
- the 1S 5 A protection board (B− and B+ pads at the ends, P− and P+ in the middle, as the Stage 20 placeholder).

## Cable schedule

All positions are in the Stage 18 robot's body coordinates. Lengths are routed along the plan, plus 2 × 10 mm into the
plugs; C7 also includes the lift's service loop.

| # | From | To (board) | Wires | Plugs | Routed / needed | Buy or make | Cable |
|---|---|---|---|---|---|---|---|
| C1 | left motor encoder board | J301 MOTOR 1 | 6 × 28 AWG | PH 2.0 6-pin ↔ SH 1.0 6-pin | 123 / 143 mm | 150 mm SH-to-PH lead, **reversed** | **crossed** |
| C2 | right motor encoder board | J302 MOTOR 2 | 6 × 28 AWG | PH 2.0 6-pin ↔ SH 1.0 6-pin | 125 / 145 mm | 150 mm SH-to-PH lead, **reversed** | **crossed** |
| C3 | protection board P+ / P− | J102 XT30 | 2 × 20 AWG silicone | soldered ↔ XT30 **female** | 82 / 102 mm | XT30 female pigtail, cut to about 110 mm | straight |
| C4 | rear cell contacts (−) | protection board B− | 1 × 20 AWG black | soldered | 14 / 34 mm | wire, or the board's nickel tab | — |
| C5 | front cell contacts (+) | protection board B+ | 1 × 20 AWG red | soldered | 106 / 126 mm | wire, 150 mm | — |
| C6 | lift MG90S | J401 SERVO 1 | servo lead | DuPont 3-pin | 57 / 77 mm | its own 250 mm lead (tie up the rest) | straight |
| C7 | gripper MG90S | J402 SERVO 2 | servo lead | DuPont 3-pin | 191 / 251 mm | own lead **+ a 150 mm servo extension** | straight |
| C8 | HC-SR04P | J403 ULTRASONIC | 4 × DuPont | 1×4 ↔ 1×4 | 86 / 106 mm | 4 female-female jumpers, 150 mm | straight |
| C9 | TCRT5000 3-channel module | J404 LINE | 5 × DuPont | 1×5 ↔ 1×5 | 118 / 138 mm | the module's own 5-wire lead, **re-pinned** | **crossed** |

### Pin maps (device → board)

- **C1, C2 (errata E-015 on V2.0):** board pin k goes to motor pin 7 − k.
  - Board pins: 1 M+, 2 M−, 3 3V3, 4 ENC A, 5 ENC B, 6 GND.
  - Motor pins: 1 M+, 2 M−, 3 V, 4 H1, 5 H2, 6 G.
  - Check with the plug out: the motor coil (a few ohms) must read between **board** pins 1 and 2.
- **C3:** P+ → BATT+ (red), P− → BATT− (black). On these boards P+ is usually B+ passed straight through, and the
  protection switches the minus side.
- **C6, C7:** orange → IO pin (pin 1), red → 5.5 V, brown → GND (pin 3, at the rear end of the header).
  - Proposal: **SERVO 1 = lift, SERVO 2 = gripper**. The firmware and IDE examples should use the same numbers.
- **C8:** VCC → 3V3, TRIG → TRIG (IO40), ECHO → ECHO (IO41), GND → GND. Straight. It must be the **3.3 V HC-SR04P**.
- **C9:** module VCC → 1 (3V3), **GND → 2 (GND)**, L → 3 (IO7), C → 4 (IO10), R → 5 (IO2).
  - A straight lead would put GND on IO7, so move the wires in the board-end housing.
  - This answers errata E-009.

**Battery wiring:** the 3 cells must be in **parallel (1S3P, 3.7 V)**. In series they make 11.1 V, which destroys the
V2.0 board's 1S input.

**Protection:** on V2.0 the 5 A protection board is required (errata E-001). E-001 recommends 8 A or more, so a long
double stall can trip the 5 A board, which is safe. V2.1 has the protection on the board.

## Where it gets tight (checked against the exported geometry)

**The rear, under the deck.**
- Between the cradle top (z 33.7 over the cells, 33 over the end blocks) and the deck (z 38) there's only 4.3 mm.
- C1, C2, C3 and C5 run there side by side, and none of them cross.
- The deck's motor notches are open only for |x| > 25.5. The motor plugs' wires leave inwards, so they run forward under
  the deck.

**Over the bridge bar, under the board.**
- The bridge bar's top is at z 41.0 and the board's underside at z 44, so the slot is 3 mm.
- Under the board's rear strip, the pins of the ultrasonic and line headers, the XT30 and the USB-C tabs stick out.
- So the cables pass only in the pin-free gaps:

  | Cable | x | Gap |
  |---|---|---|
  | C1 | −16.6 | −18 to −15.2 |
  | C5 | 7 | 4.8 to 13.9 |
  | C2 | 12 | 4.8 to 13.9 |

- **Lay the motor wires flat here.** The model shows them as a 2.2 mm round bundle, with 0.2–0.4 mm to spare.

**The battery lead (C3)** goes up through Fred's XT30 notch in the deck (x −15 to −5, y −47.8 to −41.8), over the bar
into the handle window, and down onto the XT30.

**The front.**
- A frame crossbar ties the uprights together at y 38–49, z 49–55.
- The sonar lead (C8) and the line lead (C9) pass under it.
- The lift-servo lead (C6) goes over the tower.
- The gripper lead (C7) follows the outside of the right lift arm and comes down outside the right upright. Tie it to the
  arm, with a loop at the shoulder (P1), so the lift can travel −50 to +40°.

**Checks:**
- Every route clears the frame, deck, bridge, cradle, protection board, board, motors and lift parts.
- The tightest gaps are 0.2–0.4 mm, in the slot over the bridge bar.
- No two cables come within 1.8 mm of each other.
- Every mating plug fits above its board connector.

**Accuracy of the ends:**

| Ends | Accuracy |
|---|---|
| Board connectors (from the V2.0 KiCad file) | exact |
| Motor plugs | ±1 mm (measured on the Stage 18 model on 17 Nov) |
| Protection board | ±2 mm |
| Lift-servo lead | ±5 mm |
| Sonar pins | ±5 mm |
| Gripper servo | ±10 mm |
| TCRT5000 module | **proposal only**: its mount isn't designed |

## Still to do

1. **Fusion:** restart Fusion, reconnect "fusion" in /mcp, then run `stage21_cables/c21_fusion_build.py`:
   - `step_check` first, to read the real part positions and correct any end that's off;
   - then `step_build` and `step_save`.
2. **Cradle contacts:** pockets for the C-spring and flat contacts, Samsung 65.0 mm cells, wire slots for C4 and C5, and
   the parallel bus. This needs Fred's measurements first.
3. **TCRT5000 mount:** the module is 67 × 27, wider than the old sensor opening (60.6 × 24.5).
4. **Firmware and IDE:** the slower blue motors; servo numbers SERVO 1 = lift, SERVO 2 = gripper.

## Files

`stage21_cables/`:

| File | What it does |
|---|---|
| `c21_harness.py` | the plan, routes and checks; writes `c21_harness.json` |
| `c21_scene.py` | the offline geometry |
| `c21_plugcheck.py` | plug fits above the board connectors |
| `c21_sections.py` / `c21_probe.py` | sections and probes |
| `c21_preview.py` | the pictures |
| `c21_fusion_build.py` | the Fusion builder, not run yet |

Pictures: `renders/stage21_*`.

## Built in Fusion (2026-11-25)

After Fred restarted Fusion and reconnected it, the plan was built into **"RoboCore V3 Robot"** as the new component
**"Stage 21 Cables (V2.0 harness, planned routes)"** inside the Stage 18 iteration.
- Timeline 3725 → 3744: the component, then one sketch and one pipe body per cable, C1 to C9.
- Nothing existing was touched, and every item is healthy.
- Saved as **"Stage 21: cable harness C1-C9 for the V2.0 board, planned routes (Stage 18 iteration)"**.

![Fusion view](../renders/stage21_fusion_view.png)

**What changed against the plan of the 24th:**
- **Gripper lead (C7):** the live model puts the gripper servo at y 133–161, from its tab screws, so the lead now starts
  at the far end (10, 160, 140). It's 200 mm routed and still needs the 150 mm extension.
- **Smoothed routes:**
  - Fusion's pipe refuses a bend tighter than the cable's own radius; the first try failed on C3's hairpin onto the XT30.
  - Every route is now rounded by corner cutting (`chaikin()` + `path()` in `c21_harness.py`) and handed to Fusion as a
    dense path (points at least 1.5 mm apart).
  - A 0.14 mm end segment had kinked C7's spline; points under 1.5 mm apart are no longer kept.
  - Tightest bends: C3 2.7 mm, the others 3.5 mm or more.
  - Clearances: still all positive (smallest 0.1 mm); cables at least 1.2 mm apart.
- **Checks in the live model:** the board (x ±34, y ±30, z 44–45.5), the motors, the cradle and the protection board are
  where the plan assumed.
- **Found:** the HC-SR04 instance of the Stage 18 iteration sits about 250 mm away, near the ball-caster robot and under
  its floor. C8 starts from the housing as designed. The sensor itself wasn't moved, because moving parts needs a position
  capture and that fails in this design. Fred can drag it back, or it can be re-placed in a later stage.
- **Not modelled:** the plug housings. The cables end where the wires leave each plug (DuPont tops at z 62, SH plugs at
  z 50.5, XT30 at z 64).

## Stage 21b: JST motor leads wire by wire (built 2026-11-25)

Saved in Fusion as **"Stage 21b: JST motor leads wire by wire (PH 2.0 to SH 1.0, reversed), C5 re-routed"** (timeline 3725 → 3766, all healthy).

- New component in the Stage 18 iteration: **Stage 21b JST motor leads (PH 2.0 to SH 1.0, reversed)**: per motor a PHR-6 plug body on the encoder header, a SHR-06V-S plug body in J301 / J302, and six Ø0.8 mm wires (28 AWG) coloured by the motor signal they carry: M+ red, M- black, V (3V3) orange, H1 yellow, H2 green, G blue.
- Wired reversed for the V2.0 board (E-015): board pin k ↔ motor pin 7−k. The leads run as a flat ribbon (0.9 mm pitch). The lane order is set at the motor end, so the reversal needs no twist.
- The old single C1/C2 tubes and their sketches were removed. C5 was rebuilt on its new route (moved inboard to make room for the C2 ribbon).
- Source: `stage21_cables/c21_jst.py` → `c21_jst.json`. Fusion steps: `c21_jst_fusion.py` (prune, c5, jst, reset_wires, verify, save).
- Checks run on the curve Fusion actually builds (an interpolating cubic through the points): bends ≥ 0.52 mm (wire radius 0.4), off the designed path ≤ 0.19 mm, wire surface to parts ≥ 0.09 mm (deck, right PH exit), plugs clear of all parts. Neighbouring wires overlap by up to 0.13 mm in the fan-out within ~5 mm of each motor plug, where real wires squeeze.
- Lesson: the first try fed Fusion dense, unevenly spaced points (0.7–1.4 mm). Its fitted spline overshot to a 0.29 mm bend, and C1 wire 3 failed with ASM_SELF_INTER. Points evenly spaced along the arc (1.0–1.25 mm) fixed it.
- Wire lengths: left lead 135–156 mm, right lead 130–140 mm, so a stock 150 mm PH-to-SH lead (re-pinned reversed) is enough on the right. The left needs ~160 mm, or a 200 mm lead.
- Assumption to check on the real motor: motor pin 1 is at the top of the PH header (`PIN1_TOP`).
- Picture: `renders/stage21b_jst_leads_fusion.png`.

## Stage 21c: servo and sensor leads wire by wire (built 2026-11-25)

Saved in Fusion as **"Stage 21c: servo and sensor leads wire by wire (DuPont housings, C9 GND crossed), C6-C9 tubes replaced"** (timeline 3790, all healthy). New component in the Stage 18 iteration: **Stage 21c servo and sensor leads wire by wire (DuPont)**: 7 black DuPont housings and 15 wires. The single C6–C9 tubes and their sketches were removed. C3, C4 and C5 stay as tubes (they are single wires anyway).

| Lead | Wires | Board end | Device end | Length |
|---|---|---|---|---|
| C6 lift servo | 3 × d 1.0 ribbon (orange signal, red +, brown GND), on edge | DuPont 1x3 on J401, pin 1 (signal) at the front | leaves the servo case as a ribbon | 67 mm |
| C7 gripper servo | same | DuPont 1x3 on J402 | servo case; inline DuPont pair (lead → 150 mm extension) on the straight run along the right lift arm | 211 mm |
| C8 ultrasonic | 4 × d 1.2 jumpers (VCC red, TRIG yellow, ECHO green, GND black), straight | DuPont 1x4 on J403 | DuPont 1x4 on the HC-SR04P header | 100 mm |
| C9 line sensor | 5 × d 1.2 (VCC red, L white, C yellow, R blue, GND black) | DuPont 1x5 on J404 | DuPont 1x5 on the module | 135–142 mm |

- **C9 is crossed (E-009):** module GND (wire 5) lifts out of the ribbon and crosses over L, C and R into board pin 2. The other four keep their order (VCC → 1, L → 3, C → 4, R → 5).
- **All leads drop vertically into their housings.** Each ends with a 7 mm level run, then a 10 mm drop (14 mm for C9). The ribbon width lines up with the header's pin row, so the servo ribbons stand on edge.
- **C9 rerouted** inboard of the tube route, at x 11, z 47.6. It passes under the frame's front crossbar (y 39–44, z ≥ 50), which leaves room for the C2 motor lead beside it. The module end moved 1.5 mm back; the TCRT5000 mount is still a proposal.
- **Checks** run on the curve Fusion builds:
  - Bends ≥ 0.95 mm.
  - Off the designed path ≤ 0.16 mm.
  - Housings clear of all parts.
  - Closest approaches: C9 to the frame crossbar 0.24 mm; C8 to the C1 motor lead 0.88 mm; C8 to the PCB 1.52 mm; C7 to the lift arm 1.29 mm.
  - Only overlap: C9's R and GND wires, 0.17 mm, where GND leaves the ribbon.
- **Not modelled:** the parts on the board (ESP32 module, headers) are not in the offline scene, so clearance over the PCB counts only the bare board. The C7 service loop at the shoulder is not modelled; the lead is shown at the +27° pose. The device-end housing angles are approximate.
- Source: `stage21_cables/c21_wires.py` → `c21_wires.json`. Fusion steps: `c21_jst_fusion.py` (`step_prune_c6_c9`, `step_wires`, `step_verify`).
- Picture: `renders/stage21c_servo_sensor_leads_fusion.png`.

### Stage 21c fix: servo leads from the MG90S wire stubs (2026-11-25)

Fred: the servo cables were placed wrongly. Each MG90S model has its own short wire stub on the side, and that's where the leads must connect. `stage21_cables/c21_servo_probe.py` (read-only) measured the stubs in the live model:

- **Lift servo:** stub at x −1.33, pointing forward (+y) and ending at y 72.40. Wires stacked vertically: yellow z 78.20, red 77.00, brown 75.80.
- **Gripper servo:** stub at z 140.03, pointing back (−y) and ending at y 133.36. Wires side by side: yellow x 8.80, red 10.00, brown 11.20.
- Both are Ø1.2 mm at 1.2 mm pitch.

The probe also exported the servo cases and the whole lift tray (`work/servo_*.obj`, `work/tray.obj`), which now replace the older lift mesh in the clearance check.

- **C6 (96 mm):** leaves the stub forward and loops round the servo's bottom face at x −10 (case at x ≥ −6.3, tower top below z 68). It runs back to J401 and turns 160° along the way so the signal wire lands on pin 1. Clearances: frame 0.64 mm, servo case 1.36 mm, tray 7.7 mm.
- **C7 (192 mm):** leaves the stub backwards over the gripper head and makes its quarter turn (flat → on edge) there. It then follows the right lift arm to J402. Clearances: arm 1.15 mm, servo case 1.34 mm. The inline extension plug stands on edge beside the arm.
- Wires are now Ø1.2 mm in the model's stub colours (yellow signal, red +, brown GND).
- **Length:** C7 now needs 192 mm routed plus a ~40 mm service loop ≈ 232 mm. The MG90S factory lead (~250 mm) may reach without the 150 mm extension; check on the real robot. The model keeps the extension plug.
- Saved as **"Stage 21c fix: servo leads start at the MG90S wire stubs (C6 forward + round the servo, C7 back over the head)"** (timeline 3790, all healthy).
- Pictures: `renders/stage21c_fix_lift_servo_outlet.png`, `renders/stage21c_fix_lift_servo_lead.png`, `renders/stage21c_fix_gripper_servo_outlet.png`.
