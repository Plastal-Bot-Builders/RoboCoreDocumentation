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
    hits = []
    for k in range(1881, des.timeline.count):
        try: e = des.timeline.item(k).entity; nm = e.name; typ = e.objectType.split('::')[-1]
        except Exception as ex: out.append('   %d unreadable: %s' % (k, str(ex)[:40])); continue
        if 'JST' in nm or 'plug' in nm.lower(): hits.append((k, typ, nm)); out.append('   %4d %-16s %s' % (k, typ, nm[:70]))
    out.append('cradle volume before %.3f' % vol())
    # delete the first-pass notches: ExtrudeFeatures whose name ends with 'JST plug clearance'
    victims = [e for (k, typ, nm) in hits for e in [des.timeline.item(k).entity] if typ == 'ExtrudeFeature' and nm.endswith('JST plug clearance')]
    for e in victims:
        sk = None
        try: sk = e.profile.parentSketch
        except Exception:
            try: sk = e.profile.item(0).parentSketch
            except Exception: pass
        nm = e.name; e.deleteMe(); out.append('   deleted %s' % nm[:60])
        if sk:
            try: sk.deleteMe()
            except Exception: pass
    out.append('cradle volume after %.3f (expect 27.422 - plug zones = %.3f)' % (vol(), 27.422 - (27.300 - 26.490)))
    cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume).createForAssemblyContext(cro)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('probes: rail (28.5,-46,19) %s, block front corner (27.5,-50.5,25) %s, plug zone (27.5,-57,25) %s, block rear (26,-62,25) %s' % (inside(cb, 28.5, -46, 19), inside(cb, 27.5, -50.5, 25), inside(cb, 27.5, -57, 25), inside(cb, 26, -62, 25)))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b final: cradle plug clearance only (misplaced notches removed); bearings, inserts, screws modelled')
    em = des.exportManager; path = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export/provisional/Battery_cradle.stl'
    opts = em.createSTLExportOptions(cro.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts)
    out.append('saved; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
