"""Stage 03 build: provisional N20-type ball caster references + front bridge + rear saddle + tray holes/notch.
All caster dimensions are PROVISIONAL (no manufacturer drawing verified); the carriers absorb them."""
import sys, importlib, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
# ---- provisional caster (N20-type small metal ball caster): block footprint BASE_X x BASE_Y, block height BODY_H,
#      ball dia BALL_D, total height H = mounting face -> ball bottom, two holes HOLE_D on PITCH along x
C = dict(BASE_X=22.0, BASE_Y=16.0, BODY_H=11.0, BALL_D=12.0, H=16.0, HOLE_D=4.0, PITCH=15.0)
FRONT_Y, REAR_Y, HOVER = 73.0, -82.5, 0.5          # caster centres on the centreline; front hovers 0.5 mm
FLOOR_LO, FLOOR_HI = 10.5, 14.5
PRONG_HOLES = [(-44.0, 67.0), (44.0, 67.0), (-44.0, 79.0), (44.0, 79.0)]   # M3 through the prongs
REAR_HOLES = [(-17.0, -78.5), (17.0, -78.5)]                                # M3 through the rear band
NOTCH_HW = C['BASE_X'] / 2 + 2.0                                            # notch half-width (block + 2 mm each side)
def run(context):
    app = adsk.core.Application.get()
    import rc_lib as L
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d' % (doc.dataFile.versionNumber, des.timeline.count)]
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray')); tc = tray.component
    v0 = tc.bRepBodies.item(0).volume
    try:
        # ---- user parameters (documentation of the provisional values)
        up = des.userParameters
        def param(name, val, unit, comment):
            if up.itemByName(name) is None:
                up.add(name, adsk.core.ValueInput.createByString('%s %s' % (val, unit) if unit else str(val)), unit, comment)
        for k, v in C.items(): param('CASTER_' + k, v, 'mm', 'PROVISIONAL N20-type metal ball caster (not measured) - Stage 03')
        param('CASTER_FRONT_Y', FRONT_Y, 'mm', 'front caster centre, chassis centreline (Stage 03)')
        param('CASTER_REAR_Y', REAR_Y, 'mm', 'rear caster centre, chassis centreline (Stage 03)')
        param('CASTER_FRONT_HOVER', HOVER, 'mm', 'front ball bottom above the ground plane; rear = 0 (Stage 03)')
        param('GROUND_Z', 0.0, 'mm', 'ground reference = tyre contact plane = root XY plane (Stage 03 measured)')
        # ---- tray: holes and the rear notch (append-only cuts on the Tray body)
        def B(): return [tc.bRepBodies.item(0)]
        L.cyl_z(tc, PRONG_HOLES, 3.4, FLOOR_LO - 1.0, FLOOR_HI + 1.0, L.CUT, B(), 'Stage 03 cut: front bridge M3 holes in the prongs (4x d3.4)')
        L.cyl_z(tc, REAR_HOLES, 3.4, FLOOR_LO - 1.0, FLOOR_HI + 1.0, L.CUT, B(), 'Stage 03 cut: rear saddle M3 holes in the rear band (2x d3.4)')
        L.box(tc, -NOTCH_HW, -95.0, FLOOR_LO - 1.5, NOTCH_HW, REAR_Y + C['BASE_Y'] / 2 + 1.0, 26.0, L.CUT, B(), 'Stage 03 cut: rear caster notch through the floor and the rear lip (PROVISIONAL width)')
        out.append('tray: bodies %d, %.3f -> %.3f cm3' % (tc.bRepBodies.count, v0, tc.bRepBodies.item(0).volume))
        # ---- appearances
        ap_c = L.appearance('Stage 03 carrier (orange)', (236, 120, 40)); ap_m = L.appearance('Caster REF metal', (150, 152, 158), 'Aluminum')
        if ap_m is None: ap_m = L.appearance('Caster REF metal2', (150, 152, 158))
        # ---- provisional caster references (block + ball), two instances
        tmp = adsk.fusion.TemporaryBRepManager.get()
        for (nm, cy, zb) in (('front', FRONT_Y, HOVER), ('rear', REAR_Y, 0.0)):
            occ = L.new_component('Caster REF %s (PROVISIONAL N20-type, not measured)' % nm); c = occ.component
            ztop = zb + C['H']; zblk = ztop - C['BODY_H']
            L.box(c, -C['BASE_X']/2, cy - C['BASE_Y']/2, zblk, C['BASE_X']/2, cy + C['BASE_Y']/2, ztop, L.NEW, None, 'Caster block (ref)')
            blk = c.bRepBodies.item(0)
            L.cyl_z(c, [(-C['PITCH']/2, cy), (C['PITCH']/2, cy)], C['HOLE_D'], zblk - 1, ztop + 1, L.CUT, [blk], 'Caster holes (ref)')
            sph = tmp.createSphere(adsk.core.Point3D.create(0, cy/10, (zb + C['BALL_D']/2)/10), C['BALL_D']/20)
            bf = c.features.baseFeatures.add(); bf.name = 'Caster ball (ref)'; bf.startEdit(); c.bRepBodies.add(sph, bf); bf.finishEdit()
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q); b.name = 'Ball (ref)' if b.volume < 2.0 else 'Block (ref)'; L.paint(b, ap_m)
            out.append('caster ref %s: %d bodies, ball bottom z %.1f, block z %.1f..%.1f' % (nm, c.bRepBodies.count, zb, zblk, ztop))
        # ---- front caster bridge (on top of the prongs, span between them carries the caster underneath)
        occ = L.new_component('Front caster bridge'); c = occ.component
        def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)]
        seat = HOVER + C['H']                               # span underside = caster mounting face
        top = max(21.0, seat + 4.5)
        L.box(c, -50.0, 64.0, seat, 50.0, 82.0, top, L.NEW, None, 'Span (caster seat underneath)')
        L.box(c, -50.0, 63.0, FLOOR_HI, -38.0, 83.0, top, L.JOIN, K(), 'Pad L (on the prong)')
        L.box(c, 38.0, 63.0, FLOOR_HI, 50.0, 83.0, top, L.JOIN, K(), 'Pad R (on the prong)')
        for s in (-1, 1): L.box(c, min(s*15.0, s*30.0), 68.0, seat - 1, max(s*15.0, s*30.0), 78.0, top + 1, L.CUT, K(), 'Lightening window')
        L.cyl_z(c, PRONG_HOLES, 4.0, FLOOR_HI - 1.0, FLOOR_HI + 5.0, L.CUT, K(), 'M3 heat-set insert holes (d4.0 x 5, from below)')
        L.cyl_z(c, [(-C['PITCH']/2, FRONT_Y), (C['PITCH']/2, FRONT_Y)], 3.4, seat - 1, top + 1, L.CUT, K(), 'Caster screw holes (d3.4, PROVISIONAL pitch)')
        for sx in (-1, 1):
            sk = L.sketch(c, L.plane_xy(c, top - 2.6), 'Nut pocket sk'); R = 5.7 / math.sqrt(3)
            L.poly(sk, [(sx*C['PITCH']/2 + R*math.cos(math.radians(a)), FRONT_Y + R*math.sin(math.radians(a)), top - 2.6) for a in range(30, 390, 60)]); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 3.0, L.CUT, (0, 0, 1), K(), 'M3 nut pocket (5.7 AF x 2.6, from the top)')
        fb = K()[0]; fb.name = 'Front caster bridge'; L.paint(fb, ap_c)
        out.append('front bridge: bodies %d, %.2f cm3 (%.1f g PETG), span z %.1f..%.1f' % (c.bRepBodies.count, fb.volume, fb.volume*1.27, seat, top))
        # ---- rear caster saddle (lugs on the floor top behind the cradle, span over the notch carries the caster)
        occ = L.new_component('Rear caster saddle'); c = occ.component
        seat_r = C['H']; top_r = max(21.0, seat_r + 4.5)
        L.box(c, -12.5, REAR_Y - C['BASE_Y']/2 - 1.0, seat_r, 12.5, REAR_Y + C['BASE_Y']/2 + 1.0, top_r, L.NEW, None, 'Span over the notch (caster seat underneath)')
        L.box(c, -21.5, -81.5, seat_r, 21.5, -75.5, top_r, L.JOIN, K(), 'Web between the lugs')
        L.box(c, -21.5, -81.5, FLOOR_HI, -12.5, -75.5, top_r, L.JOIN, K(), 'Lug L (on the floor)')
        L.box(c, 12.5, -81.5, FLOOR_HI, 21.5, -75.5, top_r, L.JOIN, K(), 'Lug R (on the floor)')
        L.cyl_z(c, REAR_HOLES, 4.0, FLOOR_HI - 1.0, FLOOR_HI + 5.0, L.CUT, K(), 'M3 heat-set insert holes (d4.0 x 5, from below)')
        L.cyl_z(c, [(-C['PITCH']/2, REAR_Y), (C['PITCH']/2, REAR_Y)], 3.4, seat_r - 1, top_r + 1, L.CUT, K(), 'Caster screw holes (d3.4, PROVISIONAL pitch)')
        for sx in (-1, 1):
            sk = L.sketch(c, L.plane_xy(c, top_r - 2.6), 'Nut pocket sk'); R = 5.7 / math.sqrt(3)
            L.poly(sk, [(sx*C['PITCH']/2 + R*math.cos(math.radians(a)), REAR_Y + R*math.sin(math.radians(a)), top_r - 2.6) for a in range(30, 390, 60)]); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 3.0, L.CUT, (0, 0, 1), K(), 'M3 nut pocket (5.7 AF x 2.6, from the top)')
        rb = K()[0]; rb.name = 'Rear caster saddle'; L.paint(rb, ap_c)
        out.append('rear saddle: bodies %d, %.2f cm3 (%.1f g PETG), span z %.1f..%.1f' % (c.bRepBodies.count, rb.volume, rb.volume*1.27, seat_r, top_r))
        # ---- ground reference plane (root construction plane at z 0)
        try:
            pin = root.constructionPlanes.createInput(); pin.setByOffset(root.xYConstructionPlane, adsk.core.ValueInput.createByReal(0.0))
            gp = root.constructionPlanes.add(pin); gp.name = 'Ground reference plane (z 0 = tyre contact, Stage 03)'; gp.isLightBulbOn = False
            out.append('ground plane added')
        except Exception as e: out.append('ground plane: %s' % str(e)[:80])
        if des.snapshots.hasPendingSnapshot: des.snapshots.add()
        out.append('end: timeline %d; bodies: bridge %d, saddle %d' % (des.timeline.count, L.find_occurrence('Front caster bridge').component.bRepBodies.count, L.find_occurrence('Rear caster saddle').component.bRepBodies.count))
        try: doc.save('Stage 03 build (before validation): casters, bridge, saddle, tray holes + notch'); out.append('saved -> version %s' % doc.dataFile.versionNumber)
        except Exception as e: out.append('save: %s' % str(e)[:80])
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-1200:])
    print('\n'.join(out))
