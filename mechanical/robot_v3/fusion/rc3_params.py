"""RoboCore V3 parameters (mm, robot frame: x right, y forward, z up, floor point under the axle = origin).
Flat-pack, snap-fit architecture: every printed part is a flat plate (or a small turned part) and prints flat; standing
plates go into the tray floor with two-finger snap tabs, plates cross each other with half-lap joints, the crossbar pegs
into the trusses, accessories pin on through the 8 mm grid. Bought parts and their positions are carried over from V2
(board, HC-SR04, line sensor, battery holder, 2 x MG90S, 2 x DG01D-E, wheels, tyres)."""
T = 4.0                        # plate thickness of every flat part
FLOOR_Z = 10.5                 # underside of the tray floor (ground clearance)
FLOOR_TOP = FLOOR_Z + T
CURB_H, CURB_T = 10.0, 2.5     # curb round the tray: height above the floor top, thickness
TRAY = [(-50, -84), (50, -84), (62, -72), (62, -36), (81, -30), (81, 30), (62, 36), (62, 44), (52, 60), (52, 86), (36, 86), (36, 60),
        (-36, 60), (-36, 86), (-52, 86), (-52, 60), (-62, 44), (-62, 36), (-81, 30), (-81, -30), (-62, -36), (-62, -72)]
ARCH = (62.0, 81.5, -32.0, 32.0)          # open wheel arch (x0, x1, y0, y1), both sides
FLOOR_OPENINGS = [[(-28, 54.5), (-22, 54.5), (-22, 59.5), (-28, 59.5)], [(22, 54.5), (28, 54.5), (28, 59.5), (22, 59.5)]]   # nose, beside the sensor
# line sensor: the PCB lies flush with the floor underside (as V2, TCRT5000 faces 3.4 mm off the ground) in a recess cut
# from below; the components pass up through the pocket; 2 x M3 x 8 self-tapping from below into bosses on the floor top
LINE_POCKET = (-23.5, 29.5, 23.5, 53.0)   # through the floor
LINE_POCKET2 = (-25.3, 29.5, 25.3, 36.5)  # wider at the rear for the two 0603 parts beside the connector
LINE_RECESS = (-30.3, 28.8, 30.3, 53.4, 1.6)   # x0 y0 x1 y1 depth (from the underside)
LINE_HOLES = ((-25.8, 40.1), (25.8, 40.1))
LINE_BOSS = (6.0, 20.5, 2.5)              # d, top z, pilot d
# rear ball casters: a separate snap-in cup (1/2" ball snaps up into it) hangs through a hole in the floor on its flange
CASTERS = [(-46.0, -68.0), (46.0, -68.0)]   # inboard enough for the cup flange to clear the curb
CASTER_HOLE_D = 16.4
CASTER_CUP = dict(od=16.0, flange_d=19.0, flange_t=2.0, lip_z=3.7, lip_h=1.0, lip_d=12.0, ball_d=12.7, clear=0.2, vent_d=5.5, slits=4, slit_w=1.0, slit_h=5.0)
# side trusses (A-frames) and the shoulder pivot
TRUSS_X = 29.5                 # inner face of each side truss (plates stand at |x| 29.5..33.5)
TRUSS_FEET = (18.0, 62.0)      # y of the two feet on the floor
TRUSS_APEX = (64.0, 77.0)      # (y, z) of the shoulder pivot (as V2)
TRUSS_W = 12.0                 # member width
# two-finger snap tab through the floor: tab length along the plate, slit width, slit top (above the floor top, inside the
# plate), barb beyond the slot edge, tab bottom below the floor underside, slot clearance per side
SNAP = dict(len=11.0, slit=1.8, slit_top=22.5, barb=0.5, under=1.2, fit=0.25)
PIN_D, PIN_HOLE_D = 4.8, 4.9   # Technic-compatible friction pins / holes
PEG = (8.0, 1.5, 10.0)         # headed peg for the crossbar: head d, head t, shank length
GRID = 8.0
# crossbar between the trusses (XZ plate) and the servo plate (YZ plate) that half-laps into it
CROSSBAR = (50.0, 54.0, 56.0, 68.0)       # y0 y1 z0 z1
LAP_Z = 62.0                               # the two half-lap slots meet here
SERVO_PLATE = dict(x=(-4.05, -0.05), y=(40.0, 76.0), z=(54.0, 88.0), window=(46.1, 69.6, 70.5, 83.5),
                   screws=((43.9, 77.0), (71.7, 77.0)), screw_d=1.8, notch=(58.0, 68.0, 60.0))   # notch: y0 y1 z (cable room over the sensor pins)
