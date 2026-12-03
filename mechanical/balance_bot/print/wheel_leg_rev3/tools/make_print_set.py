"""Builds the print set for the wheel-leg bot rev 3:
  ../stl/RoboCore_WheelLeg_r3_NN_<part>_<material>_x<qty>.stl   one file per part, already in its print orientation
  ../plates/Plate_N_<name>.3mf                                    parts laid out for a Bambu Lab A1 mini (180 x 180 bed)
  ../preview/Plate_N_<name>.png, ../preview/all_plates.png        top views of the plates
  ../manifest.json                                                volumes, masses, orientations, plates
Run: uv run --no-project --python 3.12 --with trimesh --with numpy --with scipy --with networkx --with rtree
     --with pymeshfix --with matplotlib --with mapbox_earcut --with lxml --with cadquery python make_print_set.py"""
import json
import os
import sys
import numpy as np
import trimesh
sys.path.insert(0, os.path.dirname(__file__))
from parts import BB, PARTS
from walls import source
from orient import up_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
BED, MARGIN, GAP = 180.0, 6.0, 6.0          # Bambu Lab A1 mini
RHO = {'PETG': 1.27, 'TPU': 1.21}            # g/cm3, solid
DIRS = {'x+': (1, 0, 0), 'x-': (-1, 0, 0), 'y+': (0, 1, 0), 'y-': (0, -1, 0), 'z+': (0, 0, 1), 'z-': (0, 0, -1)}
# print orientation = which axis of the part (robot coordinates) points UP
ORIENT = {
    'body':   ('z+', 'standing on its floor, open top up (as designed: walls upright, bays and the servo windows bridge)'),
    'tail':   ('x+', 'lying on its side (profile flat on the bed): load runs along the layers, window and tip print vertical'),
    'deck':   ('z+', 'flat, underside down'),
    'tray':   ('z+', 'flat, underside down'),
    'crank':  ('x+', 'flat, inner face (horn recess) down; the filleted outer face and the 4.6 mm standoff on top'),
    'rocker': ('x+', 'flat, inner face down; the filleted outer face and the standoff on top'),
    'leg_r':  ('x+', 'flat on its inner face (knee bosses with the 1 mm bearing lips on the bed), motor box up'),
    'leg_l':  ('x-', 'flat on its inner face (mirror of R)'),
    'wheel':  ('x-', 'outer face down (rim on the bed); the web and hub sit 1.1-2.2 mm up: support from the build plate'),
    'tyre':   ('x+', 'flat'),
}
SUPPORT = {'wheel': 'build plate only (a 1.1-2.2 mm pad under the web and hub; pulls out from below)'}
NUM = {'body': 1, 'tail': 2, 'deck': 3, 'tray': 4, 'leg_r': 5, 'leg_l': 6, 'crank': 7, 'rocker': 8, 'wheel': 9, 'tyre': 10}
NAME = {'body': 'Body_frame', 'tail': 'Tail_skid_FIXED', 'deck': 'Deck', 'tray': 'Battery_tray', 'leg_r': 'Leg_plate_R',
        'leg_l': 'Leg_plate_L', 'crank': 'Crank', 'rocker': 'Rocker', 'wheel': 'Wheel_80', 'tyre': 'Tyre_80'}
PLATES = [
    ('0', 'Fit_test_print_first', ['fit_bearing', 'fit_insert', 'fit_hub'], 'PETG'),
    ('1', 'Body', ['body', 'deck', 'tail'], 'PETG'),
    ('2', 'Legs', ['leg_r', 'leg_l', 'crank', 'crank', 'rocker', 'rocker'], 'PETG'),
    ('3', 'Wheels_and_tray_support_from_plate', ['wheel', 'wheel', 'tray'], 'PETG'),
    ('4', 'Tyres_TPU', ['tyre', 'tyre'], 'TPU'),
]


def on_bed(m):
    m.apply_translation([-(m.bounds[0][0] + m.bounds[1][0]) / 2, -(m.bounds[0][1] + m.bounds[1][1]) / 2, -m.bounds[0][2]])
    return m


def oriented_part(key, src):
    m = source(key, src)
    m.apply_transform(up_matrix(DIRS[ORIENT[key][0]]))
    if m.extents[1] > m.extents[0]:                    # long side along x (the packer may still turn it)
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1]))
    return on_bed(m)


