"""F1-P2R-core step 1: load a frame variant, move it to robot coordinates (mm), clip a box around the right P2 pivot,
save as BREP for fast follow-up analysis. Usage: v1_clip.py <variant>
variants: bc_after (pc/step_after/tray), s18_after (pc/step_after_s18/frame18), bc_before (pc/step/tray_copy),
s18g (s18/step/frame18g), s18g2 (s18/step/frame18g2), f17 (pc/step/frame17), s18_0 (s18/step/frame18), s18f (frame18f)
"""
import json
import sys
import time
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

S = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/'
PC = S + 'pc/'
OUT = PC + 'verify/F1-P2R-core/'
v = sys.argv[1]


def trsf(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


ident = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
if v == 'bc_after':
    path, m, dx, dz = PC + 'step_after/tray_native.step', json.load(open(PC + 'pc_after_transforms.json'))['tray']['world'], 225.6, 0.0
elif v == 's18_after':
    path, m, dx, dz = PC + 'step_after_s18/frame18_native.step', json.load(open(PC + 'pc_after_transforms_s18.json'))['frame18']['world'], 676.8, 4.5
elif v == 'bc_before':
    path, m, dx, dz = PC + 'step/tray_copy_native.step', json.load(open(PC + 'pc_transforms.json'))['tray_copy']['world'], 225.6, 0.0
elif v == 'f17':
    path, m, dx, dz = PC + 'step/frame17_native.step', json.load(open(PC + 'pc_transforms.json'))['frame17']['world'], 451.2, 0.0
elif v == 's16tray':
    path, m, dx, dz = S + 's16/tray_native.step', json.load(open(S + 's16/version_info.json'))['tray_world'], 451.2, 0.0
elif v in ('s18g', 's18g2', 's18_0', 's18f'):
    fn = {'s18g': 'frame18g', 's18g2': 'frame18g2', 's18_0': 'frame18', 's18f': 'frame18f'}[v]
    path, m, dx, dz = S + 's18/step/%s_native.step' % fn, ident, 225.6, 0.0
else:
    raise SystemExit('unknown variant')
t0 = time.time()
vals = cq.importers.importStep(path).vals()
print(v, path, 'solids', len(vals), 'import %.1f s' % (time.time() - t0), flush=True)
s = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
s = cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, trsf(m, dx, dz), True).Shape())
b = s.BoundingBox()
print('robot bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f vol %.1f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, s.Volume()), flush=True)
box = cq.Solid.makeBox(40, 44, 44, cq.Vector(5, 43, 37))      # x 5..45, y 43..87, z 37..81
loc = s.intersect(box)
lb = loc.BoundingBox()
print('clip vol %.2f bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (loc.Volume(), lb.xmin, lb.xmax, lb.ymin, lb.ymax, lb.zmin, lb.zmax), flush=True)
loc.exportBrep(OUT + 'clip_%s.brep' % v)
# mirror-side clip too (left P2, x -45..-5) for a symmetry reference
boxL = cq.Solid.makeBox(40, 44, 44, cq.Vector(-45, 43, 37))
locL = s.intersect(boxL)
locL.exportBrep(OUT + 'clipL_%s.brep' % v)
print('saved, total %.1f s' % (time.time() - t0), flush=True)
