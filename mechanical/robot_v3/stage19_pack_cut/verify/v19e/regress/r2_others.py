"""Stage 19e regression, part 2b: every exported part except the three cut_g targets, both robots, 19d vs 19e:
volume, surface area, exact (optimal) bounding box in robot coordinates, topology counts, and the world matrix.
Also a face-signature comparison (surface type, area, centroid) so a moved/re-shaped face would show even if the
totals happened to agree.  Output: r2_others_out.txt"""
import json
import math
import sys
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/regress/')
from common import *  # noqa

L = Log('r2_others_out.txt')
TG = set(TARGETS)


def face_sigs(shape):
    out = []
    for f in items(shape, TopAbs_FACE):
        p = GProp_GProps()
        BRepGProp.SurfaceProperties_s(f, p)
        c = p.CentreOfMass()
        out.append((int(BRepAdaptor_Surface(TopoDS.Face_s(f)).GetType()), p.Mass(), c.X(), c.Y(), c.Z()))
    return sorted(out)


n_ok = n_bad = 0
for robot in ('bc', 's18'):
    Td, Te = transforms('19d', robot), transforms('19e', robot)
    for key in Td:
        if (robot, key) in TG:
            continue
        P, S = {}, {}
        for st in ('19d', '19e'):
            s = load_robot_part(st, robot, key)
            if s is None:
                P[st] = None
                continue
            P[st] = props(s)
            S[st] = face_sigs(s)
        if P['19d'] is None or P['19e'] is None:
            wm = Td[key]['world'] == Te[key]['world']
            L('%-4s %-14s NO GEOMETRY IN THE EXPORT: 19d %s, 19e %s (STEP has no shape) | world same %s | Fusion volume 19d %.4f 19e %.4f' % (
                robot, key, 'empty' if P['19d'] is None else 'has shape', 'empty' if P['19e'] is None else 'has shape', wm,
                Td[key]['volume_mm3'], Te[key]['volume_mm3']))
            continue
        a, e = P['19d'], P['19e']
        dv, da = e['volume'] - a['volume'], e['area'] - a['area']
        dbb = max(abs(x - y) for x, y in zip(a['bbox'], e['bbox']))
        topo = all(a[k] == e[k] for k in ('solids', 'shells', 'faces', 'edges', 'vertices'))
        fs = len(S['19d']) == len(S['19e']) and all(x[0] == y[0] and max(abs(u - v) for u, v in zip(x[1:], y[1:])) <= 1e-9
                                                    for x, y in zip(S['19d'], S['19e']))
        wm = Td[key]['world'] == Te[key]['world']
        ok = abs(dv) <= 1e-9 and abs(da) <= 1e-9 and dbb <= 1e-9 and topo and fs and wm
        n_ok += ok
        n_bad += not ok
        L('%-4s %-14s %s | vol %.4f -> %.4f (%+.2e) | area %.4f -> %.4f (%+.2e) | bbox max|d| %.1e  %s | solids %d faces %d edges %d | faces same %s | world same %s' % (
            robot, key, 'SAME' if ok else 'CHANGED', a['volume'], e['volume'], dv, a['area'], e['area'], da, dbb,
            fmt_bb(e['bbox']), e['solids'], e['faces'], e['edges'], fs, wm))
L('parts identical: %d, changed: %d' % (n_ok, n_bad))
L('done', L.t())