# ---------------------------------------------------------------- fit-test pieces (print first, 15-20 min)
def fit_test_pieces(wheel_oriented):
    import cadquery as cq
    out = {}
    # 683ZZ pockets as in the leg plate bosses: pocket 3 deep from the top + 1 mm lip (d 5.4) on the bed side
    bar = cq.Workplane('XY').box(44, 14, 4, centered=(True, True, False))
    for i, d in enumerate((6.9, 7.0, 7.1)):
        x = -14 + 14 * i
        bar = bar.cut(cq.Workplane('XY').center(x, 0).circle(d / 2).extrude(3.0).translate((0, 0, 1.0)))
        bar = bar.cut(cq.Workplane('XY').center(x, 0).circle(5.4 / 2).extrude(4.0))
        for k in range(i + 1):                           # 1, 2, 3 dots = 6.9, 7.0, 7.1
            bar = bar.cut(cq.Workplane('XY').center(x - 1.5 * i / 2 + 1.5 * k, -5.6).circle(0.5).extrude(0.6).translate((0, 0, 3.4)))
    out['fit_bearing'] = bar.val()
    # M3 heat-set insert holes 4 x 5 mm as in the links, body floor and tail: d 3.9 / 4.0 / 4.1, 5.5 deep
    blk = cq.Workplane('XY').box(40, 12, 7, centered=(True, True, False))
    for i, d in enumerate((3.9, 4.0, 4.1)):
        x = -12 + 12 * i
        blk = blk.cut(cq.Workplane('XY').center(x, 0).circle(d / 2).extrude(5.5).translate((0, 0, 1.5)))
        for k in range(i + 1):
            blk = blk.cut(cq.Workplane('XY').center(x - 1.2 * i / 2 + 1.2 * k, -4.6).circle(0.45).extrude(0.6).translate((0, 0, 6.4)))
    out['fit_insert'] = blk.val()
    meshes = {}
    for k, s in out.items():
        v, f = s.tessellate(0.01, 0.1)
        meshes[k] = on_bed(trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f))
    # wheel hub test: the real D-bore traced from the wheel mesh (section at z 9 in the print orientation, inside the hub
    # boss), cut into a plain d14 hub with the wheel's own floor (2.2 mm) and height (11.7 mm), printed the same way up
    from shapely.geometry import Point, Polygon
    sec = wheel_oriented.section(plane_origin=[0, 0, 9.0], plane_normal=[0, 0, 1])
    pl, to3 = sec.to_2D()
    c2 = trimesh.transform_points([[0.0, 0.0, 9.0]], np.linalg.inv(to3))[0][:2]
    bore = None
    for poly in pl.polygons_full:
        for ring in poly.interiors:
            q = Polygon(ring)
            if q.contains(Point(*c2)) and (bore is None or q.area < bore.area):
                bore = q
    pts = [tuple(trimesh.transform_points([[x, y, 0.0]], to3)[0][:2]) for x, y in list(bore.exterior.coords)[:-1]]
    h = wheel_oriented.extents[2]
    hub = (cq.Workplane('XY').circle(7.0).extrude(h)
           .cut(cq.Workplane('XY').polyline(pts).close().extrude(h).translate((0, 0, 2.2))))
    v, f = hub.val().tessellate(0.01, 0.1)
    hub = trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f)
    bb = bore.bounds
    print('wheel bore traced: %d points, %.2f x %.2f mm, area %.2f mm2' % (len(pts), bb[2] - bb[0], bb[3] - bb[1], bore.area))
    meshes['fit_hub'] = on_bed(hub)
    return meshes


