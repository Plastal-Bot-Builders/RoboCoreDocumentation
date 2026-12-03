import sys, importlib, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
for p in (V2F, SP):
    if p not in sys.path: sys.path.insert(0, p)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    import rc_lib as L, s4_geom as G; importlib.reload(G)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = L.find_occurrence('Tray'); tc = tray.component
    v0 = tc.bRepBodies.item(0).volume
    out.append('start: timeline %d tray %.3f' % (des.timeline.count, v0))
    def B(): return [tc.bRepBodies.item(0)]
    X0, X1 = G.PLATE_X
    def plate_cut(poly, s, name):
        xa = s * (X0 - 0.5)
        sk = L.sketch(tc, L.plane_yz(tc, xa), name + ' sk'); L.poly(sk, [(xa, y, z) for (y, z) in poly]); L.done(sk)
        L.extrude(tc, sk, L.all_profiles(sk), X1 - X0 + 1.0, L.CUT, (s, 0, 0), B(), name)
    # roll back any Stage 04 work after the checkpoint (timeline index >= CHK), then rebuild in the right order
    CHK = 1334
    k = des.timeline.count - 1; removed = 0
    while k >= CHK:
        try:
            it = des.timeline.item(k); e = it.entity
            try: e.deleteMe(); removed += 1
            except Exception:
                try: it.rollTo(True)
                except Exception: pass
        except Exception: pass
        k -= 1
    des.timeline.moveToEnd()
    out.append('rollback: removed %d items, timeline now %d, tray %.3f cm3, bodies %d' % (removed, des.timeline.count, tc.bRepBodies.item(0).volume, tc.bRepBodies.count))
    def plate_join(poly, s, name):
        xa = s * X0
        sk = L.sketch(tc, L.plane_yz(tc, xa), name + ' sk'); L.poly(sk, [(xa, y, z) for (y, z) in poly]); L.done(sk)
        L.extrude(tc, sk, L.all_profiles(sk), X1 - X0, L.JOIN, (s, 0, 0), B(), name)
    for s in (1, -1):
        tag = 'R' if s > 0 else 'L'
        y0, y1, z0, z1 = G.REAR_POST
        L.box(tc, min(s*X0, s*X1), y0, z0, max(s*X0, s*X1), y1, z1, L.JOIN, B(), 'Stage 04 member: rear post closed through the old window %s' % tag)
        plate_join(G.DIAGONAL, s, 'Stage 04 member: lower diagonal (chord-post corner to column-tie corner) %s' % tag)
        for nm, poly in G.OPENINGS.items():
            plate_cut(poly, s, 'Stage 04 cut: upright opening %s %s' % (nm, tag))
        body = B()[0]
        corners = [c for poly in G.OPENINGS.values() for c in poly]
        edges = adsk.core.ObjectCollection.create()
        for e in body.edges:
            try: a, bq = e.startVertex.geometry, e.endVertex.geometry
            except Exception: continue
            ax, ay, az, bx, by, bz = a.x*10, a.y*10, a.z*10, bq.x*10, bq.y*10, bq.z*10
            if abs(ay - by) > 0.05 or abs(az - bz) > 0.05: continue          # keep only edges parallel to x
            if not (min(s*X0, s*X1) - 0.3 < ax < max(s*X0, s*X1) + 0.3): continue
            if any(abs(ay - cy) < 0.15 and abs(az - cz) < 0.15 for (cy, cz) in corners): edges.add(e)
        n = L.fillet(tc, edges, G.FILLET_R, 'Stage 04 fillet: upright opening corners r%.1f %s' % (G.FILLET_R, tag))
        out.append('%s: post + diagonal joined, openings cut, %d corner x-edges filleted' % (tag, n))
    out.append('tray: bodies %d, %.3f -> %.3f cm3' % (tc.bRepBodies.count, v0, tc.bRepBodies.item(0).volume))
    # ---- servo bridge
    ap = L.appearance('Stage 04 bridge (teal)', (40, 150, 150))
    occ = L.new_component('Servo bridge'); c = occ.component; b = G.BR
    def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda bb: bb.volume)]
    def cyl_x(pts, d, x0, x1, op, name):
        sk = L.sketch(c, L.plane_yz(c, x0), name + ' sk')
        for (y, z) in pts: L.circle(sk, x0, y, z, d)
        L.done(sk); profs = L.profiles_at(sk, [(x0, y, z) for (y, z) in pts])
        L.extrude(c, sk, profs, abs(x1 - x0), op, (1 if x1 > x0 else -1, 0, 0), K() if op != L.NEW else None, name)
    px, py, pz = b['plate_x'], b['plate_y'], b['plate_z']
    L.box(c, px[0], py[0], pz[0], px[1], py[1], pz[1], L.NEW, None, 'Servo plate')
    w = b['window']; L.box(c, px[0] - 0.5, w[0], w[1], px[1] + 0.5, w[2], w[3], L.CUT, K(), 'Lightening window')
    sl = b['slot']; L.box(c, px[0] - 0.5, sl[0], sl[1], px[1] + 0.5, sl[2], sl[3], L.CUT, K(), 'Servo U-slot (MG90S gear case 22.8 x 12.2 + 0.4)')
    cyl_x(b['tabs'], b['tab_d'], px[0] - 0.5, px[1] + 0.5, L.CUT, 'Servo tab holes d1.7 (M2 thread-forming)')
    bar = b['bar']; L.box(c, bar[0], bar[1], bar[2], bar[3], bar[4], bar[5], L.JOIN, K(), 'Cross bar')
    for s in (1, -1):
        tag = 'R' if s > 0 else 'L'
        xa, xb = sorted((s*b['pad_x'][0], s*b['pad_x'][1]))
        sk = L.sketch(c, L.plane_yz(c, xa), 'Pad %s sk' % tag); L.poly(sk, [(xa, y, z) for (y, z) in b['pad']]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), xb - xa, L.JOIN, (1, 0, 0), K(), 'End pad %s (on the upright inner face)' % tag)
        cyl_x(b['stubs'], b['stub_d'], s*b['stub_x'][0], s*b['stub_x'][1], L.JOIN, 'Locating stubs d4.8 into the upright d5 holes %s' % tag)
        cyl_x([b['screw_stub']], 3.4, s*(b['stub_x'][1] + 0.5), s*(b['stub_x'][0] - 0.5), L.CUT, 'M3 screw bore through the middle stub %s' % tag)
        cyl_x([b['screw_stub']], 4.0, s*b['stub_x'][0], s*(b['stub_x'][0] - 5.0), L.CUT, 'M3 heat-set insert hole d4 x 5 %s' % tag)
    L.box(c, -30.0, 30.0, 40.0, 30.0, 90.0, b['bottom'], L.CUT, K(), 'Flat print bottom z %.0f' % b['bottom'])
    bb = K()[0]; bb.name = 'Servo bridge'; L.paint(bb, ap)
    out.append('servo bridge: bodies %d, %.3f cm3 (%.1f g PETG)' % (c.bRepBodies.count, bb.volume, bb.volume * 1.27))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('end: timeline %d' % des.timeline.count)
    try: doc.save('Stage 04 build v3 (before validation, 9 mm column): upright frames (post + diagonal joined, 3 triangular openings, r1.5 fillets) + servo bridge'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
