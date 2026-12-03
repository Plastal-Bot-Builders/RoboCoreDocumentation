"""Render branding-zone views (lift level, joints/origins hidden) and project each zone's corners to image pixels."""
import json
import math
import adsk.core
import adsk.fusion

XC = -225.6
D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/'
VIEWS = [('front34', (XC, 40.0, 45.0), (260, 300, 210), 30.0, (0, 0, 1)),
         ('rear34', (XC, 0.0, 45.0), (-230, -300, 260), 30.0, (0, 0, 1)),
         ('underside', (XC, 0.0, 20.0), (60, 40, -400), 30.0, (0, 1, 0))]


def render():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    vp = app.activeViewport
    zones = [z for z in json.load(open(D + 'stage14_branding/s14_zones.json')) if 'error' not in z]
    J = {j.name: j for j in root.asBuiltJoints}
    p1 = J['Stage 10 joint P1 (lift arms - tray, servo axis)']
    saved_p1 = p1.jointMotion.rotationValue
    comps = [root] + [o.component for o in root.occurrences if o.component.name.startswith('Stage 1')]
    saved = [(c, c.isJointsFolderLightBulbOn, c.isOriginFolderLightBulbOn) for c in comps]
    out = {'w': vp.width, 'h': vp.height, 'views': {}}
    keep = lambda o: o.component.name.startswith('Stage 1') or o.component.name.startswith('Ultrasonic housing(Mirror)')
    vis = [(o, o.isLightBulbOn) for o in root.occurrences if not keep(o)]
    try:
        for o, on in vis:
            if on:
                o.isLightBulbOn = False
        p1.jointMotion.rotationValue = 0.0
        for c in comps:
            c.isJointsFolderLightBulbOn = False; c.isOriginFolderLightBulbOn = False
        for name, tgt, d, ext, up in VIEWS:
            cam = vp.camera
            cam.isSmoothTransition = False
            cam.target = adsk.core.Point3D.create(tgt[0] / 10, tgt[1] / 10, tgt[2] / 10)
            cam.eye = adsk.core.Point3D.create((tgt[0] + d[0]) / 10, (tgt[1] + d[1]) / 10, (tgt[2] + d[2]) / 10)
            cam.upVector = adsk.core.Vector3D.create(*up)
            cam.isFitView = False
            cam.viewExtents = ext
            vp.camera = cam
            vp.refresh()
            path = D + 'renders/stage14_branding_%s_raw.png' % name
            vp.saveAsImageFile(path, vp.width, vp.height)
            eye = cam.eye
            tc = vp.modelToViewSpace(cam.target)
            scale = round(((tc.x / (vp.width / 2.0)) + (tc.y / (vp.height / 2.0))) / 2.0, 3)
            zs = []
            for z in zones:
                pts = []
                for c in z['corners_world_cm'] + [z['centre_world_cm']]:
                    p2 = vp.modelToViewSpace(adsk.core.Point3D.create(*c))
                    pts.append([p2.x, p2.y])
                # facing the camera?
                cx, cy, cz = z['centre_world_cm']
                to_eye = (eye.x - cx, eye.y - cy, eye.z - cz)
                facing = sum(a * b for a, b in zip(z['n'], to_eye)) > 0
                zs.append({'name': z['name'], 'px': pts, 'facing': facing})
            out['views'][name] = {'image': path, 'zones': zs, 'scale': scale, 'target_px': [tc.x, tc.y]}
    finally:
        for o, on in vis:
            if o.isLightBulbOn != on:
                o.isLightBulbOn = on
        p1.jointMotion.rotationValue = saved_p1
        for c, j, o in saved:
            c.isJointsFolderLightBulbOn = j; c.isOriginFolderLightBulbOn = o
    json.dump(out, open(D + 'stage14_branding/s14_render.json', 'w'), indent=1)
    return 'viewport %dx%d; views %s' % (out['w'], out['h'], list(out['views']))
