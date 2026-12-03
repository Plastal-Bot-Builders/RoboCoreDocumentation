import adsk.core, adsk.fusion, traceback, math, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occs(p): return [root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)]
    tray = occs('Tray')[0]; tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    masks = {}
    for xx in (25.5, -25.5):
        m = [[1 if inside(tb, xx, y, z) else 0 for y in range(20, 93)] for z in range(10, 93)]   # rows z 10..92, cols y 20..92
        masks['R' if xx > 0 else 'L'] = m
        out.append('upright %s area %d mm2 -> %.2f cm3 at 3 mm' % ('R' if xx > 0 else 'L', sum(map(sum, m)), sum(map(sum, m)) * 3 / 1000))
    json.dump({'y0': 20, 'z0': 10, 'R': masks['R'], 'L': masks['L']}, open(SP + '/s4_masks.json', 'w'))
    # hole centres/diameters: scan 0.25 mm around seeds
    def hole(cy, cz, r=4.0):
        pts = [(cy + a*0.25, cz + b*0.25) for a in range(-int(r*4), int(r*4)+1) for b in range(-int(r*4), int(r*4)+1) if not inside(tb, 25.5, cy + a*0.25, cz + b*0.25)]
        if not pts: return None
        ys = [p[0] for p in pts]; zs = [p[1] for p in pts]
        return (round((min(ys)+max(ys))/2, 2), round((min(zs)+max(zs))/2, 2), round(max(ys)-min(ys)+0.25, 2), round(max(zs)-min(zs)+0.25, 2), len(pts))
    for s in ((49, 56), (52, 62), (56, 67), (64, 77), (57, 55)):
        out.append('hole near %s: centre/size (y, z, dy, dz, n) = %s' % (s, hole(*s)))
    # left side mirror check of holes
    for (cy, cz) in ((49, 56), (52, 62), (56, 67), (64, 77)):
        out.append('   L mirror at (%d,%d): %s' % (cy, cz, 'empty' if not inside(tb, -25.5, cy, cz) else 'SOLID'))
    # tie block extent: x 27..35, y 36..46, z 14..30 (1 mm)
    out.append('--- tie block R: for z 15..29, cols y 36..46, rows x 27..34')
    for z in range(15, 30, 2):
        out.append('z %d: ' % z + ' | '.join(''.join('#' if inside(tb, x, y, z) else '.' for y in range(36, 47)) for x in range(27, 35)))
    # plate x faces at the apex and foot
    out.append('x-scan apex (64,82): %s' % ''.join('#' if inside(tb, 22 + k*0.25, 64, 82) else '.' for k in range(0, 25)))
    out.append('x-scan foot (50,16): %s' % ''.join('#' if inside(tb, 22 + k*0.25, 50, 16) else '.' for k in range(0, 25)))
    # servo flange/tab: base001 along x at (y 42.5, z 77) and (y 73.2, z 77) step 0.25
    sv = occs('MG90S:1')[0]
    base = next(sv.childOccurrences.item(q) for q in range(sv.childOccurrences.count) if sv.childOccurrences.item(q).name.startswith('base001'))
    bb = base.component.bRepBodies.item(0).createForAssemblyContext(base)
    for (y, z) in ((42.5, 77.0), (73.2, 77.0), (45.5, 77.0), (57.0, 77.0), (57.0, 72.0)):
        out.append('servo body x-scan at (y %.1f, z %.1f), x -20..12 step 0.5: %s' % (y, z, ''.join('#' if inside(bb, -20 + k*0.5, y, z) else '.' for k in range(0, 65))))
    out.append('servo body yz at x -10 (lower housing): y 40..76 step 1 at z 77: %s' % ''.join('#' if inside(bb, -10, y, 77) else '.' for y in range(40, 77)))
    out.append('servo body yz at x 5 (gear case): y 40..76 step 1 at z 77: %s' % ''.join('#' if inside(bb, 5, y, 77) else '.' for y in range(40, 77)))
    out.append('servo body z at x -10, y 57: z 68..86 step 0.5: %s' % ''.join('#' if inside(bb, -10, 57, 68 + k*0.5) else '.' for k in range(0, 37)))
    # arm stored pose check: Arm body at x 0, y 70..150, z 60..110 step 2 (is it horizontal?)
    arm = occs('Arm')[0]; ab = arm.component.bRepBodies.item(0).createForAssemblyContext(arm)
    out.append('--- hidden Arm body section at x 0: rows z 108..60 step 4, cols y 50..154 step 2')
    for z in range(108, 59, -4):
        out.append('z %3d |%s|' % (z, ''.join('#' if inside(ab, 0, y, z) else '.' for y in range(50, 155, 2))))
    out.append('--- hidden Arm body section at y 64 (pivot): rows z 108..60 step 2, cols x -28..28 step 1')
    for z in range(108, 59, -2):
        out.append('z %3d |%s|' % (z, ''.join('#' if inside(ab, x, 64, z) else '.' for x in range(-28, 29))))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
