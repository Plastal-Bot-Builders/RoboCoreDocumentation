import adsk.core, adsk.fusion
def run(context):
    app = adsk.core.Application.get()
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray'))
    tc = tray.component
    has = any(tc.features.extrudeFeatures.item(i).name.startswith('Stage 03') for i in range(tc.features.extrudeFeatures.count))
    out = ['before: version %s timeline %d tray %.3f cm3 bodies %d, Stage 03 features present: %s' % (doc.dataFile.versionNumber, des.timeline.count, tc.bRepBodies.item(0).volume, tc.bRepBodies.count, has)]
    bad = 0
    for k in range(des.timeline.count):
        try:
            if des.timeline.item(k).healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState: bad += 1
        except Exception: pass
    out.append('non-healthy timeline items: %d (baseline 7)' % bad)
    if not has:
        try: doc.save('Stage 03 checkpoint: before the supporting-wheel (caster) work'); out.append('checkpoint saved -> version %s' % doc.dataFile.versionNumber)
        except Exception as e: out.append('save failed: %s' % str(e)[:100])
    print('\n'.join(out))
