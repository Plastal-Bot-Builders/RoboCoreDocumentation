#!/usr/bin/env python3
"""Build the RoboCore social branding kit: HTML pages -> PNG with headless Chrome.

    python3 build_kit.py            build every piece
    python3 build_kit.py cover      build only pieces whose name contains "cover"

Sources (logo, fonts, contours, renders) are copied from the other RoboCore
folders into src/assets on the first run, so the kit stands on its own.
"""
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
PROJ = ROOT.parents[1]                      # ~/RoboCoreProjects
SRC, ASSETS, PAGES, OUT = ROOT / "src", ROOT / "src/assets", ROOT / "src/pages", ROOT / "out"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# ---- words used across the kit: change here, then rebuild -------------------
SITE = "plastalbotbuilders.com/robocore"
LINE = "Designed and built in Zambia"
SUB = "The classroom robot and coding app."
# The cover headline. "Build. Code. Create." was retired on 2026-11-25: the XRP robot (SparkFun) uses the same words.
TAGLINE = "Robotics that Zambian classrooms can own."
YELLOW, NAVY, CREAM = "#F2B01E", "#1B2A41", "#F7F1E3"

RENDERS = {  # name: (source inside ~/RoboCoreProjects, max width in px)
    "robot_iso_fl": ("RoboCore_V3_Renders/renders/full/robot_iso_fl.png", 1800),
    "robot_hero": ("RoboCore_V3_Renders/renders/full/robot_hero.png", 1800),
    "board_hero_front": ("RoboCore/hardware/controller_v2/renders/full/robocore-controller-hero-front.png", 1800),
    "board_top": ("RoboCore/hardware/controller_v2/renders/full/robocore-controller-top.png", 1400),
    "board_edge_low": ("RoboCore/hardware/controller_v2/renders/full/robocore-controller-edge-low.png", 1800),
    "board_macro_white": ("RoboCore/hardware/controller_v2/renders/full/robocore-controller-macro-esp32-white.jpg", 1600),
    "ide_blocks": ("videos/robocore-ide-launch/assets/ide-blocks-cpp.png", 2000),
}


def prepare_assets():
    ASSETS.mkdir(parents=True, exist_ok=True)
    cards = PROJ / "RoboCore_V3_Renders/cards"
    for f in cards.glob("Barlow*.woff2"):
        shutil.copy(f, ASSETS / f.name)
    topo = (cards / "contours.svg").read_text()           # Copperbelt contours, drawn for yellow
    (ASSETS / "contours_y.svg").write_text(topo)
    (ASSETS / "contours_n.svg").write_text(topo.replace("#D9971A", "#2E4467"))
    (ASSETS / "contours_c.svg").write_text(topo.replace("#D9971A", "#E3D7BC"))
    logo = (cards / "logo_navy.svg").read_text()          # "RoboCore Zambia" lockup
    (ASSETS / "logo_navy.svg").write_text(logo)
    (ASSETS / "logo_cream.svg").write_text(logo.replace("#1B2A41", CREAM))
    mark = (PROJ / "robocore-ide/assets/images/app_mark.svg").read_text()   # Geared Ring
    for name, col in (("navy", NAVY), ("yellow", YELLOW), ("cream", CREAM)):
        (ASSETS / f"mark_{name}.svg").write_text(mark.replace("#1B2A41", col))
    for name, (path, maxw) in RENDERS.items():
        dst = ASSETS / f"{name}.png"
        if dst.exists():
            continue
        im = Image.open(PROJ / path).convert("RGBA")
        box = im.getbbox()
        if box:
            im = im.crop(box)
        if im.width > maxw:
            im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
        im.save(dst)


