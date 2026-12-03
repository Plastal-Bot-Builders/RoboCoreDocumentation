"""RoboCore V3 generator: flat-pack snap-fit chassis round the V2 bought parts. Uses the V2 helpers (rc_lib).

Parts (all print flat):  Tray | Truss R, Truss L | Motor plate R, Motor plate L | Backplate, Bezel | Crossbar, Servo plate |
Caster cup x2 | Peg x2 | Pin (demo).  Standing plates go into the tray with two-finger snap tabs (snap_tab), the servo
plate half-laps into the crossbar, the crossbar pegs into the trusses, the board sits on pads on the motor plates.
"""
import sys, math
V2 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2 not in sys.path: sys.path.insert(0, V2)
import adsk.core, adsk.fusion
import rc_lib as L
import rc3_params as P


def S(sign=1):
    return [(sign, 0), (-sign, 1)]


def cut_through(c, sk, B, d, name, extra=1.0):
    """Cut a sketch's profiles through a plate of thickness T in direction d, starting a little before the sketch plane."""
    return L.extrude(c, sk, L.all_profiles(sk), P.T + 2 * extra, L.CUT, d, B, name, start=-extra)


def snap_tab(c, B, plane, fixed, tdir, u0, name='Snap tab'):
    """Two-finger snap tab through the floor on a standing plate. plane 'yz': plate at x = fixed..fixed+tdir*T, u = y;
    plane 'xz': plate at y = fixed..fixed+tdir*T, u = x. Each finger ends in a barb that hooks under the floor."""
    Sn = P.SNAP; zf = P.FLOOR_TOP; zb = P.FLOOR_Z - Sn['under']
    half, sl, barb = Sn['len'] / 2, Sn['slit'] / 2, Sn['barb']
    def to3(poly):
        return [(fixed, u, z) for (u, z) in poly] if plane == 'yz' else [(u, fixed, z) for (u, z) in poly]
    pl = L.plane_yz(c, fixed) if plane == 'yz' else L.plane_xz(c, fixed)
    d = (tdir, 0, 0) if plane == 'yz' else (0, tdir, 0)
    for s in (-1, 1):
        ui, uo = u0 + s * sl, u0 + s * half
        poly = [(ui, zf + 0.2), (ui, zb), (uo, zb), (uo + s * barb, P.FLOOR_Z - 0.3), (uo + s * barb, P.FLOOR_Z), (uo, P.FLOOR_Z), (uo, zf + 0.2)]
        sk = L.sketch(c, pl, name); L.poly(sk, to3(poly)); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), P.T, L.JOIN, d, B, name)
    poly = [(u0 - sl, zb - 0.5), (u0 + sl, zb - 0.5), (u0 + sl, Sn['slit_top']), (u0 - sl, Sn['slit_top'])]
    sk = L.sketch(c, pl, name + ' slit'); L.poly(sk, to3(poly)); L.done(sk)
    cut_through(c, sk, B, d, name + ' slit')


def snap_slot(c, B, plane, fixed, tdir, u0):
    """The tray's slot for one snap tab."""
    Sn = P.SNAP; f = Sn['fit']; half = Sn['len'] / 2 + f
    a, b = sorted((fixed, fixed + tdir * P.T)); a -= f; b += f
    z0, z1 = P.FLOOR_Z - 1, P.FLOOR_TOP + 1
    if plane == 'yz':
        L.box(c, a, u0 - half, z0, b, u0 + half, z1, L.CUT, B, 'Snap slot')
    else:
        L.box(c, u0 - half, a, z0, u0 + half, b, z1, L.CUT, B, 'Snap slot')


