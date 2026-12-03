"""Stage 04 shared geometry (right upright; the left is the x-mirror). y-z polygons in mm."""
PLATE_X = (23.5, 27.5)                      # upright plate faces (measured 23.55 / 27.45 at 0.05 mm)
OPENINGS = {                                # triangular openings cut through the plate
    'A1 lower-rear (post / diagonal / mid tie)': [(43.5, 22.0), (43.5, 40.0), (58.0, 40.0)],
    'A2 lower-front (chord / column / diagonal)': [(48.0, 19.5), (59.5, 19.5), (59.5, 34.4)],
    'B upper (rail / column / mid tie)': [(45.0, 44.0), (59.5, 44.0), (59.5, 66.7)],
}
REAR_POST = (38.0, 43.5, 26.0, 40.5)        # y0, y1, z0, z1 added to close the rear post through the old window
DIAGONAL = [(43.5, 22.0), (48.0, 19.5), (59.5, 34.4), (58.0, 40.0)]   # lower diagonal band (joined: it crosses the old window)
FILLET_R = 1.5
PIVOT = (64.0, 77.0); PIVOT_D = 4.9
RAIL_HOLES = [(49.6, 56.9), (52.0, 62.0), (55.4, 67.0)]; RAIL_HOLE_D = 5.0
# servo bridge
BR = dict(plate_x=(2.5, 6.5), plate_y=(40.0, 76.0), plate_z=(54.0, 83.4), window=(57.0, 58.5, 74.0, 68.0),
          slot=(46.0, 70.7, 69.6, 85.0), tabs=[(43.8, 77.0), (71.8, 77.0)], tab_d=1.7,
          bar=(-20.0, 48.0, 54.0, 20.0, 56.0, 63.0), pad=[(42.8, 56.0), (50.4, 51.1), (57.7, 62.5), (50.1, 67.4)], pad_x=(20.0, 23.5),
          stubs=[(49.6, 56.9), (52.0, 62.0)], stub_d=4.8, stub_x=(23.5, 27.1), screw_stub=(52.0, 62.0), bottom=54.0)
COLUMN = (59.5, 68.0)   # front column y range (9 mm; a 7 mm column gave vertical compliance 1.64x, 9 mm gives 1.22x)
