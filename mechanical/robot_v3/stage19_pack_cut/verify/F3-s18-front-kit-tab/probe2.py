"""F3-s18-front-kit-tab: replicate pc_check.py's shank-vs-frame intersection for the lift servo kit tab screws
(s18 front / rear vs frame18, bc front / rear vs tray), then measure the same thing in independent ways:
crop-first boolean, point classification on the thread ring, distance. Robot coordinates (mm)."""
import json
import math
import sys
import time
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepCheck import BRepCheck_Analyzer

PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
HWD = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/'
TA = json.load(open(PC + 'pc_after_transforms.json'))
TS = json.load(open(PC + 'pc_after_transforms_s18.json'))
HA = json.load(open(PC + 'pc_hw.json'))
HS = json.load(open(PC + 'pc_hw_s18.json'))


def trsf_from(m, dx, dz):
    t = gp_Trsf()
    t.SetValues(m[0], m[1], m[2], m[3] * 10 + dx, m[4], m[5], m[6], m[7] * 10, m[8], m[9], m[10], m[11] * 10 + dz)
    return t


def apply(shape, t):
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())


def box(b, m):
    return cq.Solid.makeBox(b.xlen + 2 * m, b.ylen + 2 * m, b.zlen + 2 * m, cq.Vector(b.xmin - m, b.ymin - m, b.zmin - m))


def inter_check(a, b):
    """exactly pc_check.inter (without the exception fallback, so we see errors)."""
    bb = b.BoundingBox()
    c1 = a.intersect(box(bb, 1.0))
    v1 = c1.Volume()
    r = c1.intersect(b)
    return v1, r.Volume(), c1


def solids(s):
    out = []
    e = TopExp_Explorer(s.wrapped, TopAbs_SOLID)
    while e.More():
        out.append(TopoDS.Solid_s(e.Current()))
        e.Next()
    return out


def inside(sols, p):
    for so in sols:
        st = BRepClass3d_SolidClassifier(so, gp_Pnt(*p), 1e-6).State()
        if st in (TopAbs_IN, TopAbs_ON):
            return True
    return False


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


s = cq.importers.importStep(HWD + 'Screw_MG90S_kit_tab_PWA2.0x8_selftap.step').val()
b = s.BoundingBox()
print('tab screw native bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f vol %.3f' % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, s.Volume()))
head = s.intersect(cq.Solid.makeBox(20, 20, b.zmax + 1, cq.Vector(-10, -10, 0)))
shank = s.intersect(cq.Solid.makeBox(20, 20, -b.zmin + 1, cq.Vector(-10, -10, b.zmin - 1)))
sb = shank.BoundingBox()
print('shank native bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f vol %.3f (cyl r1 x %.2f = %.3f)' % (
    sb.xmin, sb.xmax, sb.ymin, sb.ymax, sb.zmin, sb.zmax, shank.Volume(), -sb.zmin, math.pi * (-sb.zmin)))
# radius profile of the shank along z (native): classify points at r on +x
shs = solids(shank)
prof = []
for zq in [-0.2, -1, -2, -3, -4, -5, -6, -7, -7.5, -7.9]:
    rmax = 0.0
    for i in range(0, 121):
        r = i * 0.01
        if inside(shs, (r, 0.0, zq)):
            rmax = r
    prof.append('z %.1f r %.2f' % (zq, rmax))
print('shank radius by native z: ' + ', '.join(prof))

parts = {}
t0 = time.time()
fr18 = cq.importers.importStep(PC + 'step_after_s18/frame18_native.step').val()
parts['frame18'] = apply(fr18, trsf_from(TS['frame18']['world'], 676.8, 4.5))
tray = cq.importers.importStep(PC + 'step_after/tray_native.step').val()
parts['tray'] = apply(tray, trsf_from(TA['tray']['world'], 225.6, 0.0))
print('frames loaded + transformed in %.1f s' % (time.time() - t0), flush=True)
for k, P in parts.items():
    print('%s valid %s, solids %d, vol %.1f' % (k, BRepCheck_Analyzer(P.wrapped).IsValid(), len(solids(P)), P.Volume()), flush=True)

cases = [('s18', 'frame18', HS, 676.8, 4.5), ('bc', 'tray', HA, 225.6, 0.0)]
for rob, pk, HJ, dx, dz in cases:
    for h in HJ['hw']:
        if 'kit tab' not in h['label'] or '77.0' not in h['label']:
            continue
        t = trsf_from(h['world'], dx, dz)
        sh = apply(shank, t)
        hd = apply(head, t)
        bb = sh.BoundingBox()
        print('\n[%s] %s  shank bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f, scale %.17f form %s' % (
            rob, h['label'], bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, t.ScaleFactor(), t.Form()), flush=True)
        P = parts[pk]
        v1, v, c1 = inter_check(P, sh)
        print('   pc_check method: crop(frame, shank bbox+1) vol %.3f -> shank common %.3f mm3' % (v1, v), flush=True)
        # same with the screw transform made exactly orthonormal
        m = h['world']
        rows = [[round(m[0]), round(m[1]), round(m[2])], [round(m[4]), round(m[5]), round(m[6])], [round(m[8]), round(m[9]), round(m[10])]]
        t2 = gp_Trsf()
        t2.SetValues(rows[0][0], rows[0][1], rows[0][2], m[3] * 10 + dx, rows[1][0], rows[1][1], rows[1][2], m[7] * 10,
                     rows[2][0], rows[2][1], rows[2][2], m[11] * 10 + dz)
        sh2 = apply(shank, t2)
        v1b, vb, _ = inter_check(P, sh2)
        print('   orthonormalised screw transform: crop %.3f -> common %.3f mm3' % (v1b, vb), flush=True)
        # crop-first with a fixed, larger box, then common with the shank
        big = cq.Solid.makeBox(14, 12, 14, cq.Vector(9.0, bb.ymin - 5, 70.0))
        c2 = P.intersect(big)
        v2 = c2.intersect(sh).Volume()
        print('   crop-first (x 9..23, y +-5, z 70..84) vol %.3f -> common %.3f mm3' % (c2.Volume(), v2), flush=True)
        # point classification on the thread ring around the axis (axis along +x from x 12; ring r 0.86..0.99)
        yc, zc = 0.5 * (bb.ymin + bb.ymax), 0.5 * (bb.zmin + bb.zmax)
        cs = solids(c2)
        hits, tot = 0, 0
        per_x = []
        for xi in range(0, 33):
            x = 12.1 + xi * 0.25
            n = 0
            for ai in range(24):
                a = math.radians(ai * 15)
                for r in (0.88, 0.94, 0.99):
                    tot += 1
                    if inside(cs, (x, yc + r * math.cos(a), zc + r * math.sin(a))):
                        hits += 1
                        n += 1
            per_x.append('%.2f:%d' % (x, n))
        print('   ring sample (axis y %.3f z %.3f, r 0.88/0.94/0.99): %d / %d points in frame material' % (yc, zc, hits, tot))
        print('   per x (72 pts each): ' + ' '.join(per_x))
        print('   distance shank-frame %.4f, head-frame %.4f' % (dist(sh, c2), dist(hd, c2)), flush=True)