def build_tray():
    L.delete_component('Tray')
    occ = L.new_component('Tray'); c = occ.component
    z0, z1 = P.FLOOR_Z, P.FLOOR_TOP
    sk = L.sketch(c, L.plane_xy(c, z0), 'Floor')
    L.poly(sk, [(x, y, z0) for (x, y) in P.TRAY]); L.done(sk)
    body = L.extrude(c, sk, L.all_profiles(sk), P.T, L.NEW, (0, 0, 1), name='Floor').bodies.item(0); body.name = 'Tray'; B = [body]
    # curb: the outline minus an inward offset, as a thin ring on top of the floor
    sk = L.sketch(c, L.plane_xy(c, z1), 'Curb')
    L.poly(sk, [(x, y, z1) for (x, y) in P.TRAY])
    inner = [(x - math.copysign(P.CURB_T, x), y - math.copysign(P.CURB_T, y)) for (x, y) in P.TRAY]
    L.poly(sk, [(x, y, z1) for (x, y) in inner]); L.done(sk)
    L.extrude(c, sk, L.profiles_at(sk, [(P.TRAY[0][0] + 1.0, P.TRAY[0][1] + 1.0, z1)]), P.CURB_H, L.JOIN, (0, 0, 1), B, 'Curb')
    for s, _ in S():
        x0, x1, y0, y1 = P.ARCH
        L.box(c, min(s * x0, s * x1), y0, z0 - 1, max(s * x0, s * x1), y1, z1 + P.CURB_H + 1, L.CUT, B, 'Wheel arch')
    for poly in P.FLOOR_OPENINGS:
        sk = L.sketch(c, L.plane_xy(c, z0 - 1), 'Opening'); L.poly(sk, [(x, y, z0 - 1) for (x, y) in poly]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), P.T + 2, L.CUT, (0, 0, 1), B, 'Floor opening')
    # line sensor: recess from below, pocket through, bosses with pilots on top
    x0, y0, x1, y1, dep = P.LINE_RECESS
    L.box(c, x0, y0, z0 - 1, x1, y1, z0 + dep, L.CUT, B, 'Line sensor recess')
    x0, y0, x1, y1 = P.LINE_POCKET
    L.box(c, x0, y0, z0 - 1, x1, y1, z1 + 1, L.CUT, B, 'Line sensor pocket')
    x0, y0, x1, y1 = P.LINE_POCKET2
    L.box(c, x0, y0, z0 - 1, x1, y1, z1 + 1, L.CUT, B, 'Line sensor pocket 2')
    bd, bz, pd = P.LINE_BOSS
    L.cyl_z(c, list(P.LINE_HOLES), bd, z0 + dep, bz, L.JOIN, B, 'Line sensor bosses')
    L.cyl_z(c, list(P.LINE_HOLES), pd, z0 + dep - 0.5, bz + 0.5, L.CUT, B, 'Line sensor pilots')
    L.cyl_z(c, P.CASTERS, P.CASTER_HOLE_D, z0 - 1, z1 + 1, L.CUT, B, 'Caster holes')
    for (plane, fixed, tdir, u0) in P.snap_tabs():
        snap_slot(c, B, plane, fixed, tdir, u0)
    # bus pin holes on the 8 mm grid through the curb (rear straight edges)
    zc = z1 + P.CURB_H / 2
    for s, _ in S():
        for y in range(-72 + int(P.GRID), -36, int(P.GRID)):
            sk = L.sketch(c, L.plane_yz(c, s * 63), 'Bus holes'); L.circle(sk, s * 63, y, zc, P.PIN_HOLE_D); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 3.0, L.CUT, (-s, 0, 0), B, 'Bus hole')
    # battery holder: side ribs and two snap fingers over the case ends
    Bt = P.BATT
    for (xa, xb, ya, yb) in Bt['ribs']:
        for s, _ in S():
            L.box(c, min(s * xa, s * xb), ya, z1 - 0.1, max(s * xa, s * xb), yb, z1 + Bt['rib_h'], L.JOIN, B, 'Battery rib')
    w, t = Bt['w'], Bt['t']
    for x in Bt['fx']:
        for (yi, sgn) in ((Bt['rear'], 1), (Bt['front'], -1)):    # sgn: direction from the finger toward the case
            ya, yb = sorted((yi, yi - sgn * t))
            L.box(c, x - w / 2, ya, z1 - 0.1, x + w / 2, yb, Bt['top'], L.JOIN, B, 'Battery finger')
            sk = L.sketch(c, L.plane_yz(c, x - w / 2), 'Hook')
            L.poly(sk, [(x - w / 2, yi, Bt['case_top']), (x - w / 2, yi + sgn * Bt['hook'], Bt['case_top']), (x - w / 2, yi, Bt['top'])]); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), w, L.JOIN, (1, 0, 0), B, 'Battery hook')
    L.bed_chamfer(c, body, 'z', z0, -1, 0.5, 'Bed chamfer')
    return occ


