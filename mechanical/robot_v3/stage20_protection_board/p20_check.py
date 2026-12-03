"""Stage 20 offline check (CadQuery, robot mm): builds the holder from p20_features.json, places the placeholder board,
and measures
  * holder volume, holder vs cradle (must overlap only by the 0.3 mm join skin),
  * board vs holder and board vs cradle (must be 0; minimum gaps printed),
  * holder + board vs every neighbour in both robots (tray copy + rear caster saddle in the ball-caster robot; Stage 18
    frame + rear deck in the Stage 18 robot) and the minimum distance to each,
  * the install path: the cradle drops in from above, so the holder + board swept up to z 90 must not hit a fixed part
    (deck excluded: it bolts on afterwards).
Run: uv run --no-project --python 3.12 --with cadquery python p20_check.py [quick]"""
import json
import sys
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage20_protection_board/p20_geom.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0])

F = json.load(open(D + 'p20_features.json', encoding='utf-8'))
BOARD_STEP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step/Protection_board_1S_DW01_4x8205A_PLACEHOLDER.step'


def feature_solid(f):
    out = None
    for lp in f['loops']:
        pts = lp['pts']
        if f['plane'] == 'YZ':      # (u, v) = (y, z), extrude along x
            wp = cq.Workplane('YZ', origin=(f['a'], 0, 0)).polyline(pts).close().extrude(f['b'] - f['a'])
        else:                        # XY: (u, v) = (x, y), extrude along z
            wp = cq.Workplane('XY', origin=(0, 0, f['a'])).polyline(pts).close().extrude(f['b'] - f['a'])
        s = wp.val()
        out = s if out is None else out.fuse(s)
    return out


def holder():
    h = None
    for f in F['features']:
        s = feature_solid(f)
        h = s if h is None else h.fuse(s)
    return h.clean()


def board():
    b = F['board']
    shp = cq.importers.importStep(BOARD_STEP).val()
    tr = gp_Trsf()
    o, X, Y, Z = b['origin'], b['x_axis'], b['y_axis'], b['z_axis']
    tr.SetValues(X[0], Y[0], Z[0], o[0], X[1], Y[1], Z[1], o[1], X[2], Y[2], Z[2], o[2])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shp.wrapped, tr, True).Shape())


def vol(a, b):
    try:
        r = a.intersect(b)
        return r.Volume() if r.Solids() else 0.0
    except Exception as ex:
        return float('nan')


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value() if d.IsDone() else float('nan')


if __name__ == '__main__':
    H = holder()
    B = board()
    C = robot_shape('cradle_bc')
    print('holder: %.1f mm3 %s' % (H.Volume(), bb(H)))
    print('board : %s' % bb(B))
    print('holder ~ cradle overlap %.2f mm3 (join skin, expected ~ 0.3 x footprint)' % vol(H, C))
    print('board ~ holder %.3f mm3, gap %.2f mm' % (vol(B, H), dist(B, H)))
    print('board ~ cradle %.3f mm3, gap %.2f mm' % (vol(B, C), dist(B, C)))
    sys.stdout.flush()
    HB = H.fuse(B)
    sweep = cq.Solid.makeBox(44.4, 4.9, 90 - 15.2, cq.Vector(-22.2, -67.5, 15.2))
    keys = ['tray_bc', 'saddle_bc', 'deck_s18', 'frame_s18'] if 'quick' not in sys.argv else ['tray_bc', 'saddle_bc', 'deck_s18']
    for k in keys:
        S = robot_shape(k)
        print('%-10s holder+board overlap %.3f mm3, min gap %.2f mm' % (k, vol(HB, S), dist(HB, S)))
        if k != 'deck_s18':
            print('%-10s install sweep (x +-22.2, y -67.5..-62.6, z 15.2..90) overlap %.2f mm3' % (k, vol(sweep, S)))
        sys.stdout.flush()
    H.exportStep(D + 'step/p20_holder_robot.step')
    B.exportStep(D + 'step/p20_board_robot.step')
