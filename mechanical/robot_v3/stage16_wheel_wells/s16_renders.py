"""Stage 16 renders of the V-wheel version only (other root parts, joint and origin folders hidden, then restored)."""
import adsk.core
import adsk.fusion

R = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/renders/'
VX = -451.2                                      # V-wheel version centre, world x mm
# name, target (xr, y, z) mm, eye offset mm, up, view extents cm
SHOTS = [('front34', (0, 30, 40), (260, 300, 210), (0, 0, 1), 26.0),
         ('rear34', (0, -10, 40), (-230, -300, 260), (0, 0, 1), 26.0),
         ('side', (0, 0, 40), (400, 0, 0), (0, 0, 1), 26.0),
         ('underside', (0, 0, 10.5), (0, 0, -400), (0, 1, 0), 23.0),
         ('front_wheel_close', (47, 71.5, 14), (200, 160, 110), (0, 0, 1), 7.5),
         ('rear_wheel_close', (53, -75.5, 14), (210, -190, 130), (0, 0, 1), 7.5),
         ('front_wheel_below', (47, 71.5, 10.5), (60, 40, -300), (0, 1, 0), 7.0),
         ('underside_branding', (0, -71, 10.5), (0, 0, -300), (0, 1, 0), 9.0)]


def run_all(prefix='stage16_vwheel_'):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    vp = app.activeViewport
    vo = next(o for o in root.occurrences if o.component.name.startswith('RoboCore V3 lift robot - V-wheel'))
    comps = [root, vo.component] + [o.component for o in vo.childOccurrences]
    saved = [(c, c.isJointsFolderLightBulbOn, c.isOriginFolderLightBulbOn) for c in comps]
    vis = [(o, o.isLightBulbOn) for o in root.occurrences if o.name != vo.name]     # API wrappers differ: compare names
    cam0 = vp.camera
    log = []
    try:
        for o, on in vis:
            if on:
                o.isLightBulbOn = False
        for c in comps:
            c.isJointsFolderLightBulbOn = False; c.isOriginFolderLightBulbOn = False
        for name, t, d, up, ext in SHOTS:
            tw = (VX + t[0], t[1], t[2])
            cam = vp.camera
            cam.isSmoothTransition = False
            cam.target = adsk.core.Point3D.create(tw[0] / 10, tw[1] / 10, tw[2] / 10)
            cam.eye = adsk.core.Point3D.create((tw[0] + d[0]) / 10, (tw[1] + d[1]) / 10, (tw[2] + d[2]) / 10)
            cam.upVector = adsk.core.Vector3D.create(*up)
            cam.isFitView = False
            cam.viewExtents = ext
            vp.camera = cam
            vp.refresh()
            path = R + prefix + name + '.png'
            log.append('%s %s' % (path, vp.saveAsImageFile(path, 1600, 1000)))
    finally:
        for c, j, o in saved:
            c.isJointsFolderLightBulbOn = j; c.isOriginFolderLightBulbOn = o
        for o, on in vis:
            if o.isLightBulbOn != on:
                o.isLightBulbOn = on
        vp.camera = cam0
    return '\n'.join(log)


FRAME_SHOTS = [('frame_top', (0, 0, 20), (0, 0, 400), (0, 1, 0), 22.0),
               ('frame_bottom', (0, 0, 10.5), (0, 0, -400), (0, 1, 0), 22.0),
               ('frame_side', (0, 0, 40), (400, 0, 0), (0, 0, 1), 22.0),
               ('frame_iso', (0, 0, 30), (260, 300, 260), (0, 0, 1), 24.0)]


def frame_only(prefix='stage17_before_'):
    """Same as run_all but only the V-wheel version's own frame is shown."""
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    vp = app.activeViewport
    vo = next(o for o in root.occurrences if o.component.name.startswith('RoboCore V3 lift robot - V-wheel'))
    comps = [root, vo.component] + [o.component for o in vo.childOccurrences]
    saved = [(c, c.isJointsFolderLightBulbOn, c.isOriginFolderLightBulbOn) for c in comps]
    vis = [(o, o.isLightBulbOn) for o in root.occurrences if o.name != vo.name]
    kids = [(o, o.isLightBulbOn) for o in vo.component.occurrences if 'Frame' not in o.component.name]
    cam0 = vp.camera
    log = []
    try:
        for o, on in vis + kids:
            if on:
                o.isLightBulbOn = False
        for c in comps:
            c.isJointsFolderLightBulbOn = False; c.isOriginFolderLightBulbOn = False
        for name, t, d, up, ext in FRAME_SHOTS:
            tw = (VX + t[0], t[1], t[2])
            cam = vp.camera
            cam.isSmoothTransition = False
            cam.target = adsk.core.Point3D.create(tw[0] / 10, tw[1] / 10, tw[2] / 10)
            cam.eye = adsk.core.Point3D.create((tw[0] + d[0]) / 10, (tw[1] + d[1]) / 10, (tw[2] + d[2]) / 10)
            cam.upVector = adsk.core.Vector3D.create(*up)
            cam.isFitView = False
            cam.viewExtents = ext
            vp.camera = cam
            vp.refresh()
            path = R + prefix + name + '.png'
            log.append('%s %s' % (path, vp.saveAsImageFile(path, 1600, 1000)))
    finally:
        for c, j, o in saved:
            c.isJointsFolderLightBulbOn = j; c.isOriginFolderLightBulbOn = o
        for o, on in vis + kids:
            if o.isLightBulbOn != on:
                o.isLightBulbOn = on
        vp.camera = cam0
    return '\n'.join(log)