def bar(p, q, width):
    (y0, z0), (y1, z1) = p, q; dy, dz = y1 - y0, z1 - z0; ln = math.hypot(dy, dz); ny, nz = -dz / ln * width / 2, dy / ln * width / 2
    return [(y0 + ny, z0 + nz), (y1 + ny, z1 + nz), (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)]


def build_truss(side=1):
    """One side truss in the YZ plane, built per side (a mirror cannot be an instance transform): an A-frame with a back
    leg from the first foot to the apex, a vertical front leg, a floor chord and a mid brace; two snap tabs through the
    floor; a round boss with the pivot hole at the apex; a peg hole for the crossbar; pin holes on the back leg."""
    name = 'Truss R' if side > 0 else 'Truss L'
    L.delete_component(name)
    occ = L.new_component(name); c = occ.component
    (ya, za), w = P.TRUSS_APEX, P.TRUSS_W
    yf0, yf1 = P.TRUSS_FEET
    zf = P.FLOOR_TOP
    x0 = side * P.TRUSS_X; d = (side, 0, 0); xa, xb = sorted((x0, x0 + side * P.T))
    body = None; B = []
    for nm, (p, q) in (('Back leg', ((yf0, zf), (ya, za))), ('Front leg', ((yf1, zf), (ya, za))), ('Floor chord', ((yf0, zf + w / 2), (yf1, zf + w / 2))), ('Mid brace', ((yf1, zf + 22), (ya - 18, za - 18)))):
        sk = L.sketch(c, L.plane_yz(c, x0), nm); L.poly(sk, [(x0, y, z) for (y, z) in bar(p, q, w)]); L.done(sk)
        f = L.extrude(c, sk, L.all_profiles(sk), P.T, L.NEW if body is None else L.JOIN, d, B if body else None, nm)
        if body is None: body = f.bodies.item(0); body.name = name; B.append(body)
    sk = L.sketch(c, L.plane_yz(c, x0), 'Apex boss'); L.circle(sk, x0, ya, za, 16.0); L.done(sk); L.extrude(c, sk, L.all_profiles(sk), P.T, L.JOIN, d, B, 'Apex boss')
    L.box(c, xa - 1, -10, -5, xb + 1, 100, zf, L.CUT, B, 'Trim below the floor')
    sk = L.sketch(c, L.plane_yz(c, x0), 'Pivot hole'); L.circle(sk, x0, ya, za, P.PIN_HOLE_D); L.done(sk); cut_through(c, sk, B, d, 'Pivot hole')
    cy, cz = (P.CROSSBAR[0] + P.CROSSBAR[1]) / 2, (P.CROSSBAR[2] + P.CROSSBAR[3]) / 2
    sk = L.sketch(c, L.plane_yz(c, x0), 'Crossbar peg hole'); L.circle(sk, x0, cy, cz, P.PIN_HOLE_D); L.done(sk); cut_through(c, sk, B, d, 'Crossbar peg hole')
    for k in range(1, 6):
        t = k / 6.0; y, z = yf0 + (ya - yf0) * t, zf + (za - zf) * t
        sk = L.sketch(c, L.plane_yz(c, x0), 'Grid hole'); L.circle(sk, x0, y, z, P.PIN_HOLE_D); L.done(sk); cut_through(c, sk, B, d, 'Grid hole')
    for yf in (yf0, yf1):
        snap_tab(c, B, 'yz', x0, side, yf, 'Foot tab')
    L.bed_chamfer(c, body, 'x', x0, -side, 0.4, 'Bed chamfer')
    return occ


