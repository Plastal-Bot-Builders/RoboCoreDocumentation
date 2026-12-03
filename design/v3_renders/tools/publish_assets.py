"""Copy the V3 renders and line drawings into every publication, at the size and name each one expects.

    python3 tools/publish_assets.py [--site DIR] [--ide DIR] [only ...]
      only: any of event, play, video, ide, idefigma, site, box   (default: all)

Sources: renders/full (finished colour renders), renders/lineart/final (navy + cream line drawings).
--site / --ide point at git worktrees of the website and the IDE app (the main checkouts are left alone).
"""
import argparse, base64, io, json, re, shutil, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FULL, LINE = ROOT / 'renders' / 'full', ROOT / 'renders' / 'lineart' / 'final'
HOME = Path.home() / 'RoboCoreProjects'
EVENT = HOME / 'RoboCore_Event_Branding'
PLAY = HOME / 'RoboCore_Play_App' / 'figma-plugin'
VIDEO = HOME / 'videos' / 'robocore-ide-launch'
IDE_FIGMA = HOME / 'RoboCore_IDE_Design' / 'figma-plugin' / 'src' / '00_art.js'
BOX = Path('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/packaging')

ap = argparse.ArgumentParser()
ap.add_argument('--site')
ap.add_argument('--ide')
ap.add_argument('only', nargs='*')
A = ap.parse_args()
want = lambda k: not A.only or k in A.only


def fit(src, longest=None, width=None):
    im = Image.open(src).convert('RGBA')
    if width and im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    elif longest and max(im.size) > longest:
        im.thumbnail((longest, longest), Image.LANCZOS)
    return im


def save(im, dst, **kw):
    dst = Path(dst); dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix == '.webp':
        im.save(dst, quality=kw.get('quality', 88), method=6)
    elif dst.suffix in ('.jpg', '.jpeg'):
        im.convert('RGB').save(dst, quality=kw.get('quality', 88))
    else:
        im.save(dst, optimize=True)
    print('  %-70s %s' % (str(dst).replace(str(Path.home()), '~'), im.size))


# ---------------------------------------------------------------- event branding (Figma builder assets)
if want('event'):
    print('event branding')
    for v in ('iso_fl', 'iso_fr', 'iso_rr', 'front', 'back', 'left', 'right', 'top'):
        save(fit(FULL / f'robot_{v}.png', 4000), EVENT / 'assets' / 'renders' / f'robot_{v}.png')
    save(fit(LINE / 'robot_lineart_iso_fl.png', 2400), EVENT / 'assets' / 'robot_lineart.png')
    for f in sorted(FULL.glob('box_*.png')):
        save(fit(f, 4000), EVENT / 'assets' / 'renders' / f.name)

# ---------------------------------------------------------------- RoboCore Play (Figma builder + canvas)
if want('play'):
    print('play')
    save(fit(FULL / 'robot_iso_fl.png', width=1000), PLAY / 'assets' / 'robot-iso.png')

# ---------------------------------------------------------------- IDE launch video (HyperFrames assets)
if want('video'):
    print('launch video')
    im = fit(FULL / 'robot_iso_fl.png', width=2093)
    save(im, VIDEO / 'assets' / 'robot-iso.png')
    save(im, VIDEO / 'capture' / 'assets' / 'robot-iso.png')
    save(fit(FULL / 'robot_top.png', 2000), VIDEO / 'capture' / 'assets' / 'robot-top.png')

# ---------------------------------------------------------------- IDE app (Flutter assets, worktree)
if want('ide') and A.ide:
    print('ide app')
    ide = Path(A.ide) / 'assets' / 'images'
    save(fit(LINE / 'robot_lineart_iso_fl.png', width=720), ide / 'robot.webp', quality=88)
    save(fit(LINE / 'robot_lineart_iso_fl_cream.png', width=720), ide / 'robot_cream.webp', quality=88)

# ---------------------------------------------------------------- IDE Figma builder (embedded line art)
if want('idefigma'):
    print('ide figma')
    s = IDE_FIGMA.read_text()
    for key, src in (('robot', 'robot_lineart_iso_fl.png'), ('robotCream', 'robot_lineart_iso_fl_cream.png')):
        im = fit(LINE / src, width=900).quantize(colors=24, method=Image.FASTOCTREE)   # one ink + alpha: a palette is plenty
        buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
        entry = '"%s": {"w": %d, "h": %d, "png": "%s"}' % (key, im.width, im.height, base64.b64encode(buf.getvalue()).decode())
        s, n = re.subn(r'"%s": \{"w": \d+, "h": \d+, "png": "[^"]+"\}' % key, lambda m: entry, s)
        assert n == 1, key
        print('  00_art.js %-10s %s, %d KB' % (key, im.size, len(buf.getvalue()) // 1024))
    s = s.replace('// Box artwork reused from RoboCore_V2/mech/robot/cardboard/art (navy line art + topography contours)',
                  '// Line art of the V3 robot (RoboCore_V3_Renders, Freestyle) + the box topography contours')
    IDE_FIGMA.write_text(s)

# ---------------------------------------------------------------- packaging drawings (make_box_v3.py)
if want('box'):
    print('packaging art_v3')
    m = {'robot_lineart.png': 'robot_lineart_iso_fl', 'robot_side.png': 'robot_lineart_left', 'robot_side_flipped.png': 'robot_lineart_right',
         'robot_rear.png': 'robot_lineart_back', 'chassis_iso.png': 'part_frame_iso_fl', 'battery_cradle.png': 'part_cradle_iso_fl',
         'wheel.png': 'part_wheel_iso_fl', 'vwheel.png': 'part_vwheel_iso_fl', 'lift.png': 'part_lift_iso_fl', 'deck.png': 'part_deck_iso_fl',
         'handle.png': 'part_handle_iso_fl'}
    for dst, src in m.items():
        save(fit(LINE / f'{src}.png', 1800), BOX / 'art_v3' / dst)
    im = Image.open(LINE / 'robot_lineart_top.png').rotate(90, expand=True)       # front to the right, as the V2 art
    im.thumbnail((1800, 1800), Image.LANCZOS)
    save(im, BOX / 'art_v3' / 'robot_top.png')

# ---------------------------------------------------------------- website (public/resources/RoboCore, worktree)
if want('site') and A.site:
    print('website')
    R = Path(A.site) / 'public' / 'resources' / 'RoboCore'
    save(fit(FULL / 'robot_iso_fl.png', width=1400), R / 'robot-hero.webp')
    save(fit(FULL / 'robot_iso_fr.png', width=1000), R / 'robot-iso-fr.webp')
    save(fit(FULL / 'robot_front.png', width=700), R / 'robot-front.webp')
    save(fit(FULL / 'robot_left.png', width=700), R / 'robot-left.webp')
    save(fit(FULL / 'robot_top.png', width=700), R / 'robot-top.webp')
    if (FULL / 'robot-arm-motion.png').exists():
        save(fit(FULL / 'robot-arm-motion.png', width=892), R / 'robot-arm-motion.webp')
    for k in ('kit-printed', 'kit-battery', 'kit-wheel', 'kit-vwheel'):
        if (FULL / f'{k}_iso_fl.png').exists():
            save(fit(FULL / f'{k}_iso_fl.png', 720), R / f'{k}.webp')
    if (FULL / 'box_open_iso_fl.png').exists():
        save(fit(FULL / 'box_open_iso_fl.png', width=900), R / 'kit-box-open.webp')
    save(fit(LINE / 'part_frame_iso_fl.png', width=800), R / 'chassis.webp')
