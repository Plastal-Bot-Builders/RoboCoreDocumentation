import adsk.core, adsk.fusion, traceback
OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19d_save_log.txt'
DESC = ('Stage 19d: review fixes - lower jaw stubs get 3 mm of thread (counterbore 0.75 deep, screws 1.05 mm lower); kit tab pilots and screws on the '
        'servo 28.0 hole pitch; rear lift-servo post d13 relief for the MG90S output boss; P2 right d4 tip relief so the M3x14 clamps the 683ZZ; '
        'hardware placed in all three robots')

def run(_context: str):
    log = []
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        tl = des.timeline
        if tl.count == 3594 and tl.markerPosition == tl.count and not des.snapshots.hasPendingSnapshot:
            log.append('save: %s; modified after: %s' % (app.activeDocument.save(DESC), app.activeDocument.isModified))
        else:
            log.append('NOT SAVED (timeline %d marker %d pending %s)' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    open(OUT, 'w').write('\n'.join(log))
    print('\n'.join(log))