def build_motor_plate(side=1):
    """YZ plate inboard of the motor: the motor bolts to it through its own bores (2 x M3 x 30 from outside, nuts captive
    in hex pockets on the inner face); two snap tabs into the floor; three windows; two board pads on top with M2 pilots."""
    M = P.MOTOR_PLATE; name = 'Motor plate R' if side > 0 else 'Motor plate L'
    L.delete_component(name)
    occ = L.new_component(name); c = occ.component
    x0 = side * M['x0']; x1 = x0 + side * P.T; xa, xb = sorted((x0, x1)); d = (side, 0, 0)
    (y0, y1), z0, z1 = M['y'], P.FLOOR_TOP, M['z_top']
    body = L.box(c, xa, y0, z0, xb, y1, z1, L.NEW, None, 'Plate').bodies.item(0); body.name = name; B = [body]
    for (wy0, wy1, wz0, wz1) in M['windows']:
        sk = L.sketch(c, L.plane_yz(c, x0), 'Window'); L.rounded_poly(sk, [(wy0, wz0), (wy1, wz0), (wy1, wz1), (wy0, wz1)], 2.0, plane='yz', fixed=x0); L.done(sk)
        cut_through(c, sk, B, d, 'Window')
    sk = L.sketch(c, L.plane_yz(c, x0), 'Bolt holes')
    for (by, bz) in M['bolts']: L.circle(sk, x0, by, bz, M['bolt_d'])
    L.done(sk); cut_through(c, sk, B, d, 'Bolt holes')
    af, dep = M['nut']; r = af / math.sqrt(3.0)
    sk = L.sketch(c, L.plane_yz(c, x0), 'Nut pockets')
    for (by, bz) in M['bolts']:
        L.poly(sk, [(x0, by + r * math.cos(math.radians(60 * k + 30)), bz + r * math.sin(math.radians(60 * k + 30))) for k in range(6)])
    L.done(sk); L.extrude(c, sk, L.all_profiles(sk), dep + 0.5, L.CUT, d, B, 'Nut pockets', start=-0.5)
    xi, pz, hl = P.PAD
    for (hx, hy) in P.BOARD_HOLES:
        if hx * side <= 0: continue
        pa, pb = sorted((side * xi, x0 + side * 1.0))
        L.box(c, pa, hy - hl, pz, pb, hy + hl, P.BOARD_Z, L.JOIN, B, 'Board pad')
        L.cyl_z(c, [(hx, hy)], P.PILOT_M2[0], P.BOARD_Z - P.PILOT_M2[1], P.BOARD_Z + 0.5, L.CUT, B, 'M2 pilot')
    for yt in M['tabs']:
        snap_tab(c, B, 'yz', x0, side, yt, 'Snap tab')
    L.bed_chamfer(c, body, 'x', x1, side, 0.4, 'Bed chamfer')
    return occ


def build_backplate():
    """XZ plate behind the HC-SR04: a ledge and a 2 mm pocket hold the PCB (dropped in from above); two snap tabs."""
    Bk = P.BACKPLATE; L.delete_component('Backplate')
    occ = L.new_component('Backplate'); c = occ.component
    y0 = Bk['y0']; y1 = y0 + P.T; zf = P.FLOOR_TOP; x = Bk['x']
    body = L.box(c, -x, y0, zf, x, y1, Bk['z_top'], L.NEW, None, 'Plate').bodies.item(0); body.name = 'Backplate'; B = [body]
    hw, pd = Bk['pocket_hw'], Bk['pocket_d']
    L.box(c, -hw, y1 - pd, P.SENSOR_Z0, hw, y1 + 0.5, Bk['z_top'] + 1, L.CUT, B, 'PCB pocket')
    for xt in Bk['tabs']:
        snap_tab(c, B, 'xz', y0, 1, xt, 'Snap tab')
    L.bed_chamfer(c, body, 'y', y0, -1, 0.4, 'Bed chamfer')
    return occ


