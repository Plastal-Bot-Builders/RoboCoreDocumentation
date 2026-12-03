import sys, importlib, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/sensor_housing'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    import rc_lib as L, checks; importlib.reload(checks)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    hs = L.find_occurrence('Ultrasonic housing'); c = hs.component
    L.box(c, -5.5, 73.0, 40.2, 5.5, 75.5, 41.3, L.CUT, [c.bRepBodies.item(0)], 'Header solder-tail relief, lower extension')
    b = c.bRepBodies.item(0); out.append('housing %.3f cm3, bodies %d' % (b.volume, c.bRepBodies.count))
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    out.append('interference (%d pairs): ' % len(lines) + ' | '.join(lines)[:600])
    em = des.exportManager; opts = em.createSTLExportOptions(c, OUT + '/RoboCore_Ultrasonic_Housing_v2_stage06.stl'); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; em.execute(opts); out.append('STL re-exported')
    try: doc.save('Stage 06 final: ultrasonic housing validated (ears screwed to the upright front faces, 2x M2; sensor at y 74 / z 23.5; STL exported)'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('timeline %d' % des.timeline.count)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
