"""RoboCore ultrasonic sensor housing: standalone, fully parametric Fusion design built from housing_params.py.

Document "RoboCore Sensor Housing" (parametric): every value is a named user parameter, every feature is named, the
main extents reference the parameters by expression. The chassis is never touched; the interface values were measured on
the V3 tray (housing_params.INTERFACE).

Frame: x across (0 centre), y forward (rear plane y 0 faces the chassis, sensor face at y housing_depth), z up (0 = bottom
edge = floor underside level). Print face down: the open rear, the hooks, fingers, wings and lugs all point up.

Mechanism (clip onto the tray floor's front edge, no chassis change):
  * fixed hooks: two L-hooks from the bottom wall run back under the floor and lift a lip up into the two existing floor
    openings (resist pull-forward; the legs carry the weight on the floor underside);
  * flexible lock: two fingers run back over the floor top with a ramped nub; they lift over the floor edge as the housing
    rotates in and then bear on the floor top, which stops the nose-up rotation that would unhook the lips;
  * wings bear on the prong curbs (sideways), lugs bear on the truss legs' front faces (pitch).
  Install: nose up, lips into the openings from below, rotate nose-down until the fingers click. Remove: lift the two
  fingers (reachable from above, between the truss legs) and rotate nose-up."""
import sys, math
V2 = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2 not in sys.path: sys.path.insert(0, V2)
import adsk.core, adsk.fusion
import rc_lib as L
import housing_params as HP

DOC_NAME = 'RoboCore Sensor Housing'
PART = 'Sensor housing'


def expr(s):
    return adsk.core.ValueInput.createByString(s)


def ensure_parameters(design):
    ups = design.userParameters
    for (name, value, unit, comment) in HP.ALL:
        p = ups.itemByName(name)
        if p is None:
            ups.add(name, expr('%g %s' % (value, unit)), unit, comment)
        else:
            p.expression = '%g %s' % (value, unit); p.comment = comment
    return {name: ups.itemByName(name).value * 10.0 for (name, _, _, _) in HP.ALL}


def extrude_expr(comp, sk, profs, dist_expr, op, direction, bodies=None, name=None, start=0.0):
    feats = comp.features.extrudeFeatures
    coll = adsk.core.ObjectCollection.create()
    for p in profs: coll.add(p)
    inp = feats.createInput(coll, op)
    n = L.sk_normal(sk)
    sgn = 1.0 if (n.x * direction[0] + n.y * direction[1] + n.z * direction[2]) >= 0 else -1.0
    dirn = adsk.fusion.ExtentDirections.PositiveExtentDirection if sgn > 0 else adsk.fusion.ExtentDirections.NegativeExtentDirection
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(expr(dist_expr)), dirn)
    if start:
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(L.vi(start * sgn))
    if bodies is not None: inp.participantBodies = list(bodies)
    f = feats.add(inp)
    if name: f.name = name
    return f


def silhouette(V):
    w2, b2 = V['housing_width'] / 2, V['housing_bottom_w'] / 2
    zs, zsd, zt, ze, ew = V['housing_shoulder_z'], V['housing_side_z'], V['housing_top_z'], V['ear_z'], V['ear_w']
    return [(-b2, 0), (b2, 0), (w2, zs), (w2, zsd), (w2 - 1.5, ze), (w2 - ew, ze), (w2 - ew - 3.0, zt),
            (-(w2 - ew - 3.0), zt), (-(w2 - ew), ze), (-(w2 - 1.5), ze), (-w2, zsd), (-w2, zs)]


def sbox(c, B, xa, ya, za, xb, yb, zb, op, name):
    return L.box(c, min(xa, xb), min(ya, yb), min(za, zb), max(xa, xb), max(ya, yb), max(za, zb), op, B, name)