def build_bezel():
    """The face: an XZ plate in front of the HC-SR04 with a gable top and two eye holes round the transducers; two snap tabs."""
    Bz = P.BEZEL; L.delete_component('Bezel')
    occ = L.new_component('Bezel'); c = occ.component
    y0 = Bz['y0']; zf = P.FLOOR_TOP; x = Bz['x']
    sk = L.sketch(c, L.plane_xz(c, y0), 'Face')
    L.rounded_poly(sk, [(-x, zf), (x, zf), (x, Bz['gable']), (0, Bz['z_top']), (-x, Bz['gable'])], [0, 0, 3.0, 4.0, 3.0], plane='xz', fixed=y0); L.done(sk)
    body = L.extrude(c, sk, L.all_profiles(sk), P.T, L.NEW, (0, 1, 0), name='Face').bodies.item(0); body.name = 'Bezel'; B = [body]
    sk = L.sketch(c, L.plane_xz(c, y0), 'Eyes')
    for ex in Bz['eyes_x']: L.circle(sk, ex, y0, Bz['eye_z'], Bz['eye_d'])
    L.done(sk); cut_through(c, sk, B, (0, 1, 0), 'Eyes')
    for xt in Bz['tabs']:
        snap_tab(c, B, 'xz', y0, 1, xt, 'Snap tab')
    L.bed_chamfer(c, body, 'y', y0, -1, 0.4, 'Bed chamfer')
    return occ


def build_crossbar():
    """XZ bar between the trusses: peg holes along x at both ends, a half-lap slot from the top for the servo plate."""
    L.delete_component('Crossbar')
    occ = L.new_component('Crossbar'); c = occ.component
    y0, y1, z0, z1 = P.CROSSBAR; xe = P.TRUSS_X - 0.2
    sk = L.sketch(c, L.plane_xz(c, y0), 'Bar'); L.rounded_poly(sk, [(-xe, z0), (xe, z0), (xe, z1), (-xe, z1)], 2.0, plane='xz', fixed=y0); L.done(sk)
    body = L.extrude(c, sk, L.all_profiles(sk), P.T, L.NEW, (0, 1, 0), name='Bar').bodies.item(0); body.name = 'Crossbar'; B = [body]
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    for s, _ in S():
        sk = L.sketch(c, L.plane_yz(c, s * (xe + 0.5)), 'Peg hole'); L.circle(sk, s * (xe + 0.5), cy, cz, P.PIN_HOLE_D); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), P.PEG[2] - P.T + 0.5, L.CUT, (-s, 0, 0), B, 'Peg hole')
    sx0, sx1 = P.SERVO_PLATE['x']
    L.box(c, sx0 - 0.3, y0 - 0.5, P.LAP_Z, sx1 + 0.3, y1 + 0.5, z1 + 0.5, L.CUT, B, 'Lap slot')
    L.bed_chamfer(c, body, 'y', y0, -1, 0.4, 'Bed chamfer')
    return occ


def build_servo_plate():
    """YZ plate carrying the shoulder MG90S (window + its two M2 tab screws); half-laps into the crossbar from above;
    a notch along the bottom edge leaves room for the HC-SR04 cable."""
    Sv = P.SERVO_PLATE; L.delete_component('Servo plate')
    occ = L.new_component('Servo plate'); c = occ.component
    (x0, x1), (y0, y1), (z0, z1) = Sv['x'], Sv['y'], Sv['z']
    sk = L.sketch(c, L.plane_yz(c, x0), 'Plate'); L.rounded_poly(sk, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], 3.0, plane='yz', fixed=x0); L.done(sk)
    body = L.extrude(c, sk, L.all_profiles(sk), P.T, L.NEW, (1, 0, 0), name='Plate').bodies.item(0); body.name = 'Servo plate'; B = [body]
    wy0, wy1, wz0, wz1 = Sv['window']
    sk = L.sketch(c, L.plane_yz(c, x0), 'Servo window'); L.rounded_poly(sk, [(wy0, wz0), (wy1, wz0), (wy1, wz1), (wy0, wz1)], 1.0, plane='yz', fixed=x0); L.done(sk)
    cut_through(c, sk, B, (1, 0, 0), 'Servo window')
    sk = L.sketch(c, L.plane_yz(c, x0), 'Servo screws')
    for (sy, sz) in Sv['screws']: L.circle(sk, x0, sy, sz, Sv['screw_d'])
    L.done(sk); cut_through(c, sk, B, (1, 0, 0), 'Servo screws')
    cy0, cy1, cz0, cz1 = P.CROSSBAR
    L.box(c, x0 - 0.5, cy0 - 0.3, z0 - 0.5, x1 + 0.5, cy1 + 0.3, P.LAP_Z, L.CUT, B, 'Lap slot')
    ny0, ny1, nz = Sv['notch']
    L.box(c, x0 - 0.5, ny0, z0 - 0.5, x1 + 0.5, ny1, nz, L.CUT, B, 'Cable notch')
    L.bed_chamfer(c, body, 'x', x0, -1, 0.4, 'Bed chamfer')
    return occ


