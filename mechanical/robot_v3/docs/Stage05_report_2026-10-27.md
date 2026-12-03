# RoboCore V2 — Stage 05: Electronics Mounting and Cable Management (2026-10-27)

Fusion document **RoboCore V3 Robot**. Saves: "Stage 05 checkpoint: before the electronics mounting and cable management
work" (timeline 1405) → "Stage 05 build (before validation)" → **"Stage 05 final: controller board on four chord tabs
(M2 thread-forming), tie slots; board visible; validated"** (timeline 1441).

Status: **PASS.** The controller board (real imported hardware, not a placeholder) now has a mount; the line sensor
already had one; cable routing is a documented proposal, not verified wiring. The board is now *visible* in the model.

---

## 1. Hardware found (imported models vs placeholders)

| Item | Status | Facts |
|---|---|---|
| Controller PCB `RoboCore_V2:1` | **real** KiCad import (occurrence z offset 52 mm), was hidden | PCB 68 × 60 × 1.5 at x ±34, y ±30, z 52.0..53.5; side notches to |x| 28.5 for y −9.5..5; corner notches; four **M2 holes Ø2.2** (KiCad H101–H104) at (−30.5, 26.65), (30.6, 26.25), (−30.95, −26.8), (30.85, −26.95). KiCad → Fusion: x = kx − 136.3, y = 91.55 − ky |
| Connectors (KiCad refs) | real | USB-C J101 rear edge centre (x ±4.5, y −30..−22, z 52.7..56.8, facing −y); XT30UPB J102 vertical at x −16.5..−6.3, y −28.8..−23.7, to z 64.3; MOTOR_1/2 JST-SH 6p top-entry at x ±(19.3..27.3), y 17.8..21.4; Qwiic JST-SH 4p at x 29.4..33, y 16.6..22.6; SERVO_1..4 1×3 headers at |x| 25.3..27.9, y −10.5..5.9; LINE_FOLLOWER 1×5 at x 13.9..26.6, y −27..−24.5; ULTRASONIC 1×4 at x −28.1..−17.9, y −27..−24.5; EXPANSION_A/B 1×14 sockets at |x| 12.4..15; ON/OFF slide switch at the right edge y −22..−13; RESET/BOOT/USER buttons |
| Underside | | header and socket pins protrude to z 50.5 (1.5 mm below the PCB); XT30 pins to 51.6 — the board cannot lie on a full surface, only on corner tabs |
| Line sensor `RoboCore_LineSensor:1` | real, visible | PCB 60 × 24 × 1.5 at y 29.1..53.1, z 10.5..12.0, captured in a floor recess (60 × 24 from below, 44 × 22 window above); PCB holes Ø3.2 at (±25.8, 40.1); floor slots 4.5 × 2 at (±24.75, 40); JST-SH 5p socket on top at (10, 34), pointing up; three TCRT5000 to z 3.4 |
| Ultrasonic HC-SR04 | real model, hidden | at the nose y 62.6..69.8, z 47..81; its housing is a separate document, not re-fitted; header behind the PCB |
| Battery terminals | **provisional** | vendor `BatteryCaseSpring` bodies in the cradle's contact walls (rear y −72, front y 17, z 17..32); no leads modelled |
| Motor connectors | real | DG01D-E encoder boards at the motors' rear ends (y −54.6..−52.8), **JST-PH 6p** at x ±(35.9..44.1), y −57.9..−54.6, z 20..36, facing −y |
| Servo | real | MG90S cable stub exits at x ≈ −13, y 69..72, z 77 |
| Previous PCB mounting points | none | V3 "board pads" were removed by hand earlier; the chords' inner faces (x ±34.25) are 0.25 mm from the PCB edges |

## 2. Controller placement (kept where it is)

The board stays at its imported position: on top of the chassis between the side frames, z 52 (chord tops are 52.0).
Visible from above (nothing above z 56 inside its footprint), USB-C reachable from the rear (plug envelope x ±6,
y −52..−30, z 50.5..58.5 probed empty), XT30 and all headers top-entry, 8–10 mm clear channel under the board above the
upper bridge (z 41, pads 48) and the cells (z 33.7). No hardware was moved.

## 3. New mechanical features (all on the Tray, append-only, "Stage 05 …")

| Feature | Geometry |
|---|---|
| Board tab FL / FR | box x ±(27.5..34.6), y 18..31, z 46..52, fused to the chord's inner face where the chord is full (y ≤ 24); 7 mm forward cantilever to the hole |
| Board tab RL / RR | box x ±(28.5..34.6), y −31.3..−22.3, z 48.5..52 (3.5 mm: the upper-bridge pads sit at z 48 underneath; inner edge at |x| 28.5 keeps 1.4 mm to the ULTRASONIC header pins) |
| M2 pilots | Ø1.7 through each tab at the PCB hole positions (thread-forming M2) |
| Cable-tie slots | 1.6 × 3.6 through each tab at its free end (front tabs y 19..22.6, rear tabs y −24.6..−23.0) |
| Tray volume | 81.337 → 82.603 cm³ (+1.27 cm³, +1.6 g) |

Nothing else was added: no platform, no walls, no clips. The side frames, uprights, servo bridge, cradle, casters,
motors and wheels are untouched.

