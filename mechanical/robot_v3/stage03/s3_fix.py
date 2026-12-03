import sys, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
def run(context):
    app = adsk.core.Application.get()
    import rc_lib as L
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = []
    try:
        for (nm, holes, bodyname) in (('Front caster bridge', [(44.0, 67.0), (44.0, 79.0)], 'Front caster bridge'), ('Rear caster saddle', [(17.0, -78.5)], 'Rear caster saddle')):
            o = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(nm)); c = o.component
            if c.bRepBodies.count > 1:
                main = max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
                tools = adsk.core.ObjectCollection.create()
                for q in range(c.bRepBodies.count):
                    b = c.bRepBodies.item(q)
                    if b is not main and b.volume > 0.001 and b.name != main.name: tools.add(b)
                ci = c.features.combineFeatures.createInput(main, tools); ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation; ci.isKeepToolBodies = False
                f = c.features.combineFeatures.add(ci); f.name = 'Join right pad/lug'
                main = max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)
                L.cyl_z(c, holes, 4.0, 13.5, 19.5, L.CUT, [main], 'M3 heat-set insert holes R (d4.0 x 5, from below)')
                main = max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume); main.name = bodyname
            out.append('%s: bodies %d, %.3f cm3, faces %d' % (nm, c.bRepBodies.count, c.bRepBodies.item(0).volume, c.bRepBodies.item(0).faces.count))
        out.append('timeline %d' % des.timeline.count)
    except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
    print('\n'.join(out))