def build_caster_cup():
    """Snap-in cup for a 1/2" ball: tube with a flange on the floor top, a lip 0.7 smaller than the ball with four slits,
    a vent on top. Built at the origin, placed at both caster positions."""
    C = P.CASTER_CUP; L.delete_component('Caster cup')
    occ = L.new_component('Caster cup'); c = occ.component
    zt = P.FLOOR_TOP + C['flange_t']
    body = L.cyl_z(c, [(0, 0)], C['od'], C['lip_z'], P.FLOOR_TOP + 0.1, L.NEW, None, 'Tube').bodies.item(0); body.name = 'Caster cup'; B = [body]
    L.cyl_z(c, [(0, 0)], C['flange_d'], P.FLOOR_TOP, zt, L.JOIN, B, 'Flange')
    cav = C['ball_d'] + 2 * C['clear']
    L.cyl_z(c, [(0, 0)], cav, C['lip_z'] + C['lip_h'], C['ball_d'] + C['clear'] + 0.3, L.CUT, B, 'Ball cavity')
    L.cyl_z(c, [(0, 0)], C['lip_d'], C['lip_z'] - 0.5, C['lip_z'] + C['lip_h'] + 0.1, L.CUT, B, 'Lip opening')
    L.cyl_z(c, [(0, 0)], C['vent_d'], C['lip_z'], zt + 0.5, L.CUT, B, 'Vent')
    for k in range(C['slits']):
        a = math.radians(360.0 * k / C['slits'] + 45); w = C['slit_w'] / 2; r = C['od'] / 2 + 0.5
        ca, sa = math.cos(a), math.sin(a)
        pts = [(w * -sa, w * ca), (r * ca + w * -sa, r * sa + w * ca), (r * ca - w * -sa, r * sa - w * ca), (-(w * -sa), -(w * ca))]
        sk = L.sketch(c, L.plane_xy(c, C['lip_z'] - 0.5), 'Slit'); L.poly(sk, [(x, y, C['lip_z'] - 0.5) for (x, y) in pts]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), C['slit_h'] + 0.5, L.CUT, (0, 0, 1), B, 'Slit')
    L.place_instances(c, [L.matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1)), (x, y, 0)) for (x, y) in P.CASTERS])
    return c


def build_peg():
    """Headed friction peg: head on the outside of the truss, split shank through the truss into the crossbar end."""
    hd, ht, ln = P.PEG; L.delete_component('Peg')
    occ = L.new_component('Peg'); c = occ.component
    body = L.cyl_z(c, [(0, 0)], hd, 0.0, ht, L.NEW, None, 'Head').bodies.item(0); body.name = 'Peg'; B = [body]
    L.cyl_z(c, [(0, 0)], P.PIN_D, ht - 0.1, ht + ln, L.JOIN, B, 'Shank')
    L.box(c, -0.5, -3.0, ht + ln - 6.0, 0.5, 3.0, ht + ln + 0.5, L.CUT, B, 'Split')
    cy, cz = (P.CROSSBAR[0] + P.CROSSBAR[1]) / 2, (P.CROSSBAR[2] + P.CROSSBAR[3]) / 2
    xo = P.TRUSS_X + P.T + ht      # the head sits on the truss's outer face; local z points inward
    mats = [L.matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0)), (xo, cy, cz)), L.matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)), (-xo, cy, cz))]
    L.place_instances(c, mats)
    return c


