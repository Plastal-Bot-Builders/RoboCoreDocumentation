import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    cro = occ('Battery cradle'); cc = cro.component
    def vol(): return max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume).volume
    mine = []
    for k in range(1881, des.timeline.count):
        try: e = des.timeline.item(k).entity; nm = e.name; typ = e.objectType.split('::')[-1]
        except Exception: continue
        try: pc = e.parentComponent.name
        except Exception: pc = '?'
        if pc.startswith('Battery cradle') or 'cradle' in nm.lower():
            info = ''
            try:
                xs = []
                for q in range(e.faces.count):
                    f = e.faces.item(q).createForAssemblyContext(cro); bb = f.boundingBox; xs.append((bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
                if xs: info = 'world faces x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (min(a[0] for a in xs), max(a[1] for a in xs), min(a[2] for a in xs), max(a[3] for a in xs), min(a[4] for a in xs), max(a[5] for a in xs))
            except Exception: pass
            out.append('   %4d %-16s %-20s %-55s %s' % (k, typ, pc[:20], nm[:55], info))
            if typ == 'ExtrudeFeature' and '+ wire' not in nm: mine.append(e)
    out.append('cradle volume before %.3f; candidate orphan cuts: %d' % (vol(), len(mine)))
    for e in mine:
        sk = None
        try: sk = e.profile.parentSketch
        except Exception:
            try: sk = e.profile.item(0).parentSketch
            except Exception: pass
        nm = e.name; e.deleteMe(); out.append('   deleted %s' % nm[:60])
        if sk:
            try: sk.deleteMe()
            except Exception: pass
    out.append('cradle volume after %.3f (expect 26.612)' % vol())
    cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume).createForAssemblyContext(cro)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('probes: rail (28.5,-46,19) %s, block front corner (27.5,-50.5,25) %s, plug zone (27.5,-57,25) %s, block rear (26,-62,25) %s' % (inside(cb, 28.5, -46, 19), inside(cb, 27.5, -50.5, 25), inside(cb, 27.5, -57, 25), inside(cb, 26, -62, 25)))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b final: cradle plug clearance only; bearings, inserts, screws modelled')
    em = des.exportManager; path = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export/provisional/Battery_cradle.stl'
    opts = em.createSTLExportOptions(cro.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts)
    out.append('saved; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
