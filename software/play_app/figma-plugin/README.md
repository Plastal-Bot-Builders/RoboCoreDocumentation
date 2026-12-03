# RoboCore Play — Figma builder

Builds the page **08 — RoboCore Play** in the RoboCore IDE design file
(Figma `P7i2WBM8G96B2fTPHpp8yi`, next to pages 01–07). It makes 39 phone frames (the 10 screens and their states), the
prototype links between them, and a components block (top bar, tile, button, block chips, 49 Phosphor Fill icons), all
coloured by the **Play · Color** variables.

Rebuilding replaces only this page. The IDE builder (`RoboCore_IDE_Design/figma-plugin`) leaves the page alone
(`companion()` in its `src/11_main.js`). Play makes no text or effect styles, because the IDE builder deletes styles it
did not create.

## Rebuild

```bash
node tools/gen_assets.js
```

This runs only when `assets/` changed: icons, Copperbelt contours, the robot render.

```bash
./build.sh
```

This joins `src/*.js` into `code.js` and syntax-checks it.

```bash
node test/run.js
```

This is a dry run against the mock Figma API.

```bash
python3 -I test/server.py ../review
```

This starts the asset and review server on `127.0.0.1:8768`.

Then, in Figma desktop with the IDE file open, go to **Plugins → Development → RoboCore Play Builder → Build / Rebuild the
RoboCore Play page**. A run takes about 30 s. The server saves `play_<state>.png` for every frame plus `report.json`
(errors, warnings, counts) in `../review`.

## Files

| File | What it holds |
|---|---|
| `src/01_base.js` | tokens + variables, fonts, layout helpers, icon components, image bridge, Copperbelt contours |
| `src/02_parts.js` | components and small drawn parts (pills, sliders, segmented controls) |
| `src/03_screens_a.js` | Find your robot, Home, Drive, Dig, Draw & Drive |
| `src/04_screens_b.js` | Radar, Brains, Party, Missions, My Pad |
| `src/05_page.js` | columns of states, read-me notes, prototype wiring, timed returns |
| `src/09_main.js` | page set-up, build order, review export |

The clickable canvas version of the prototype (working joystick, drawing pad and sound) is at
https://claude.ai/artifact/TWJvQvYBrxEMPDdEgzkQNA. The concept is in `../concept.md`.