def build_pin():
    """Technic-compatible friction pin for the 8 mm grid: two shanks with a collar, split bore; parked beside the robot."""
    L.delete_component('Pin')
    occ = L.new_component('Pin'); c = occ.component
    sk = L.sketch(c, L.plane_xy(c, 0.0), 'Pin'); L.circle(sk, 0, 0, 0, P.PIN_D); L.done(sk)
    body = L.extrude(c, sk, L.all_profiles(sk), 16.0, L.NEW, (0, 0, 1), name='Shank').bodies.item(0); body.name = 'Pin'; B = [body]
    L.cyl_z(c, [(0, 0)], P.PIN_D + 1.6, 7.6, 8.4, L.JOIN, B, 'Collar')
    L.cyl_z(c, [(0, 0)], 2.2, -0.5, 16.5, L.CUT, B, 'Split bore')
    L.place_instances(c, [L.matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1)), P.PIN_PARK)])
    return c


def place_sensor():
    """Stand the HC-SR04 on the back plate's ledge (bottom edge of the PCB at SENSOR_Z0), keeping x and y."""
    root = L.design().rootComponent
    o = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('HCSR04'))
    mm = adsk.core.Application.get().measureManager
    X, Y = adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0)
    zmin = 1e9
    for q in range(o.component.bRepBodies.count):
        b = o.component.bRepBodies.item(q).createForAssemblyContext(o); ob = mm.getOrientedBoundingBox(b, X, Y)
        zmin = min(zmin, ob.centerPoint.z * 10 - ob.height * 5)
    t = o.transform2 if hasattr(o, 'transform2') else o.transform; t = t.copy()
    tr = t.translation; tr.z += (P.SENSOR_Z0 - zmin) / 10; t.translation = tr
    L.set_transform(o, t)
    return 'sensor moved by %.1f mm' % (P.SENSOR_Z0 - zmin)


def build_shoulder_peg():
    """Left shoulder pivot: Ø8 head outside the left truss, Ø4.8 shank through the truss's pivot hole, Ø9 spacer collar to
    the boom's left plate, Ø5 stub into the boom's Ø5.4 bore (the V2 arm base had the same Ø5 pin). Built along x."""
    Pg = P.SHOULDER_PEG; L.delete_component('Shoulder peg')
    occ = L.new_component('Shoulder peg'); c = occ.component
    (ya, za) = P.TRUSS_APEX
    xo = -(P.TRUSS_X + P.T)                   # outer face of the left truss
    xi = -P.TRUSS_X                           # inner face
    hd, ht = Pg['head']
    def cyl_x(x0, d, length, op, bodies=None, name=None):
        sk = L.sketch(c, L.plane_yz(c, x0), name); L.circle(sk, x0, ya, za, d); L.done(sk)
        return L.extrude(c, sk, L.all_profiles(sk), abs(length), op, (1 if length > 0 else -1, 0, 0), bodies, name)
    body = cyl_x(xo, hd, -ht, L.NEW, None, 'Head').bodies.item(0); body.name = 'Shoulder peg'; B = [body]
    cyl_x(xo - 0.05, Pg['shank_d'], (xi - xo) + 0.1, L.JOIN, B, 'Shank')
    xb = Pg['bore_x'] - 0.2                   # collar stops 0.2 short of the boom plate
    cyl_x(xi, Pg['collar_d'], (xb - xi), L.JOIN, B, 'Collar')      # starts flush with the truss's inner face
    sd, sl = Pg['stub']
    cyl_x(xb - 0.05, sd, sl + 0.05, L.JOIN, B, 'Stub')
    L.box(c, xo - 0.5, ya - 0.5, za - 3.5, xi + 0.5, ya + 0.5, za + 3.5, L.CUT, B, 'Split')
    return occ


