"""Exact planar sections of Fred's V-wheel frame (robot coords xr) + neighbours, for the Stage 18 design.
Writes sections.json {plane_key: [[ [u,v],... ], ...]} and prints loop bboxes."""
import os, sys, json
W = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage16_wheel_wells'
sys.path.insert(0, W)
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
from OCP.TopTools import TopTools_HSequenceOfShape
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE, TopAbs_WIRE
from OCP.BRepAdaptor import BRepAdaptor_CompCurve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.TopoDS import TopoDS
os.chdir(W)
from s16_load import load, tr
F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage18_refinement/step/frame17_fred_native.step'

def section(shape, axis, val):
    n = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    p = [0, 0, 0]; p['xyz'.index(axis)] = val
    sec = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(*p), gp_Dir(*n)))
    sec.Build()
    edges = TopTools_HSequenceOfShape()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE)
    while ex.More():
        edges.Append(ex.Current()); ex.Next()
    wires = TopTools_HSequenceOfShape()
    ShapeAnalysis_FreeBounds.ConnectEdgesToWires_s(edges, 1e-4, False, wires)
    loops = []
    for i in range(1, wires.Length() + 1):
        w = TopoDS.Wire_s(wires.Value(i))
        c = BRepAdaptor_CompCurve(w)
        d = GCPnts_QuasiUniformDeflection(c, 0.02)
        pts = []
        for k in range(1, d.NbPoints() + 1):
            q = d.Value(k)
            xyz = (q.X(), q.Y(), q.Z())
            uv = [xyz[j] for j in range(3) if j != 'xyz'.index(axis)]
            pts.append([round(uv[0], 3), round(uv[1], 3)])
        loops.append(pts)
    return loops

PLANES = [('x', v) for v in (0.0, 20.0, 30.0, 33.0, 36.0, 37.4, 39.1, 41.2, 43.87, 50.0, 54.28, 60.78, -36.0, -37.4, -43.87, -54.28, -60.78)] + \
         [('y', v) for v in (71.5, 60.0, 50.0, 40.0, 26.5, 0.0, -12.0, -20.0, -26.9, -33.0, -40.0, -45.0, -50.0, -55.0, -60.0, -64.0, -68.0, -72.0, -75.5, -80.0, -84.0, -88.0)] + \
         [('z', v) for v in (12.5, 16.0, 20.0, 25.0, 30.0, 35.0, 40.0, 44.0, 48.0, 51.0)]
out = {}
fr = cq.importers.importStep(F).val().translate(cq.Vector(225.6, 0, 0))
bb = fr.BoundingBox()
print('frame bbox', [round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], flush=True)
for ax, v in PLANES:
    L = section(fr, ax, v)
    out['frame %s %.2f' % (ax, v)] = L
    print('frame %s=%.2f loops %d' % (ax, v, len(L)), flush=True)
parts = {'motor_R': load('motor_R', tr('motor_R')), 'stage11': load('stage11', tr('stage11')), 'linesensor': load('linesensor', tr('linesensor'))}
for k, s in parts.items():
    b = s.BoundingBox()
    print(k, 'solids', len(s.Solids()), 'bbox', [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], flush=True)
    for i, so in enumerate(s.Solids()):
        b = so.BoundingBox()
        print('   solid %d vol %.1f bbox %s' % (i, so.Volume(), [round(v, 2) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]))
for ax, v in [('x', 0.0), ('x', 31.0), ('x', 33.0), ('y', -33.5), ('y', -27.0), ('z', 40.0), ('z', 44.5), ('z', 36.0)]:
    out['stage11 %s %.2f' % (ax, v)] = section(parts['stage11'], ax, v)
for ax, v in [('x', 36.0), ('x', 40.0), ('x', 44.0), ('y', -57.0), ('y', -62.0), ('z', 30.0)]:
    out['motor_R %s %.2f' % (ax, v)] = section(parts['motor_R'], ax, v)
for ax, v in [('z', 9.7), ('z', 8.0), ('y', 41.1)]:
    out['linesensor %s %.2f' % (ax, v)] = section(parts['linesensor'], ax, v)
json.dump(out, open('sections.json', 'w'))
print('done')