CSS = """
@font-face{font-family:B;font-weight:400;src:url(../assets/Barlow-400.woff2)}
@font-face{font-family:B;font-weight:500;src:url(../assets/Barlow-500.woff2)}
@font-face{font-family:B;font-weight:600;src:url(../assets/Barlow-600.woff2)}
@font-face{font-family:B;font-weight:700;src:url(../assets/Barlow-700.woff2)}
@font-face{font-family:BC;font-weight:600;src:url(../assets/BarlowCondensed-600.woff2)}
@font-face{font-family:BC;font-weight:700;src:url(../assets/BarlowCondensed-700.woff2)}
*{box-sizing:border-box}
html,body{margin:0;background:transparent}
.c{position:relative;overflow:hidden;font-family:B;font-weight:500}
.bg-y{background:#F2B01E;color:#1B2A41}
.bg-n{background:#1B2A41;color:#F7F1E3}
.bg-c{background:#F7F1E3;color:#1B2A41}
.topo{position:absolute;inset:-2%;background-position:center;background-size:cover;background-repeat:no-repeat}
.bg-y>.topo{background-image:url(../assets/contours_y.svg);opacity:.55}
.bg-n>.topo{background-image:url(../assets/contours_n.svg);opacity:.9}
.bg-c>.topo{background-image:url(../assets/contours_c.svg);opacity:.9}
.abs{position:absolute}
p{margin:0}
.h{font-family:BC;font-weight:700;text-transform:uppercase;letter-spacing:.5px;line-height:.94;margin:0}
.y{color:#F2B01E}
.kicker{font:700 22px B;letter-spacing:2.5px;text-transform:uppercase;padding:10px 20px;border-radius:999px;white-space:nowrap}
.k-n{background:#1B2A41;color:#F7F1E3}
.k-y{background:#F2B01E;color:#1B2A41}
.pill{font:700 30px B;padding:18px 32px;border-radius:999px;background:#1B2A41;color:#F7F1E3;white-space:nowrap}
.shadow{filter:drop-shadow(0 14px 24px rgba(27,42,65,.22))}
.foot{position:absolute;left:64px;right:64px;bottom:54px;display:flex;justify-content:space-between;align-items:center;font-size:25px;font-weight:600}
.foot b{font-weight:700}
.chip{background:#F7F1E3;border-radius:16px;padding:16px 22px;line-height:0}
"""


def doc(w, h, bg, body, css="", wrap=True):
    inner = f'<div class="c {bg}" style="width:{w}px;height:{h}px">{body}</div>' if wrap else body
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{css}</style></head><body>{inner}</body></html>'


def logo(bg, x=64, y=58, w=236):
    name = "logo_cream" if bg == "bg-n" else "logo_navy"
    return f'<img class="abs" style="left:{x}px;top:{y}px;width:{w}px" src="../assets/{name}.svg">'


def tagline(*counts):
    """TAGLINE broken into lines of the given word counts, e.g. tagline(2, 2, 3)."""
    words, lines = TAGLINE.split(), []
    for n in counts:
        lines.append(" ".join(words[:n]))
        words = words[n:]
    return "<br>".join(lines + ([" ".join(words)] if words else []))


def foot(left=LINE, right=SITE):
    return f'<div class="foot"><span>{left}</span><b>{right}</b></div>'


# ---------------------------------------------------------------- pieces ----
def profile(bg, mark):
    return doc(1080, 1080, bg, f'<img class="abs" style="left:205px;top:353px;width:670px" src="../assets/mark_{mark}.svg">')


def cover_facebook():
    # 1640x720 = 2x of 820x360. Desktop shows the middle 624 px of height, phones the middle 1280 px of width.
    return doc(1640, 720, "bg-y", f'''<div class="topo"></div>
{logo("bg-y", 232, 112, 250)}
<h1 class="h abs" style="left:229px;top:212px;font-size:84px">{tagline(2, 2)}</h1>
<p class="abs" style="left:232px;top:478px;font-size:31px;line-height:1.32;font-weight:600">{SUB}<br>{LINE}.</p>
<img class="abs shadow" style="left:960px;top:170px;width:500px" src="../assets/robot_iso_fl.png">''')


def cover_linkedin():
    # 2256x382 = 2x of 1128x191. The page logo covers the lower left, so the left 560 px stay empty.
    return doc(2256, 382, "bg-y", f'''<div class="topo"></div>
<h1 class="h abs" style="left:600px;top:40px;font-size:92px;white-space:nowrap">{tagline(3)}</h1>
<p class="abs" style="left:604px;top:226px;font-size:33px;font-weight:600;white-space:nowrap">{SUB} {LINE}.</p>
{logo("bg-y", 604, 290, 180)}
<img class="abs shadow" style="left:1680px;top:38px;width:520px" src="../assets/robot_iso_fl.png">''')


def cover_youtube():
    # 2560x1440. Text and logo sit inside the 1546x423 middle area that every device shows.
    return doc(2560, 1440, "bg-y", f'''<div class="topo"></div>
{logo("bg-y", 560, 524, 200)}
<h1 class="h abs" style="left:557px;top:606px;font-size:80px">{tagline(2, 2)}</h1>
<p class="abs" style="left:560px;top:848px;font-size:30px;line-height:1.32;font-weight:600">{SUB}<br>{LINE}.</p>
<img class="abs shadow" style="left:1380px;top:532px;width:640px" src="../assets/robot_iso_fl.png">''')


