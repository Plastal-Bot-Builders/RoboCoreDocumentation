import adsk.core, adsk.fusion, traceback, json
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19b_save2_log.txt'
DESC = ('Stage 19b: pack cut, hardware - 683ZZ + M3x14 + nyloc at P1 left; three M3x10 jaw stubs; MG90S kit horn screw (arm R) and kit tab screws; '
        'jaw R horn screws = salvaged 2 mm self-tappers; ball-caster PCB rear M2x6, line sensor M3x10 at xr 25.8, caster bridge M3x10; '
        'MR85ZZ, dowel, M3x40 + nut, M3x8, M2x10, washer, M2x4, M2x8 removed; new parts placed in all three robots; rigid groups updated')

def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')

def run(_context: str):
    open(OUT, 'w').write('')
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        T = json.load(open(PC + 'pc_transforms.json'))
        occs = {o.fullPathName: o for o in root.allOccurrences}
        worst = 0.0
        for key, v in T.items():
            o = occs.get(v['path'])
            if o is None:
                w('%-16s path missing: %s' % (key, v['path'][:60])); worst = 99; continue
            m = o.transform2
            now = [m.getCell(r, c) for r in range(4) for c in range(4)]
            d = max(abs(a - b) * (10 if i in (3, 7, 11) else 1) for i, (a, b) in enumerate(zip(now, v['world'])))
            worst = max(worst, d)
            w('%-16s max diff %.5f (mm / rotation)' % (key, d))
        tl = des.timeline
        w('worst %.5f; timeline %d marker %d pending %s' % (worst, tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot))
        if worst < 0.01 and tl.markerPosition == tl.count and not des.snapshots.hasPendingSnapshot:
            w('save: %s' % app.activeDocument.save(DESC))
            w('modified after save: %s' % app.activeDocument.isModified)
        else:
            w('NOT SAVED')
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
