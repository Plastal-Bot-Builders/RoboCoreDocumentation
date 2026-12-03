import sys, math
import adsk.core, adsk.fusion
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['doc %s version %s timeline %d' % (doc.name, doc.dataFile.versionNumber, des.timeline.count)]
    X = adsk.core.Vector3D.create(1, 0, 0); Y = adsk.core.Vector3D.create(0, 1, 0)
    def tight(b):
        ob = mm.getOrientedBoundingBox(b, X, Y); c = ob.centerPoint
        return (c.x*10 - ob.length*5, c.y*10 - ob.width*5, c.z*10 - ob.height*5, c.x*10 + ob.length*5, c.y*10 + ob.width*5, c.z*10 + ob.height*5)
    def loose(b):
        bb = b.boundingBox; return (bb.minPoint.x*10, bb.minPoint.y*10, bb.minPoint.z*10, bb.maxPoint.x*10, bb.maxPoint.y*10, bb.maxPoint.z*10)
    def walk(occ, depth, path):
        if occ.name.startswith('RoboCore_V2'):
            out.append('  %s%-40s (board subtree skipped, %s)' % ('  '*depth, path[:40], 'VIS' if occ.isLightBulbOn else 'hid')); return
        comp = occ.component
        for q in range(comp.bRepBodies.count):
            b = comp.bRepBodies.item(q)
            try: bp = b.createForAssemblyContext(occ)
            except Exception: bp = b
            vis = occ.isLightBulbOn and b.isLightBulbOn
            try: vol = bp.volume
            except Exception: vol = float('nan')
            try: t = tight(bp)
            except Exception: t = loose(bp)
            out.append('  %s%-40s %-18s %s vol %7.2f  x %6.1f..%6.1f y %6.1f..%6.1f z %6.1f..%6.1f' % ('  '*depth, path[-40:], b.name[:18], 'VIS' if vis else 'hid', vol, *t))
        for q in range(occ.childOccurrences.count):
            ch = occ.childOccurrences.item(q); walk(ch, depth+1, path + '/' + ch.name)
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        out.append('%s %s' % ('VIS' if o.isLightBulbOn else 'hid', o.name)); walk(o, 1, o.name)
    for q in range(root.bRepBodies.count):
        b = root.bRepBodies.item(q); out.append('root body %s %s box %s' % (b.name, 'VIS' if b.isLightBulbOn else 'hid', loose(b)))
    out.append('--- root sketches: %d' % root.sketches.count)
    for i in range(root.sketches.count):
        s = root.sketches.item(i); out.append('   %s %s' % ('VIS' if s.isVisible else 'hid', s.name[:70]))
    out.append('--- user parameters: %d' % des.userParameters.count)
    for i in range(min(des.userParameters.count, 40)):
        p = des.userParameters.item(i); out.append('   %s = %s' % (p.name, p.expression))
    print('\n'.join(out))
