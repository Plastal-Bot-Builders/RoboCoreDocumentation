import adsk.core, adsk.fusion, traceback, os
STEP = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
def run(context):
  out = []
  app = adsk.core.Application.get(); doc = app.activeDocument; des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent; imp = app.importManager
  path = os.path.join(STEP, 'Dowel_ISO2338_5m6x10.step')
  try:
    out.append('pending snapshot %s' % des.snapshots.hasPendingSnapshot)
    if des.snapshots.hasPendingSnapshot: des.snapshots.add(); out.append('snapshot captured')
    out.append('design type %s, active component %s, marker at end %s' % (des.designType, des.activeComponent.name, des.timeline.markerPosition == des.timeline.count))
    n0 = root.occurrences.count
    # A: importToTarget2
    try:
        opts = imp.createSTEPImportOptions(path); opts.isViewFit = False
        res = imp.importToTarget2(opts, root); out.append('A importToTarget2 ok: %s' % ([res.item(i).name for i in range(res.count)] if res else res))
    except Exception as e: out.append('A importToTarget2: %s' % str(e)[:120])
    if root.occurrences.count == n0:
        # B: into a fresh empty component
        try:
            no = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()); no.component.name = 'STEP import test'
            opts = imp.createSTEPImportOptions(path); opts.isViewFit = False
            ok = imp.importToTarget(opts, no.component); out.append('B importToTarget(new comp) ok %s, bodies %d, children %d' % (ok, no.component.bRepBodies.count, no.childOccurrences.count))
            if no.component.bRepBodies.count == 0 and no.childOccurrences.count == 0: no.deleteMe()
        except Exception as e: out.append('B importToTarget(new comp): %s' % str(e)[:120])
    if root.occurrences.count == n0:
        # C: new document (validates the file), then close it
        try:
            opts = imp.createSTEPImportOptions(path)
            nd = imp.importToNewDocument(opts)
            if nd:
                d2 = adsk.fusion.Design.cast(nd.products.itemByProductType('DesignProductType')); out.append('C importToNewDocument ok: root bodies %d, occurrences %d' % (d2.rootComponent.bRepBodies.count, d2.rootComponent.occurrences.count))
                nd.close(False)
            else: out.append('C importToNewDocument returned None')
        except Exception as e: out.append('C importToNewDocument: %s' % str(e)[:120])
    out.append('root occurrences %d -> %d; modified %s' % (n0, root.occurrences.count, doc.isModified))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
