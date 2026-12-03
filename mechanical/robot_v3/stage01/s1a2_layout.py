"""Stage 01A.2: floor layout revised round the battery (mm, robot frame). Side openings S1/S2/S3 as approved in 01A;
B1/B3 dropped (contact end blocks need the floor); B2 replaced by three cell windows W1..W3 between two rails.
Battery references measured 2026-10-27: cell axes x -19.8 / 0 / +19.8, axis z 24.7, cells between the contact tips
y -60.5 and 5.5 (18650: d 18, l 65); contact plates 6.6 wide, z 17.4..32.1, rear y -71.2..-60.5, front y 5.5..16.2."""
from s1a_layout import rect, chamfered, area, OPENINGS as OPENINGS_01A, G, R
CELL_X, CELL_Z, CELL_D, CELL_L = (-19.8, 0.0, 19.8), 24.7, 18.0, 65.0
CELL_Y = (-60.5, 5.5)                        # between the contact tips
CONTACTS = [((cx - 3.3, -71.2, cx + 3.3, -60.5), 'rear') for cx in CELL_X] + [((cx - 3.3, 5.5, cx + 3.3, 16.2), 'front') for cx in CELL_X]
C1, C2 = (-53.0, -45.0), (-4.0, 4.0)         # widened to 8 mm: the combs sit on them
RAIL_HW = 2.0                                # rails x +-(8..12) between the cells, C1 to C2
WIN_Y = (C1[1], C2[0])                       # cell windows y -45..-4
# battery mounting regions (plan footprints) — drawn in a distinct colour, not part of the frame
BATTERY = {
    'rear contact block': rect(-28.0, -73.0, 28.0, -58.0),
    'front contact block': rect(-28.0, 3.0, 28.0, 18.0),
    'comb on C1 (3 scallops, 4 ridges)': rect(-31.0, C1[0], 31.0, C1[1]),
    'comb on C2': rect(-31.0, C2[0], 31.0, C2[1]),
    'rail L (x -12..-8)': rect(-12.0, C1[1], -8.0, C2[0]),
    'rail R (x 8..12)': rect(8.0, C1[1], 12.0, C2[0]),
}
SOLID_FOR_BATTERY = [rect(-28.0, -81.5, 28.0, -53.0), rect(-28.0, -4.0, 28.0, 26.0)]   # end zones incl. C1/C3 merges (plan)
OPENINGS = [(n, p) for n, p in OPENINGS_01A if n.startswith('S')] + [
    ('W1 cell L', chamfered(rect(-28.0, WIN_Y[0], -12.0, WIN_Y[1]))),
    ('W2 cell C', chamfered(rect(-8.0, WIN_Y[0], 8.0, WIN_Y[1]))),
    ('W3 cell R', chamfered(rect(12.0, WIN_Y[0], 28.0, WIN_Y[1]))),
]
if __name__ == '__main__':
    tot = sum(area(p) for _, p in OPENINGS)
    for n, p in OPENINGS: print('%-12s %6.0f mm2' % (n, area(p)))
    old = sum(area(p) for _, p in OPENINGS_01A)
    print('total %.0f mm2 (01A: %.0f) -> %.1f cm3, %.0f %% of the 108.8 cm3 tray (01A: %.0f %%)' % (tot, old, tot * 4 / 1000, tot * 4 / 1000 / 108.8 * 100, old * 4 / 1000 / 108.8 * 100))
