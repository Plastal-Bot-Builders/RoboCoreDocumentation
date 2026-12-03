import sys, importlib, math, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
EXP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/export'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; mm = app.measureManager
    import rc_lib as L, checks; importlib.reload(checks)
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    P = adsk.core.Point3D.create
    def occ(p): return next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(p)), None)
    def bodies(o):
        res = []
        def walk(oc):
            for q in range(oc.component.bRepBodies.count):
                b = oc.component.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.005: res.append(b)
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
        walk(o); return res
    def dist(a, b):
        try: return mm.measureMinimumDistance(a, b).value * 10
        except Exception: return float('nan')
    tmp = adsk.fusion.TemporaryBRepManager.get()
    jo = occ('Jaw R'); jc = jo.component; arm = bodies(occ('Arm'))[0]
    v0 = jc.bRepBodies.item(0).volume
    L.box(jc, 11.5, 144.5, 87.9, 19.5, 153.5, 89.3, L.CUT, [jc.bRepBodies.item(0)], 'Stage 08 cut: 0.7 mm skim of the jaw top over the region that passes under the boom bar (x 11.5..19.5, y 144.5..153.5)')
    jr = jc.bRepBodies.item(0).createForAssemblyContext(jo); out.append('jaw R skim: %.3f -> %.3f cm3, bodies %d' % (v0, jc.bRepBodies.item(0).volume, jc.bRepBodies.count))
    scr = bodies(occ('Screw M3x8'))[0]; bbs = scr.boundingBox; idle = ((bbs.minPoint.x + bbs.maxPoint.x)/2, (bbs.minPoint.y + bbs.maxPoint.y)/2)
    for ang in (0.0, 10.0, 15.0, 20.0, 25.0, 30.0):
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(-ang), adsk.core.Vector3D.create(0, 0, 1), P(idle[0], idle[1], 8.6)); c_ = tmp.copy(jr); tmp.transform(c_, m)
        r = mm.measureMinimumDistance(c_, arm); out.append('   right jaw opened %4.0f deg: to boom %.2f at jaw (%.1f,%.1f,%.1f)' % (ang, r.value*10, r.positionOne.x*10, r.positionOne.y*10, r.positionOne.z*10))
    jl = bodies(occ('Jaw L'))[0]; out.append('   jaws rest gap %.2f; jaw R to wrist servo %.2f' % (dist(jl, jr), min(dist(jr, b) for b in bodies(occ('MG90S:2')))))
    bad = sum(1 for k in range(des.timeline.count) if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState)
    res = checks.interference(); lines = [ln for ln in res.split('\n')[1:] if ln.strip()]
    real = [ln for ln in lines if not any(k in ln for k in ('Screw', 'horn', 'pivot pin', 'DG01D-E motor with encoder:1/Body2  X  Wheel'))]
    out.append('timeline non-healthy %d (baseline 7); interference %d pairs, unexplained %d' % (bad, len(lines), len(real)))
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    em = des.exportManager
    for (nm, fn, folder) in (('Jaw R', 'RoboCore_V2_Jaw_R_V3copy_tailtrim', 'ready'), ('Upper bridge', 'RoboCore_V2_Upper_bridge', 'ready')):
        try:
            opts = em.createSTLExportOptions(occ(nm).component, '%s/%s/%s.stl' % (EXP, folder, fn)); opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh; ok_ = em.execute(opts); out.append('export %s: %s' % (nm, ok_))
        except Exception as e: out.append('export %s failed: %s' % (nm, str(e)[:80]))
    try: doc.save('Stage 08 final v4: jaw top skim at the boom-bar crossing; exports complete'); out.append('saved, modified %s; timeline %d' % (doc.isModified, des.timeline.count))
    except Exception as e: out.append('save: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-700:])
  print('\n'.join(out))
