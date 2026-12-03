# RoboCore Quick Start card: copy (RC-QS-01, rev A)

A5 portrait card, printed on both sides. This file is the source of the words; the Figma build script copies them.

Facts checked against: `RoboCore/docs/RoboCore_V2_pin_reference.md` (LEDs, buttons, BOOT/RESET recovery),
`RoboCore/docs/RoboCore_V2_bring-up.md` (CHG/FULL/USB/3V3/MOT lights, charging), the V2 PCB (SW101 ON/OFF,
SW201 RESET, SW202 BOOT, SW203 USER, J101 USB-C, J102 XT30, D201 RGB, D101–D105 status lights) and the IDE source
(`robocore-ide/lib/data/catalog.dart`: example "Blink an LED" in Basics; Board Setup page; Verify and Upload buttons).

## Front

**Header:** RoboCore logo · QUICK START · "Make your first program run in about 10 minutes."

**You need**
- RoboCore V2 controller, on its own or fitted in your robot
- A USB-C cable that carries data (some cables only charge)
- A computer with macOS, Windows or Linux

**1 · Charge.** Connect the battery, then plug in the USB-C cable. You can carry on while it charges.
(Beside it: CHG red = charging, FULL green = full.)

**2 · Install.** Download the RoboCore IDE and install it.
QR → www.plastalbotbuilders.com/robocore/download

**3 · Connect.** Slide the switch to ON and plug the board into your computer.
In the IDE, open Board Setup, choose RoboCore V2 and press Connect.

**4 · Open Blink.** Open Examples → Basics → Blink an LED.
(Picture: the blocks inside it: forever / turn LED on / wait 1 secs / turn LED off / wait 1 secs.)

**5 · Upload.** Press Upload. The colour light on the board blinks once a second.
**You just programmed RoboCore!**

## Back

**Your board at a glance** (top render with labels): USB-C · Battery plug · ON/OFF switch · RESET · BOOT · USER button ·
Colour light · Status lights.

**Status lights:** CHG red = charging · FULL green = battery full · USB blue = USB power · 3V3 green = board on ·
MOT red = motor power on.

**If something's wrong**
- *The IDE can't find the board.* Try another cable: charge-only cables have no data wires. Then press Connect again.
- *Upload won't start.* Hold BOOT, tap RESET, let go of BOOT, then press Upload again.
- *No lights at all.* Slide the switch to ON and charge the battery.

**What's next**
- Build your robot: follow the build guide. QR → www.plastalbotbuilders.com/robocore/start
- Explore the other examples in the IDE, starting with Basics.

**Battery safety**
- Charge only through the RoboCore board, with an adult nearby.
- Never short, bend, puncture or heat the cells. Keep them dry.
- If anything gets hot, smells or swells: unplug it and switch off at once.
- Switch off when you finish.
- Small parts: keep away from young children.

**Help:** WhatsApp +260 975 608103 · plastalbotbuilders@gmail.com · www.plastalbotbuilders.com/robocore

**Footer:** RoboCore · Designed and built in Zambia · Plastal-Bot Builders ·
RC-QS-01 rev A · November 2026 · For the RoboCore V2 controller (rev 2.0) and RoboCore IDE 1.0.2

## Not printed: checks before this goes to print
1. Blink on a real V2: confirm the colour light blinks (bring-up says "ran; Fred to confirm").
2. www.plastalbotbuilders.com/robocore/start does not exist yet (the box points there too).
3. Step 3 wording: confirm the Board Setup → RoboCore V2 → Connect flow in the 1.0.2 Mac app.
4. Age marking and battery wording: not decided; check the rules for selling in Zambia.
