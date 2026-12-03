"""Stage 01A.3: bottom-loaded battery. The cells (and their cassette) enter from below, so nothing of the chassis may lie
under the cells: C1/C2 stop at the spines, the bay is one opening sized for the cells, and the scalloped bars move onto a
separate cassette that snaps up into the opening. Cells, contacts and all other hardware stay where they are."""
from s1a_layout import rect, chamfered, area, OPENINGS as OPENINGS_01A, G, R
from s1a2_layout import CELL_X, CELL_Z, CELL_D, CELL_L, CELL_Y, CONTACTS
BAY = (-29.5, -61.8, 29.5, 6.8)             # x0 y0 x1 y1: 59 x 68.6 (widened 2026-10-27 so the three cells, 57.6 wide, pass; r 2 corners, no gussets)
C1_OUT, C2_OUT = (-52.0, -46.0), (-3.0, 3.0) # crossmembers kept only outboard of the spines (x +-28..54), as before
END_REAR = rect(-28.0, -81.5, 28.0, -61.8)   # rear contact block, merged with the rear band (20.7 deep)
END_FRONT = rect(-28.0, 6.8, 28.0, 26.0)     # front contact block, merged with C3
CASSETTE = dict(frame=rect(-27.6, -60.3, 27.6, 5.3), bars=[rect(-27.6, -52.0, 27.6, -44.0), rect(-27.6, -4.0, 27.6, 4.0)],
                rails=[rect(-27.6, -60.3, -24.0, 5.3), rect(24.0, -60.3, 27.6, 5.3)], hooks=[(-26.0, -48.0), (26.0, -48.0), (-26.0, 0.0), (26.0, 0.0)])
BRIDGE = rect(-38.2, -31.5, 38.2, -23.5)     # optional upper bridge between the motor walls over the cells (z 34..40), separate part
OPENINGS = [(n, p) for n, p in OPENINGS_01A if n.startswith('S')] + [('BAY (cassette)', rect(*BAY))]
if __name__ == '__main__':
    tot = sum(area(p) for _, p in OPENINGS)
    for n, p in OPENINGS: print('%-16s %6.0f mm2' % (n, area(p)))
    print('total %.0f mm2 -> %.1f cm3, %.0f %% of the 108.8 cm3 tray (01A: 22 %%, 01A.2: 13 %%)' % (tot, tot * 4 / 1000, tot * 4 / 1000 / 108.8 * 100))

# ---- Stage 01C parts (2026-10-27) ----
CONTACT_BLOCK = dict(rear=(-28.0, -72.0, 28.0, -61.8), front=(-28.0, 6.8, 28.0, 17.0), z=(14.5, 33.5), pocket_hw=4.0, pocket_z=(16.5, 33.0))   # provisional, holds the measured springs
BRIDGE = dict(y=(-34.0, -26.0), z=(41.0, 48.0), x_in=34.2, pad_x=30.2, pad_y=(-36.0, -22.0), peg_y=(-33.0, -25.0), peg_z=44.5, peg_d=4.8, hole_d=4.9, slot=(-20.0, 20.0, 43.0, 46.0))
CASSETTE = dict(flange=((-30.5, -64.5, 30.5, 9.5), (-24.0, -58.0, 24.0, 3.0), (9.0, 10.5)), rails=(24.5, 27.7, -61.5, 6.5, 10.5, 15.7), ends=((-61.5, -60.5), (5.5, 6.5), 10.5, 14.0),
                bars=((-52.0, -44.0), (-4.0, 4.0), 9.0, 16.5), scallop_d=18.4, ridges_out=(25.6, 27.7, 31.0), ridges_in=(9.1, 10.7, 23.5), lug=(6.5, 1.5, 14.0, 31.0),
                hooks=((-50.0, -46.0), (-2.0, 2.0)), hook_t=1.2, hook_w=6.0, hook_z=(9.0, 17.0), barb=1.2, notch_z=(32.0, 33.5), retainer=(6.0, 2.0, 33.9))
