import sys, importlib, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
for p in (V2F, ST):
    if p not in sys.path: sys.path.insert(0, p)
def run(context):
    app = adsk.core.Application.get()
    import rc_lib as L, s1a3_layout as L3; importlib.reload(L3)
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d' % (doc.dataFile.versionNumber, des.timeline.count)]
    try:
        for nm in ('Battery cassette', 'Cassette retainer'): L.delete_component(nm)
        occ = L.new_component('Battery cassette'); c = occ.component
        def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)]
        fz0, fz1 = 9.0, 10.5
        L.box(c, -31.5, -64.5, fz0, 31.5, 9.5, fz1, L.NEW, None, 'Flange')
        L.box(c, -24.0, -58.0, fz0 - 0.5, 24.0, 3.0, fz1 + 0.5, L.CUT, K(), 'Flange opening')
        BARS = ((-52.0, -44.0), (-4.0, 4.0)); BZ1 = 18.0
        for (by0, by1) in BARS: L.box(c, -26.5, by0, fz0, 26.5, by1, BZ1, L.JOIN, K(), 'Scallop bar')
        for s in (-1, 1): L.box(c, min(s * 26.2, s * 29.2), -61.5, fz1 - 0.1, max(s * 26.2, s * 29.2), 6.5, 15.7, L.JOIN, K(), 'Side rail')
        for (ey0, ey1) in ((-61.5, -60.5), (5.5, 6.5)): L.box(c, -29.2, ey0, fz1 - 0.1, 29.2, ey1, 14.0, L.JOIN, K(), 'End rail')
        for cx in L3.CELL_X:
            sk = L.sketch(c, L.plane_xz(c, -70.0), 'Scallop'); L.circle(sk, cx, -70.0, L3.CELL_Z, 18.4); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 85.0, L.CUT, (0, 1, 0), K(), 'Scallop')
        for cx in L3.CELL_X:
            for s in (-1, 1):
                for (ey0, ey1) in ((-61.5, -60.5), (5.5, 6.5)):
                    L.box(c, cx + s * 5.0 - 0.75, ey0, 13.9, cx + s * 5.0 + 0.75, ey1, 31.0, L.JOIN, K(), 'End lug')
        for (sx, sy) in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
            cxr, cyr = sx * 29.7, (-62.0 if sy < 0 else 7.0)
            sk = L.sketch(c, L.plane_xy(c, 10.4), 'Corner chamfer'); L.poly(sk, [(cxr, cyr, 10.4), (cxr, cyr + sy * 4.5, 10.4), (cxr - sx * 4.5, cyr, 10.4)]); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 22.0, L.CUT, (0, 0, 1), K(), 'Corner chamfer')
        for (by0, by1) in BARS:   # retainer leg slots through the bar plateau between the cells, with a notch in the +y wall
            yc = (by0 + by1) / 2
            for s in (-1, 1):
                L.box(c, min(s * 9.2, s * 10.6), yc - 3.2, fz0 - 0.5, max(s * 9.2, s * 10.6), yc + 3.2, BZ1 + 0.5, L.CUT, K(), 'Retainer slot')
                L.box(c, min(s * 9.2, s * 10.6), yc + 3.2, 9.5, max(s * 9.2, s * 10.6), yc + 4.1, 11.2, L.CUT, K(), 'Retainer notch')
        # snap fingers in the flange plane (strip x 25.7..27.7, 2 wide, 18 long), hook post + barb at the tip, release tab below
        for (fy0, fy1, py0, py1, tip) in ((-58.0, -40.0, -58.0, -54.0, 'rear'), (-14.0, 4.0, 0.0, 4.0, 'front')):
            for s in (-1, 1):
                xa, xb = 27.2, 29.2
                L.box(c, min(s * (xa - 0.6), s * xa), fy0 - (0.6 if tip == 'rear' else 0), fz0 - 0.5, max(s * (xa - 0.6), s * xa), fy1 + (0.6 if tip == 'front' else 0), fz1 + 0.5, L.CUT, K(), 'Finger slit')
                L.box(c, min(s * xb, s * (xb + 0.6)), fy0 - (0.6 if tip == 'rear' else 0), fz0 - 0.5, max(s * xb, s * (xb + 0.6)), fy1 + (0.6 if tip == 'front' else 0), fz1 + 0.5, L.CUT, K(), 'Finger slit')
                t0, t1 = ((fy0 - 0.6, fy0) if tip == 'rear' else (fy1, fy1 + 0.6))
                L.box(c, min(s * (xa - 0.6), s * (xb + 0.6)), t0, fz0 - 0.5, max(s * (xa - 0.6), s * (xb + 0.6)), t1, fz1 + 0.5, L.CUT, K(), 'Finger tip slit')
                L.box(c, min(s * 26.5, s * 29.9), fy0 - 0.7, fz1 - 0.5, max(s * 26.5, s * 29.9), fy1 + 0.7, 16.0, L.CUT, K(), 'Rail gap over the finger')
                L.box(c, min(s * (xb - 1.2), s * xb), py0, fz0 + 0.5, max(s * (xb - 1.2), s * xb), py1, 17.0, L.JOIN, K(), 'Hook post')
                sk = L.sketch(c, L.plane_xz(c, py0), 'Barb'); L.poly(sk, [(s * xb, py0, 14.6), (s * (xb + 1.2), py0, 14.6), (s * (xb + 1.2), py0, 15.6), (s * xb, py0, 17.0)]); L.done(sk)
                L.extrude(c, sk, L.all_profiles(sk), py1 - py0, L.JOIN, (0, 1, 0), K(), 'Barb')
                L.cyl_z(c, [(s * 28.2, (py0 + py1) / 2)], 2.5, fz0 - 0.5, fz1 + 0.5, L.CUT, K(), 'Release hole (tool from below)')
        main = K()[0]; main.name = 'Battery cassette'
        out.append('cassette: bodies %d, main %.1f cm3 (%.0f g PETG solid), faces %d' % (c.bRepBodies.count, main.volume, main.volume * 1.27, main.faces.count))
        if c.bRepBodies.count > 1:
            out.append('   extra bodies: %s' % [(c.bRepBodies.item(q).name, round(c.bRepBodies.item(q).volume, 2)) for q in range(c.bRepBodies.count) if c.bRepBodies.item(q) != main][:8])
        # retainer strips: strip over the three cells, two legs between the cells into the bar slots, barb in +y
        orr = L.new_component('Cassette retainer'); rc = orr.component
        def KR(): return [max((rc.bRepBodies.item(q) for q in range(rc.bRepBodies.count)), key=lambda b: b.volume)]
        yc = (BARS[0][0] + BARS[0][1]) / 2
        L.box(rc, -28.0, yc - 3.0, 33.9, 28.0, yc + 3.0, 35.9, L.NEW, None, 'Strip')
        for s in (-1, 1):
            L.box(rc, min(s * 9.3, s * 10.5), yc - 3.0, 9.6, max(s * 9.3, s * 10.5), yc + 3.0, 34.0, L.JOIN, KR(), 'Leg')
            sk = L.sketch(rc, L.plane_yz(rc, s * 9.3), 'Barb'); L.poly(sk, [(s * 9.3, yc + 3.0, 11.0), (s * 9.3, yc + 3.8, 11.0), (s * 9.3, yc + 3.0, 9.8)]); L.done(sk)
            L.extrude(rc, sk, L.all_profiles(sk), 1.2, L.JOIN, (s, 0, 0), KR(), 'Barb')
        rb = KR()[0]; rb.name = 'Cassette retainer'
        L.place_instances(rc, [L.matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0, 0, 0)), L.matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0, BARS[1][0] - BARS[0][0], 0))])
        out.append('retainer: bodies %d, %.2f cm3 each, 2 placed' % (rc.bRepBodies.count, rb.volume))
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-900:]); print('\n'.join(out)); return
    try: doc.save('Stage 01C: cassette release tabs replaced by release holes (prints flat); final cassette'); out.append('saved version %s' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('timeline %d' % des.timeline.count)
    print('\n'.join(out))
