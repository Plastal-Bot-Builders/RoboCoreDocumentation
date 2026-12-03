import adsk.core, adsk.fusion, traceback, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def abody(o):
        c = o.component; return max((c.bRepBodies.item(q).createForAssemblyContext(o) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
    tb = abody(occ('Tray')); bb = abody(occ('Servo bridge'))
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    h = 2.0; xs = [-40 + h*i + h/2 for i in range(40)]; ys = [20 + h*j + h/2 for j in range(35)]; zs = [10 + h*k + h/2 for k in range(38)]
    tray, bridge = [], []
    for z in zs:
        for y in ys:
            for x in xs:
                tray.append(1 if (inside(tb, x, y, z) or inside(tb, x + 0.7, y + 0.7, z + 0.7) or inside(tb, x - 0.7, y - 0.7, z - 0.7)) else 0)
                bridge.append(1 if (abs(x) < 25 and 39 < y < 77 and 53 < z < 82 and (inside(bb, x, y, z) or inside(bb, x + 0.7, y + 0.7, z + 0.7) or inside(bb, x - 0.7, y - 0.7, z - 0.7))) else 0)
    json.dump({'h': h, 'xs': xs, 'ys': ys, 'zs': zs, 'tray': tray, 'bridge': bridge}, open(SP + '/s11_voxels.json', 'w'))
    out.append('voxels: tray %d, bridge %d of %d (2 mm, region x -40..40 y 20..90 z 10..86)' % (sum(tray), sum(bridge), len(tray)))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
