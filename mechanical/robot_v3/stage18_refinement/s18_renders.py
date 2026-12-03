"""Stage 18 comparison renders: Stage 17 V-wheel version vs the Stage 18 iteration, same ground-relative orthographic
cameras, one robot visible at a time (other root parts, joint and origin folders hidden; everything restored after).
Fred's hidden left motor/wheel/tyre in the V-wheel version are shown for the shots and hidden again afterwards.
exec'd by a small MCP runner; returns a log string and never raises."""
import traceback
import adsk.core
import adsk.fusion

R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/renders/'
ROBOTS = [('s17', 'RoboCore V3 lift robot - V-wheel version', -451.2),
          ('s18', 'RoboCore V3 – Stage 18 iteration', -676.8)]
# name, target (xr, y, z_world) mm, eye offset mm, up, view extents cm
SHOTS = [('rear', (0, -20, 38), (0, -400, 0), (0, 0, 1), 22.0),
         ('side', (0, 18, 45), (-400, 0, 0), (0, 0, 1), 30.0),
         ('top', (0, 18, 30), (0, 0, 400), (0, 1, 0), 30.0),
         ('iso_rear', (0, -25, 35), (-260, -300, 230), (0, 0, 1), 25.0),
         ('iso_front', (0, 25, 35), (260, 300, 210), (0, 0, 1), 30.0),
         ('rear_close', (0, -62, 32), (-190, -230, 210), (0, 0, 1), 12.5),
         ('side_rear_close', (0, -55, 30), (-400, 0, 0), (0, 0, 1), 12.0),
         ('corner_front', (47, 71.5, 14), (200, 160, 110), (0, 0, 1), 7.5),
         ('corner_rear', (53, -75.5, 14), (210, -190, 130), (0, 0, 1), 7.5),
         ('underside', (0, 0, 8), (0, 0, -400), (0, 1, 0), 24.0),
         ('board_top', (0, -10, 45), (0, -60, 400), (0, 1, 0), 13.0)]


def run_all(only=None):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    vp = app.activeViewport
    log = []
    cam0 = vp.camera
    allvis = [(o, o.isLightBulbOn) for o in root.occurrences]
    comps = [root]
    for o in root.occurrences:
        if any(o.name.startswith(p) for _, p, _ in ROBOTS):
            comps.append(o.component)
            comps += [c.component for c in o.childOccurrences]
    saved = [(c, c.isJointsFolderLightBulbOn, c.isOriginFolderLightBulbOn) for c in comps]
    vo = next(o for o in root.occurrences if o.name.startswith(ROBOTS[0][1]))
    hidden_kids = [(c, c.isLightBulbOn) for c in vo.childOccurrences if not c.isLightBulbOn and any(
        k in c.component.name for k in ('DG01D-E', 'Wheel (3)', 'Tyre (2)'))]
    try:
        for c in comps:
            try:
                c.isJointsFolderLightBulbOn = False
                c.isOriginFolderLightBulbOn = False
            except Exception:
                pass
        for c, on in hidden_kids:
            c.isLightBulbOn = True
        for tag, pref, vx in ROBOTS:
            for o, on in allvis:
                want = o.name.startswith(pref)
                if o.isLightBulbOn != want:
                    o.isLightBulbOn = want
            for name, t, d, up, ext in SHOTS:
                if only and name not in only:
                    continue
                tw = (vx + t[0], t[1], t[2])
                cam = vp.camera
                cam.isSmoothTransition = False
                cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
                cam.target = adsk.core.Point3D.create(tw[0] / 10, tw[1] / 10, tw[2] / 10)
                cam.eye = adsk.core.Point3D.create((tw[0] + d[0]) / 10, (tw[1] + d[1]) / 10, (tw[2] + d[2]) / 10)
                cam.upVector = adsk.core.Vector3D.create(*up)
                cam.isFitView = False
                cam.viewExtents = ext
                vp.camera = cam
                vp.refresh()
                path = R + 'stage18_cmp_%s_%s.png' % (name, tag)
                log.append('%s %s' % (path.split('/')[-1], vp.saveAsImageFile(path, 1600, 1000)))
    except Exception:
        log.append('FAILED ' + traceback.format_exc())
    finally:
        for c, j, o in saved:
            try:
                c.isJointsFolderLightBulbOn = j
                c.isOriginFolderLightBulbOn = o
            except Exception:
                pass
        for c, on in hidden_kids:
            try:
                c.isLightBulbOn = on
            except Exception:
                pass
        for o, on in allvis:
            try:
                if o.isLightBulbOn != on:
                    o.isLightBulbOn = on
            except Exception:
                pass
        try:
            vp.camera = cam0
        except Exception:
            pass
    return '\n'.join(log)
