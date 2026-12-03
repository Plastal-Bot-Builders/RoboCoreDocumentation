import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    cro = occ('Battery cradle'); cc = cro.component
    def vol(): return max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume).volume
    out.append('cradle before %.3f' % vol())
    # the two first-pass notches (built with the 10 mm offset) are named '... JST plug clearance' without '+ wire'
    for k in range(des.timeline.count - 1, 1880, -1):
        try: e = des.timeline.item(k).entity; nm = e.name
        except Exception: continue
        if e.objectType.endswith('ExtrudeFeature') and nm.startswith('Stage 09b cut') and 'JST plug clearance' in nm and '+ wire' not in nm:
            xs = []
            for q in range(e.faces.count):
                f = e.faces.item(q).createForAssemblyContext(cro); bb = f.boundingBox; xs.append((bb.minPoint.x*10, bb.maxPoint.x*10, bb.minPoint.y*10, bb.maxPoint.y*10, bb.minPoint.z*10, bb.maxPoint.z*10))
            out.append('   removing %d %s world faces %s' % (k, nm[:46], None if not xs else tuple(round(v, 1) for v in (min(a[0] for a in xs), max(a[1] for a in xs), min(a[2] for a in xs), max(a[3] for a in xs), min(a[4] for a in xs), max(a[5] for a in xs)))))
            sk = None
            try: sk = e.profile.parentSketch
            except Exception:
                try: sk = e.profile.item(0).parentSketch
                except Exception: pass
            e.deleteMe()
            if sk:
                try: sk.deleteMe()
                except Exception: pass
    out.append('cradle after %.3f (Fred 27.422 minus the two plug zones)' % vol())
    cb = max((cc.bRepBodies.item(k) for k in range(cc.bRepBodies.count)), key=lambda b: b.volume).createForAssemblyContext(cro)
    def inside(b, x, y, z): return b.pointContainment(P(x/10, y/10, z/10)) == adsk.fusion.PointContainment.PointInsidePointContainment
    out.append('side rail check (world): (28.5,-46,19) %s (28.5,-30,15) %s; plug zone (27.5,-57,25) %s' % (inside(cb, 28.5, -46, 19), inside(cb, 28.5, -30, 15), inside(cb, 27.5, -57, 25)))
    out.append('cradle feature names at the end: %s' % [des.timeline.item(k).entity.name[:40] for k in range(des.timeline.count - 4, des.timeline.count)])
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b final: misplaced first-pass cradle notches removed; plug clearance cuts in place')
    em = des.exportManager; path = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export/provisional/Battery_cradle.stl'
    opts = em.createSTLExportOptions(cro.component, path); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; opts.sendToPrintUtility = False; em.execute(opts)
    out.append('saved; timeline %d; modified %s' % (des.timeline.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1200:])
  print('\n'.join(out))
