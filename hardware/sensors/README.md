# RoboCore sensor boards: line sensor and ultrasonic

Our own versions of the two sensors a RoboCore robot uses, designed by the RoboCore team on 2026-10-05. They are complete
KiCad designs (0 DRC errors, schematics matched), **but no prototype has been made yet**: PCBWay quoted $59 and $106 for two
of each in October, so they were shelved and the robots use bought-in modules for now.

This page is for **content**: photos, videos, posts, slides, the website. The renders come from the KiCad files, made in
Blender (Cycles) on 2026-12-10 with the same studio and lighting as the controller renders.

## What is true to say

- Say "designed", never "built", "made" or "available": these boards exist only as designs and renders.
- **The line for these boards (Fred, 2026-12-10): "Our own sensor boards, designed for RoboCore."** Use it instead of the usual "Designed and built in Zambia", which would wrongly say they are built. Also fine: "Coming next: RoboCore's own line and distance sensors".
- The renders are computer images, not photos. Don't caption them as photos of real boards.
- When the first boards are made, real photos can replace the renders and this section can change.

## Line sensor (3 × TCRT5000)

- **What it does:** three infrared sensors look at the floor and tell the robot where a black line is.
- **Talking point 1, students see what the sensor sees:** a green LED above each sensor lights up when it is over the line,
  before anyone writes code.
- **Talking point 2, smooth readings:** each sensor gives a voltage, not just on/off, so a program can calibrate to any floor.
- **Talking point 3, sized for the classroom:** the sensors are 16 mm apart, made for 19 mm electrical tape.
- Board 60 × 24 mm, chamfered front corners, 2 × M3 mounting holes. 3.3 V, about 45 mA. JST SH 5-pin.
- Artwork: "RoboCore Zambia" on the parts side, Plastal-Bot Builders logo on the sensor side.

## Ultrasonic distance sensor (CS100A)

- **What it does:** sends a 40 kHz chirp and times the echo: distances from 2 cm to about 4 m.
- **Talking point 1, a drop-in:** same size and signals as the HC-SR04 that every robotics class knows, so existing code works.
- **Talking point 2, made for our robot:** runs on 3.3 V, the same as the RoboCore controller, with one ranging chip (CS100A).
- Board 46 × 22 mm, 4 × M2 mounting holes. 3.3 V, about 5 mA. JST SH 4-pin.
- Artwork: "RoboCore Zambia" and "CS100A 2cm–4m" on the transducer side, Plastal-Bot Builders logo on the parts side.

## The renders

| Board | Folder | Name prefix |
|---|---|---|
| Line sensor | `line_sensor/renders/` | `robocore-line-sensor-` |
| Ultrasonic | `ultrasonic/renders/` | `robocore-ultrasonic-sensor-` |

| Shot | Line sensor | Ultrasonic | Good for |
|---|---|---|---|
| `hero-sensors` / `hero-front` | Sensor side up, three-quarter: the three TCRT5000s | Transducer side up, three-quarter: the two silver cans | Hero images, posts, slides |
| `hero-top` / `hero-rear` | Parts side: LM339, LEDs, connector | Parts side: CS100A, crystal, connector | Second angle, "inside the sensor" |
| `edge-low` | Low view across the three sensors | (none) | Banners, video openers |
| `top` | Parts side, straight down, about 46 px per mm | Parts side, straight down, about 57 px per mm | Diagrams, pin callouts |
| `bottom` | Sensor side, straight down | Transducer side, straight down | Diagrams, "how it sees" graphics |

Each folder holds the same file set as the controller renders:

| Path | What |
|---|---|
| `full/<name>.png` | Full size (hero shots 3600 × 2400), **transparent background** with a soft shadow |
| `full/<name>-white.jpg` | Full size on white |
| `web/<name>.png`, `.webp`, `-white.jpg` | 1600 px wide, for the website and posts |
| `<name>-parts.json` | Where each part sits in the image, in full-size pixels (for callout labels) |
| `<prefix>-contact-sheet.jpg` | All shots on one page |

Don't edit the images here. New shots come from the board render script. The source is
`~/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/tools/blender/render_board.sh --board line_sensor`
(or `--board ultrasonic`); a copy of the scripts is in `hardware/controller_v2/tools/blender/` here. The KiCad projects are in `line_sensor/` and `ultrasonic/` here, and the full design notes are in
`RoboCore_V2/docs/RoboCore_Sensors.md`.