# motor plates (YZ) inboard of each DG01D-E: 2 x M3 x 30 through the motor's bores from outside into captive nuts; the
# board pads on top carry the V2 board on its 4 x M2 thread-forming screws
MOTOR_PLATE = dict(x0=34.2, y=(-50.0, 33.0), z_top=52.0, bolts=((-20.0, 19.1), (-20.0, 36.9)), bolt_d=3.4, nut=(5.7, 2.5), tabs=(-40.0, 4.0),
                   windows=[(-46.0, -27.0, 24.0, 40.0), (-13.0, 9.0, 24.0, 40.0), (13.0, 29.0, 24.0, 40.0)])
BOARD_HOLES = [(-30.50, 26.65), (30.60, 26.25), (-30.95, -26.80), (30.85, -26.95)]   # the V2 board's M2 holes
BOARD_Z = 52.0                 # underside of the PCB (as V2)
PAD = (27.5, 44.0, 4.0)        # board pads on the motor plates: inner |x|, bottom z, half length along y
PILOT_M2 = (1.7, 6.0)
# sensor pod: back plate (ledge + pocket for the HC-SR04 PCB) and bezel (the face, with the two eyes), both XZ plates
SENSOR_Z0 = FLOOR_TOP + 6.0    # bottom edge of the HC-SR04 PCB, on the back plate's ledge (pins point up, as V2)
BEZEL = dict(y0=76.6, x=28.0, gable=44.0, z_top=52.0, eyes_x=(-13.0, 13.0), eye_z=SENSOR_Z0 + 10.0, eye_d=16.6, tabs=(-18.0, 18.0))
BACKPLATE = dict(y0=60.4, x=28.5, z_top=40.0, pocket_hw=22.8, pocket_d=2.0, tabs=(-16.0, 16.0))
# battery holder: lies on the floor between the motors; two snap fingers hook over the case ends, low ribs locate it sideways
BATT = dict(fx=(-10.0, 10.0), w=6.0, t=2.4, rear=-67.2, front=12.0, top=32.2, hook=1.0, case_top=30.6,
            ribs=((31.0, 32.6, -45.0, -30.0), (31.0, 32.6, -10.0, 5.0)), rib_h=4.0)
PIN_PARK = (92.0, -90.0, 0.0)  # where the loose demo pin stands on the bed, beside the robot


def snap_tabs():
    """Every snap tab in the design as (plane, fixed, thickness direction, u0): the tray cuts a slot for each."""
    t = []
    for s in (1, -1):
        for yf in TRUSS_FEET:
            t.append(('yz', s * TRUSS_X, s, yf))
        for yt in MOTOR_PLATE['tabs']:
            t.append(('yz', s * MOTOR_PLATE['x0'], s, yt))
    for xt in BEZEL['tabs']:
        t.append(('xz', BEZEL['y0'], 1, xt))
    for xt in BACKPLATE['tabs']:
        t.append(('xz', BACKPLATE['y0'], 1, xt))
    return t

# ---- arm (added 2026-10-24, after Fred merged the trusses and motor plates into the tray) ----
# The V2 arm comes over as-is (boom, yoke web, jaws, horns, screws, wrist servo) at its V2 pose: the shoulder axis is the
# trusses' pivot (64, 77). Left side: a stepped peg from the left truss carries the boom's Ø5.4 pivot bore. Right side: the
# shoulder MG90S drives the boom through its horn (as V2) and sits in a servo seat that half-laps into the crossbar.
SHOULDER_PEG = dict(head=(8.0, 1.5), shank_d=4.8, collar_d=9.0, stub=(5.0, 2.8), bore_x=-21.0)   # stub enters the bore at x -21.2..-18.4
SERVO_SEAT = dict(x=(-4.05, -0.05), y=(40.0, 74.5), z=(56.0, 83.4), slot=(46.1, 69.6, 70.5),   # open-top slot: y0 y1 z_bottom
                  screws=((43.9, 77.0), (71.7, 77.0)), screw_d=1.8)
# V2 occurrences to copy (name prefix in V2 -> component name in V3); bodies are copied in world coordinates
ARM_PARTS = [('Arm (3)', 'Arm'), ('Jaw L (3)', 'Jaw L'), ('Jaw R (3)', 'Jaw R'), ('SG90 horn (9):2', 'Shoulder horn'), ('SG90 horn (9):3', 'Wrist horn'),
             ('Screw M2x4 pan', 'Screws M2x4 (gripper horn)'), ('Screw M2x5 pan', 'Screws M2x5 (boom to horn)'),
             ('Screw M2x8 pan (10):4', 'Screw M2x8 (shoulder horn centre)'), ('Screw M2x8 pan (10):5', 'Screws M2x8 (wrist servo tabs)'),
             ('Screw M2x8 pan (10):6', 'Screws M2x8 (wrist servo tabs)'), ('Screw M2x8 pan (10):2', 'Screws M2x8 (shoulder servo tabs)'),
             ('Screw M2x8 pan (10):3', 'Screws M2x8 (shoulder servo tabs)'), ('Screw M3x8 pan (9):4', 'Screw M3x8 (idle jaw pivot)')]
