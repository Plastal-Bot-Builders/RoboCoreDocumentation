import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    brd = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('RoboCore_V2'))
    pcb = next(brd.childOccurrences.item(q) for q in range(brd.childOccurrences.count) if brd.childOccurrences.item(q).name.startswith('RoboCore_V2_PCB'))
    pb = pcb.component.bRepBodies.item(0).createForAssemblyContext(pcb)
    def inside(x, y, z): return pb.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('PCB plan at z 52.75, 1 mm: rows y 30..-30, cols x -34..34')
    for yy in range(60, -61, -2):
        y = yy / 2
        out.append('y %5.1f |%s|' % (y, ''.join('#' if inside(x, y, 52.75) else '.' for x in range(-34, 35))))
    out.append('PCB right edge detail 0.5 mm: rows y 30..-30 step 1, cols x 26..34.5 step 0.5')
    for y in range(30, -31, -1):
        out.append('y %4d |%s|' % (y, ''.join('#' if inside(26 + k*0.5, y, 52.75) else '.' for k in range(0, 18))))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-400:])
  print('\n'.join(out))
