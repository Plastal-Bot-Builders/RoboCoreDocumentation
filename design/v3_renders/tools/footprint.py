"""Pocket outline of the robot for the box insert: its top-view silhouette in the packing pose (jaws on the floor,
lift at -44 deg; tools/silhouette_top.py, 0.25 mm/px), as the union of 1 mm bands along its length, grown by the
pocket clearance and simplified.
    python3 tools/footprint.py  -> fusion_export/footprint_pose-44.json (mm, robot frame: x across, y forward)"""
import json, os
import numpy as np
from PIL import Image
from shapely.geometry import box
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = np.array(Image.open(os.path.join(ROOT, 'fusion_export', 'silhouette_top_pose-44.png')).getchannel('A')) > 8
MMPX, N = 0.25, a.shape[0]
CLEAR = 3.0
rects = []
for r0 in range(0, N, 4):                      # 4 px = 1 mm bands
    band = a[r0:r0 + 4].any(axis=0)
    cols = np.nonzero(band)[0]
    if len(cols):
        y_top = (N / 2 - r0) * MMPX            # image row 0 = +y (front)
        rects.append(box((cols[0] - N / 2) * MMPX, y_top - 1.0, (cols[-1] + 1 - N / 2) * MMPX, y_top))
fp = unary_union(rects).buffer(CLEAR, join_style=2).simplify(1.5)
out = {'pose_deg': -44, 'clearance_mm': CLEAR, 'bounds': [round(v, 1) for v in fp.bounds],
       'outline': [[round(x, 1), round(y, 1)] for x, y in fp.exterior.coords]}
json.dump(out, open(os.path.join(ROOT, 'fusion_export', 'footprint_pose-44.json'), 'w'), indent=1)
print('footprint', out['bounds'], len(out['outline']), 'points; size %.1f x %.1f mm' % (fp.bounds[2] - fp.bounds[0], fp.bounds[3] - fp.bounds[1]))
