import sys
import numpy as np
S = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/'
W = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage16_wheel_wells'
sys.path.insert(0, W)
import os; os.chdir(W)
import cadquery as cq
from s16_load import load, tr, classifier
fr = cq.importers.importStep(S + 'step/frame18_native.step').val().translate(cq.Vector(225.6, 0, 0))
inF = classifier(fr)
ls = load('linesensor', tr('linesensor')).translate(cq.Vector(0, 0, 4.29))
for i, so in enumerate(ls.Solids()):
    b = so.BoundingBox()
    c = classifier(so)
    hits = []
    st = 0.2
    for x in np.arange(b.xmin + st / 2, b.xmax, st):
        for y in np.arange(b.ymin + st / 2, b.ymax, st):
            for z in np.arange(b.zmin + st / 2, b.zmax, st):
                if c(x, y, z) and inF(x, y, z):
                    hits.append((x, y, z))
    if hits:
        h = np.array(hits)
        print('solid %2d bbox %s: %d samples inside the frame (~%.2f mm3) at x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
            i, [round(t, 2) for t in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], len(hits), len(hits) * st ** 3,
            h[:, 0].min(), h[:, 0].max(), h[:, 1].min(), h[:, 1].max(), h[:, 2].min(), h[:, 2].max()), flush=True)
print('done')
