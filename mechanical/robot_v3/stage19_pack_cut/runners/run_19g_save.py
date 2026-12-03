"""Fusion runner, Stage 19e save (per-step saves approved by Fred). Checks the 19e state first (timeline 3605)."""
import adsk.core, adsk.fusion, traceback
PC = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/'
OUT = PC + 'run_19g_save_log.txt'


def w(line):
    with open(OUT, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def run(_context: str):
    open(OUT, 'w').write('')
    try:
        app = adsk.core.Application.get()
        doc = app.activeDocument
        des = adsk.fusion.Design.cast(app.activeProduct)
        tl = des.timeline
        w('doc %s version %s modified %s timeline %d marker %d' % (doc.name, doc.dataFile.versionNumber if doc.dataFile else None, doc.isModified, tl.count, tl.markerPosition))
        if tl.count != 3605 or tl.markerPosition != 3605:
            w('unexpected timeline state; not saved')
        else:
            ok = doc.save('Stage 19e: servo way-in trim on the lift-servo post (y 72.5 extension starts at y 70.5) in the tray copy and the Stage 18 frame; upper-bridge front pilots on the screw axis through the skin')
            w('save returned %s; modified now %s; version %s' % (ok, doc.isModified, doc.dataFile.versionNumber if doc.dataFile else None))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT, encoding='utf-8').read())
