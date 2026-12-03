import adsk.core, adsk.fusion, traceback, time
def run(context):
  out = []
  try:
    app = adsk.core.Application.get()
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct)
    out.append('before: API version %s, timeline %d, modified %s' % (doc.dataFile.versionNumber, des.timeline.count, doc.isModified))
    for attempt in range(3):
        try:
            doc.save('Stage 03 final: supporting wheels validated (front bridge + rear saddle, provisional N20-type casters, tray holes + rear notch)')
            out.append('saved on attempt %d; API version now %s, modified %s' % (attempt + 1, doc.dataFile.versionNumber, doc.isModified)); break
        except Exception as e:
            out.append('attempt %d: %s' % (attempt + 1, str(e)[:80])); time.sleep(5)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-600:])
  print('\n'.join(out))