def build(design):
    V = ensure_parameters(design)
    L.delete_component(PART)
    occ = L.new_component(PART); c = occ.component
    D, wt = V['housing_depth'], V['wall_t']
    # 1. body
    sk = L.sketch(c, L.plane_xz(c, 0.0), 'Front silhouette')
    L.poly(sk, [(x, 0.0, z) for (x, z) in silhouette(V)]); L.done(sk)
    body = extrude_expr(c, sk, L.all_profiles(sk), 'housing_depth', L.NEW, (0, 1, 0), None, 'Body').bodies.item(0)
    body.name = PART; B = [body]
    # 2. shell from the rear (open back)
    L.shell(c, [L.face_at(body, 'y', 0.0, -1)], wt, 'Shell, open rear')
    body = c.bRepBodies.item(0); B = [body]
    # 3. PCB cradle
    pw2, ph, pt, fit, pz, can = V['sensor_pcb_w'] / 2, V['sensor_pcb_h'], V['sensor_pcb_t'], V['sensor_fit'], V['pcb_z'], V['sensor_can_len']
    y_front = D - can; y_back = y_front - pt
    sbox(c, B, -(pw2 + 4.0), y_back - 1.0, wt - 0.1, pw2 + 4.0, D - wt + 0.1, pz - fit, L.JOIN, 'PCB ledge')
    for s in (-1, 1):
        sbox(c, B, s * (pw2 + fit), y_back - fit, pz - fit - 0.1, s * (pw2 + 4.0), y_front + fit, pz + ph / 2, L.JOIN, 'PCB side guide')
        sbox(c, B, s * (pw2 - 3.0), y_front + fit, pz - fit - 0.1, s * pw2, D - wt + 0.1, pz + 3.0, L.JOIN, 'PCB front stop')
    # 4. eyes (diameter bound to eye_d) and bezels
    ez, pitch = V['eye_z'], V['sensor_can_pitch']
    sk = L.sketch(c, L.plane_xz(c, D - wt - 0.5), 'Eyes')
    for s in (-1, 1):
        circ = L.circle(sk, s * pitch / 2, D - wt - 0.5, ez, V['eye_d'])
        try:
            dim = sk.sketchDimensions.addDiameterDimension(circ, L.sp(sk, s * pitch / 2 + 12, D - wt - 0.5, ez + 12)); dim.parameter.expression = 'eye_d'
        except Exception: pass
    L.done(sk)
    extrude_expr(c, sk, L.all_profiles(sk), 'wall_t + eye_bezel + 1 mm', L.CUT, (0, 1, 0), B, 'Eyes')
    sk = L.sketch(c, L.plane_xz(c, D), 'Eye bezels')
    for s in (-1, 1):
        L.circle(sk, s * pitch / 2, D, ez, V['eye_d'] + 4.0); L.circle(sk, s * pitch / 2, D, ez, V['eye_d'])
    L.done(sk)
    extrude_expr(c, sk, L.profiles_at(sk, [(s * pitch / 2 + V['eye_d'] / 2 + 1.0, D, ez) for s in (-1, 1)]), 'eye_bezel', L.JOIN, (0, 1, 0), B, 'Eye bezels')
    # 5. header slot through the top wall: the header body sits behind the PCB, its pins rise above the top edge
    hw2 = V['sensor_header_w'] / 2 + 0.6
    sbox(c, B, -hw2, -0.5, pz + ph - 0.5, hw2, y_back + 0.5, V['ear_z'] + 1.0, L.CUT, 'Header slot')
    # 6. PCB clips in the side walls (two slits make a tab, an inward blade with a lip holds the PCB back face)
    lip, cw, xin = V['retain_lip'], V['retain_clip_w'], V['housing_width'] / 2 - wt
    zc = pz + V['retain_clip_z']           # low on the PCB edge, where the back side is bare
    for s in (-1, 1):
        for zz in (zc - cw / 2 - 1.0, zc + cw / 2):
            sbox(c, B, s * (xin - 0.5), -0.5, zz, s * (xin + wt + 0.5), D - wt - 1.5, zz + 1.0, L.CUT, 'Clip slit')
        sbox(c, B, s * (pw2 - lip), y_back - 1.5, zc - cw / 2, s * (xin + 0.1), y_back, zc + cw / 2, L.JOIN, 'PCB clip blade')
        sk = L.sketch(c, L.plane_yz(c, s * (pw2 - lip)), 'Clip lead-in')
        L.poly(sk, [(s * (pw2 - lip), y_back - 1.5, zc - cw / 2), (s * (pw2 - lip), y_back - 1.5 - 1.2, zc - cw / 2), (s * (pw2 - lip), y_back - 1.5, zc + cw / 2)]); L.done(sk)
        try: L.extrude(c, sk, L.all_profiles(sk), lip + fit, L.JOIN, (s, 0, 0), B, 'Clip lead-in')
        except Exception: pass
    # 7. fixed hooks: neck down through the bottom wall, leg back under the floor, lip up into the opening
    mw2, fw, ht, eng, cl = V['chassis_mount_width'] / 2, V['foot_w'], V['snap_hook_thickness'], V['snap_hook_engagement'], V['chassis_interface_clearance']
    sb, slot_h = V['chassis_slot_setback'], V['chassis_slot_height']
    z_leg = -cl                       # leg top just under the floor underside (z 0)
    for s in (-1, 1):
        sbox(c, B, s * mw2 - fw / 2, 0.0, z_leg - ht, s * mw2 + fw / 2, 1.6, wt + 0.1, L.JOIN, 'Hook neck')
        sbox(c, B, s * mw2 - fw / 2, -(sb + cl), z_leg - ht, s * mw2 + fw / 2, 1.6, z_leg, L.JOIN, 'Hook leg')
        sbox(c, B, s * mw2 - fw / 2, -(sb + cl), z_leg - 0.1, s * mw2 + fw / 2, -(sb + cl) + 1.6, z_leg + eng, L.JOIN, 'Hook lip')
    # 8. flexible latch fingers over the floor top: channel through the ledge, beam, ramped nub
    lt, lw, lx, ll = V['latch_t'], V['latch_w'], V['latch_x'], V['latch_len']
    z_floor_top = V['chassis_wall_thickness']        # floor top level in this frame
    nub_z0 = z_floor_top + cl; beam_z0 = nub_z0 + eng
    for s in (-1, 1):
        sbox(c, B, s * lx - lw / 2 - 1.5, -0.5, wt - 0.1, s * lx + lw / 2 + 1.5, ll - 2.0, pz - fit + 0.1, L.CUT, 'Latch channel')
        sbox(c, B, s * lx - lw / 2, -(sb - 2.0), beam_z0, s * lx + lw / 2, ll, beam_z0 + lt, L.JOIN, 'Latch finger')
        sbox(c, B, s * lx - lw / 2, -(sb - 2.0), nub_z0, s * lx + lw / 2, -(sb - 2.0) + 1.8, beam_z0 + 0.1, L.JOIN, 'Latch nub')
        sk = L.sketch(c, L.plane_yz(c, s * lx - lw / 2), 'Nub ramp')   # 45 deg ramp on the nub's front, rides over the floor edge
        L.poly(sk, [(s * lx - lw / 2, -(sb - 2.0) + 1.8, nub_z0), (s * lx - lw / 2, -(sb - 2.0) + 1.8 + eng, beam_z0), (s * lx - lw / 2, -(sb - 2.0) + 1.8, beam_z0)]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), lw, L.JOIN, (1, 0, 0), B, 'Nub ramp')
    # 9. wings to the prong curbs, lugs on the truss legs
    w2 = V['housing_width'] / 2
    bw2 = V['chassis_bay_width'] / 2 - cl
    for s in (-1, 1):
        sbox(c, B, s * (w2 - wt - 0.1), 0.0, 0.0, s * bw2, 4.0, V['wing_h'], L.JOIN, 'Wing')
        sbox(c, B, s * (w2 - 1.0), V['chassis_leg_front_y'] + 0.5, V['chassis_leg_z0'] + 0.5, s * (V['chassis_leg_x'] + V['chassis_leg_t']), V['chassis_leg_front_y'] + 3.5, 29.5, L.JOIN, 'Leg lug')
        sbox(c, B, s * (w2 - 0.2), 3.0, V['chassis_leg_z0'] + 1.0, s * (V['chassis_leg_x'] - cl), V['chassis_leg_front_y'] + 0.6, V['rib_z1'], L.JOIN, 'Leg side rib')
    # 10. ear windows (styling from the sketch), front chamfers, bed chamfer
    for s in (-1, 1):
        xc = s * (w2 - V['ear_w'] / 2 - 0.75)
        sbox(c, B, xc - V['ear_window_w'] / 2, D - wt - 0.5, V['ear_z'] - 6.5, xc + V['ear_window_w'] / 2, D + 0.5, V['ear_z'] - 6.5 + V['ear_window_h'], L.CUT, 'Ear window')
    body = c.bRepBodies.item(0)
    try:
        L.chamfer(c, L.edges_where(body, lambda e: abs(L._vtx(e)[0].y * 10 - D) < 0.05 and abs(L._vtx(e)[1].y * 10 - D) < 0.05 and abs(L._vtx(e)[0].x - L._vtx(e)[1].x) < 1e-4 and abs(L._vtx(e)[0].x * 10) > w2 - 1.6), V['front_chamfer'], 'Front chamfers')
    except Exception: pass
    body = c.bRepBodies.item(0)
    try: L.bed_chamfer(c, body, 'y', D, 1, 0.5, 'Bed chamfer')
    except Exception: pass
    return occ


def main():
    app = adsk.core.Application.get()
    doc = next((app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith(DOC_NAME)), None)
    created = False
    if doc is None:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType); created = True
    doc.activate()
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    occ = build(design)
    body = occ.component.bRepBodies.item(0); bb = body.boundingBox
    return 'built %s; %d user parameters; %d timeline items; body %.1f cm3, box (%.1f %.1f %.1f)..(%.1f %.1f %.1f); new document %s' % (
        occ.component.name, design.userParameters.count, design.timeline.count, body.volume, bb.minPoint.x * 10, bb.minPoint.y * 10, bb.minPoint.z * 10,
        bb.maxPoint.x * 10, bb.maxPoint.y * 10, bb.maxPoint.z * 10, created)
