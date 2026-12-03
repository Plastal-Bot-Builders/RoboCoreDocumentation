# RoboCore social branding kit

Version 1, 11 November 2026. Pictures and words for RoboCore's own pages on Facebook, Instagram, LinkedIn,
YouTube and TikTok, separate from the Plastal-Bot Builders pages.

Open `out/robocore-social-kit-sheet.png` first: it shows everything on one page.

**Figma file (editable):** [RoboCore — Social Branding Kit](https://www.figma.com/design/YdC0LQTvmwbeSOpSzmNbdB), in the
Plastal-Bot Builders team drafts. Page 01 is the brand kit board with the components and uploaded pictures below it,
page 02 the profile pictures and covers, page 03 the post templates and blanks (the Starter plan allows three pages).
Every frame carries a PNG export at true size and is named like the files in `out/`. Colours are variables, type is
text styles, and the logo, mark, footer, kicker, pill and contour lines are components.

Page name: **RoboCore Zambia**. Handle: **@robocorezambia**. Fred confirmed both on 11 November 2026. The handle was
free on Instagram, Facebook, TikTok and YouTube that day (`@robocore` belongs to RoboCore Tecnologia in Brazil), but
only sign-up settles it. It is not printed on any picture, so the kit stays valid if a platform forces another one.

## What to upload where

| File in `out/` | Goes to | Size |
| --- | --- | --- |
| `profile/robocore-profile-yellow.png` | Profile picture on all five pages (first choice, matches the app icon) | 1080 x 1080 |
| `profile/robocore-profile-navy.png`, `-cream.png` | Alternatives | 1080 x 1080 |
| `covers/facebook-cover-1640x720.png` | Facebook page cover | 1640 x 720 |
| `covers/linkedin-cover-2256x382.png` | LinkedIn showcase page cover | 2256 x 382 (shows as 1128 x 191) |
| `covers/youtube-banner-2560x1440.png` | YouTube channel banner | 2560 x 1440 |

Instagram and TikTok have no cover picture.

The covers keep their words where every screen shows them: Facebook cuts the top and bottom on a computer and the
sides on a phone, YouTube shows only the middle strip on phones and computers, and the LinkedIn logo covers the lower
left corner.

## Post templates

`out/templates/` holds worked examples, ready to post or to copy:

| File | Use |
| --- | --- |
| `post-square-announce.png` | News with one picture (1080 x 1080) |
| `post-square-code.png` | Screenshot post on cream (1080 x 1080) |
| `post-portrait-photo.png` | Photo with a caption band (1080 x 1350) |
| `post-portrait-photo-overlay.png` | The same band with a see-through window: lay it over any 1080 x 1350 photo |
| `carousel-1-cover.png`, `carousel-2-slide.png`, `carousel-3-end.png` | Carousel: cover, inner slide, last slide (1080 x 1350) |
| `reel-cover.png` | Cover for Reels, Shorts and TikTok (1080 x 1920) |

`out/blanks/` holds the empty backgrounds (logo, contour lines, footer) in yellow, navy and cream at 1080 x 1080,
1080 x 1350 and 1080 x 1920. Add words in Canva or a phone editor with the fonts below.

## Brand rules

- Colours: yellow `#F2B01E`, navy `#1B2A41`, cream `#F7F1E3`. Nothing else, apart from the pictures themselves.
- Headlines: Barlow Condensed Bold, capitals. Text: Barlow Medium and SemiBold. Both are free on Google Fonts and
  available in Canva.
- Logo: the "RoboCore Zambia" lockup, navy on yellow or cream, cream on navy. Profile picture: the Geared Ring mark.
- Background lines: the Copperbelt contour map, always faint.
- The line is "Designed and built in Zambia". Not "Made in Zambia" while the boards are fabricated abroad.
- The robot and the kit are "RoboCore". The board is the "RoboCore V2 controller".
- One ask per post, and the website on every picture: plastalbotbuilders.com/robocore

## Bios

| Page | Limit | Text |
| --- | --- | --- |
| Instagram | 150 | RoboCore: a classroom robot and coding app. Designed and built in Zambia by Plastal-Bot Builders. |
| TikTok | 80 | A classroom robot and coding app. Designed and built in Zambia. |
| Facebook intro | 101 | A classroom robot and coding app. Designed and built in Zambia by Plastal-Bot Builders. |
| LinkedIn tagline | 120 | A classroom robot and coding app, designed and built in Zambia by Plastal-Bot Builders. |
| YouTube description | 1000 | RoboCore is a classroom robot and a coding app for young makers, designed and built in Zambia by Plastal-Bot Builders. Watch the robot and its controller board take shape, and learn to code with the free RoboCore IDE: plastalbotbuilders.com/robocore |

Link on every page: https://www.plastalbotbuilders.com/robocore (keep the `www`; the address does not open without it).

## Changing and rebuilding

Every picture is drawn by `build_kit.py` (HTML to PNG through Chrome, about 45 seconds for the whole kit).

    python3 build_kit.py            # everything
    python3 build_kit.py cover      # only files with "cover" in the name

The shared words (website, the Zambia line, the tagline under the headline) sit at the top of the script. Each piece
is one short function. Logo, fonts, contours and renders are copied into `src/assets` from the other RoboCore folders
on the first run; delete a file there to refresh it from its source.

## Not in version 1

- Instagram highlight covers (they wait for the icon style you pick).
- A short animated logo to open and close videos.

The Figma file and this folder are two builds of the same kit. A change made in one is not copied to the other.