## 4. Proposed cable routing (`renders/stage05_routing.png`) — mechanical paths only, wiring not verified

| Cable | Proposed path | Features used |
|---|---|---|
| Motor 1/2 (JST-PH at the motor rear → JST-SH MOTOR_1/2 at the front corners) | from the encoder connector (±40, −58, z 30) inboard past the rear post, forward **under the board** at x ±24, z 44..50, up at the front edge, plug down | tie slot in the front tabs |
| Line sensor (5p socket at (10, 34) pointing up → LINE 1×5 at the rear right) | up from the floor, under the board's front edge, rearward at x ≈ 18..20, up at the rear edge | tie slot in tab RR |
| Ultrasonic (nose → ULTRA 1×4 rear left) | down the nose behind the servo bridge plate, under the board on the left at x ≈ −25, up at the rear edge | tie slot in tab RL |
| Shoulder servo (exit at (−13, 70, 77) → SERVO_1 at (−26.6, −9..−4)) | down past the servo bridge, over the board's front-left corner, along the left edge on top | tie slot in tab FL |
| Battery (contact walls → XT30 at (−11, −26), plug from above) | rear lead straight up behind the board edge; front lead rearward under the board on the left | tie slot in tab RL |

Kept away from: wheel shafts (y 0, |x| > 60), the arm sweep (y > 38, z > 55), the servo horn (x > 11, y 60..80).

## 5. Validation

| Check | Result |
|---|---|
| PCB mounting compatibility | all four pilots open under the PCB holes; PCB rests on the tabs (min distance 0.000, no overlap) |
| Connector / USB accessibility | USB-C envelope empty; XT30, servo, sensor and motor connectors all top-entry and uncovered |
| Clearance for components | header/socket pins to the tray ≥ 1.38 mm (ULTRASONIC 1×4 vs tab RL), XT30 12 mm; rear tabs 0.2 mm above the upper-bridge pads |
| Wire routing feasibility | continuous 8–10 mm channel under the board from the rear edge to the front edge on both sides and the centre; paths drawn, lengths and connector orientations not verified |
| Mechanical interference | only the known motor-shaft / wheel-bore touch, with the board visible and included |
| Servo and arm motion | hidden arm swept −35.7..85°: ≥ 35 mm from the PCB |
| Battery accessibility | with the upper bridge off, each cell tilted 30/45/60° about its front-bottom edge stays ≥ 21 mm from the PCB → cells come out without removing the board |
| Assembly / maintenance | board: 4 × M2 from above; cables tie to the tab slots; bridge, board and casters each come off with their own screws |
| FDM printability | tabs print with the tray (flat), no overhangs beyond 7 mm horizontal tabs on a 4 mm chord (print the tray floor-down as before) |
| Chassis consistency | tabs are chord-level extensions, no new walls or platforms; 7 timeline warnings (= baseline) |

## 6. Printability and assembly review

Tray prints as before (floor down); the rear tabs are 3.5 mm bridges over the pad region, fine in PETG. Assembly order:
cradle and bridge screws, side-frame bridge screws, servo bridge, then the board last (its connectors face up, the
cables are dressed under it first), then the four M2 screws. Removal is the reverse; the board can stay in place for a
battery change.

## 7. Fasteners (not modelled; McMaster insert is a UI dialog)

| Qty | Item | Where |
|---|---|---|
| 4 | M2 × 6 thread-forming screw for plastic (e.g. McMaster 96817A208, verify) | PCB → tabs |
| 2 | M2 × 6 (sensor Ø3.2 holes vs 2 mm floor slots — see unresolved) | line sensor → floor |
| 4–6 | 2.5 mm cable ties | tab slots |

## 8. Unresolved

1. **Connector families differ**: the motors carry JST-PH 2.0 mm 6-pin plugs, the board has JST-SH 1.0 mm 6-pin
   sockets → a PH-to-SH 6-wire adapter cable per motor is needed (not modelled). Line sensor (JST-SH 5p) → 1×5 pin
   header needs an SH-to-DuPont cable; HC-SR04 → 1×4 DuPont.
2. The line-sensor floor slots are 2 mm wide while the sensor PCB holes are Ø3.2: M2 screws with washers, or open the
   floor slots to Ø3.2 for M3 — your call (floor untouched this stage).
3. Battery contacts and leads are still the provisional vendor springs; the XT30 lead lengths are unknown.
4. Rear tabs sit 0.2 mm above the upper-bridge pads: fine, but a printed bridge that comes out 0.3 mm tall will touch
   them (harmless contact, not a clamp).
5. Ultrasonic housing (separate document) still to be re-fitted to the nose; its cable path assumes an exit at the
   housing's rear.
6. The HC-SR04 occurrence remains hidden; the controller board is now shown — hide it again if you prefer the older
   view state.

## 9. Files

- Views: `renders/stage05_{iso,rear_iso,top,board_closeup,tab_FR,tab_RR,rear_usb,under_board}.png`, routing diagram
  `renders/stage05_routing.png`.
- Scripts `stage05/`: `s5_inspect.py`, `s5_probe.py`, `s5_pcbmap.py` (read-only), `s5_build.py`, `s5_validate.py`,
  `s5_routing.py`; results `s5_validate_results.txt`, `s5_inspect_results.txt`.