def pack(items):
    """skyline bottom-left packing of footprint rectangles on one bed; items = [(name, w, h)]; 90 deg turns allowed.
    returns [(name, x0, y0, turned)] or None if they don't fit."""
    W = H = BED - 2 * MARGIN
    sky = [(0.0, W, 0.0)]                                # segments (x0, x1, y)
    placed = []
    for name, w0, h0 in sorted(items, key=lambda t: -max(t[1], t[2]) * min(t[1], t[2])):
        best = None
        for turned in (False, True):
            w, h = (h0, w0) if turned else (w0, h0)
            xs = sorted(set([s[0] for s in sky] + [s[1] - w for s in sky]))
            for x in xs:
                if x < -1e-9 or x + w > W + 1e-9:
                    continue
                y = max([s[2] for s in sky if s[0] < x + w - 1e-9 and s[1] > x + 1e-9] + [0.0])
                if y + h > H + 1e-9:
                    continue
                if best is None or (y, x) < (best[0], best[1]):
                    best = (y, x, w, h, turned)
        if best is None:
            return None
        y, x, w, h, turned = best
        placed.append((name, x, y, turned))
        top = y + h + GAP
        new = []
        for s in sky:
            if s[1] <= x or s[0] >= x + w + GAP:
                new.append(s)
            else:
                if s[0] < x:
                    new.append((s[0], x, s[2]))
                if s[1] > x + w + GAP:
                    new.append((x + w + GAP, s[1], s[2]))
        new.append((x, min(W, x + w + GAP), top))
        sky = sorted(new)
    return placed


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'stl'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'plates'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'preview'), exist_ok=True)
    mats = {p[0]: p for p in PARTS}
    M, man = {}, {'printer': 'Bambu Lab A1 mini (180 x 180), 0.4 nozzle', 'parts': [], 'plates': []}
    for key, label, src, chk, qty, mat in PARTS:
        m = oriented_part(key, src)
        M[key] = m
        fn = 'RoboCore_WheelLeg_r3_%02d_%s_%s_x%d.stl' % (NUM[key], NAME[key], mat, qty)
        m.export(os.path.join(ROOT, 'stl', fn))
        g = m.volume / 1000 * RHO[mat]
        man['parts'].append(dict(key=key, label=label, file='stl/' + fn, qty=qty, material=mat, orientation=ORIENT[key][1],
                                 support=SUPPORT.get(key, 'none'), size_mm=[round(v, 1) for v in m.extents],
                                 volume_cm3=round(m.volume / 1000, 2), solid_mass_g=round(g, 1), watertight=bool(m.is_watertight)))
        print('%-7s %-34s x%d %-4s size %s  vol %.2f cm3  solid %.1f g  watertight %s' % (
            key, NAME[key], qty, mat, np.round(m.extents, 1), m.volume / 1000, g, m.is_watertight))
    fit = fit_test_pieces(M['wheel'])
    for k, m in fit.items():
        M[k] = m
        fn = 'RoboCore_WheelLeg_r3_00_%s_PETG_x1.stl' % {'fit_bearing': 'Fit_test_683ZZ_pockets_6.9_7.0_7.1',
                                                       'fit_insert': 'Fit_test_M3_insert_holes_3.9_4.0_4.1',
                                                       'fit_hub': 'Fit_test_wheel_hub_D_bore'}[k]
        m.export(os.path.join(ROOT, 'stl', fn))
        man['parts'].append(dict(key=k, file='stl/' + fn, qty=1, material='PETG', size_mm=[round(v, 1) for v in m.extents],
                                 volume_cm3=round(m.volume / 1000, 2), watertight=bool(m.is_watertight)))
        print('%-7s fit test size %s watertight %s' % (k, np.round(m.extents, 1), m.is_watertight))
    for pid, pname, keys, mat in PLATES:
        items = [('%s#%d' % (k, i), M[k].extents[0], M[k].extents[1]) for i, k in enumerate(keys)]
        placed = pack(items)
        if placed is None:
            print('PLATE %s %s DOES NOT FIT' % (pid, pname))
            continue
        scene = trimesh.Scene()
        vol = 0.0
        for name, x, y, turned in placed:
            k = name.split('#')[0]
            m = M[k].copy()
            if turned:
                m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1]))
            m.apply_translation([MARGIN + x - m.bounds[0][0], MARGIN + y - m.bounds[0][1], -m.bounds[0][2]])
            scene.add_geometry(m, node_name=name.replace('#', '_'), geom_name=name.replace('#', '_'))
            vol += m.volume
        fn = 'Plate_%s_%s.3mf' % (pid, pname)
        scene.export(os.path.join(ROOT, 'plates', fn))
        b = scene.bounds
        man['plates'].append(dict(plate=pid, name=pname, file='plates/' + fn, material=mat, parts=keys,
                                  extent_mm=[round(v, 1) for v in (b[1] - b[0])], height_mm=round(b[1][2], 1),
                                  solid_mass_g=round(vol / 1000 * RHO[mat], 1)))
        print('plate %s %-28s %d parts, used %.0f x %.0f mm, height %.1f mm, solid %.0f g' % (
            pid, pname, len(placed), b[1][0] - b[0][0], b[1][1] - b[0][1], b[1][2], vol / 1000 * RHO[mat]))
    json.dump(man, open(os.path.join(ROOT, 'manifest.json'), 'w'), indent=1)
