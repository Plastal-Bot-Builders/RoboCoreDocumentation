"""Bounding boxes of the hardware STEP library files used by bc / s18 (axis +Z, seat at z=0): does each file match its name?"""
import glob, os
import cadquery as cq
L = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
for f in sorted(glob.glob(L + '*.step')):
    try:
        vals = cq.importers.importStep(f).vals()
        sol = [s for v in vals for s in v.Solids()]
        bb = cq.Compound.makeCompound(vals).BoundingBox()
        vol = sum(s.Volume() for s in sol)
        print('%-44s solids %d  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f  vol %.1f' % (os.path.basename(f), len(sol), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, vol), flush=True)
    except Exception as e:
        print(os.path.basename(f), 'ERR', e)
