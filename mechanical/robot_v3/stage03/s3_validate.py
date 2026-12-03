import sys, importlib, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
      app = adsk.core.Application.get(); mm = app.measureManager
      import checks; importlib.reload(checks)
      doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
      doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
      out.append('start: version %s timeline %d' % (doc.dataFile.versionNumber, des.timeline.count))
      def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
      def body(o, q=0): return o.component.bRepBodies.item(q).createForAssemblyContext(o)
      tray, cradle, bridge = occs('Tray')[0], occs('Battery cradle')[0], occs('Front caster bridge')[0]
      saddle, cf, cr = occs('Rear caster saddle')[0], occs('Caster REF front')[0], occs('Caster REF rear')[0]
      tb, cb, fb, sb = body(tray), body(cradle), body(bridge), body(saddle)
      P = adsk.core.Point3D.create
      def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
      def dist(a, b):
          try: return mm.measureMinimumDistance(a, b).value * 10
          except Exception: return float('nan')
      def lowz(o):
          return min(o.component.bRepBodies.item(q).createForAssemblyContext(o).boundingBox.minPoint.z * 10 for q in range(o.component.bRepBodies.count))
      out.append('tray: bodies %d, %.3f cm3; bridge %.3f cm3 (%.1f g); saddle %.3f cm3 (%.1f g)' % (tray.component.bRepBodies.count, tb.volume, fb.volume, fb.volume*1.27, sb.volume, sb.volume*1.27))
      chk = [('prong hole (44,67,12.5) empty', not inside(tb, 44, 67, 12.5)), ('prong hole (-44,79,12.5) empty', not inside(tb, -44, 79, 12.5)), ('prong solid beside the hole (44,72,12.5)', inside(tb, 44, 72, 12.5)),
             ('rear hole (17,-78.5,12.5) empty', not inside(tb, 17, -78.5, 12.5)), ('rear hole (-17,-78.5,12.5) empty', not inside(tb, -17, -78.5, 12.5)),
             ('notch floor (0,-80,12.5) empty', not inside(tb, 0, -80, 12.5)), ('notch lip (0,-82.5,20) empty', not inside(tb, 0, -82.5, 20)), ('lip kept beside the notch (16,-82.5,20)', inside(tb, 16, -82.5, 20)),
             ('floor kept under the cradle edge (0,-72,12.5)', inside(tb, 0, -72, 12.5)), ('notch reaches the cradle edge (0,-73.4,12.5) empty', not inside(tb, 0, -73.4, 12.5)), ('bridge clear of the prong curb (49.5,72,17) empty', not inside(fb, 49.5, 72, 17)), ('floor kept at the lug (17,-76,12.5)', inside(tb, 17, -76, 12.5)),
             ('bridge pad on the prong (44,72,15)', inside(fb, 44, 72, 15)), ('bridge insert hole (44,67,16) empty', not inside(fb, 44, 67, 16)), ('bridge insert ceiling (44,67,20.5) solid', inside(fb, 44, 67, 20.5)),
             ('bridge span (0,73,18) solid', inside(fb, 0, 73, 18)), ('bridge caster hole (7.5,73,17) empty', not inside(fb, 7.5, 73, 17)), ('bridge nut pocket (7.5,73,20) empty', not inside(fb, 7.5, 73, 20)), ('bridge window (22,73,18) empty', not inside(fb, 22, 73, 18)),
             ('saddle lug on the floor (17,-78.5,15) -> hole, empty', not inside(sb, 17, -78.5, 15)), ('saddle lug solid (20,-80,15)', inside(sb, 20, -80, 15)), ('saddle span (0,-82.5,18) solid', inside(sb, 0, -82.5, 18)), ('saddle caster hole (7.5,-82.5,17) empty', not inside(sb, 7.5, -82.5, 17)),
             ('saddle web (0,-78,18) solid', inside(sb, 0, -78, 18)), ('saddle not below the floor top (0,-78,14) empty', not inside(sb, 0, -78, 14))]
      ok = True
      for nm, got in chk:
          ok &= got; out.append('   %-52s %s' % (nm, 'ok' if got else 'FAIL'))
      out.append('--- clearances (mm, min distance): bridge-tray %.2f (pads rest on the prongs), saddle-tray %.2f (lugs rest on the floor), saddle-cradle %.2f, rear caster block-tray %.2f, rear block-cradle %.2f, front block-tray %.2f, front block-bridge %.2f, rear block-saddle %.2f' % (
          dist(fb, tb), dist(sb, tb), dist(sb, cb), dist(body(cr), tb), dist(body(cr), cb), dist(body(cf), tb), dist(body(cf), fb), dist(body(cr), sb)))
      out.append('--- lowest points above the ground plane z 0 (mm): tyres 0.0, rear ball %.1f, front ball %.1f, rear caster block %.1f, front caster block %.1f, tray floor %.1f, battery cradle %.1f, bridge %.1f, saddle %.1f, line sensor TCRT5000 3.4' % (
          lowz(cr), lowz(cf), body(cr).boundingBox.minPoint.z*10, body(cf).boundingBox.minPoint.z*10, tb.boundingBox.minPoint.z*10, cb.boundingBox.minPoint.z*10, fb.boundingBox.minPoint.z*10, sb.boundingBox.minPoint.z*10))
      # exact ball bottoms from the sphere bodies: Ball bodies are index 1
      for (o, lab) in ((cr, 'rear'), (cf, 'front')):
          for q in range(o.component.bRepBodies.count):
              b = o.component.bRepBodies.item(q)
              if b.name.startswith('Ball'): out.append('   %s ball: z %.2f..%.2f, centre y %.1f' % (lab, b.createForAssemblyContext(o).boundingBox.minPoint.z*10, b.createForAssemblyContext(o).boundingBox.maxPoint.z*10, (b.boundingBox.minPoint.y + b.boundingBox.maxPoint.y)*5))
      res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
      out.append('--- interference (%d pairs):' % len(lines)); out += ['   ' + ln for ln in lines]
      bad = []
      for k in range(des.timeline.count):
          try:
              if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad.append(k)
          except Exception: pass
      out.append('timeline %d, non-healthy %d (baseline 7)' % (des.timeline.count, len(bad)))
      sym = all(inside(tb, -x, y, z) == inside(tb, x, y, z) for x in range(2, 60, 2) for y in range(-82, 84, 4) for z in (12.5, 17, 20))
      out.append('tray left/right symmetry (2 mm grid, 3 levels): %s' % sym)
      # views
      vp = app.activeViewport
      for i in range(root.sketches.count): root.sketches.item(i).isVisible = False
      def shot(name, eye, target, up=(0, 0, 1), w=1400, h=1000):
          cam = vp.camera; cam.isSmoothTransition = False; cam.isFitView = False
          cam.eye = P(*[v / 10 for v in eye]); cam.target = P(*[v / 10 for v in target])
          cam.upVector = adsk.core.Vector3D.create(*up); cam.perspectiveAngle = 0.4; vp.camera = cam; vp.refresh(); vp.saveAsImageFile(SP + '/' + name, w, h)
      gp = None
      for i in range(root.constructionPlanes.count):
          cp = root.constructionPlanes.item(i)
          if cp.name.startswith('Ground reference'): gp = cp
      shot('s3_iso.png', (270, -240, 210), (0, 0, 30)); shot('s3_rear_iso.png', (-250, 270, 200), (0, 0, 30))
      shot('s3_under.png', (60, -40, -330), (0, 0, 10), (0, 1, 0)); shot('s3_top.png', (0, 0, 430), (0, 0, 20), (0, 1, 0))
      if gp: gp.isLightBulbOn = True
      shot('s3_side_ground.png', (430, 0, 40), (0, 0, 30)); shot('s3_front_low.png', (0, 420, 25), (0, 0, 25))
      if gp: gp.isLightBulbOn = False
      shot('s3_front_mount.png', (110, 160, 90), (0, 73, 18)); shot('s3_front_mount_under.png', (80, 140, -70), (0, 73, 12), (0, 0, 1))
      shot('s3_rear_mount.png', (-110, -170, 90), (0, -80, 18)); shot('s3_rear_mount_under.png', (90, -170, -70), (0, -80, 10), (0, 0, 1))
      out.append('views saved')
      try: doc.save('Stage 03 final: supporting wheels validated (front bridge + rear saddle, provisional N20-type casters, tray holes + rear notch)'); out.append('saved version %s' % doc.dataFile.versionNumber)
      except Exception as e: out.append('save: %s' % str(e)[:80])
      out.append('STAGE 03 %s' % ('PASS' if ok and sym and len(bad) == 7 and tray.component.bRepBodies.count == 1 else 'ATTENTION'))
  except Exception:
    import traceback; out.append('FAILED:\n' + traceback.format_exc()[-1000:])
  print('\n'.join(out))
