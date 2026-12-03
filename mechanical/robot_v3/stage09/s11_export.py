import adsk.core, adsk.fusion, traceback, os
R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; em = des.exportManager
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    for name, sub, fn in (('Tray', 'ready', 'RoboCore_V2_Tray.stl'), ('Servo bridge', 'ready', 'Servo_bridge.stl'), ('Shoulder sleeve R', 'ready', 'Shoulder_sleeve_R_printed.stl')):
        o = occ(name); path = os.path.join(R, sub, fn)
        opts = em.createSTLExportOptions(o.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False
        em.execute(opts); out.append('exported %s -> %s (%.0f kB)' % (name, path, os.path.getsize(path)/1024))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
