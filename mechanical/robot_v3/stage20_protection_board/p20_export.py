"""Stage 20 - read-only export for the offline clip design and clearance check.
Exports (native component coordinates, mm) the shared Stage 11 battery cradle, the ball-caster tray copy, its rear caster
saddle copy, the Stage 18 frame and rear deck, and writes each proxy's world matrix to p20_transforms.json.
Also lists the timeline items added since Stage 19e (index >= 3600) so hand edits near the cradle are seen."""
import adsk.core
import adsk.fusion
import json
import os
import traceback

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage20_protection_board/'
OUT = D + 'logs/p20_export.log'
S18 = 'RoboCore V3 – Stage 18 iteration (V-wheel version):1'
WANT = {  # key: (full path predicate, robot -> world offset)
    'cradle_bc': (lambda p: p == 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1+Stage 11 Battery cradle (tray copy, PETG):1', (-225.6, 0, 0)),
    'cradle_s18': (lambda p: p == S18 + '+Stage 11 Battery cradle (tray copy, PETG):2', (-676.8, 0, -4.5)),
    'tray_bc': (lambda p: p == 'Ultrasonic housing(Mirror):1', (-225.6, 0, 0)),
    'saddle_bc': (lambda p: p.startswith('Stage 12 Running gear + sensors (tray copy):1+Stage 12 Rear caster saddle'), (-225.6, 0, 0)),
    'frame_s18': (lambda p: p.startswith(S18 + '+Stage 18 Frame'), (-676.8, 0, -4.5)),
    'deck_s18': (lambda p: p.startswith(S18 + '+Stage 18 Rear deck'), (-676.8, 0, -4.5)),
}


def walk(occs, acc, depth=0):
    for i in range(occs.count):
        try:
            o = occs.item(i)
            acc.append(o)
            if depth < 6:
                walk(o.childOccurrences, acc, depth + 1)
        except Exception:
            pass
    return acc


def w(line):
    with open(OUT, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def build():
    open(OUT, 'w', encoding='utf-8').write('')
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        tl = des.timeline
        w('timeline %d, modified %s' % (tl.count, app.activeDocument.isModified))
        for i in range(3600, tl.count):
            try:
                it = tl.item(i)
                w('  tl %d  %s' % (i, it.name[:110]))
            except Exception as ex:
                w('  tl %d  ? %s' % (i, ex))
        occs = walk(root.occurrences, [])
        os.makedirs(D + 'step', exist_ok=True)
        tr = {}
        done = set()
        for o in occs:
            try:
                p = o.fullPathName
            except Exception:
                continue
            for key, (pred, off) in WANT.items():
                if key in tr or not pred(p):
                    continue
                m = o.transform2
                tr[key] = {'path': p, 'component': o.component.name, 'offset': off,
                           'matrix': [m.getCell(r, c) for r in range(4) for c in range(4)]}
                cname = o.component.name
                if cname in done:
                    tr[key]['step'] = 'shared with an earlier export'
                    w('%s: %s (component already exported)' % (key, p))
                    continue
                fn = D + 'step/%s_native.step' % key
                opts = des.exportManager.createSTEPExportOptions(fn, o.component)
                ok = des.exportManager.execute(opts)
                done.add(cname)
                tr[key]['step'] = fn
                w('%s: %s -> %s (%s)' % (key, p, fn, ok))
        with open(D + 'p20_transforms.json', 'w', encoding='utf-8') as f:
            json.dump(tr, f, indent=1)
        w('missing: %s' % [k for k in WANT if k not in tr])
        w('done')
    except Exception:
        w('FAILED\n' + traceback.format_exc())
    return open(OUT, encoding='utf-8').read()
