import sys, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    tray = occ('Tray'); tc = tray.component
    out.append('start: timeline %d tray %.3f' % (des.timeline.count, tc.bRepBodies.item(0).volume))
    if not any(tc.features.extrudeFeatures.item(i).name.startswith('Stage 08') for i in range(tc.features.extrudeFeatures.count)):
        try: doc.save('Stage 08 checkpoint: before the mechanical corrections'); out.append('checkpoint saved')
        except Exception as e: out.append('checkpoint: %s' % str(e)[:60])
    def B(): return [tc.bRepBodies.item(0)]
    # ---- (b) rear board tabs 3.5 -> 3.0 mm: trim their undersides from z 48.5 to 49.0 (gap to the upper-bridge pads 0.2 -> 1.0)
    for s in (1, -1):
        L.box(tc, min(s*27.4, s*34.2), -31.5, 48.0, max(s*27.4, s*34.2), -22.1, 49.0, L.CUT, B(), 'Stage 08 cut: rear board tab underside to z 49.0 (3.0 mm tab, 1.0 mm to the bridge pad) %s' % ('R' if s > 0 else 'L'))
    out.append('rear tabs trimmed; tray %.3f' % tc.bRepBodies.item(0).volume)
    # ---- (g) line-sensor M2 pilots into the chords above the slots (slot stays as clearance)
    L.cyl_z(tc, [(-25.5, 40.1), (25.5, 40.1)], 1.7, 14.2, 20.0, L.CUT, B(), 'Stage 08 cut: line-sensor M2 thread-forming pilots d1.7 in the upright bottom chords (through the existing floor slots)')
    out.append('line-sensor pilots cut; tray %.3f' % tc.bRepBodies.item(0).volume)
    # ---- (a) ultrasonic housing rebuild: ears to x +-29.5, keeper lugs 4 mm wide
    FACE_Y, PCB_FRONT, PCB_BACK, REAR_Y, LUG_REAR = 76.5, 74.0, 72.4, 69.75, 69.25
    BX, WX = 24.9, 22.5; BOT_Z, CAV_Z0, CAV_Z1, TOP_Z = 21.5, 23.3, 43.8, 45.8
    EYES = [(-13.0, 33.5), (13.0, 33.5)]; EYE_D, BEZEL_D, BEZEL_DEPTH = 16.6, 19.4, 0.8
    CRYSTAL = (-5.5, 5.5, 23.4, 28.6); EAR_X = 29.5
    EAR = [(17.0, TOP_Z), (EAR_X, TOP_Z), (EAR_X, 52.0), (19.5, 52.0), (17.0, 49.5)]
    PILOT = [(-25.5, 49.0), (25.5, 49.0)]; CBORE_D, CBORE_DEPTH = 4.2, 2.5
    KEEPER = [(-21.0, 71.05), (21.0, 71.05)]; KEEPER_X = (18.5, 22.5)
    TIE = [(-7.0, 70.4, -5.4, 72.0), (5.4, 70.4, 7.0, 72.0)]
    L.delete_component('Ultrasonic housing')
    ap = L.appearance('Stage 06 housing (slate)', (70, 90, 110))
    o = L.new_component('Ultrasonic housing'); c = o.component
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
    for s in (-1, 1): poly_xz([(s*x, z) for (x, z) in EAR], LUG_REAR, FACE_Y, L.JOIN, 'Ear / mounting lug %s (x to %.1f, Stage 08)' % ('L' if s < 0 else 'R', EAR_X))
    cyl_y(PILOT, 2.4, LUG_REAR - 1.0, FACE_Y + 1.0, L.CUT, 'Ear screw holes d2.4 (M2 clearance)')
    cyl_y(PILOT, CBORE_D, FACE_Y - CBORE_DEPTH, FACE_Y + 1.0, L.CUT, 'Ear counterbores d%.1f x %.1f' % (CBORE_D, CBORE_DEPTH))
    for s in (-1, 1): poly_xz([(s*BX, BOT_Z), (s*BX, BOT_Z + 4.0), (s*(BX - 4.0), BOT_Z)], REAR_Y - 1, FACE_Y + 1, L.CUT, 'Lower corner chamfer %s' % ('L' if s < 0 else 'R'))
    cyl_y(EYES, EYE_D, PCB_FRONT - 1.0, FACE_Y + 1.0, L.CUT, 'Transducer eyes d%.1f' % EYE_D)
    cyl_y(EYES, BEZEL_D, FACE_Y - BEZEL_DEPTH, FACE_Y + 1.0, L.CUT, 'Eye bezels (counterbore)')
    L.box(c, CRYSTAL[0], PCB_FRONT - 1.0, CRYSTAL[2], CRYSTAL[1], FACE_Y + 1.0, CRYSTAL[3], L.CUT, K(), 'Crystal slot')
    L.box(c, -5.5, PCB_FRONT - 1.0, 40.2, 5.5, PCB_FRONT + 1.5, CAV_Z1, L.CUT, K(), 'Header solder-tail relief in the front wall')
    for (kx, ky) in KEEPER:
        xa, xb = sorted((math.copysign(KEEPER_X[0], kx), math.copysign(KEEPER_X[1], kx)))
        L.box(c, xa, REAR_Y, CAV_Z0 - 0.5, xb, PCB_BACK - 0.1, 24.5, L.JOIN, K(), 'PCB keeper lug at x %.0f (4 mm wide, Stage 08)' % kx)
        L.cyl_z(c, [(kx, ky)], 1.7, 21.9, 25.0, L.CUT, K(), 'Keeper pilot d1.7 (M2 thread-forming)')
    for (x0, y0, x1, y1) in TIE: L.box(c, x0, y0, CAV_Z1 - 0.5, x1, y1, TOP_Z + 0.5, L.CUT, K(), 'Cable-tie slot in the top wall')
    body = K()[0]; edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        try: a, b = e.startVertex.geometry, e.endVertex.geometry
        except Exception: continue
        if abs(abs(a.x*10) - BX) < 0.05 and abs(abs(b.x*10) - BX) < 0.05 and abs(a.y*10 - FACE_Y) < 0.05 and abs(b.y*10 - FACE_Y) < 0.05 and abs(a.x - b.x) < 1e-6: edges.add(e)
    L.fillet(c, edges, 1.5, 'Front vertical edge fillets r1.5')
    body = K()[0]; body.name = 'Ultrasonic housing'; L.paint(body, ap)
    out.append('housing rebuilt: %.3f cm3, bodies %d, ears to x +-%.1f' % (body.volume, c.bRepBodies.count, EAR_X))
    # ---- (c) rear caster saddle rebuild: lugs y -81.5..-74.5 with d3.4 clearance holes (M3 from below, nut on top)
    REAR_Y_C, BASE_Y, H = -82.5, 16.0, 16.0; seat_r = H; top_r = 21.0; BOT = 14.5
    L.delete_component('Rear caster saddle')
    apc = L.appearance('Stage 03 carrier (orange)', (236, 120, 40))
    o2 = L.new_component('Rear caster saddle'); c2 = o2.component
    def K2(): return [max((c2.bRepBodies.item(q) for q in range(c2.bRepBodies.count)), key=lambda b: b.volume)]
    L.box(c2, -12.5, REAR_Y_C - BASE_Y/2 - 1.0, seat_r, 12.5, REAR_Y_C + BASE_Y/2 + 1.0, top_r, L.NEW, None, 'Span over the notch (caster seat underneath, PROVISIONAL)')
    L.box(c2, -21.5, -81.5, seat_r, 21.5, -74.5, top_r, L.JOIN, K2(), 'Web between the lugs')
    L.box(c2, -21.5, -81.5, BOT, -12.5, -74.5, top_r, L.JOIN, K2(), 'Lug L (on the floor, 7 mm long, Stage 08)')
    L.box(c2, 12.5, -81.5, BOT, 21.5, -74.5, top_r, L.JOIN, K2(), 'Lug R (on the floor, 7 mm long, Stage 08)')
    L.cyl_z(c2, [(-17.0, -78.5), (17.0, -78.5)], 3.4, BOT - 0.5, top_r + 0.5, L.CUT, K2(), 'M3 clearance holes d3.4 (screw from below the floor, M3 nut on the lug top; Stage 08 replaces the inserts)')
    sk = L.sketch(c2, L.plane_xy(c2, top_r - 2.6), 'Caster nut pocket sk'); R = 5.7 / math.sqrt(3)
    for sx in (-1, 1): L.poly(sk, [(sx*7.5 + R*math.cos(math.radians(a)), REAR_Y_C + R*math.sin(math.radians(a)), top_r - 2.6) for a in range(30, 390, 60)])
    L.done(sk); L.extrude(c2, sk, L.all_profiles(sk), 3.0, L.CUT, (0, 0, 1), K2(), 'M3 nut pockets for the caster screws (PROVISIONAL pitch)')
    L.cyl_z(c2, [(-7.5, REAR_Y_C), (7.5, REAR_Y_C)], 3.4, seat_r - 1, top_r + 1, L.CUT, K2(), 'Caster screw holes d3.4 (PROVISIONAL pitch)')
    sb = K2()[0]; sb.name = 'Rear caster saddle'; L.paint(sb, apc)
    out.append('rear saddle rebuilt: %.3f cm3, bodies %d' % (sb.volume, c2.bRepBodies.count))
    # ---- (d) arm shoulder relief: cut 0.3 mm off the left cheek's inner skin facing the servo
    arm = occ('Arm'); ac = arm.component; ab = ac.bRepBodies.item(0)
    L.box(ac, -18.95, 44.0, 68.0, -18.0, 72.0, 86.0, L.CUT, [ab], 'Stage 08 cut: shoulder relief +0.3 (left cheek inner skin x -18.95.., servo body at -18.3)')
    out.append('arm relief cut; arm %.3f cm3, bodies %d' % (ac.bRepBodies.item(0).volume, ac.bRepBodies.count))
    # ---- (e) servo bridge: 3 mm chamfer on the front post's front-top edge (pinch point at (y 76, z 80.5))
    sbo = occ('Servo bridge'); sc = sbo.component; sbb = sc.bRepBodies.item(0)
    sk = L.sketch(sc, L.plane_yz(sc, 2.0), 'Front post chamfer sk'); L.poly(sk, [(2.0, 76.5, 77.5), (2.0, 76.5, 81.0), (2.0, 73.0, 81.0)]); L.done(sk)
    L.extrude(sc, sk, L.all_profiles(sk), 5.5, L.CUT, (1, 0, 0), [sbb], 'Stage 08 cut: 3 mm chamfer on the front post top edge (boom pinch 1.0 -> ~2 mm)')
    out.append('servo bridge chamfered; %.3f cm3' % sc.bRepBodies.item(0).volume)
    # ---- (f) boom relief where the right jaw tail touches at 15 deg: inspect the boom locally then cut 0.6 mm off the face
    abp = ac.bRepBodies.item(0).createForAssemblyContext(arm)
    xs = [14.0 + k*0.1 for k in range(0, 80) if inside(abp, 14.0 + k*0.1, 151.2, 89.2)]
    zs = [84.0 + k*0.1 for k in range(0, 80) if inside(abp, 17.6, 151.2, 84.0 + k*0.1)]
    out.append('boom at the jaw contact (y 151.2): x solid %s..%s ; at x 17.6 z solid %s..%s' % (round(min(xs), 1) if xs else None, round(max(xs), 1) if xs else None, round(min(zs), 1) if zs else None, round(max(zs), 1) if zs else None))
    if xs and zs and max(zs) - 0.3 <= 89.4 and max(zs) >= 88.5:
        L.box(ac, 14.5, 148.0, max(zs) - 0.6, 21.0, 155.0, max(zs) + 0.5, L.CUT, [ac.bRepBodies.item(0)], 'Stage 08 cut: 0.6 mm relief on the boom top face under the right jaw tail (y 148..155)')
        out.append('boom top relief cut (jaw tail): z %.1f -> %.1f' % (max(zs), max(zs) - 0.6)); relief = 'top'
    elif xs and abs(min(xs) - 17.8) < 0.4:
        L.box(ac, min(xs) - 0.1, 148.0, 85.0, min(xs) + 0.6, 155.0, 93.0, L.CUT, [ac.bRepBodies.item(0)], 'Stage 08 cut: 0.6 mm relief on the boom side face at the right jaw tail')
        out.append('boom side relief cut (jaw tail)'); relief = 'side'
    else: out.append('boom relief NOT cut (contact geometry unclear) -> documented'); relief = 'none'
    out.append('arm after reliefs: %.3f cm3, bodies %d' % (ac.bRepBodies.item(0).volume, ac.bRepBodies.count))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('timeline %d' % des.timeline.count)
    try: doc.save('Stage 08 build (before validation): housing ears/lugs, rear tabs 3.0, saddle lugs + nuts, shoulder relief, bridge chamfer, boom relief (%s), line-sensor pilots' % relief); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
