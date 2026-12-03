"""q12: analytic cross-checks (pure geometry, no CAD): upper-bridge thread ring fractions and walls, frame pilot walls."""
import math
N = 2000
h = 3.2 / N
ring = ring_in = ring_in_new = cres_in = 0.0
for i in range(N):
    for j in range(N):
        y = -26.7 + (i + 0.5) * h      # robot y
        z = 42.9 + (j + 0.5) * h
        r_new = math.hypot(y + 25.1, z - 44.5)
        r_old = math.hypot(y + 25.0, z - 44.5)
        inpart = y < -24.0
        if 1.25 <= r_new <= 1.5:
            ring += h * h
            if inpart:
                ring_in_new += h * h            # mouth: only the new bore
                if r_old > 1.25:
                    ring_in += h * h            # old-bore zone: union of both bores
        if inpart and r_old < 1.25 and r_new >= 1.25:
            cres_in += h * h
print('thread ring area %.5f mm2 (exact %.5f)' % (ring, math.pi * (1.5 ** 2 - 1.25 ** 2)))
print('mouth (new bore only): ring in material %.4f mm2 = %.2f %%' % (ring_in_new, 100 * ring_in_new / ring))
print('old-bore zone (union): ring in material %.4f mm2 = %.2f %%; old bore beyond the new one, inside the part: %.4f mm2' % (ring_in, 100 * ring_in / ring, cres_in))
# per-mm engaged-length equivalents as pc_check counts them (thread mm3 / ring area)
L_old, L_mouth = 5.5, 0.5      # |x| 28.0..33.5 and 33.5..34.0
print('pad thread volume %.3f mm3 -> %.2f mm engaged (pc_check formula)' % (ring_in * L_old + ring_in_new * L_mouth, (ring_in * L_old + ring_in_new * L_mouth) / ring))
# tip-room walls
for nm, (xc, yc) in (('+x', (30.85, -26.95)), ('-x', (-30.95, -26.8))):
    ye = yc + 1.1
    for lab, yb in (('19e new bore y -25.1', -25.1), ('19d old bore y -25.0', -25.0)):
        print('tip room %s, %s: wall %.4f mm' % (nm, lab, math.hypot(ye - yb, 46.6 - 44.5) - 1.25))
    print('tip room %s, M3 thread major (axis y -25.1): wall %.4f mm' % (nm, math.hypot(ye + 25.1, 2.1) - 1.5))
# frame: pilot wall vs z inside the pilot band, 19d (d13 relief) vs 19e (plane y 70.5)
for dz in (0.0, 0.2, 0.4, 0.6, 0.8, 0.85):
    yp = 72.554 - math.sqrt(max(0.7225 - dz * dz, 0))
    w19e = yp - 70.5
    w19d = yp - (64.0 + math.sqrt(42.25 - (dz + 0.004) ** 2))
    print('frame pilot band dz %.2f: wall in y 19d %.4f, 19e %.4f, diff %.4f' % (dz, w19d, w19e, w19d - w19e))
