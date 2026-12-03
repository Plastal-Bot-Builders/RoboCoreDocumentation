"""v1: servo_lift (all solids) + frame (tray / frame18) -> robot coordinates, from the STEP exports, my own reader.
Saves servo_<case>.brep, frame_full_<case>.brep, crop_<case>.brep (frame Common box), faces_<case>.brep (faces of the
full frame whose bbox meets the box, no boolean). Prints volumes / bboxes so they can be compared with the JSON and with
the earlier agent's files."""
import sys, json, time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/wayin2/')
from lib2 import *
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer

BOX = (-16.0, 34.0, 34.0, 83.0, 62.0, 90.0)
if '--wide' in sys.argv:
    BOX = (-34.0, 34.0, 34.0, 83.0, 62.0, 90.0)
TAG = 'wide_' if '--wide' in sys.argv else ''
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]


def read_step_solids(fn):
    r = STEPControl_Reader()
    st = r.ReadFile(fn)
    assert st == IFSelect_RetDone, 'read failed %s' % fn
    r.TransferRoots()
    sh = r.OneShape()
    return subshapes(sh, TopAbs_SOLID)


def xf(s, t):
    return BRepBuilderAPI_Transform(s, t, True).Shape()


def fmt_bb(b):
    return 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (b[0], b[3], b[1], b[4], b[2], b[5])


for case, (sd, tj, fkey, DX, DZ) in CASES.items():
    if ONLY and case not in ONLY:
        continue
    T = json.load(open(tj))
    t0 = time.time()
    if not TAG:
        # servo
        m = T['servo_lift']['world']
        t = trsf_from(m, DX, DZ)
        sols = [xf(s, t) for s in read_step_solids(sd + 'servo_lift_native.step')]
        print('== %s servo_lift: %d solids (%.1f s); robot translation %.3f %.3f %.3f' % (
            case, len(sols), time.time() - t0, m[3] * 10 + DX, m[7] * 10, m[11] * 10 + DZ), flush=True)
        tot = 0
        for i, s in enumerate(sols):
            v = volume(s)
            tot += v
            print('  solid %2d %-9s vol %9.3f faces %4d %s valid %s' % (i, GROUP_OF[i], v, len(subshapes(s, TopAbs_FACE)),
                                                                     fmt_bb(bbox(s)), BRepCheck_Analyzer(s).IsValid()), flush=True)
        S = compound(sols)
        print('  total vol %.3f bbox %s' % (tot, fmt_bb(bbox(S))), flush=True)
        write_brep(S, W2 + 'servo_%s.brep' % case)
    # frame
    t1 = time.time()
    fs = read_step_solids(sd + '%s_native.step' % fkey)
    assert len(fs) == 1, len(fs)
    F = xf(fs[0], trsf_from(T[fkey]['world'], DX, DZ))
    print('== %s %s: read+xf %.1f s, vol %.3f (json %.3f), faces %d, %s, valid %s' % (
        case, fkey, time.time() - t1, volume(F), T[fkey]['volume_mm3'], len(subshapes(F, TopAbs_FACE)), fmt_bb(bbox(F)),
        BRepCheck_Analyzer(F).IsValid()), flush=True)
    if not TAG:
        write_brep(F, W2 + 'frame_full_%s.brep' % case)
    x0, x1, y0, y1, z0, z1 = BOX
    bx = BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()
    t2 = time.time()
    op = BRepAlgoAPI_Common(F, bx)
    C = op.Shape()
    csol = subshapes(C, TopAbs_SOLID)
    print('  crop %s: done %s, %.1f s, solids %d, vol %.3f, faces %d, %s, valid %s' % (
        BOX, op.IsDone(), time.time() - t2, len(csol), volume(C), len(subshapes(C, TopAbs_FACE)), fmt_bb(bbox(C)),
        BRepCheck_Analyzer(C).IsValid()), flush=True)
    write_brep(C, W2 + '%scrop_%s.brep' % (TAG, case))
    fl = []
    for f in subshapes(F, TopAbs_FACE):
        b = bbox(f)
        if b[3] < x0 or b[0] > x1 or b[4] < y0 or b[1] > y1 or b[5] < z0 or b[2] > z1:
            continue
        fl.append(f)
    write_brep(compound(fl), W2 + '%sfaces_%s.brep' % (TAG, case))
    print('  face subset (no boolean): %d faces' % len(fl), flush=True)
print('done', flush=True)
