"""Where do the s18 non-lift screws land? bbox of the Stage 18 deck / bridge (state 18g exports; x_native = xr - 225.6)
and distance from each s18 non-lift M3x10 head point to those parts."""
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.gp import gp_Pnt
S = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d77e9da1-fe8a-4c28-88c7-ae85c8e214c4/scratchpad/s18/step/'
parts = {}
for k in ('deck18g', 'bridge18g'):
    s = cq.importers.importStep(S + k + '_native.step').val()
    s = s.translate(cq.Vector(225.6, 0, 0))
    parts[k] = s
    b = s.BoundingBox()
    print('%-10s solids %d vol %.0f  xr %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f' % (k, len(s.Solids()), s.Volume(), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
pts = {'M3x10 top (31.8,-47.6,40.2)': (31.8, -47.6, 40.2), 'M3x10 top (31.8,-69.1,40.2)': (31.8, -69.1, 40.2),
       'M3x10 top (-31.8,-47.6,40.2)': (-31.8, -47.6, 40.2), 'M3x10 bridge (37.8,-33,44.5)': (37.8, -33.0, 44.5),
       'M3x10 bridge (37.8,-33,38.5)': (37.8, -33.0, 38.5), 'M2x6 PCB (30.6,26.2,45.5)': (30.6, 26.2, 45.5),
       'M2x6 PCB (30.8,-26.9,45.5)': (30.8, -26.9, 45.5)}
for lab, p in pts.items():
    v = BRepBuilderAPI_MakeVertex(gp_Pnt(*p)).Vertex()
    out = []
    for k, s in parts.items():
        d = BRepExtrema_DistShapeShape(v, s.wrapped)
        d.Perform()
        out.append('%s %.2f' % (k, d.Value()))
    print('  %-32s %s' % (lab, ' | '.join(out)))
