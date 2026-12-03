"""v13: hardware near the lift servo (from pc_hw*.json): where it sits relative to the servo's way in. Distance from the
whole servo at a few way-in poses to each hardware item within 40 mm of the servo (hardware in its final place)."""
import sys, json, time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

HWDIR = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
CFG = {'bc_19e': (PC + 'pc_hw.json', 225.6, 0.0), 's18_19e': (PC + 'pc_hw_s18.json', 676.8, 4.5)}
_cache = {}


def load(fn):
    if fn not in _cache:
        r = STEPControl_Reader()
        r.ReadFile(HWDIR + fn)
        r.TransferRoots()
        _cache[fn] = r.OneShape()
    return _cache[fn]


for case, (hj, DX, DZ) in CFG.items():
    S = read_brep(W2 + 'servo_%s.brep' % case)
    H = json.load(open(hj))['hw']
    print('== %s: %d hardware items in %s' % (case, len(H), hj.split('/')[-1]), flush=True)
    for h in H:
        m = h['world']
        p = (m[3] * 10 + DX, m[7] * 10, m[11] * 10 + DZ)
        if not (-25 < p[0] < 45 and 25 < p[1] < 95 and 45 < p[2] < 110):
            continue
        shp = BRepBuilderAPI_Transform(load(h['step']), trsf_from(m, DX, DZ), True).Shape()
        b = bbox(shp)
        ds = []
        for dx, dz in ((0.0, 0.0), (-2.7, 0.0), (-2.7, 5.0), (-3.5, 0.0), (-2.7, 25.0)):
            ds.append('dx %+.1f dz %4.1f: %.3f' % (dx, dz, dist(moved(S, dx, 0, dz), shp)[0]))
        print('  %-52s bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f | servo distance %s' % (
            h['label'][:52], b[0], b[3], b[1], b[4], b[2], b[5], '; '.join(ds)), flush=True)
print('done', flush=True)
