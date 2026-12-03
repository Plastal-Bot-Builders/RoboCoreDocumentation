import sys, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
# ---- robot-frame geometry (mm) --------------------------------------------------------------
DY, DZ = 5.4, 3.0                         # sensor occurrence move: PCB front face 68.6 -> 74.0, PCB bottom 20.5 -> 23.5
FACE_Y, PCB_FRONT, PCB_BACK, REAR_Y = 76.5, 74.0, 72.4, 69.75
BX, WX = 24.9, 22.5                       # body half-width, cavity half-width (PCB +-22.0 measured)
BOT_Z, CAV_Z0, CAV_Z1, TOP_Z = 21.4, 23.3, 43.3, 45.3
EYES = [(-13.0, 33.5), (13.0, 33.5)]; EYE_D, BEZEL_D, BEZEL_DEPTH = 16.6, 19.4, 0.8
CRYSTAL = (-5.5, 5.5, 23.4, 28.6)         # x0, x1, z0, z1 slot through the front wall (front-side crystal d4 at z 25.7)
EAR = [(17.0, 45.3), (24.9, 45.3), (24.9, 52.0), (19.5, 52.0), (17.0, 49.5)]
EAR_WIN = (18.5, 23.5, 47.2, 51.2)
KEEPER = [(-21.0, 71.05), (21.0, 71.05)]  # M2 x 4 pan head + washer, from above; head overlaps the PCB back face
NECK_X, NECK_Z = 18.0, (21.4, 24.4)
HEEL = (59.75, 64.0); FOOT = (-20.0, 53.75, 14.4, 20.0, 59.75, 20.0)
INSERTS = [(-15.0, 56.75), (15.0, 56.75)]
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    import rc_lib as L
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = L.find_occurrence('Tray'); tc = tray.component
    out.append('start: timeline %d tray %.3f' % (des.timeline.count, tc.bRepBodies.item(0).volume))
    # 1. chassis interface: two M3 holes in the nose crossbar (append-only)
    if not any(tc.features.extrudeFeatures.item(i).name.startswith('Stage 06 cut') for i in range(tc.features.extrudeFeatures.count)):
        L.cyl_z(tc, INSERTS, 3.4, 10.0, 15.0, L.CUT, [tc.bRepBodies.item(0)], 'Stage 06 cut: ultrasonic housing M3 holes in the nose crossbar (2x d3.4)')
    out.append('crossbar holes present; tray %.3f' % tc.bRepBodies.item(0).volume)
    # 2. move and show the sensor
    hc = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('HCSR04')); m = hc.transform2.copy(); t = m.translation; t.y += DY / 10; t.z += DZ / 10; m.translation = t; hc.transform2 = m
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    hc.isLightBulbOn = True
    out.append('HC-SR04 moved by (0, %.1f, %.1f) and shown; transform %s' % (DY, DZ, [round(v, 3) for v in hc.transform2.asArray()]))
    # 3. the housing
    L.delete_component('Ultrasonic housing')
    ap = L.appearance('Stage 06 housing (slate)', (70, 90, 110))
    occ = L.new_component('Ultrasonic housing'); c = occ.component
    def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)]
    def poly_xz(pts, y0, y1, op, name):          # polygon in an x-z plane at y0, extruded to y1
        sk = L.sketch(c, L.plane_xz(c, y0), name + ' sk'); L.poly(sk, [(x, y0, z) for (x, z) in pts]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), abs(y1 - y0), op, (0, 1 if y1 > y0 else -1, 0), K() if op != L.NEW else None, name)
    def cyl_y(pts, d, y0, y1, op, name):
        sk = L.sketch(c, L.plane_xz(c, y0), name + ' sk')
        for (x, z) in pts: L.circle(sk, x, y0, z, d)
        L.done(sk); profs = L.profiles_at(sk, [(x, y0, z) for (x, z) in pts])
        L.extrude(c, sk, profs, abs(y1 - y0), op, (0, 1 if y1 > y0 else -1, 0), K() if op != L.NEW else None, name)
    L.box(c, -BX, REAR_Y, BOT_Z, BX, FACE_Y, TOP_Z, L.NEW, None, 'Body (shell blank)')
    L.box(c, -WX, REAR_Y - 1.0, CAV_Z0, WX, PCB_FRONT, CAV_Z1, L.CUT, K(), 'Cavity (PCB pocket, open to the rear)')
    for s in (-1, 1): poly_xz([(s*x, z) for (x, z) in EAR], REAR_Y, FACE_Y, L.JOIN, 'Ear %s (chamfered inner corner)' % ('L' if s < 0 else 'R'))
    for s in (-1, 1): L.box(c, min(s*EAR_WIN[0], s*EAR_WIN[1]), REAR_Y - 1, EAR_WIN[2], max(s*EAR_WIN[0], s*EAR_WIN[1]), FACE_Y + 1, EAR_WIN[3], L.CUT, K(), 'Ear window %s (cable-tie anchor)' % ('L' if s < 0 else 'R'))
    for s in (-1, 1): poly_xz([(s*BX, BOT_Z), (s*BX, BOT_Z + 4.0), (s*(BX - 4.0), BOT_Z)], REAR_Y - 1, FACE_Y + 1, L.CUT, 'Lower corner chamfer %s' % ('L' if s < 0 else 'R'))
    cyl_y(EYES, EYE_D, PCB_FRONT - 1.0, FACE_Y + 1.0, L.CUT, 'Transducer eyes d%.1f' % EYE_D)
    cyl_y(EYES, BEZEL_D, FACE_Y - BEZEL_DEPTH, FACE_Y + 1.0, L.CUT, 'Eye bezels (counterbore d%.1f x %.1f, face-down printable)' % (BEZEL_D, BEZEL_DEPTH))
    L.box(c, CRYSTAL[0], PCB_FRONT - 1.0, CRYSTAL[2], CRYSTAL[1], FACE_Y + 1.0, CRYSTAL[3], L.CUT, K(), 'Crystal slot (front-side d4 crystal clears the face)')
    for (kx, ky) in KEEPER:
        L.box(c, min(kx - 1.5, kx + 1.5), REAR_Y, CAV_Z0 - 0.5, max(kx - 1.5, kx + 1.5), PCB_BACK - 0.1, 24.5, L.JOIN, K(), 'PCB keeper lug at x %.0f' % kx)
        L.cyl_z(c, [(kx, ky)], 1.7, 21.8, 25.0, L.CUT, K(), 'Keeper pilot d1.7 (M2 thread-forming)')
    # neck over the bridge span, heel wedge over the gap, foot on the crossbar
    L.box(c, -NECK_X, HEEL[1], NECK_Z[0], NECK_X, REAR_Y + 0.5, NECK_Z[1], L.JOIN, K(), 'Neck plate (over the caster bridge span, 0.5 clear)')
    for s in (-1, 1): L.box(c, min(s*(NECK_X - 2.0), s*NECK_X), HEEL[1], NECK_Z[1] - 0.1, max(s*(NECK_X - 2.0), s*NECK_X), REAR_Y + 0.5, 30.0, L.JOIN, K(), 'Neck rib %s' % ('L' if s < 0 else 'R'))
    sk = L.sketch(c, L.plane_yz(c, -NECK_X), 'Heel wedge sk'); L.poly(sk, [(-NECK_X, HEEL[0], FOOT[2]), (-NECK_X, HEEL[1], NECK_Z[0]), (-NECK_X, HEEL[1], NECK_Z[1]), (-NECK_X, HEEL[0], NECK_Z[1])]); L.done(sk)
    L.extrude(c, sk, L.all_profiles(sk), 2 * NECK_X, L.JOIN, (1, 0, 0), K(), 'Heel wedge (over the gap between the crossbar and the span; 31 deg overhang face-down)')
    L.box(c, FOOT[0], FOOT[1], FOOT[2], FOOT[3], FOOT[4], FOOT[5], L.JOIN, K(), 'Foot (on the crossbar top z 14.4)')
    L.cyl_z(c, INSERTS, 4.0, FOOT[2] - 0.5, FOOT[2] + 5.0, L.CUT, K(), 'M3 heat-set insert holes d4 x 5 (screws from below the floor)')
    body = K()[0]
    edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        try: a, b = e.startVertex.geometry, e.endVertex.geometry
        except Exception: continue
        if abs(abs(a.x*10) - BX) < 0.05 and abs(abs(b.x*10) - BX) < 0.05 and abs(a.y*10 - FACE_Y) < 0.05 and abs(b.y*10 - FACE_Y) < 0.05 and abs(a.x - b.x) < 1e-6: edges.add(e)
    n = L.fillet(c, edges, 1.5, 'Front vertical edge fillets r1.5')
    body = K()[0]; body.name = 'Ultrasonic housing'; L.paint(body, ap)
    out.append('housing: bodies %d, %.3f cm3 (%.1f g PETG), %d edges filleted' % (c.bRepBodies.count, body.volume, body.volume * 1.27, n))
    # user parameters (documentation of the driving values)
    up = des.userParameters
    def param(name, val, comment):
        if up.itemByName(name) is None: up.add(name, adsk.core.ValueInput.createByString('%s mm' % val), 'mm', comment)
    for (nm, v, cm) in (('ush_face_y', FACE_Y, 'housing front face (robot y); cans reach y 86'), ('ush_rear_y', REAR_Y, 'rear plane, 0.5 ahead of the upright front faces'),
                        ('ush_pcb_front_y', PCB_FRONT, 'HC-SR04 PCB front face against the front wall'), ('ush_pcb_z0', 23.5, 'PCB bottom edge'), ('ush_half_width', BX, 'body half width'),
                        ('ush_bottom_z', BOT_Z, 'bottom face, 0.5 above the caster bridge span'), ('ush_eye_d', EYE_D, 'transducer openings'), ('ush_eye_pitch', 26.0, 'measured can centre distance'),
                        ('ush_eye_z', 33.5, 'transducer axis height'), ('ush_ear_top_z', 52.0, 'ear tops, 2.1 below the servo bridge plate'), ('ush_foot_y0', FOOT[1], 'foot rear face on the crossbar'),
                        ('ush_insert_x', 15.0, 'M3 inserts / crossbar holes at x +-15, y 56.75')):
        param(nm, v, cm + ' (Stage 06)')
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('timeline %d' % des.timeline.count)
    try: doc.save('Stage 06 build (before validation): ultrasonic housing (screw foot on the crossbar), sensor moved +5.4/+3.0 and shown, crossbar M3 holes'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