def post_square_announce():
    return doc(1080, 1080, "bg-y", f'''<div class="topo"></div>{logo("bg-y")}
<div class="abs kicker k-n" style="left:64px;top:186px">Build log</div>
<h1 class="h abs" style="left:61px;top:258px;font-size:110px">Our V2 controller<br>boards are here.</h1>
<img class="abs shadow" style="left:330px;top:478px;width:730px" src="../assets/board_hero_front.png">
{foot()}''')


def post_portrait_photo(overlay=False):
    photo = "" if overlay else '''<div class="abs c bg-y" style="left:0;top:0;width:1080px;height:880px"><div class="topo"></div>
<img class="abs shadow" style="left:100px;top:190px;width:880px" src="../assets/robot_iso_fl.png"></div>'''
    body = f'''{photo}
<div class="abs chip" style="left:48px;top:44px"><img style="width:190px" src="../assets/logo_navy.svg"></div>
<div class="abs c bg-n" style="left:0;top:880px;width:1080px;height:470px"><div class="topo"></div>
<div class="abs y" style="left:64px;top:50px;font:700 23px B;letter-spacing:2.5px;text-transform:uppercase">Meet the robot</div>
<h1 class="h abs" style="left:61px;top:92px;font-size:108px">Meet RoboCore.</h1>
<p class="abs" style="left:64px;top:212px;width:940px;font-size:31px;line-height:1.36">A classroom robot that drives, follows a line, measures distance, and lifts and grips.</p>
{foot()}</div>'''
    if overlay:
        return doc(1080, 1350, "", f'<div class="c" style="width:1080px;height:1350px">{body}</div>', wrap=False)
    return doc(1080, 1350, "bg-n", body)


def carousel_cover():
    return doc(1080, 1350, "bg-n", f'''<div class="topo"></div>{logo("bg-n")}
<div class="abs kicker k-y" style="left:64px;top:196px">Build log</div>
<h1 class="h abs" style="left:60px;top:268px;font-size:168px">One board,<br><span class="y">six views.</span></h1>
<p class="abs" style="left:64px;top:608px;width:640px;font-size:34px;line-height:1.35">What each part of the RoboCore V2 controller does.</p>
<img class="abs shadow" style="left:300px;top:690px;width:640px" src="../assets/board_top.png">
<div class="foot"><span>1 / 6</span><span class="kicker k-y">Swipe &rarr;</span></div>''')


def carousel_slide():
    return doc(1080, 1350, "bg-c", f'''<div class="topo"></div>{logo("bg-c", 64, 58, 200)}
<div class="abs" style="right:64px;top:74px;font:600 25px B">2 / 6</div>
<div class="h abs y" style="left:58px;top:176px;font-size:230px">02</div>
<h1 class="h abs" style="left:61px;top:404px;font-size:112px">The brain</h1>
<p class="abs" style="left:64px;top:528px;width:760px;font-size:35px;line-height:1.38">An ESP32-S3 module runs your program and connects over Wi-Fi and Bluetooth.</p>
<img class="abs" style="left:64px;top:686px;width:952px;height:524px;object-fit:cover;border-radius:20px;box-shadow:0 18px 40px rgba(27,42,65,.22)" src="../assets/board_macro_white.png">
{foot()}''')


def carousel_end():
    return doc(1080, 1350, "bg-y", f'''<div class="topo"></div>{logo("bg-y")}
<img class="abs" style="right:-150px;bottom:40px;width:760px;opacity:.13" src="../assets/mark_navy.svg">
<h1 class="h abs" style="left:59px;top:330px;font-size:190px">Follow<br>the build.</h1>
<p class="abs" style="left:64px;top:716px;width:820px;font-size:36px;line-height:1.35;font-weight:600">New posts every Monday, Wednesday and Friday.</p>
<div class="abs pill" style="left:64px;top:852px">{SITE}</div>
{foot(LINE, "6 / 6")}''')


def reel_cover():
    # 1080x1920. Words stay in the middle 1080x1350, which is what the profile grid shows.
    return doc(1080, 1920, "bg-n", f'''<div class="topo"></div>{logo("bg-n", 80, 318, 250)}
<div class="abs kicker k-y" style="left:80px;top:452px">Build log</div>
<h1 class="h abs" style="left:76px;top:530px;font-size:140px">From schematic<br>to board<br><span class="y">in 30 seconds.</span></h1>
<img class="abs shadow" style="left:70px;top:960px;width:940px" src="../assets/board_edge_low.png">''')


