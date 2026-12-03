"""The lift's range in one picture (website "A lift that reaches", posters): the level carrying pose solid, the floor
(-44 deg) and top (+40 deg) poses faded behind it. All three side views share one camera (FRAME_POSES in render_all.sh).
    python3 tools/arm_motion.py -> renders/full/robot-arm-motion.png + robot-arm-motion.json (label anchors, px)"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FULL = ROOT / 'renders' / 'full'
FADE = 0.36
poses = {k: Image.open(FULL / f'arm{k}_left.png').convert('RGBA') for k in ('-44', '0', '40')}
model = {k: (np.array(im.getchannel('A')) >= 250) for k, im in poses.items()}

out = Image.new('RGBA', poses['0'].size, (0, 0, 0, 0))
for k in ('40', '-44'):                       # faded ghosts: the model only, no second shadow
    im = poses[k].copy()
    m = Image.fromarray((model[k] * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))
    a = ImageChops.multiply(im.getchannel('A'), m).point(lambda v: round(v * FADE))
    im.putalpha(a)
    out.alpha_composite(im)
out.alpha_composite(poses['0'])
box = out.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
pad = 24
box = (max(0, box[0] - pad), max(0, box[1] - pad), min(out.width, box[2] + pad), min(out.height, box[3] + pad))
out = out.crop(box)
out.save(FULL / 'robot-arm-motion.png', optimize=True)

anchors = {}
for k, others in (('-44', ('0', '40')), ('40', ('0', '-44')), ('0', ('-44', '40'))):
    only = model[k] & ~model[others[0]] & ~model[others[1]]
    ys, xs = np.nonzero(only)
    anchors[{'-44': 'floor', '0': 'carry', '40': 'up'}[k]] = {
        'cx': float(xs.mean() - box[0]), 'cy': float(ys.mean() - box[1]),
        'x0': int(xs.min() - box[0]), 'x1': int(xs.max() - box[0]), 'y0': int(ys.min() - box[1]), 'y1': int(ys.max() - box[1])}
json.dump({'size': out.size, 'anchors': anchors}, open(FULL / 'robot-arm-motion.json', 'w'), indent=1)
print(out.size, json.dumps(anchors))
