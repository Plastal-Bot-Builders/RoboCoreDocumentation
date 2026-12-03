"""w1: frame (tray / frame18) for each case -> robot coordinates; save full solid + crop (box Common) + face subset as BREP.
Crop box (robot mm) covers the servo's swept volume (descent at x -2.7 from dz +30, slide to x 0) with >= 5 mm margin."""
import json, sys, time
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/v19e/wayin/'
CASES = {
    'bc_19e': (PC + 'step_after/tray_native.step', PC + 'pc_after_transforms.json', 'tray', 225.6, 0.0),
    'bc_19d': (PC + 'before_19e/step_after/tray_native.step', PC + 'before_19e/pc_after_transforms.json', 'tray', 225.6, 0.0),
    's18_19e': (PC + 'step_after_s18/frame18_native.step', PC + 'pc_after_transforms_s18.json', 'frame18', 676.8, 4.5),
    's18_19d': (PC + 'before_19e/step_after_s18/frame18_native.step', PC + 'before_19e/pc_after_transforms_s18.json', 'frame18', 676.8, 4.5),
}
ONLY = sys.argv[1:]
BOX = (-16.0, 32.0, 36.0, 81.0, 64.0, 120.0)

def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t

def fbox(f):
    b = Bnd_Box()
    BRepBndLib.Add_s(f.wrapped, b)
    return b.Get()

for case, (fn, tj, key, DX, DZ) in CASES.items():
    if ONLY and case not in ONLY:
        continue
    T = json.load(open(tj))
    t0 = time.time()
    vals = cq.importers.importStep(fn).vals()
    sols = [s for v in vals for s in v.Solids()]
    print('== %s %s: %d vals %d solids, import %.1f s, json vol %.3f' % (case, key, len(vals), len(sols), time.time() - t0, T[key]['volume_mm3']), flush=True)
    assert len(sols) == 1, 'expected one solid'
    t = trsf_from(T[key]['world'], DX, DZ)
    S = cq.Shape.cast(BRepBuilderAPI_Transform(sols[0].wrapped, t, True).Shape())
    b = S.BoundingBox()
    print('  full: vol %.3f faces %d valid %s bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (S.Volume(), len(S.Faces()), S.isValid(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), flush=True)
    BRepTools.Write_s(S.wrapped, OUT + 'frame_full_%s.brep' % case)
    x0, x1, y0, y1, z0, z1 = BOX
    boxs = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    t1 = time.time()
    C = S.intersect(boxs)
    cb = C.BoundingBox()
    print('  crop (Common with box): %.1f s, vol %.3f, solids %d, faces %d, valid %s, bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (
        time.time() - t1, C.Volume(), len(C.Solids()), len(C.Faces()), C.isValid(), cb.xmin, cb.xmax, cb.ymin, cb.ymax, cb.zmin, cb.zmax), flush=True)
    BRepTools.Write_s(C.wrapped, OUT + 'frame_crop_%s.brep' % case)
    # face subset (no boolean): faces of the full solid whose bbox meets the crop box
    bld = BRep_Builder(); comp = TopoDS_Compound(); bld.MakeCompound(comp)
    n = 0
    for f in S.Faces():
        fx0, fy0, fz0, fx1, fy1, fz1 = fbox(f)
        if fx1 < x0 or fx0 > x1 or fy1 < y0 or fy0 > y1 or fz1 < z0 or fz0 > z1:
            continue
        bld.Add(comp, f.wrapped); n += 1
    BRepTools.Write_s(comp, OUT + 'frame_faces_%s.brep' % case)
    print('  face subset: %d faces' % n, flush=True)
print('done', flush=True)
