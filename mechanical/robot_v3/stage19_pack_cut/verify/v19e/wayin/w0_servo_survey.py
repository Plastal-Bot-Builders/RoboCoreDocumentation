"""w0: servo_lift solids in robot coordinates (19e and 19d exports, bc and s18) - names, volumes, bboxes."""
import json, sys, time
import cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'verify/v19e/wayin/'
CASES = {
    'bc_19e': (PC + 'step_after/', PC + 'pc_after_transforms.json', 225.6, 0.0),
    'bc_19d': (PC + 'before_19e/step_after/', PC + 'before_19e/pc_after_transforms.json', 225.6, 0.0),
    's18_19e': (PC + 'step_after_s18/', PC + 'pc_after_transforms_s18.json', 676.8, 4.5),
    's18_19d': (PC + 'before_19e/step_after_s18/', PC + 'before_19e/pc_after_transforms_s18.json', 676.8, 4.5),
}

def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t

def bb(s):
    b = s.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)

for case, (sd, tj, DX, DZ) in CASES.items():
    T = json.load(open(tj))
    m = T['servo_lift']['world']
    t = trsf_from(m, DX, DZ)
    t0 = time.time()
    vals = cq.importers.importStep(sd + 'servo_lift_native.step').vals()
    sols = []
    for v in vals:
        for s in v.Solids():
            sols.append(cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape()))
    print('== %s: %d vals, %d solids, import %.1f s; R rows %s; t(mm) %.3f %.3f %.3f' % (
        case, len(vals), len(sols), time.time() - t0, [m[0:3], m[4:7], m[8:11]], m[3] * 10 + DX, m[7] * 10, m[11] * 10 + DZ), flush=True)
    tot = 0
    for i, s in enumerate(sols):
        b = bb(s)
        tot += s.Volume()
        print('  solid %2d vol %9.3f faces %4d  x %8.3f..%8.3f  y %8.3f..%8.3f  z %8.3f..%8.3f valid %s' % (
            i, s.Volume(), len(s.Faces()), *b, s.isValid()), flush=True)
    c = cq.Compound.makeCompound(sols)
    print('  total vol %.3f  bbox %s' % (tot, ['%.3f' % v for v in bb(c)]), flush=True)
    BRepTools.Write_s(c.wrapped, OUT + 'servo_robot_%s.brep' % case)
print('done')
