"""Stage 17 (Fred, 2026-11-02): skeleton floor + open-top wheel wells on the V-wheel version's own frame.

Runs the Stage 16 build in memory (s16_frame: tray-copy export -> fills -> fenders -> branding D; a CadQuery STEP
re-import of frame16 misbehaves in booleans, so it is not used as the start), then:
  1. Wheel wells open on top: between rib and outer wall, everything above the axle within 13 mm of it goes, so the
     hoods disappear; the low arch feet in front of / behind each wheel stay as ties. The 1 mm bearing collars are
     added back afterwards.
  2. Floor truss from s17_skeleton.py: one fuzzy cut of all windows (z 10.0..14.8), one fuzzy union of the strut
     patches over the old octagon windows (z 10.5..14.55, the floor's own thickness).
Writes frame17_native.step (version-native, x = XC + xr) and scratchpad frame17_rel.step.
Usage: uv run --offline --no-project --python 3.12 --with cadquery python -I s17_frame.py
"""
import json
import sys
import cadquery as cq

sys.path.insert(0, '.')
from s16_load import S
import s16_frame as F16

XC = -225.6
CFG = json.load(open('s16_frame.json'))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def prism(geo, z0, z1):
    """GeoJSON-style polygon mapping -> solid extruded from z0 to z1."""
    rings = geo['coordinates']
    wp = cq.Workplane('XY').workplane(offset=z0)
    outer = cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in rings[0][:-1]], close=True)
    inner = [cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in r[:-1]], close=True) for r in rings[1:]]
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, inner), cq.Vector(0, 0, z1 - z0))


def build():
    frame = F16.build_frame()                        # Stage 16 geometry, in memory
    v0 = frame.Volume()
    for key in ('FRONT', 'REAR'):
        c = CFG[key]
        for sx in (1, -1):
            x0, x1 = sorted((sx * (c['rib'][1] - 0.05), sx * (c['wall'][0] + 0.05)))
            frame = frame.cut(box(x0, x1, c['ya'] - 13.05, c['ya'] + 13.05, c['za'], 40.0))
        _, _, coll, hole = F16.corner(F16.FRONT if key == 'FRONT' else F16.REAR)
        collars = coll.cut(hole)                     # the opening cut took the collars' upper halves: put them back
        frame = frame.fuse(collars).fuse(F16.mirror_x(collars))
    v1 = frame.Volume()
    plan = json.load(open('s17_windows.json'))
    cuts = cq.Compound.makeCompound([prism(g, 10.0, 14.8) for g in plan['windows']])
    adds = cq.Compound.makeCompound([prism(g, 10.5, 14.55) for g in plan['add']])
    frame = frame.cut(cuts, tol=1e-4)                # one boolean each, fuzzy: the frame has ~5,800 faces
    v2 = frame.Volume()
    print('after wells %.0f, after windows %.0f, solids %d' % (v1, v2, len(frame.Solids())), flush=True)
    frame = frame.fuse(adds, tol=1e-4)
    v3 = frame.Volume()
    bb = frame.BoundingBox()
    print('volumes mm3: Stage 16 %.0f, wells opened %.0f (%+.0f), windows %.0f (%+.0f), struts %.0f (%+.0f); total %+.0f' % (
        v0, v1, v1 - v0, v2, v2 - v1, v3, v3 - v2, v3 - v0))
    print('bbox x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, solids %d' % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax,
                                                                     len(frame.Solids())))
    cq.exporters.export(cq.Workplane().add(frame), S + 'frame17_rel.step')
    cq.exporters.export(cq.Workplane().add(frame.translate((XC, 0, 0))), 'frame17_native.step')
    json.dump({'volume_mm3': v3, 'from_stage16_mm3': v0}, open('s17_frame.json', 'w'), indent=1)
    return frame


if __name__ == '__main__':
    build()
