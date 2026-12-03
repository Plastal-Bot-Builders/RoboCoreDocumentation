import adsk.core, adsk.fusion, traceback
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19c_save_log.txt'
DESC = ('Stage 19c: pack cut, Stage 18 frame - P1 left MR85ZZ pocket filled, d5 boss + d3.4 for the M3x14/nyloc (683ZZ in arm L); '
        'lift servo posts extended to x 21.2 with d1.7 pilots 6.4 deep for the MG90S kit tab screws')

def run(_context: str):
    log = []
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        tl = des.timeline
        if tl.markerPosition == tl.count and not des.snapshots.hasPendingSnapshot:
            log.append('save: %s; modified after: %s' % (app.activeDocument.save(DESC), app.activeDocument.isModified))
        else:
            log.append('NOT SAVED (marker %d / %d, pending %s)' % (tl.markerPosition, tl.count, des.snapshots.hasPendingSnapshot))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    open(OUT, 'w').write('\n'.join(log))
    print('\n'.join(log))
    g = {'__name__': 'pc_export'}
    exec(open(PC + 'pc_export_after.py', encoding='utf-8').read(), g)
    g['run']('')
