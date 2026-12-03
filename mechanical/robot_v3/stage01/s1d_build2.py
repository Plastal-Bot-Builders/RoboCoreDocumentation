import sys, importlib, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
CELL_X, CELL_Z = (-19.8, 0.0, 19.8), 24.7
SCREWS_FLOOR = [(-10.0, -67.5), (10.0, -67.5), (-10.0, 12.5), (10.0, 12.5)]
def run(context):
    app = adsk.core.Application.get()
    import rc_lib as L
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d' % (doc.dataFile.versionNumber, des.timeline.count)]
    try:
        tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray')); tc = tray.component
        tl = des.timeline
        for k in range(tl.count - 1, -1, -1):
            e = tl.item(k).entity
            try: nm = e.name
            except Exception: continue
            if False:
                try: e.deleteMe()
                except Exception: pass
        B = [tc.bRepBodies.item(0)]
        for (hx, hy) in []:
            L.cyl_z(tc, [(hx, hy)], 3.4, 9.5, 15.5, L.CUT, B, 'Stage 01D cradle screw hole')
            body = tc.bRepBodies.item(0); B = [body]
            edges = L.edges_where(body, lambda x, y, z, hx=hx, hy=hy: abs(z - 10.5) < 0.05 and abs(math.hypot(x - hx, y - hy) - 1.7) < 0.1)
            if edges: L.chamfer(tc, edges, 1.6, 'Stage 01D countersink')
        out.append('floor holes re-cut at %s; tray %.3f cm3 bodies %d' % (SCREWS_FLOOR, tc.bRepBodies.item(0).volume, tc.bRepBodies.count))
        L.delete_component('Battery cradle')
        occ = L.new_component('Battery cradle'); c = occ.component
        def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)]
        L.box(c, -29.0, -61.3, 11.0, 29.0, 6.3, 13.0, L.NEW, None, 'Base plate')
        for cx in CELL_X: L.box(c, cx - 8.0, -43.0, 10.5, cx + 8.0, -5.0, 13.5, L.CUT, K(), 'Lightening window')
        for (ry0, ry1) in ((-52.0, -44.0), (-4.0, 4.0)): L.box(c, -29.0, ry0, 12.9, 29.0, ry1, 20.0, L.JOIN, K(), 'Saddle rib')
        for s in (-1, 1): L.box(c, min(s * 27.0, s * 29.0), -61.3, 12.9, max(s * 27.0, s * 29.0), 6.3, 16.5, L.JOIN, K(), 'Side rail')
        for (ey0, ey1) in ((-61.3, -59.0), (4.0, 6.3)): L.box(c, -29.0, ey0, 12.9, 29.0, ey1, 15.5, L.JOIN, K(), 'End bar')
        for (sx, cy) in ((1, -61.3), (-1, -61.3), (1, 6.3), (-1, 6.3)):
            sy = -1 if cy < 0 else 1
            sk = L.sketch(c, L.plane_xy(c, 10.4), 'Corner chamfer'); L.poly(sk, [(sx * 29.5, cy + sy * 0.5, 10.4), (sx * 29.5, cy - sy * 2.5, 10.4), (sx * 26.5, cy + sy * 0.5, 10.4)]); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 7.0, L.CUT, (0, 0, 1), K(), 'Corner chamfer')
        for cx in CELL_X:
            sk = L.sketch(c, L.plane_xz(c, -61.4), 'Scallop'); L.circle(sk, cx, -61.4, CELL_Z, 18.4); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 67.8, L.CUT, (0, 1, 0), K(), 'Scallop')
        for (py0, py1, wy0, wy1, sy0, sy1, wn0, wn1) in ((-73.0, -60.8, -72.5, -70.0, -71.7, -69.9, -69.5, -63.5), (5.4, 18.7, 15.7, 18.2, 15.6, 16.7, 8.0, 14.0)):
            L.box(c, -28.0, py0, 14.5, 28.0, py1, 16.5, L.JOIN, K(), 'End plate (on the floor)')
            for wx in (-21.0, 0.0, 21.0): L.box(c, wx - 4.5, wn0, 14.0, wx + 4.5, wn1, 17.0, L.CUT, K(), 'End plate window')
            L.box(c, -27.0, wy0, 16.4, 27.0, wy1, 33.0, L.JOIN, K(), 'Contact wall')
            for cx in CELL_X: L.box(c, cx - 3.6, sy0, 16.0, cx + 3.6, sy1, 33.5, L.CUT, K(), 'Contact slot')
            for wx in (-9.9, 9.9, -27.5, 27.5):
                if abs(wx) < 20: L.box(c, wx - 2.5, wy0 - 0.5, 19.0, wx + 2.5, wy1 + 0.5, 29.0, L.CUT, K(), 'Contact wall window')
        for (hx, hy) in SCREWS_FLOOR:
            L.cyl_z(c, [(hx, hy)], 7.0, 16.4, 21.0, L.JOIN, K(), 'Screw boss')
            L.cyl_z(c, [(hx, hy)], 2.5, 14.0, 21.5, L.CUT, K(), 'M3 pilot (thread-forming)')
        for cx in CELL_X:
            for s in (-1, 1):
                L.box(c, cx + s * 5.0 - 1.0, -61.7, 15.4, cx + s * 5.0 + 1.0, -60.5, 31.0, L.JOIN, K(), 'Axial lug rear')
                L.box(c, cx + s * 5.0 - 1.0, 5.4, 15.4, cx + s * 5.0 + 1.0, 6.6, 31.0, L.JOIN, K(), 'Axial lug front')
        cb = K()[0]; cb.name = 'Battery cradle'
        out.append('cradle: bodies %d, %.2f cm3 (%.1f g), faces %d' % (c.bRepBodies.count, cb.volume, cb.volume * 1.27, cb.faces.count))
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-700:]); print('\n'.join(out)); return
    try: doc.save('Stage 01D: front end plate moved clear of the cell ends (final cradle)'); out.append('saved version %s' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    print('\n'.join(out))
