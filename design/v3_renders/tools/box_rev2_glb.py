"""Folded 3D preview of a box revision drawn in Figma.

    python3 tools/box_rev2_glb.py [DIR]      DIR (default box_rev2) holds figma/outside_4x.png and figma/inside_4x.png

The PNGs are the Figma rev 2 frames exported at 4 px/mm (701 x 657 mm with the 10 mm margin, notes and dieline
hidden). They are cropped to the sheet and used as the print textures of make_box_v3.py's own box model, so the
folds, tabs and the open lid are exactly the generator's. Writes DIR/box_closed.glb and DIR/box_open.glb, which the
event render script picks up with BOX_DIR=DIR.
"""
import os
import sys

from PIL import Image

PACK = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/packaging'
sys.path.insert(0, PACK)
import make_box_v3 as B  # noqa: E402  (only defines things unless run as a script)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'box_rev2')
PX = 4                                                     # px per mm in the export


def tex(name):
    im = Image.open(os.path.join(DIR, 'figma', name)).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    m = 10 * PX
    im = bg.convert('RGB').crop((m, m, m + round(B.SHEET_W * PX), m + round(B.SHEET_H * PX)))
    im.save(os.path.join(DIR, 'texture_' + name.replace('_4x', '')))
    return im


out_im, in_im = tex('outside_4x.png'), tex('inside_4x.png')
names = [k for k in B.panels().keys() if 'tab' not in k]
B.write_glb([B.slab(n) for n in names], os.path.join(DIR, 'box_closed.glb'), out_im, in_im)
B.write_glb([B.slab(n, open_lid=True) for n in names] + [B.insert_mesh()], os.path.join(DIR, 'box_open.glb'), out_im, in_im)
print('textures', out_im.size, in_im.size, '->', DIR)
