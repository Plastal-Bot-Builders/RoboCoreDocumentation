import numpy as np, trimesh
from c21_scene import load
br, dk = load('bridge'), load('deck')
print('bridge bar: highest bridge point below z 43.9 (vertical ray from 43.9 down), rows y, cols x')
xs = np.arange(-22, 23, 4.0); ys = np.arange(-40, -22.9, 2.0)
print('      ' + ' '.join('%6.0f' % x for x in xs))
for y in ys:
    o = np.array([[x, y, 43.9] for x in xs]); d = np.tile([0, 0, -1.0], (len(xs), 1))
    loc, ri, _ = br.ray.intersects_location(o, d, multiple_hits=False)
    z = np.full(len(xs), np.nan)
    if len(ri): z[ri] = np.asarray(loc).reshape(-1, 3)[:, 2]
    print('y %4.0f ' % y + ' '.join('%6s' % ('-' if np.isnan(v) else '%.1f' % v) for v in z))
print('\ndeck presence at z 40 (# solid, . open), rows y -62..-40, cols x -34..34 step 1.5')
xs = np.arange(-34, 34.1, 1.5)
for y in np.arange(-62, -39.9, 1.5):
    p = np.array([[x, y, 40.0] for x in xs]); c = dk.contains(p)
    print('y %5.1f ' % y + ''.join('#' if v else '.' for v in c))
