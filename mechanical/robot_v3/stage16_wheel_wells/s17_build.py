"""Stage 17 Fusion steps (one per call, logged to s17_log.txt, never raise): swap the V-wheel version's Stage 16 frame
for the Stage 17 skeleton frame (frame17_native.step). Reuses the Stage 16 steps with new names."""
import traceback
import adsk.core
import adsk.fusion
import s16_build as B

B.FRAME_NAME = 'Stage 17 Frame skeleton with open wheel wells (V-wheel version, PETG)'
B.RG16 = 'RG Stage 17 V-wheel version (skeleton frame, back, running gear, wheels)'
OLD_FRAME = 'Stage 16 Frame with wheel wells (V-wheel version, PETG)'
OLD_RG = 'RG Stage 16 V-wheel version'


def log(lines):
    txt = '\n'.join(lines)
    open(B.D + 's17_log.txt', 'a').write(txt + '\n')
    return txt


def step_import():
    """Delete the Stage 16 rigid group, import the Stage 17 frame and copy the old frame's appearance onto it."""
    out = ['--- s17 step_import']
    try:
        app, des, root = B.ctx()
        vo = B.version(root); vc = vo.component
        rg = next((g for g in vc.rigidGroups if g.name.startswith(OLD_RG)), None)
        if rg:
            rg.deleteMe(); out.append('deleted %s' % OLD_RG)
        if any(o.component.name == B.FRAME_NAME for o in vc.occurrences):
            out.append('already imported'); return log(out)
        before = set(o.name for o in vc.occurrences)
        opts = app.importManager.createSTEPImportOptions(B.D + 'frame17_native.step')
        try:
            app.importManager.importToTarget(opts, vc)
        except RuntimeError as e:
            if 'results' not in str(e):
                raise
        new = [o for o in vc.occurrences if o.name not in before][0]
        new.component.name = B.FRAME_NAME
        old = next((o for o in vc.occurrences if o.component.name == OLD_FRAME), None)
        if old is not None:
            new.component.bRepBodies.item(0).appearance = old.component.bRepBodies.item(0).appearance
        out.append('imported %s; timeline %d' % (new.name, des.timeline.count))
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)


def step_swap():
    """Place the new frame (version shift), delete the Stage 16 frame occurrence, ground + new rigid group."""
    out = ['--- s17 step_swap']
    try:
        app, des, root = B.ctx()
        vo = B.version(root); vc = vo.component
        fo = next(o for o in vc.occurrences if o.component.name == B.FRAME_NAME)
        shift = adsk.core.Matrix3D.create(); shift.translation = adsk.core.Vector3D.create(B.SHIFT, 0, 0)
        fo.createForAssemblyContext(vo).transform2 = shift
        try:
            des.snapshots.add()
        except Exception as e:
            out.append('snapshot: %s' % str(e)[:60])
        old = next((o for o in vc.occurrences if o.component.name == OLD_FRAME), None)
        if old is not None:
            old.deleteMe(); out.append('deleted the Stage 16 frame')
        out.append('frame at xr %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % B.xr_box(fo.createForAssemblyContext(vo)))
        out.append(B.step_rigid())
    except Exception:
        out.append('FAILED ' + traceback.format_exc())
    return log(out)
