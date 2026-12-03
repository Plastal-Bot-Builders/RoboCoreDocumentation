import sys, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
FACE_Y, PCB_FRONT, PCB_BACK, REAR_Y, LUG_REAR = 76.5, 74.0, 72.4, 69.75, 69.25
BX, WX = 24.9, 22.5
BOT_Z, CAV_Z0, CAV_Z1, TOP_Z = 21.5, 23.3, 43.8, 45.8
EYES = [(-13.0, 33.5), (13.0, 33.5)]; EYE_D, BEZEL_D, BEZEL_DEPTH = 16.6, 19.4, 0.8
CRYSTAL = (-5.5, 5.5, 23.4, 28.6); TAILS = (-5.5, 5.5, 41.0, 43.8, 1.5)
EAR = [(17.0, TOP_Z), (27.5, TOP_Z), (27.5, 52.0), (19.5, 52.0), (17.0, 49.5)]      # ear/lug, x 17..27.5 covers the upright plate x 23.5..27.5
PILOT = [(-25.5, 49.0), (25.5, 49.0)]; PILOT_D, PILOT_DEPTH, CBORE_D, CBORE_DEPTH = 1.7, 6.0, 4.2, 2.5
KEEPER = [(-21.0, 71.05), (21.0, 71.05)]
TIE = [(-7.0, 70.4, -5.4, 72.0), (5.4, 70.4, 7.0, 72.0)]
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    import rc_lib as L
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = L.find_occurrence('Tray'); tc = tray.component
    # 1. undo the crossbar holes of build 1 (extrude + its sketch), delete the first housing
    L.delete_component('Ultrasonic housing')
    for i in range(tc.features.extrudeFeatures.count - 1, -1, -1):
        f = tc.features.extrudeFeatures.item(i)
        if f.name.startswith('Stage 06 cut: ultrasonic housing M3 holes'):
            try: f.deleteMe(); out.append('crossbar-hole feature deleted')
            except Exception as e: out.append('delete extrude: %s' % str(e)[:60])
    for i in range(tc.sketches.count - 1, -1, -1):
        s = tc.sketches.item(i)
        if s.name.startswith('Stage 06 cut: ultrasonic housing M3 holes'):
            try: s.deleteMe()
            except Exception: pass
    out.append('tray after undo: %.3f cm3 (82.603 expected), bodies %d' % (tc.bRepBodies.item(0).volume, tc.bRepBodies.count))
    # 2. chassis interface: two M2 pilots in the upright front faces (along -y)
    if not any(tc.features.extrudeFeatures.item(i).name.startswith('Stage 06 cut: housing M2 pilots') for i in range(tc.features.extrudeFeatures.count)):
        sk = L.sketch(tc, L.plane_xz(tc, LUG_REAR + 0.5), 'Stage 06 cut: housing M2 pilots in the upright front faces sk')
        for (x, z) in PILOT: L.circle(sk, x, LUG_REAR + 0.5, z, PILOT_D)
        L.done(sk); profs = L.profiles_at(sk, [(x, LUG_REAR + 0.5, z) for (x, z) in PILOT])
        L.extrude(tc, sk, profs, PILOT_DEPTH + 0.5, L.CUT, (0, -1, 0), [tc.bRepBodies.item(0)], 'Stage 06 cut: housing M2 pilots in the upright front faces (2x d1.7 x 6, thread-forming)')
    out.append('pilots cut; tray %.3f' % tc.bRepBodies.item(0).volume)
    # 3. housing
    ap = L.appearance('Stage 06 housing (slate)', (70, 90, 110))
    occ = L.new_component('Ultrasonic housing'); c = occ.component
    def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)]
    def poly_xz(pts, y0, y1, op, name):
        sk = L.sketch(c, L.plane_xz(c, y0), name + ' sk'); L.poly(sk, [(x, y0, z) for (x, z) in pts]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), abs(y1 - y0), op, (0, 1 if y1 > y0 else -1, 0), K() if op != L.NEW else None, name)
    def cyl_y(pts, d, y0, y1, op, name):
        sk = L.sketch(c, L.plane_xz(c, y0), name + ' sk')
        for (x, z) in pts: L.circle(sk, x, y0, z, d)
        L.done(sk); profs = L.profiles_at(sk, [(x, y0, z) for (x, z) in pts])
        L.extrude(c, sk, profs, abs(y1 - y0), op, (0, 1 if y1 > y0 else -1, 0), K() if op != L.NEW else None, name)
    L.box(c, -BX, REAR_Y, BOT_Z, BX, FACE_Y, TOP_Z, L.NEW, None, 'Body (shell blank)')
    L.box(c, -WX, REAR_Y - 1.0, CAV_Z0, WX, PCB_FRONT, CAV_Z1, L.CUT, K(), 'Cavity (PCB pocket, open to the rear)')
    for s in (-1, 1): poly_xz([(s*x, z) for (x, z) in EAR], LUG_REAR, FACE_Y, L.JOIN, 'Ear / mounting lug %s (rear face on the upright front face)' % ('L' if s < 0 else 'R'))
    cyl_y(PILOT, 2.4, LUG_REAR - 1.0, FACE_Y + 1.0, L.CUT, 'Ear screw holes d2.4 (M2 clearance)')
    cyl_y(PILOT, CBORE_D, FACE_Y - CBORE_DEPTH, FACE_Y + 1.0, L.CUT, 'Ear counterbores d%.1f x %.1f (the sketch openings; M2 pan heads)' % (CBORE_D, CBORE_DEPTH))
    for s in (-1, 1): poly_xz([(s*BX, BOT_Z), (s*BX, BOT_Z + 4.0), (s*(BX - 4.0), BOT_Z)], REAR_Y - 1, FACE_Y + 1, L.CUT, 'Lower corner chamfer %s' % ('L' if s < 0 else 'R'))
    cyl_y(EYES, EYE_D, PCB_FRONT - 1.0, FACE_Y + 1.0, L.CUT, 'Transducer eyes d%.1f' % EYE_D)
    cyl_y(EYES, BEZEL_D, FACE_Y - BEZEL_DEPTH, FACE_Y + 1.0, L.CUT, 'Eye bezels (counterbore d%.1f x %.1f)' % (BEZEL_D, BEZEL_DEPTH))
    L.box(c, CRYSTAL[0], PCB_FRONT - 1.0, CRYSTAL[2], CRYSTAL[1], FACE_Y + 1.0, CRYSTAL[3], L.CUT, K(), 'Crystal slot (front-side d4 crystal)')
    L.box(c, TAILS[0], PCB_FRONT - 1.0, TAILS[2], TAILS[1], PCB_FRONT + TAILS[4], TAILS[3], L.CUT, K(), 'Header solder-tail relief in the front wall')
    for (kx, ky) in KEEPER:
        L.box(c, min(kx - 1.5, kx + 1.5), REAR_Y, CAV_Z0 - 0.5, max(kx - 1.5, kx + 1.5), PCB_BACK - 0.1, 24.5, L.JOIN, K(), 'PCB keeper lug at x %.0f' % kx)
        L.cyl_z(c, [(kx, ky)], 1.7, 21.9, 25.0, L.CUT, K(), 'Keeper pilot d1.7 (M2 thread-forming)')
    for (x0, y0, x1, y1) in TIE: L.box(c, x0, y0, CAV_Z1 - 0.5, x1, y1, TOP_Z + 0.5, L.CUT, K(), 'Cable-tie slot in the top wall')
    body = K()[0]
    edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        try: a, b = e.startVertex.geometry, e.endVertex.geometry
        except Exception: continue
        if abs(abs(a.x*10) - BX) < 0.05 and abs(abs(b.x*10) - BX) < 0.05 and abs(a.y*10 - FACE_Y) < 0.05 and abs(b.y*10 - FACE_Y) < 0.05 and abs(a.x - b.x) < 1e-6: edges.add(e)
    n = L.fillet(c, edges, 1.5, 'Front vertical edge fillets r1.5')
    body = K()[0]; body.name = 'Ultrasonic housing'; L.paint(body, ap)
    out.append('housing v2: bodies %d, %.3f cm3 (%.1f g PETG), %d edges filleted' % (c.bRepBodies.count, body.volume, body.volume * 1.27, n))
    up = des.userParameters
    for (nm, v, cm) in (('ush_lug_rear_y', LUG_REAR, 'ear/lug rear faces on the upright front faces'), ('ush_pilot_x', 25.5, 'M2 pilots in the uprights at x +-25.5, z 49, 6 deep'), ('ush_pilot_z', 49.0, 'pilot height'), ('ush_half_width_ears', 27.5, 'overall half width over the ears')):
        if up.itemByName(nm) is None: up.add(nm, adsk.core.ValueInput.createByString('%s mm' % v), 'mm', cm + ' (Stage 06)')
    for nm in ('ush_foot_y0', 'ush_insert_x'):
        p = up.itemByName(nm)
        if p:
            try: p.deleteMe()
            except Exception: pass
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('timeline %d' % des.timeline.count)
    try: doc.save('Stage 06 build v2 (before validation): housing hung on the uprights by its ears (2x M2 into the upright front faces); crossbar holes removed'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
