import adsk.core, adsk.fusion, traceback, math
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    def bodies(o):
        res = []
        def walk(oc, path):
            try: c = oc.component
            except Exception: return
            for q in range(c.bRepBodies.count):
                b = c.bRepBodies.item(q).createForAssemblyContext(oc)
                try:
                    if b.volume > 0.0005: res.append((path + '/' + c.bRepBodies.item(q).name[:20], b))
                except Exception: pass
            for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q), path + '/' + oc.childOccurrences.item(q).name[:14])
        walk(o, o.name[:18]); return res
    scan = ['Tray', 'Servo bridge', 'Ultrasonic housing', 'Front caster bridge', 'Rear caster saddle', 'Battery cradle', 'Upper bridge', 'Arm', 'Jaw L', 'Jaw R', 'Shoulder horn', 'Wrist horn', 'HCSR04', 'RoboCore_V2:1', 'RoboCore_LineSensor', 'Caster REF front', 'Caster REF rear', 'MG90S:1', 'MG90S:2', 'Wheel (3):1', 'Shoulder sleeve R']
    hw_axes = set()
    for i in range(root.occurrences.count):
        o = root.occurrences.item(i)
        if 'STEP' in o.name and o.isLightBulbOn:
            for n, b in bodies(o):
                for f in b.faces:
                    g = f.geometry
                    if isinstance(g, adsk.core.Cylinder):
                        ax = g.axis; a = 'x' if abs(ax.x) > 0.99 else 'y' if abs(ax.y) > 0.99 else 'z' if abs(ax.z) > 0.99 else None
                        if a: hw_axes.add((a, round(g.origin.x*10, 1), round(g.origin.y*10, 1), round(g.origin.z*10, 1)))
    groups = {}
    for nm in scan:
        o = next((root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith(nm)), None)
        if not o or not o.isLightBulbOn: continue
        for n, b in bodies(o):
            if nm.startswith('RoboCore_V2') and 'RoboCore_V2_PCB' not in n: continue
            if nm.startswith('RoboCore_LineSensor') and 'PCB' not in n: continue
            if nm.startswith('HCSR04') and b.volume < 0.5: continue
            for f in b.faces:
                g = f.geometry
                if not isinstance(g, adsk.core.Cylinder): continue
                r = g.radius*10
                if not (0.7 <= r <= 2.75): continue
                ax = g.axis; a = 'x' if abs(ax.x) > 0.99 else 'y' if abs(ax.y) > 0.99 else 'z' if abs(ax.z) > 0.99 else None
                if not a: continue
                bb = f.boundingBox; o_ = (g.origin.x*10, g.origin.y*10, g.origin.z*10)
                if a == 'x': key = ('x', round(o_[1], 1), round(o_[2], 1)); ext = (bb.minPoint.x*10, bb.maxPoint.x*10)
                elif a == 'y': key = ('y', round(o_[0], 1), round(o_[2], 1)); ext = (bb.minPoint.y*10, bb.maxPoint.y*10)
                else: key = ('z', round(o_[0], 1), round(o_[1], 1)); ext = (bb.minPoint.z*10, bb.maxPoint.z*10)
                groups.setdefault(key, set()).add((nm[:14], round(r, 2), round(ext[0], 1), round(ext[1], 1)))
    merged = []
    for k in sorted(groups.keys()):
        for mk in merged:
            if mk[0][0] == k[0] and abs(mk[0][1] - k[1]) < 0.25 and abs(mk[0][2] - k[2]) < 0.25: mk[1].update(groups[k]); break
        else: merged.append((k, set(groups[k])))
    def has_hw(k):
        for a in hw_axes:
            if a[0] != k[0]: continue
            c = (a[2], a[3]) if k[0] == 'x' else (a[1], a[3]) if k[0] == 'y' else (a[1], a[2])
            if abs(c[0] - k[1]) < 0.3 and abs(c[1] - k[2]) < 0.3: return True
        return False
    out.append('%d hole axes (r 0.7..2.75 mm); * = STEP hardware already on this axis' % len(merged))
    for k, items in sorted(merged, key=lambda t: (t[0][0], t[0][1], t[0][2])):
        out.append('%s %s (%.1f, %.1f): %s' % ('*' if has_hw(k) else ' ', k[0], k[1], k[2], '; '.join('%s r%.2f [%.1f..%.1f]' % it for it in sorted(items))))
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-1000:])
  print('\n'.join(out))
