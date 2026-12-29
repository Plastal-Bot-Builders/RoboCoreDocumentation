# Drive commands for the wheel-leg robot: a proposal

**Status: proposal, 9 December 2026; first board version 14 December 2026.** The simulated robot inside the app
(`web/js/simrobot.js`) understands it, and so does `firmware/v2_bringup` 1.6 (`wheel_leg.h`), which runs the
MuJoCo simulation's reference balance controller on the board (built and checked on the computer, not yet loaded or
tried on the robot). 1.6 also has the board-only additions marked **1.6** below.

It **adds** to the twin protocol (`RoboCore_V2/docs/RoboCore_V2_twin_protocol.md`, firmware `v2_bringup`). No existing
command or message changes. For the board work (which owns the protocol) and the machine learning work (which owns the balance policy)
to accept, change or replace.

## How the app knows a robot can drive

`hello` gains one optional field:

```json
{"type":"hello","board":"RoboCore V2","fw":"...","mac":"...","rate_hz":50,"caps":["drive"]}
```

- `"drive"` in `caps`: the robot has the commands below. Without it the app shows the Drive screen as not available.
- `"sim"` in `caps`: it is the simulator, which also has the two pretend commands at the end.
- `"bench"` (**1.6**): it has `bench on|off`, wheels in the air with no balancing.
- `"wiring"` (**1.6**): it balances by itself, so the app sends it its wiring settings (`wheels`, `hips`, `level`).

## Commands (app to robot)

| Command | Meaning |
|---|---|
| `balance on` | Stand up and balance. Refused while already balancing. |
| `balance off` | Park: stop, lower the body to the bottom, then cut the motors so the robot rests on its tail skid. |
| `drive V W H` | The wish while balancing. `V` forward speed in m/s (−0.3 to 0.3). `W` turn rate in rad/s, **+ is left** (−2 to 2). `H` hip angle in degrees, **+ lifts the body** (−38 to 38; +20 is the standing height). |
| `stop` | As today: everything off at once. A balancing robot drops onto its tail skid. |
| `bench on` / `bench off` (**1.6**) | Wheels in the air: `drive` then turns the wheels at the speeds that `V` and `W` would give, and moves both hips to `H`, with no balancing. A wheel that turns hard against its push for 0.3 s stops everything (its encoder setting is wrong) with a `stopped` event. |
| `wheels LM LREV LFLIP RM RREV RFLIP COUNTS` (**1.6**) | The app's wheel settings: motor number, reversed (1/0), encoder flipped (1/0) for the left then the right wheel, and counts per wheel turn. Refused while driving. |
| `hips LS LREV LCENTRE RS RREV RCENTRE USPERDEG` (**1.6**) | The app's hip settings: servo, reversed, centre pulse (µs) for each side, and µs per degree. Refused while driving. |
| `level PITCH` (**1.6**) | What the board reads (degrees) when the body sits level; taken off its pitch. |
| `tune` / `tune NAME VALUE` (**1.6**) | Lists or changes the balance numbers without new firmware: `k0`–`k3` (LQR gains), `kt`, `w0` (motor torque at full duty, no-load speed), `kyaw`, `kiyaw`, `diff`, `xerr`, `dead` (dead-band duty), `benchkp`, `akp` (motion-filter gain while driving), `leanon`. The answer is one `{"type":"tune",...}` line. |

Rules:

- The app sends `drive` 10 times a second. If the robot hears none for **400 ms** it sets speed and turn to zero and
  keeps balancing where it is. The existing 1.5 s Wi-Fi lease still turns everything off when the app is gone.
- A good `drive` gets **no ack** (there are 10 a second). A refused one gets
  `{"type":"ack","cmd":"drive","ok":false,"msg":"..."}`, at most once a second.
- Values past the limits are held at the limits. The robot ramps to them itself (0.5 m/s², 5 rad/s², 34 °/s on the hips).
- `motor` and `servo` are refused while balancing (`"Not while balancing"`; 1.6 says `"Not while driving"`, and also
  refuses `decay` and the long serial tests then).
- **1.6**: `balance on` answers `{"type":"ack","cmd":"balance","ok":true,"msg":"Hold it upright: ..."}`. The real
  robot does not stand itself up: the hips go to standing height, and balancing starts once a hand has held it within
  0.2 rad of its balance point for 0.25 s (given up after 20 s). `balance off` while `starting` cancels.

## State (robot to app)

Each `state` line gains these fields. A robot without them is treated as a test-only robot.

| Field | Meaning |
|---|---|
| `mode` | `idle`, `starting`, `balancing`, `parking`, `fallen`, or (**1.6**) `bench` |
| `pitch` | body tilt in degrees, **+ is nose down** (the app also works this out from `q`) |
| `vel` | forward speed, m/s |
| `yaw_rate` | turn rate, rad/s, + is left |
| `hip` | `[left, right]` leg angle in degrees |
| `duty` | `[left, right]` motor drive, −1 to 1, **+ drives that wheel forward** |
| `ref` | `[V, W, H]` the wish the robot is following right now, after its own ramps |

The existing fields keep their meaning. On the robot the board sits with **X forward, Y left, Z up**.

## Events (robot to app)

```json
{"type":"event","event":"balancing","msg":"Balancing"}
{"type":"event","event":"parked","msg":"Parked on the tail skid"}
{"type":"event","event":"fell","msg":"Fell forwards. Motors off."}
```

`fell` is sent when the tilt passes −28° (back, onto the skid) or +45° (front). The motors are cut and the mode
becomes `fallen`. `balance on` stands it up again.

**1.6** adds two that also turn everything off (mode `idle`): `stopped` (with the reason: a wheel against its push
on the bench, wheels faster than 0.6 m/s for half a second while balancing, or no hand within 20 s after
`balance on`) and `fault` (the motor driver's nFAULT line went low). The app treats both like `fell`.

## Simulator only

| Command | Meaning |
|---|---|
| `push F` | A shove of `F` newtons for 0.1 s: + from behind, − from the front (held to ±5). |
| `turnwheel N` | A hand turns the wheel on motor `N` one full turn, for the counts-per-turn tool. |

## How the simulated robot is wired

The simulator copies the real robot's quirks so the app's Wiring settings have something to get right:

- motor 1 is the left wheel and + turns it forward; motor 2 is the right wheel, mounted mirrored, so + turns it backward;
- each encoder counts up when its own motor is driven with +;
- servo 1 is the left hip (longer pulse lifts the body), servo 2 the right hip, mirrored;
- hip pulse = centre ± 11.1 µs for each degree (MG90S), centre 1500 µs.

Whether the real robot matches is exactly what the Test screen is for. The app's defaults assume it does.

## What the simulator is, and is not

A two-wheel inverted pendulum with the v3 model's numbers (521 g, 80 mm wheels, track 163.6 mm, centre of mass and
inertia changing with leg angle, motor torque falling with speed, 0.20 N·m driver limit), a 100 Hz LQR balance loop
with gains that follow the leg angle, 1 ms physics steps and 50 state lines a second. It is good for learning the
controls and for building the app. It is **not** the MuJoCo model: no wheel slip, no leg dynamics, no backlash, no
sensor delay. Numbers measured in it say nothing about the real robot.
