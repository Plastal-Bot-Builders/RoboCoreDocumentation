# Ran on 4 Nov 2026 at 11:18, after the Fusion restart (log: checks/run_19g_log.txt); saved as "Stage 19e" by run_19g_save.py.
"""Fusion runner, Stage 19e (prepared 4 Nov, NOT yet run: Fusion's script endpoint stopped answering).
Cuts the 'cut_g' features from pc_features.json:
  * tray copy + Stage 18 frame: the y 72.5 lift-servo post extension starts at y 70.5 (strip y 69.5..70.5), so the
    servo's output boss clears it while the servo is dropped in 2.7 mm left of its place (Stage 10 rev 4 order);
  * upper bridge (shared with Stage 17): d2.5 pilots on the front M3x10 axes (y -25.1), through the 0.5 mm skin (F2).
Run only when the timeline is 3594 long (Stage 19d state). Then re-export (pc_export_after.py), re-check, save 19e."""
import adsk.core, adsk.fusion, traceback
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19g_log.txt'


def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')


def run(_context: str):
    open(OUT, 'w').write('')
    try:
        g = {}
        exec(open(PC + 'pc_fusion_lib.py', encoding='utf-8').read(), g)
        app, des, root = g['ctx']()
        tl = des.timeline
        w('timeline before %d modified %s' % (tl.count, app.activeDocument.isModified))
        if tl.count != 3594:
            w('unexpected timeline length; stop')
            return
        for key, label in (('tray', 'Stage 19e tray copy: lift servo post y 72.5 extension starts at y 70.5 (servo boss path on the way in)'),
                           ('frame18', 'Stage 19e Stage 18 frame: lift servo post y 72.5 extension starts at y 70.5 (servo boss path on the way in)'),
                           ('upper_bridge', 'Stage 19e upper bridge: d2.5 pilots on the front M3x10 axes (y -25.1), through the 0.5 mm skin')):
            w(g['step_tools']('cut_g', key))
            w(g['step_combine'](key, 'cut', label))
        w('timeline %d marker %d pending %s; tail warnings %s' % (tl.count, tl.markerPosition, des.snapshots.hasPendingSnapshot,
          [(i, tl.item(i).name[:34], tl.item(i).healthState) for i in range(tl.count - 10, tl.count) if tl.item(i).healthState in (1, 2)]))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
