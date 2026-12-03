"""Stage 20: what occupies the space behind the cradle's rear end plate in each robot?
Common of each neighbour part with the region box x -30..30, y -76..-62.9, z 11..40 (robot mm), then a coarse map of the
result: for each (x, z) cell, the largest y that is solid (= how close the neighbour comes to the plate face y -63)."""
import sys
import cadquery as cq
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage20_protection_board/p20_geom.py', encoding='utf-8').read().split("if __name__ == '__main__':")[0])

X0, X1, Y0, Y1, Z0, Z1 = -30.0, 30.0, -76.0, -62.9, 11.0, 40.0
REG = cq.Solid.makeBox(X1 - X0, Y1 - Y0, Z1 - Z0, cq.Vector(X0, Y0, Z0))

for key in sys.argv[1:]:
    s = robot_shape(key)
    r = s.intersect(REG)
    vol = r.Volume() if r.Solids() else 0.0
    print('%s: region solid %.1f mm3 %s' % (key, vol, bb(r) if vol > 0 else ''))
    if vol <= 0:
        continue
    rows = []
    for z in [Z1 - 1 - 2 * i for i in range(14)]:
        cells = []
        for x in range(-28, 29, 4):
            ymax = None
            for yi in range(int(Y1 * 10) - 1, int(Y0 * 10), -5):
                y = yi / 10.0
                if r.isInside(cq.Vector(x, y, z), 1e-4):
                    ymax = y
                    break
            cells.append('  .  ' if ymax is None else '%5.1f' % ymax)
        rows.append('z %4.1f ' % z + ' '.join(cells))
    print('       x ' + ' '.join('%5d' % x for x in range(-28, 29, 4)))
    print('\n'.join(rows))
    sys.stdout.flush()
