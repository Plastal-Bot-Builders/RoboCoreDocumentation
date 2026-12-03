import sys, importlib, traceback, math, json
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
for p in (V2F, SP):
    if p not in sys.path: sys.path.insert(0, p)
HOLES = [(47.5, 56.0), (51.0, 62.0)]          # NEW M3 holes in the rail (the old slot/holes were filled by hand before Stage 04)
PAD = [(42.3, 56.1), (50.1, 51.6), (56.2, 61.9), (48.4, 66.5)]
CHK = 1334
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    import rc_lib as L
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    tray = L.find_occurrence('Tray'); tc = tray.component
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    # (a) checkpoint mask by rolling the timeline marker back (non-destructive)
    try:
        des.timeline.markerPosition = CHK
        tb0 = tc.bRepBodies.item(0).createForAssemblyContext(tray)
        m = [[1 if inside(tb0, 25.5, y, z) else 0 for y in range(20, 93)] for z in range(10, 93)]
        json.dump({'y0': 20, 'z0': 10, 'R': m}, open(SP + '/s4_masks_chk.json', 'w'))
        out.append('checkpoint mask: %d mm2 (marker at %d, tray %.3f)' % (sum(map(sum, m)), des.timeline.markerPosition, tb0.volume))
    except Exception as e: out.append('checkpoint mask failed: %s' % str(e)[:80])
    des.timeline.moveToEnd()
    tb = tc.bRepBodies.item(0).createForAssemblyContext(tray)
    out.append('after moveToEnd: timeline %d marker %d tray %.3f' % (des.timeline.count, des.timeline.markerPosition, tb.volume))
    # (b) new M3 holes through both rails
    def B(): return [tc.bRepBodies.item(0)]
    for s in (1, -1):
        tag = 'R' if s > 0 else 'L'
        sk = L.sketch(tc, L.plane_yz(tc, s*23.0), 'Stage 04 cut: servo bridge M3 holes in the rail %s sk' % tag)
        for (y, z) in HOLES: L.circle(sk, s*23.0, y, z, 3.4)
        L.done(sk); profs = L.profiles_at(sk, [(s*23.0, y, z) for (y, z) in HOLES])
        L.extrude(tc, sk, profs, 5.0, L.CUT, (s, 0, 0), B(), 'Stage 04 cut: servo bridge M3 holes in the rail %s (NEW interface, 2x d3.4)' % tag)
    out.append('rail holes cut; tray %.3f cm3, bodies %d' % (tc.bRepBodies.item(0).volume, tc.bRepBodies.count))
    xin = next((23.0 + k*0.02 for k in range(0, 50) if inside(tc.bRepBodies.item(0).createForAssemblyContext(tray), 23.0 + k*0.02, 50, 50)), 23.5)
    # (c) rebuild the bridge
    L.delete_component('Servo bridge')
    ap = L.appearance('Stage 04 bridge (teal)', (40, 150, 150))
    occ = L.new_component('Servo bridge'); c = occ.component
    def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda bb: bb.volume)]
    def cyl_x(pts, d, x0, x1, op, name):
        sk = L.sketch(c, L.plane_yz(c, x0), name + ' sk')
        for (y, z) in pts: L.circle(sk, x0, y, z, d)
        L.done(sk); profs = L.profiles_at(sk, [(x0, y, z) for (y, z) in pts])
        L.extrude(c, sk, profs, abs(x1 - x0), op, (1 if x1 > x0 else -1, 0, 0), K() if op != L.NEW else None, name)
    PX0 = 2.75; PX1 = 6.75; TOP = 80.5; BOT = 54.0; XI = round(xin, 2)
    L.box(c, PX0, 40.0, BOT, PX1, 76.0, TOP, L.NEW, None, 'Servo plate (x %.2f..%.2f, flange face at 2.65)' % (PX0, PX1))
    L.box(c, PX0 - 0.5, 57.0, 58.5, PX1 + 0.5, 74.0, 68.0, L.CUT, K(), 'Lightening window')
    L.box(c, PX0 - 0.5, 46.0, 70.7, PX1 + 0.5, 69.6, 85.0, L.CUT, K(), 'Servo U-slot (MG90S gear case 22.8 x 12.2 + 0.4, open top)')
    cyl_x([(43.8, 77.0), (71.8, 77.0)], 1.7, PX0 - 0.5, PX1 + 0.5, L.CUT, 'Servo tab holes d1.7 (M2 thread-forming)')
    L.box(c, -20.0, 46.0, BOT, 20.0, 54.0, 63.0, L.JOIN, K(), 'Cross bar')
    for s in (1, -1):
        tag = 'R' if s > 0 else 'L'
        xa, xb = sorted((s*(XI - 6.5), s*XI))
        sk = L.sketch(c, L.plane_yz(c, xa), 'Pad %s sk' % tag); L.poly(sk, [(xa, y, z) for (y, z) in PAD]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), xb - xa, L.JOIN, (1, 0, 0), K(), 'End pad %s (6.5 thick, on the upright inner face)' % tag)
        cyl_x(HOLES, 4.0, s*XI, s*(XI - 5.0), L.CUT, 'M3 heat-set insert holes d4 x 5 %s' % tag)
    L.box(c, -30.0, 30.0, 40.0, 30.0, 90.0, BOT, L.CUT, K(), 'Flat print bottom z %.0f' % BOT)
    bb = K()[0]; bb.name = 'Servo bridge'; L.paint(bb, ap)
    out.append('servo bridge v3: bodies %d, %.3f cm3 (%.1f g PETG); pads x %.2f..%.2f' % (c.bRepBodies.count, bb.volume, bb.volume*1.27, XI - 6.5, XI))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('timeline %d' % des.timeline.count)
    try: doc.save('Stage 04 build v5: 2x M3 rail holes per side (new interface) + servo bridge with inserts; plate on the flange face; posts to z 80.5'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1000:])
  print('\n'.join(out))
