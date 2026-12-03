import adsk.core, adsk.fusion, traceback, math, json
SP = '/private/tmp/claude-501/-Users-fred-RoboCoreProjects/d74760b1-d1b8-4bd6-a0d9-2e0436da6afd/scratchpad'
PARTS = [  # (occurrence prefix, print 'up' vector in robot frame, note)
    ('Tray', (0, 0, 1), 'floor down'), ('Battery cradle', (0, 0, 1), 'base plate down'), ('Upper bridge', (0, 0, 1), 'bar bottom down'),
    ('Front caster bridge', (0, 0, -1), 'flat top down'), ('Rear caster saddle', (0, 0, -1), 'flat top down'), ('Servo bridge', (0, 0, 1), 'flat bottom down'),
    ('Ultrasonic housing', (0, -1, 0), 'front face down'), ('Arm', (1, 0, 0), 'on its side (V2 orientation to confirm)'), ('Jaw L', (0, 0, 1), 'flat'), ('Jaw R', (0, 0, 1), 'flat')]
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    out.append('timeline %d' % des.timeline.count)
    try: doc.save('Stage 07 DFMA checkpoint: before the manufacturing and assembly review'); out.append('checkpoint saved')
    except Exception as e: out.append('checkpoint: %s' % str(e)[:60])
    # ---- printed parts inventory with overhang analysis
    out.append('--- printed parts (volume cm3, box mm, faces; overhang = downward-facing area beyond 45 deg in the print orientation, bridges = near-horizontal downward area, excluding the bed face)')
    inv = {}
    for (nm, up, note) in PARTS:
        o = occ(nm)
        if o is None: out.append('   %s: not found' % nm); continue
        b = o.component.bRepBodies.item(0).createForAssemblyContext(o); bb = b.boundingBox
        u = adsk.core.Vector3D.create(*up)
        lo = min(bb.minPoint.x*up[0] + bb.minPoint.y*up[1] + bb.minPoint.z*up[2], bb.maxPoint.x*up[0] + bb.maxPoint.y*up[1] + bb.maxPoint.z*up[2])  # bed level along u (cm)
        over = 0.0; bridge = 0.0; bed = 0.0; nf = 0
        for f in b.faces:
            nf += 1
            try:
                pt = f.pointOnFace; ok_, n = f.evaluator.getNormalAtPoint(pt)
                if not ok_: continue
                d = n.x*up[0] + n.y*up[1] + n.z*up[2]
                h = pt.x*up[0] + pt.y*up[1] + pt.z*up[2]
                if d < -0.999 and abs(h - lo) < 0.02: bed += f.area; continue
                if d < -0.95: bridge += f.area
                elif d < -0.707: over += f.area
            except Exception: pass
        dims = (bb.maxPoint.x - bb.minPoint.x, bb.maxPoint.y - bb.minPoint.y, bb.maxPoint.z - bb.minPoint.z)
        inv[nm] = dict(volume=b.volume, box=[round(v*10, 1) for v in dims], faces=nf, bed_area=bed*100, overhang_area=over*100, bridge_area=bridge*100, orientation=note)
        out.append('   %-20s %7.2f cm3 (%5.1f g solid) box %5.1f x %5.1f x %5.1f  faces %4d | bed face %6.0f mm2, bridging %6.0f mm2, overhang>45 %6.0f mm2 | %s' % (nm, b.volume, b.volume*1.27, dims[0]*10, dims[1]*10, dims[2]*10, nf, bed*100, bridge*100, over*100, note))
    json.dump(inv, open(SP + '/s8_inventory.json', 'w'), indent=1)
    # ---- fastener edge-distance / wall probes
    tray = occ('Tray'); tb = tray.component.bRepBodies.item(0).createForAssemblyContext(tray)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    def extent(b, x0, y0, z0, axis, lo_, hi_, step=0.1):
        pts = []
        for k in range(int((hi_ - lo_) / step) + 1):
            v = lo_ + k*step; p = [x0, y0, z0]; p[axis] = v
            if inside(b, *p): pts.append(v)
        return (min(pts), max(pts)) if pts else (None, None)
    out.append('--- edge distances at screwed joints (mm)')
    for (hy, hz) in ((47.5, 56.0), (51.0, 62.0)):
        e = extent(tb, 25.5, hy, hz, 1, hy - 10, hy + 10); out.append('   upright rail M3 hole at (%.1f,%.1f): rail y %s..%s -> walls %.1f rear / %.1f front (hole d3.4)' % (hy, hz, e[0], e[1], hy - 1.7 - e[0], e[1] - hy - 1.7))
    e = extent(tb, 25.5, 66.0, 49.0, 0, 22.0, 29.0, 0.05); out.append('   upright M2 pilot (25.5, 49) d1.7: plate x %s..%s -> walls %.2f / %.2f' % (e[0], e[1], 25.5 - 0.85 - e[0], e[1] - 25.5 - 0.85))
    hs = occ('Ultrasonic housing'); hb = hs.component.bRepBodies.item(0).createForAssemblyContext(hs)
    e = extent(hb, 0, 72.0, 49.0, 0, 20.0, 30.0, 0.05); out.append('   housing ear: x extent at (y 72, z 49) %s..%s; screw hole d2.4 at 25.5 -> outer wall %.2f; counterbore d4.2 -> outer wall %.2f (negative = breakout)' % (e[0], e[1], e[1] - 25.5 - 1.2, e[1] - 25.5 - 2.1))
    out.append('   housing counterbore breakout probe: housing solid at (27.45, 75.5, 49)? %s ; at (27.45, 75.5, 46.5)? %s' % (inside(hb, 27.45, 75.5, 49), inside(hb, 27.45, 75.5, 46.5)))
    e = extent(hb, 21.0, 71.0, 24.0, 0, 15.0, 25.0, 0.05); out.append('   housing keeper lug at (21, 71): x %s..%s -> walls round the d1.7 pilot %.2f / %.2f' % (e[0], e[1], 21 - 0.85 - e[0], e[1] - 21 - 0.85))
    sd = occ('Rear caster saddle'); sb = sd.component.bRepBodies.item(0).createForAssemblyContext(sd)
    e = extent(sb, 17.0, -78.5, 16.0, 1, -85.0, -72.0, 0.05); out.append('   rear saddle lug insert (17,-78.5) d4: lug y %s..%s -> walls %.2f rear / %.2f front' % (e[0], e[1], -78.5 - 2 - e[0], e[1] + 78.5 - 2))
    cb = occ('Front caster bridge'); cbb = cb.component.bRepBodies.item(0).createForAssemblyContext(cb)
    e = extent(cbb, 44.0, 67.0, 16.0, 0, 36.0, 52.0, 0.05); out.append('   caster bridge pad insert (44,67) d4: pad x %s..%s -> walls %.2f / %.2f' % (e[0], e[1], 44 - 2 - e[0], e[1] - 44 - 2))
    e = extent(cbb, 44.0, 67.0, 16.0, 1, 60.0, 72.0, 0.05); out.append('      pad y %s..%s -> walls %.2f / %.2f' % (e[0], e[1], 67 - 2 - e[0], e[1] - 67 - 2))
    for (hx, hy, z0) in ((-30.5, 26.65, 47.0), (-30.95, -26.8, 49.5)):
        e = extent(tb, hx, hy, z0, 0, -36.0, -26.0, 0.05); out.append('   board tab pilot (%.2f,%.2f) d1.7: tab x %s..%s -> walls %.2f inner / %.2f outer(wall)' % (hx, hy, e[0], e[1], e[1] - hx - 0.85, hx - 0.85 - e[0]))
    cr = occ('Battery cradle'); crb = cr.component.bRepBodies.item(0).createForAssemblyContext(cr)
    e = extent(crb, 10.0, -67.5, 18.0, 0, 4.0, 16.0, 0.05); out.append('   cradle boss (10,-67.5) d7 with d2.5 pilot: boss x %s..%s' % (e[0], e[1]))
    svb = occ('Servo bridge').component.bRepBodies.item(0).createForAssemblyContext(occ('Servo bridge'))
    e = extent(svb, 4.75, 44.51, 77.0, 1, 39.0, 48.0, 0.05); out.append('   servo bridge tab pilot (y 44.51) d1.7: post y %s..%s -> walls %.2f / %.2f' % (e[0], e[1], 44.51 - 0.85 - e[0], e[1] - 44.51 - 0.85))
    # upper bridge pad vs board tabs gap, bridge screw heads vs motor
    ub = occ('Upper bridge').component.bRepBodies.item(0).createForAssemblyContext(occ('Upper bridge'))
    out.append('   upper bridge <-> tray (rear board tabs above the pads): %.2f mm' % mm.measureMinimumDistance(ub, tb).value * 10)
    # ---- thin members in the tray: scan a few known members for thickness
    out.append('--- tray member thicknesses (mm, probed)')
    for (lab, x, y, z, axis, lo_, hi_) in (('side frame top chord (z)', 36.2, -5.0, 49.0, 2, 44.0, 54.0), ('side frame bottom chord (z)', 36.2, -5.0, 17.5, 2, 13.0, 23.0), ('wall plate (x)', 36.2, -5.0, 49.0, 0, 32.0, 40.0),
                                           ('upright plate (x)', 25.5, 63.5, 30.0, 0, 21.0, 30.0), ('upright front column (y)', 25.5, 63.5, 30.0, 1, 55.0, 72.0), ('upright mid tie (z)', 25.5, 52.0, 42.0, 2, 38.0, 46.0), ('upright rear post (y)', 25.5, 40.5, 33.0, 1, 36.0, 46.0),
                                           ('floor plate (z)', 0.0, -75.0, 12.5, 2, 9.0, 16.0), ('floor spine beside the bay (x)', 35.0, -20.0, 12.5, 0, 28.0, 42.0), ('nose prong (x)', 44.0, 72.0, 12.5, 0, 35.0, 53.0), ('rear bumper lip (y)', 30.0, -82.5, 20.0, 1, -85.0, -80.0), ('board tab FL (z)', -31.0, 22.0, 49.0, 2, 44.0, 53.0), ('board tab RL (z)', -31.0, -24.0, 50.0, 2, 46.0, 53.0)):
        e = extent(tb, x, y, z, axis, lo_, hi_, 0.05); out.append('   %-34s %s..%s = %s' % (lab, e[0], e[1], None if e[0] is None else round(e[1] - e[0] + 0.05, 2)))
    # ---- voxel mask of the tray (4 mm, 3 sub-samples) for the relative FE
    xs = list(range(-72, 73, 4)); ys = list(range(-84, 87, 4)); zs = list(range(11, 87, 4))
    mask = []
    for z in zs:
        for y in ys:
            for x in xs:
                s = inside(tb, x, y, z) or inside(tb, x + 1.5, y + 1.5, z + 1.5) or inside(tb, x - 1.5, y - 1.5, z - 1.5)
                mask.append(1 if s else 0)
    json.dump({'xs': xs, 'ys': ys, 'zs': zs, 'mask': mask}, open(SP + '/s8_tray_voxels.json', 'w'))
    out.append('voxel mask: %d of %d cells solid (4 mm grid)' % (sum(mask), len(mask)))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-900:])
  print('\n'.join(out))