def build_servo_seat():
    """YZ plate at x -4..0 for the shoulder MG90S: the servo body drops into an open-top slot, its flange rests on the +x
    face (2 x M2 tab screws). Half-laps into the crossbar. Top flush with the servo (83.4) so the boom's yoke web clears it."""
    Sv = P.SERVO_SEAT; L.delete_component('Servo seat')
    occ = L.new_component('Servo seat'); c = occ.component
    (x0, x1), (y0, y1), (z0, z1) = Sv['x'], Sv['y'], Sv['z']
    sk = L.sketch(c, L.plane_yz(c, x0), 'Plate'); L.rounded_poly(sk, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], [3.0, 3.0, 2.0, 2.0], plane='yz', fixed=x0); L.done(sk)
    body = L.extrude(c, sk, L.all_profiles(sk), P.T, L.NEW, (1, 0, 0), name='Plate').bodies.item(0); body.name = 'Servo seat'; B = [body]
    sy0, sy1, sz = Sv['slot']
    L.box(c, x0 - 0.5, sy0, sz, x1 + 0.5, sy1, z1 + 1.0, L.CUT, B, 'Servo slot')
    sk = L.sketch(c, L.plane_yz(c, x0), 'Servo screws')
    for (sy, szz) in Sv['screws']: L.circle(sk, x0, sy, szz, Sv['screw_d'])
    L.done(sk); cut_through(c, sk, B, (1, 0, 0), 'Servo screws')
    cy0, cy1, cz0, cz1 = P.CROSSBAR
    L.box(c, x0 - 0.5, cy0 - 0.3, z0 - 0.5, x1 + 0.5, cy1 + 0.3, P.LAP_Z, L.CUT, B, 'Lap slot')
    L.bed_chamfer(c, body, 'x', x0, -1, 0.4, 'Bed chamfer')
    return occ


def transfer_arm():
    """Copy the V2 arm parts into V3 as direct-modelling bodies at their V2 world pose (TemporaryBRepManager.copy of the
    assembly-context proxies keeps world coordinates). One V3 component per entry in ARM_PARTS; same names merge."""
    app = adsk.core.Application.get()
    v2 = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V2 Robot'))
    r2 = adsk.fusion.Design.cast(v2.products.itemByProductType('DesignProductType')).rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()
    made = {}; log = []
    for prefix, name in P.ARM_PARTS:
        srcs = [r2.occurrences.item(i) for i in range(r2.occurrences.count) if r2.occurrences.item(i).name.startswith(prefix)]
        if not srcs: log.append('%s: not found in V2' % prefix); continue
        if name not in made:
            L.delete_component(name); made[name] = L.new_component(name)
        c = made[name].component
        for o in srcs:
            for q in range(o.component.bRepBodies.count):
                b = o.component.bRepBodies.item(q)
                if not b.isVisible: continue
                tmp = tbm.copy(b.createForAssemblyContext(o))
                bf = c.features.baseFeatures.add(); bf.startEdit()
                nb = c.bRepBodies.add(tmp, bf); bf.finishEdit()
                nb.name = o.name.split(':')[0] if len(srcs) > 1 or c.bRepBodies.count > 1 else name
        log.append('%s -> %s (%d bodies)' % (prefix, name, c.bRepBodies.count))
    return '; '.join(log)


STEPS = {'tray': build_tray, 'truss_r': lambda: build_truss(1), 'truss_l': lambda: build_truss(-1),
         'motor_r': lambda: build_motor_plate(1), 'motor_l': lambda: build_motor_plate(-1),
         'backplate': build_backplate, 'bezel': build_bezel, 'crossbar': build_crossbar, 'servo_plate': build_servo_plate,
         'caster': build_caster_cup, 'peg': build_peg, 'pin': build_pin, 'sensor': place_sensor,
         'shoulder_peg': build_shoulder_peg, 'servo_seat': build_servo_seat, 'arm': transfer_arm}
ALL = ['tray', 'truss_r', 'truss_l', 'motor_r', 'motor_l', 'backplate', 'bezel', 'crossbar', 'servo_plate', 'caster', 'peg', 'pin', 'sensor']
# Fred hand-edits the V3 document since 2026-10-24 (trusses and motor plates merged into the tray): never run ALL again;
# run single steps that only add new components, e.g. main(['shoulder_peg', 'servo_seat', 'arm']).


def main(steps=None):
    log = []
    for s in steps or ALL:
        try:
            r = STEPS[s](); log.append('%s: ok%s' % (s, (' (' + r + ')') if isinstance(r, str) else ''))
        except Exception:
            import traceback; log.append('%s: FAILED %s' % (s, traceback.format_exc().splitlines()[-1]))
    return '\n'.join(log)
