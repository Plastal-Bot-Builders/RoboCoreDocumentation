import adsk.core, adsk.fusion, traceback
def run(context):
  out = []
  try:
    app = adsk.core.Application.get()
    out.append('isOffLine: %s' % app.isOffLine)
    try:
        d = app.activeDocument; out.append('activeDocument: %s, modified %s' % (d.name, d.isModified))
        des = adsk.fusion.Design.cast(app.activeProduct); out.append('timeline %d, occurrences %d' % (des.timeline.count, des.rootComponent.occurrences.count))
    except Exception as e: out.append('activeDocument failed: %s' % str(e)[:80])
    try: out.append('documents count %d' % app.documents.count)
    except Exception as e: out.append('documents failed: %s' % str(e)[:80])
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-400:])
  print('\n'.join(out))
