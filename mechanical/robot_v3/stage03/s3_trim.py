import sys, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get()
    import rc_lib as L
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = L.find_occurrence('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    P = adsk.core.Point3D.create
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    for z in (15, 17, 20, 22, 24):
        out.append('prong section y 72, z %2d, x 36..52 step 0.5: %s' % (z, ''.join('#' if inside(tb, 36 + k*0.5, 72, z) else '.' for k in range(33))))
    out.append('prong section y 72, z 12.5: %s' % ''.join('#' if inside(tb, 36 + k*0.5, 72, 12.5) else '.' for k in range(33)))
    # inner face of the curb at z 17
    xin = None
    for k in range(0, 33):
        x = 36 + k*0.5
        if inside(tb, x, 72, 17): xin = x; break
    out.append('curb inner face at z 17: x %s' % xin)
    occ = L.find_occurrence('Front caster bridge'); c = occ.component
    body = c.bRepBodies.item(0)
    xcut = (xin if xin else 49.0) - 1.0
    for s in (-1, 1):
        L.box(c, min(s*xcut, s*52.0), 62.0, 14.0, max(s*xcut, s*52.0), 84.0, 22.0, L.CUT, [c.bRepBodies.item(0)], 'Trim: clear the prong curb (%s)' % ('L' if s < 0 else 'R'))
    body = c.bRepBodies.item(0); bb = body.boundingBox
    out.append('bridge after trim: bodies %d, %.3f cm3 (%.1f g), x %.1f..%.1f' % (c.bRepBodies.count, body.volume, body.volume*1.27, bb.minPoint.x*10, bb.maxPoint.x*10))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    try: doc.save('Stage 03: bridge pads trimmed clear of the prong curbs'); out.append('saved')
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
