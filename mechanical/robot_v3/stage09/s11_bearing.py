import adsk.core, adsk.fusion, traceback, math, sys
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    import rc_lib as L
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    FO = adsk.fusion.FeatureOperations; CUT, JOIN, NEW = FO.CutFeatureOperation, FO.JoinFeatureOperation, FO.NewBodyFeatureOperation
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def native_big(o):
        c = o.component; return max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    def cyl_x(comp, x0, x1, y, z, d, op, bodies=None, name=None):
        sk = L.sketch(comp, L.plane_yz(comp, min(x0, x1)), (name or 'cyl') + ' sk'); L.circle(sk, min(x0, x1), y, z, d); L.done(sk)
        return L.extrude(comp, sk, L.all_profiles(sk), abs(x1 - x0), op, (1, 0, 0), bodies, name)
    tray = occ('Tray'); tc = tray.component; tbn = native_big(tray)
    v0 = tbn.volume
    # 1. right upright bore to Ø5.3 (journal clearance for the printed sleeve)
    cyl_x(tc, 23.0, 28.0, 64.0, 77.0, 5.3, CUT, [tbn], 'Stage 09 cut: right shoulder bore 5.3 (sleeve journal, was 4.9)')
    tbn = native_big(tray); out.append('tray %.3f -> %.3f cm3 (bore cut %.1f mm3)' % (v0, tbn.volume, (v0 - tbn.volume)*1000))
    doc.save('Stage 09 build 1a: right shoulder bore opened to 5.3')
    # 2. printed sleeve component
    so = L.new_component('Shoulder sleeve R (printed PETG, Stage 09)'); sc = so.component
    f = cyl_x(sc, 19.8, 21.0, 64, 77, 4.0, NEW, None, 'Sleeve spigot 4.0 (pilots in the cheek bore 4.2)'); sb = f.bodies.item(0)
    cyl_x(sc, 21.0, 22.5, 64, 77, 7.0, JOIN, [sb], 'Sleeve collar 7.0 (clamp face on the cheek boss)'); sb = sc.bRepBodies.item(0)
    cyl_x(sc, 22.5, 27.75, 64, 77, 4.9, JOIN, [sb], 'Sleeve journal 4.9 (runs in the upright bore 5.3)'); sb = sc.bRepBodies.item(0)
    cyl_x(sc, 27.75, 28.75, 64, 77, 8.0, JOIN, [sb], 'Sleeve flange 8.0 (0.3 off the upright, screw head seat)'); sb = sc.bRepBodies.item(0)
    cyl_x(sc, 19.5, 29.0, 64, 77, 2.4, CUT, [sb], 'Sleeve bore 2.4 (M2 clearance)'); sb = sc.bRepBodies.item(0)
    sb.name = 'Shoulder sleeve R'
    try: L.paint(sb, L.appearance('Stage09 sleeve (PETG natural)', (235, 235, 225)))
    except Exception as e: out.append('paint sleeve: %s' % str(e)[:60])
    out.append('sleeve volume %.3f cm3 (%.2f g PETG)' % (sb.volume, sb.volume*1.27))
    doc.save('Stage 09 build 1b: printed shoulder sleeve R')
    # 3. REF fastener placeholders (clearly NOT inserted hardware)
    fo = L.new_component('REF fasteners (placeholders, NOT inserted hardware)'); fc = fo.component
    try: mag = L.appearance('REF placeholder (magenta)', (255, 0, 200))
    except Exception: mag = None
    def screw_x(x_head, x_tip, y, z, d_shank, d_head, h_head, name):
        f = cyl_x(fc, x_tip, x_head, y, z, d_shank, NEW, None, name + ' shank'); b = f.bodies.item(0)
        cyl_x(fc, x_head, x_head + h_head if x_head > x_tip else x_head - h_head, y, z, d_head, JOIN, [b], name + ' head')
        b = [fc.bRepBodies.item(q) for q in range(fc.bRepBodies.count)][-1]; b.name = name
        if mag: L.paint(b, mag)
        return b
    def screw_y(y_head, y_tip, x, z, d_shank, d_head, h_head, name):
        comp = fc; y0, y1 = min(y_head, y_tip), max(y_head, y_tip)
        sk = L.sketch(comp, L.plane_xz(comp, y0), name + ' sk'); L.circle(sk, x, y0, z, d_shank); L.done(sk)
        f = L.extrude(comp, sk, L.all_profiles(sk), y1 - y0, NEW, (0, 1, 0), None, name + ' shank'); b = f.bodies.item(0)
        yh0 = y_head if y_head > y_tip else y_head - h_head
        sk2 = L.sketch(comp, L.plane_xz(comp, yh0), name + ' head sk'); L.circle(sk2, x, yh0, z, d_head); L.done(sk2)
        L.extrude(comp, sk2, L.all_profiles(sk2), h_head, JOIN, (0, 1, 0), [b], name + ' head')
        b = [fc.bRepBodies.item(q) for q in range(fc.bRepBodies.count)][-1]; b.name = name
        if mag: L.paint(b, mag)
        return b
    screw_x(28.75, 8.75, 64, 77, 2.0, 3.8, 1.4, 'REF placeholder M2x20 pan head (shoulder sleeve / horn centre) NOT inserted')
    for (y, z) in ((47.5, 56.0), (51.0, 62.0)):
        screw_x(27.45, 17.45, y, z, 3.0, 5.5, 1.65, 'REF placeholder M3x10 button head (servo bridge pad, right, y%.1f) NOT inserted' % y)
        screw_x(-27.45, -17.45, y, z, 3.0, 5.5, 1.65, 'REF placeholder M3x10 button head (servo bridge pad, left, y%.1f) NOT inserted' % y)
    for x in (25.5, -25.5):
        screw_y(74.0, 64.0, x, 49.0, 2.0, 3.8, 1.4, 'REF placeholder M2x10 pan head (housing ear, x%+.1f) NOT inserted' % x)
    out.append('placeholder bodies: %d' % fc.bRepBodies.count)
    old = occ('Screw M2x8 (shoulder horn centre)'); old.isLightBulbOn = False; out.append('V2 reference M2x8 horn centre screw hidden (replaced by M2x20 placeholder)')
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09 build 1c: fastener REF placeholders (NOT inserted hardware); old M2x8 horn-centre reference hidden')
    # 4. quick checks
    def abody(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    sA = abody(so); tA = abody(tray); aA = abody(occ('Arm')); hA = abody(occ('Shoulder horn'))
    def dist(a, b):
        r = mm.measureMinimumDistance(a, b); return r.value*10, (round(r.positionOne.x*10, 2), round(r.positionOne.y*10, 2), round(r.positionOne.z*10, 2))
    for nm, b in (('tray', tA), ('arm', aA), ('horn', hA)): out.append('sleeve <-> %s: %.3f at %s' % (nm, *dist(sA, b)))
    scr = next(fc.bRepBodies.item(q) for q in range(fc.bRepBodies.count) if 'M2x20' in fc.bRepBodies.item(q).name).createForAssemblyContext(fo)
    for nm, b in (('sleeve', sA), ('arm', aA), ('horn', hA), ('tray', tA)): out.append('M2x20 placeholder <-> %s: %.3f' % (nm, dist(scr, b)[0]))
    coll = adsk.core.ObjectCollection.create(); [coll.add(b) for b in (sA, tA, aA, hA, scr)]
    res = des.analyzeInterference(des.createInterferenceInput(coll)); out.append('interference sleeve/screw/tray/arm/horn: %d bodies, %.2f mm3' % (res.count if res else 0, sum(res.item(k).interferenceBody.volume for k in range(res.count))*1000 if res else 0))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    rs = [r*0.05 for r in range(0, 100) if inside(tA, 25.5, 64 + r*0.05, 77)]; out.append('right bore radius now %.2f' % min(rs))
    out.append('timeline %d, modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