def post_square_code():
    return doc(1080, 1080, "bg-c", f'''<div class="topo"></div>{logo("bg-c")}
<div class="abs kicker k-n" style="left:64px;top:186px">Code it</div>
<h1 class="h abs" style="left:61px;top:258px;font-size:110px">Drag blocks.<br>Get real code.</h1>
<img class="abs" style="left:110px;top:500px;width:860px;border-radius:16px;box-shadow:0 18px 40px rgba(27,42,65,.28)" src="../assets/ide_blocks.png">
{foot()}''')


def blank(w, h, bg):
    return doc(w, h, bg, f'<div class="topo"></div>{logo(bg)}{foot()}')


def sheet():
    def item(src, hh, cap, small, round_=False):
        r = "border-radius:50%" if round_ else "border-radius:12px"
        return (f'<div class="item"><img src="../../out/{src}" style="height:{hh}px;{r}">'
                f'<div class="cap">{cap}<small>{small}</small></div></div>')

    def sw(col, name, fg):
        return (f'<div class="item"><div class="sw" style="background:{col};color:{fg}">{name}<br>{col}</div></div>')

    css = """
.sheet{width:2400px;height:1620px;padding:76px 90px;display:flex;flex-direction:column;gap:46px}
.row{display:flex;gap:38px;align-items:flex-end}
.item{display:flex;flex-direction:column;gap:14px}
.item img{box-shadow:0 6px 18px rgba(27,42,65,.16)}
.cap{font:700 22px B}.cap small{display:block;font:500 19px B;opacity:.72;margin-top:2px}
.sw{width:210px;height:210px;border-radius:12px;padding:20px;font:700 22px/1.35 B;display:flex;align-items:flex-end;box-shadow:0 6px 18px rgba(27,42,65,.16)}
.tile{width:400px;height:210px;border-radius:12px;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 18px rgba(27,42,65,.16)}
.tile img{width:290px;box-shadow:none}
.type{display:flex;flex-direction:column;gap:6px;justify-content:flex-end;height:210px}
.lab{font:700 20px B;letter-spacing:2.5px;text-transform:uppercase;opacity:.6;margin-bottom:-22px}
"""
    body = f'''<div class="c bg-c sheet"><div class="topo"></div>
<div style="position:relative;display:flex;justify-content:space-between;align-items:flex-end">
 <div><div class="h" style="font-size:86px">RoboCore social branding kit</div>
 <div style="font:600 28px B;margin-top:10px">Version 1, 11 November 2026. For the RoboCore pages on Facebook, Instagram, LinkedIn, YouTube and TikTok.</div></div>
 <img src="../assets/logo_navy.svg" style="width:300px"></div>
<div class="lab" style="position:relative">Logo, colour, type</div>
<div class="row" style="position:relative">
 <div class="item"><div class="tile" style="background:{YELLOW}"><img src="../assets/logo_navy.svg"></div><div class="cap">Logo on yellow<small>first choice</small></div></div>
 <div class="item"><div class="tile" style="background:{NAVY}"><img src="../assets/logo_cream.svg"></div><div class="cap">Logo on navy<small>cream ink</small></div></div>
 {sw(YELLOW, "Yellow", NAVY)}{sw(NAVY, "Navy", CREAM)}
 <div class="item"><div class="sw" style="background:{CREAM};color:{NAVY};border:2px solid #E3D7BC">Cream<br>{CREAM}</div></div>
 <div class="type"><div class="h" style="font-size:92px">Barlow Condensed</div>
 <div style="font:600 27px B">Headlines: Barlow Condensed Bold, capitals.</div>
 <div style="font:500 27px B">Text: Barlow Medium and SemiBold. Both free on Google Fonts.</div></div>
</div>
<div class="lab" style="position:relative">Profile picture and covers</div>
<div class="row" style="position:relative">
 {item("profile/robocore-profile-yellow.png", 220, "Profile picture", "1080 x 1080, first choice", True)}
 {item("profile/robocore-profile-navy.png", 220, "On navy", "alternative", True)}
 {item("covers/facebook-cover-1640x720.png", 220, "Facebook cover", "1640 x 720")}
 {item("covers/youtube-banner-2560x1440.png", 220, "YouTube banner", "2560 x 1440, words in the middle")}
 {item("covers/linkedin-cover-2256x382.png", 100, "LinkedIn cover", "2256 x 382 (shows as 1128 x 191)")}
</div>
<div class="lab" style="position:relative">Post templates</div>
<div class="row" style="position:relative">
 {item("templates/post-square-announce.png", 340, "Square post", "1080 x 1080")}
 {item("templates/post-portrait-photo.png", 340, "Photo post", "1080 x 1350")}
 {item("templates/carousel-1-cover.png", 340, "Carousel cover", "1080 x 1350")}
 {item("templates/carousel-2-slide.png", 340, "Carousel slide", "1080 x 1350")}
 {item("templates/carousel-3-end.png", 340, "Carousel end", "1080 x 1350")}
 {item("templates/reel-cover.png", 340, "Vertical cover", "1080 x 1920")}
 {item("templates/post-square-code.png", 340, "Square post, cream", "1080 x 1080")}
</div>
<div style="position:relative;font:600 26px B">Always: "{LINE}". The robot and kit are "RoboCore"; the board is the "RoboCore V2 controller". One ask per post. {SITE}</div>
</div>'''
    return doc(2400, 1620, "", body, css, wrap=False)


