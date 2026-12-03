import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    out.append('timeline %d (Stage 09 final v2 was 1784), modified %s' % (des.timeline.count, doc.isModified))
    ops = {0: 'JOIN', 1: 'CUT', 2: 'INTERSECT', 3: 'NEWBODY', 4: 'NEWCOMP'}
    for k in range(1784, des.timeline.count):
        it = des.timeline.item(k)
        try: e = it.entity; typ = e.objectType.split('::')[-1]; nm = e.name
        except Exception: continue
        info = ''
        try:
            comp = e.parentComponent.name[:20]
            if typ in ('ExtrudeFeature', 'MirrorFeature', 'CombineFeature', 'HoleFeature', 'FilletFeature', 'ChamferFeature'):
                occs = root.allOccurrencesByComponent(e.parentComponent); oc = occs.item(0) if occs.count else None
                xs = []
                for q in range(e.faces.count):
                    f = e.faces.item(q); f = f.createForAssemblyContext(oc) if oc else f; bb = f.boundingBox
                    xs.append((bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
                if xs: info = 'bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (min(a[0] for a in xs), max(a[1] for a in xs), min(a[2] for a in xs), max(a[3] for a in xs), min(a[4] for a in xs), max(a[5] for a in xs))
                if typ == 'ExtrudeFeature': info = ops.get(e.operation, '?') + ' ' + info
        except Exception as ex: comp = '?'; info = str(ex)[:40]
        out.append('   %4d %-16s %-20s %-28s %s' % (k, typ, comp, nm[:28], info))
    for i in range(45, root.occurrences.count):
        o = root.occurrences.item(i)
        try: out.append('   occ %s %s' % ('VIS' if o.isLightBulbOn else 'hid', o.name[:44]))
        except Exception: pass
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def box(b):
        bb = b.boundingBox; return tuple(round(v, 2) for v in (bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0002: res.append((path, b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name[:34])
        walk(o, o.name[:12]); return res
    def dist(a, b): return mm.measureMinimumDistance(a, b).value*10
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    for nm in ('Tray', 'Battery cradle', 'Servo bridge', 'Arm', 'Shoulder sleeve R', 'Ultrasonic housing'):
        o = occ(nm); bs = bodies(o) if o else []
        out.append('volume %-20s %s' % (nm, [round(b.volume, 3) for _, b in bs]))
    pcb = occ('RoboCore_V2:1'); cr = [b for _, b in bodies(occ('Battery cradle'))]; cells = [b for _, b in bodies(occ('Battery cells'))]
    pcbb = [(n, b) for n, b in bodies(pcb)]
    board = [b for n, b in pcbb if 'RoboCore_V2_PCB' in n]
    out.append('PCB board box %s; cradle boxes %s; cells z top %.1f' % (box(board[0]) if board else None, [box(b) for b in cr], max(box(b)[5] for b in cells)))
    zb = box(board[0])[4] if board else 52.0
    out.append('--- PCB parts below the board underside and all connectors (dist to cradle / cells):')
    for n, b in pcbb:
        bx = box(b); key = n.split('/')[-1]
        if bx[4] < zb - 0.3 or any(k in n for k in ('JST', 'XT30', 'PinHeader', 'PinSocket', 'USB')):
            out.append('   %-44s box %s  cradle %.2f cells %.2f' % (key[:44], bx, min(dist(b, c) for c in cr), min(dist(b, c) for c in cells)))
    tmp = adsk.fusion.TemporaryBRepManager.get()
    def env_box(x0, x1, y0, y1, z0, z1):
        ob = adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/20, (y0+y1)/20, (z0+z1)/20), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0), (x1-x0)/10, (y1-y0)/10, (z1-z0)/10)
        return tmp.createBox(ob)
    tray = [b for _, b in bodies(occ('Tray'))][0]; brg = [b for _, b in bodies(occ('Servo bridge'))][0]; arm = [b for _, b in bodies(occ('Arm'))][0]
    for n, b in pcbb:
        if 'XT30' in n or 'JST' in n:
            bx = box(b); key = n.split('/')[-1][:30]
            if 'XT30' in n: env = env_box(bx[0]-1, bx[1]+1, bx[2]-1, bx[3]+1, bx[5], bx[5]+16)
            else: env = env_box(bx[0]-0.5, bx[1]+0.5, bx[2]-0.5, bx[3]+0.5, bx[5], bx[5]+6)
            out.append('   plug envelope on %-30s: cradle %.2f, cells %.2f, tray %.2f, servo bridge %.2f, arm (0 deg) %.2f' % (key, min(dist(env, c) for c in cr), min(dist(env, c) for c in cells), dist(env, tray), dist(env, brg), dist(env, arm)))
    out.append('cradle top z %.1f vs board underside z %.1f' % (max(box(b)[5] for b in cr), zb))
    def cyls(b, axis, lo, hi):
        res = []
        for f in b.faces:
            g = f.geometry
            if isinstance(g, adsk.core.Cylinder) and abs(getattr(g.axis, axis)) > 0.99 and lo <= g.radius*10 <= hi:
                o = (g.origin.x*10, g.origin.y*10, g.origin.z*10); bb = f.boundingBox
                res.append((round(g.radius*10, 2), tuple(round(v, 2) for v in o), round(getattr(bb.minPoint, axis)*10, 2), round(getattr(bb.maxPoint, axis)*10, 2)))
        return sorted(set(res))
    out.append('bridge pad insert pockets (x cyl r 1.5..2.5): %s' % cyls(brg, 'x', 1.5, 2.5))
    out.append('bridge tab pilots (x cyl r 0.7..1.0): %s' % cyls(brg, 'x', 0.7, 1.0))
    out.append('tray rail holes (x cyl r 1.6..1.8, y 45..53): %s' % [c for c in cyls(tray, 'x', 1.6, 1.8) if 45 < c[1][1] < 53])
    out.append('tray pivot bores: %s' % [c for c in cyls(tray, 'x', 2.3, 2.8) if abs(c[1][1]-64) < 1])
    out.append('tray housing pilots (y cyl r 0.8..0.9 near z 49): %s' % [c for c in cyls(tray, 'y', 0.8, 0.9) if abs(c[1][2]-49) < 1])
    out.append('arm left cheek bore + boss: %s' % [c for c in cyls(arm, 'x', 2.5, 7.5) if abs(c[1][1]-64) < 1 and c[1][2] > 70])
    for xx in (25.5, -25.5):
        rs = []
        for ang in range(0, 360, 15):
            r = [k*0.1 for k in range(0, 160) if inside(tray, xx, 64 + k*0.1*math.cos(math.radians(ang)), 77 + k*0.1*math.sin(math.radians(ang)))]
            rs.append(round(max(r), 1) if r else 0)
        out.append('upright at x %.1f: solid radius about the pivot per 15 deg: %s' % (xx, rs))
    ys = [60 + k*0.05 for k in range(0, 200) if inside(tray, 25.5, 60 + k*0.05, 49.0)]
    out.append('right front post at z 49 (x 25.5): y %.2f..%.2f' % (min(ys), max(ys)))
    xs = [22 + k*0.05 for k in range(0, 120) if inside(tray, 22 + k*0.05, 66.0, 49.0)]
    out.append('right front post thickness at (y 66, z 49): x %.2f..%.2f' % (min(xs), max(xs)))
    for y in (44.51, 72.51):
        xs = [0 + k*0.05 for k in range(0, 160) if inside(brg, 0 + k*0.05, y, 79.5)]
        out.append('bridge plate at (y %.2f, z 79.5): x %.2f..%.2f' % (y, min(xs), max(xs)))
    out.append('V2 tab screw refs: %s' % [box(b) for _, b in bodies(occ('Screws M2x8 (shoulder servo tabs)'))])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
