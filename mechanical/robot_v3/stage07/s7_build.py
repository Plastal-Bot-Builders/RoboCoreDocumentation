import sys, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
DY, DZ = 0.71, -0.05                    # shoulder servo shaft (63.29, 77.05) -> design pivot axis (64.00, 77.00)
HOLES = [(47.5, 56.0), (51.0, 62.0)]; PAD = [(42.3, 56.1), (50.1, 51.6), (56.2, 61.9), (48.4, 66.5)]
PIN = (-28.5, -18.5, 64.0, 77.0, 5.0)   # ISO 2338 dowel 5 m6 x 10: x range, axis y, z, dia
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    import rc_lib as L
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    out.append('start: timeline %d' % des.timeline.count)
    if occ('Shoulder pivot pin') is None:
        try: doc.save('Stage 07 checkpoint: before the arm module integration'); out.append('checkpoint saved')
        except Exception as e: out.append('checkpoint: %s' % str(e)[:60])
    # 1. move the shoulder servo (and its hidden V2 tab-screw reference) onto the pivot axis
    sv = occ('MG90S:1'); m = sv.transform2.copy(); t = m.translation; t.y += DY / 10; t.z += DZ / 10; m.translation = t; sv.transform2 = m
    scr = occ('Screws M2x8 (shoulder servo tabs)')
    if scr:
        m2 = scr.transform2.copy(); t2 = m2.translation; t2.y += DY / 10; t2.z += DZ / 10; m2.translation = t2; scr.transform2 = m2
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('shoulder servo moved by (0, %.2f, %.2f)' % (DY, DZ))
    # 2. rebuild the servo bridge with the slot and tab holes shifted to the new servo position (rail holes unchanged)
    L.delete_component('Servo bridge')
    ap = L.appearance('Stage 04 bridge (teal)', (40, 150, 150))
    o2 = L.new_component('Servo bridge'); c = o2.component
    def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda bb: bb.volume)]
    def cyl_x(pts, d, x0, x1, op, name):
        sk = L.sketch(c, L.plane_yz(c, x0), name + ' sk')
        for (y, z) in pts: L.circle(sk, x0, y, z, d)
        L.done(sk); profs = L.profiles_at(sk, [(x0, y, z) for (y, z) in pts])
        L.extrude(c, sk, profs, abs(x1 - x0), op, (1 if x1 > x0 else -1, 0, 0), K() if op != L.NEW else None, name)
    PX0, PX1, TOP, BOT, XI = 2.75, 6.75, 80.5, 54.0, 23.5
    L.box(c, PX0, 40.0, BOT, PX1, 76.0, TOP, L.NEW, None, 'Servo plate (x %.2f..%.2f)' % (PX0, PX1))
    L.box(c, PX0 - 0.5, 57.0, 58.5, PX1 + 0.5, 74.0, 68.0, L.CUT, K(), 'Lightening window')
    L.box(c, PX0 - 0.5, 46.0 + DY, 70.7 + DZ, PX1 + 0.5, 69.6 + DY, 85.0, L.CUT, K(), 'Servo U-slot (gear case + 0.4, servo on the pivot axis)')
    cyl_x([(43.8 + DY, 77.0 + DZ), (71.8 + DY, 77.0 + DZ)], 1.7, PX0 - 0.5, PX1 + 0.5, L.CUT, 'Servo tab holes d1.7 (M2 thread-forming)')
    L.box(c, -20.0, 46.0, BOT, 20.0, 54.0, 63.0, L.JOIN, K(), 'Cross bar')
    for s in (1, -1):
        tag = 'R' if s > 0 else 'L'
        xa, xb = sorted((s*(XI - 6.5), s*XI))
        sk = L.sketch(c, L.plane_yz(c, xa), 'Pad %s sk' % tag); L.poly(sk, [(xa, y, z) for (y, z) in PAD]); L.done(sk)
        L.extrude(c, sk, L.all_profiles(sk), xb - xa, L.JOIN, (1, 0, 0), K(), 'End pad %s (6.5 thick, on the upright inner face)' % tag)
        cyl_x(HOLES, 4.0, s*XI, s*(XI - 5.0), L.CUT, 'M3 heat-set insert holes d4 x 5 %s' % tag)
    L.box(c, -30.0, 30.0, 40.0, 30.0, 90.0, BOT, L.CUT, K(), 'Flat print bottom z %.0f' % BOT)
    bb = K()[0]; bb.name = 'Servo bridge'; L.paint(bb, ap)
    out.append('servo bridge rebuilt: %.3f cm3, slot y %.2f..%.2f, tab holes y %.2f / %.2f' % (bb.volume, 46.0 + DY, 69.6 + DY, 43.8 + DY, 71.8 + DY))
    # 3. shoulder pivot pin (reference body for a standard dowel) replacing the hidden printed split peg
    L.delete_component('Shoulder pivot pin')
    apm = L.appearance('Caster REF metal2', (150, 152, 158)) or L.appearance('Caster REF metal', (150, 152, 158))
    o3 = L.new_component('Shoulder pivot pin 5x10 (REF, ISO 2338 dowel, press fit in the upright, runs in the arm)'); c3 = o3.component
    sk = L.sketch(c3, L.plane_yz(c3, PIN[0]), 'Pin sk'); L.circle(sk, PIN[0], PIN[2], PIN[3], PIN[4]); L.done(sk)
    L.extrude(c3, sk, L.all_profiles(sk), PIN[1] - PIN[0], L.NEW, (1, 0, 0), None, 'Dowel pin d5 x 10')
    pb = c3.bRepBodies.item(0); pb.name = 'Dowel pin (ref)'; L.paint(pb, apm)
    out.append('pivot pin ref added x %.1f..%.1f' % (PIN[0], PIN[1]))
    # 4. show the arm module, keep the obsolete V3 parts hidden
    for p in ('Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'MG90S:2', 'Screws M2x4', 'Screws M2x5', 'Screw M2x8 (shoulder horn', 'Screws M2x8 (wrist', 'Screws M2x8 (shoulder servo', 'Screw M3x8'):
        o = occ(p)
        if o: o.isLightBulbOn = True
    for p in ('Shoulder peg', 'Servo seat', 'Crossbar', 'Peg (1)'):
        for i in range(root.occurrences.count):
            oo = root.occurrences.item(i)
            if oo.name.startswith(p): oo.isLightBulbOn = False
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    out.append('arm module shown; timeline %d' % des.timeline.count)
    try: doc.save('Stage 07 build (before validation): shoulder servo on the pivot axis (+0.71 y), servo bridge re-cut to match, dowel pin pivot ref, arm module shown'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1000:])
  print('\n'.join(out))