PIECES = [  # (output path, width, height, builder)
    ("profile/robocore-profile-yellow.png", 1080, 1080, lambda: profile("bg-y", "navy")),
    ("profile/robocore-profile-navy.png", 1080, 1080, lambda: profile("bg-n", "yellow")),
    ("profile/robocore-profile-cream.png", 1080, 1080, lambda: profile("bg-c", "navy")),
    ("covers/facebook-cover-1640x720.png", 1640, 720, cover_facebook),
    ("covers/linkedin-cover-2256x382.png", 2256, 382, cover_linkedin),
    ("covers/youtube-banner-2560x1440.png", 2560, 1440, cover_youtube),
    ("templates/post-square-announce.png", 1080, 1080, post_square_announce),
    ("templates/post-square-code.png", 1080, 1080, post_square_code),
    ("templates/post-portrait-photo.png", 1080, 1350, post_portrait_photo),
    ("templates/post-portrait-photo-overlay.png", 1080, 1350, lambda: post_portrait_photo(True)),
    ("templates/carousel-1-cover.png", 1080, 1350, carousel_cover),
    ("templates/carousel-2-slide.png", 1080, 1350, carousel_slide),
    ("templates/carousel-3-end.png", 1080, 1350, carousel_end),
    ("templates/reel-cover.png", 1080, 1920, reel_cover),
]
for _w, _h, _n in ((1080, 1080, "square"), (1080, 1350, "portrait"), (1080, 1920, "vertical")):
    for _bg, _c in (("bg-y", "yellow"), ("bg-n", "navy"), ("bg-c", "cream")):
        PIECES.append((f"blanks/blank-{_n}-{_c}.png", _w, _h, (lambda w=_w, h=_h, bg=_bg: blank(w, h, bg))))
PIECES.append(("robocore-social-kit-sheet.png", 2400, 1620, sheet))     # last: it shows the others


def shoot(html, png, w, h, profile_dir):
    png.parent.mkdir(parents=True, exist_ok=True)
    if png.exists():
        png.unlink()
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           "--force-device-scale-factor=1", f"--window-size={w},{h}", "--default-background-color=00000000",
           "--virtual-time-budget=6000", f"--user-data-dir={profile_dir}", f"--screenshot={png}", html.as_uri()]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    while time.time() - t0 < 90 and p.poll() is None:      # Chrome sometimes never exits: stop it once the file is there
        if png.exists() and time.time() - png.stat().st_mtime > 1.5:
            break
        time.sleep(0.25)
    if p.poll() is None:
        p.kill()
    if not png.exists():
        return "NOT WRITTEN"
    size = Image.open(png).size
    return "ok" if size == (w, h) else f"SIZE {size} (wanted {w}x{h})"


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    prepare_assets()
    PAGES.mkdir(parents=True, exist_ok=True)
    prof = tempfile.mkdtemp(prefix="robocore-kit-chrome-")
    try:
        for out, w, h, build in PIECES:
            if only and only not in out:
                continue
            html = PAGES / (out.replace("/", "__").replace(".png", ".html"))
            html.write_text(build())
            print(f"{shoot(html, OUT / out, w, h, prof):>8}  {out}", flush=True)
    finally:
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == "__main__":
    main()
