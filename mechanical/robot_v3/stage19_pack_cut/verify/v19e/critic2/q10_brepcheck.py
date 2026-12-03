"""q10: B-rep validity (BRepCheck_Analyzer) of the changed parts, 19d vs 19e, and of every face near the 19e cuts;
free (unshared) edges count via ShapeAnalysis_FreeBounds; tessellation of the regions near the cuts (BRepMesh) with a
closed-mesh test (every triangle edge shared by exactly two triangles) on the cropped regions.
usage: q10_brepcheck.py"""
import sys
import time
sys.path.insert(0, '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/verify/v19e/critic2/')
from q0_lib import *
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
from OCP.TopTools import TopTools_HSequenceOfShape
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_SHELL

t0 = time.time()


def free_edges(shape):
    fb = ShapeAnalysis_FreeBounds(wrap(shape), 1e-6, False, False)
    w = fb.GetClosedWires()
    o = fb.GetOpenWires()
    n = 0
    for s in (w, o):
        ex = TopExp_Explorer(s, TopAbs_EDGE)
        while ex.More():
            n += 1
            ex.Next()
    return n


def mesh_closed(shape, defl=0.01):
    BRepMesh_IncrementalMesh(wrap(shape), defl, False, 0.2, True)
    edges = {}
    ntri = 0
    for f in faces_of(shape):
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is None:
            return None, 'face without triangulation'
        tr = loc.Transformation()
        pts = {}
        for i in range(1, tri.NbNodes() + 1):
            p = tri.Node(i).Transformed(tr)
            pts[i] = (round(p.X(), 5), round(p.Y(), 5), round(p.Z(), 5))
        for i in range(1, tri.NbTriangles() + 1):
            a, b, c = tri.Triangle(i).Get()
            ntri += 1
            for u, v in ((a, b), (b, c), (c, a)):
                k = tuple(sorted((pts[u], pts[v])))
                edges[k] = edges.get(k, 0) + 1
    bad = sum(1 for v in edges.values() if v != 2)
    return ntri, bad


jobs = [('bc', 'tray'), ('s18', 'frame18'), ('bc', 'upper_bridge')]
for robot, key in jobs:
    for state in ('before', 'after'):
        s = part(state, robot, key)
        t1 = time.time()
        an = BRepCheck_Analyzer(s.wrapped, True)
        ok = an.IsValid()
        nsh = 0
        ex = TopExp_Explorer(s.wrapped, TopAbs_SHELL)
        while ex.More():
            nsh += 1
            ex.Next()
        print('%-4s %-13s %s: BRepCheck valid %s, shells %d, faces %d, free edges %d  [check %.0f s, total %.0f s]' % (
            robot, key, '19d' if state == 'before' else '19e', ok, nsh, len(faces_of(s)), free_edges(s), time.time() - t1, time.time() - t0), flush=True)
        if not ok:
            nbad = 0
            for f in faces_of(s):
                if not BRepCheck_Analyzer(f, True).IsValid():
                    nbad += 1
                    b = cq.Shape.cast(f).BoundingBox()
                    if nbad <= 12:
                        print('     invalid face %s' % bbs(b), flush=True)
            print('     invalid faces: %d' % nbad, flush=True)
# closed-mesh test on the crops / the bridge
for robot, key, src in (('bc', 'tray', 'servo'), ('s18', 'frame18', 'servo')):
    for state in ('before', 'after'):
        c = read_brep(CRIT1 + 'k1_%s_%s_%s_%s.brep' % (robot, key, state, src))
        r = mesh_closed(c)
        print('%-4s %-8s crop %s %s: BRepCheck valid %s; mesh triangles %s, edges not shared by exactly 2 triangles %s' % (
            robot, key, src, '19d' if state == 'before' else '19e', BRepCheck_Analyzer(c.wrapped, True).IsValid(), r[0], r[1]), flush=True)
for state in ('before', 'after'):
    s = part(state, 'bc', 'upper_bridge')
    r = mesh_closed(s, 0.02)
    print('bc   upper_bridge %s: mesh triangles %s, edges not shared by exactly 2 triangles %s' % ('19d' if state == 'before' else '19e', r[0], r[1]), flush=True)
print('done %.0f s' % (time.time() - t0), flush=True)
