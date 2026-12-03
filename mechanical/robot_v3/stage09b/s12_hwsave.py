import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument; des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    js = next(root.asBuiltJoints.item(i) for i in range(root.asBuiltJoints.count) if root.asBuiltJoints.item(i).name.startswith('Shoulder')); adsk.fusion.RevoluteJointMotion.cast(js.jointMotion).rotationValue = 0.0; adsk.doEvents()
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    doc.save('Stage 09b final v2: STEP hardware library in place (bearings, dowel, screws, inserts as components)')
    hw = [root.occurrences.item(i).name for i in range(root.occurrences.count) if 'STEP' in root.occurrences.item(i).name]
    out.append('saved; timeline %d; modified %s; STEP hardware occurrences %d' % (des.timeline.count, doc.isModified, len(hw)))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
