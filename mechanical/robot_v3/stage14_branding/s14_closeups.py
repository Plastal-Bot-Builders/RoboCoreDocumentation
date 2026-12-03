"""Save the doc, then close-up renders of the four engraved marks (lift raised for the brow shot; everything restored)."""
import json
import math
import adsk.core
import adsk.fusion

D = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/'


def run_all():
    app = adsk.core.Application.get()
    doc = app.activeDocument
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    log = ['saved %s' % doc.save('Stage 14: branding debossed - A sonar brow RoboCore word, B handle rear RoboCore Zambia lockup, C tower rear slope Geared Ring + RoboCore, D underside lockup + Designed and built in Zambia / Plastal-Bot Builders 2026')]
    zones = {z['name'].split(' ')[0]: z for z in json.load(open(D + 'stage14_branding/s14_zones.json')) if 'error' not in z}
    vp = app.activeViewport
    J = {j.name: j for j in root.asBuiltJoints}
    p1 = J['Stage 10 joint P1 (lift arms - tray, servo axis)']
    saved_p1 = p1.jointMotion.rotationValue
    comps = [root] + [o.component for o in root.occurrences if o.component.name.startswith('Stage 1')]
    saved = [(c, c.isJointsFolderLightBulbOn, c.isOriginFolderLightBulbOn) for c in comps]
    keep = lambda o: o.component.name.startswith('Stage 1') or o.component.name.startswith('Ultrasonic housing(Mirror)')
    vis = [(o, o.isLightBulbOn) for o in root.occurrences if not keep(o)]
    try:
        for o, on in vis:
            if on:
                o.isLightBulbOn = False
        for c in comps:
            c.isJointsFolderLightBulbOn = False; c.isOriginFolderLightBulbOn = False
        p1.jointMotion.rotationValue = math.radians(40)
        shots = [('A_brow', 'Z3', (40, 0, 30), 6.0, (0, 0, 1)), ('B_handle', 'Z1', (25, 0, 30), 6.5, (0, 0, 1)),
                 ('C_slope', 'Z12', (-20, 0, 10), 5.5, (0, 0, 1)), ('D_underside', 'Z7', (0, -30, 0), 13.5, (0, 1, 0))]
        for name, zk, off, ext, up in shots:
            z = zones[zk]
            c = z['centre_world_cm']; n = z['n']
            cam = vp.camera
            cam.isSmoothTransition = False
            cam.target = adsk.core.Point3D.create(*c)
            cam.eye = adsk.core.Point3D.create(c[0] + (n[0] * 250 + off[0]) / 10, c[1] + (n[1] * 250 + off[1]) / 10, c[2] + (n[2] * 250 + off[2]) / 10)
            cam.upVector = adsk.core.Vector3D.create(*up)
            cam.isFitView = False
            cam.viewExtents = ext
            vp.camera = cam
            vp.refresh()
            path = D + 'renders/stage14_engraved_%s.png' % name
            log.append('%s %s' % (path, vp.saveAsImageFile(path, 1600, 1000)))
        for name, tgt, d in (('rear34', (-225.6, 0.0, 45.0), (-230, -300, 260)), ('front34', (-225.6, 40.0, 45.0), (260, 300, 210))):
            cam = vp.camera
            cam.target = adsk.core.Point3D.create(tgt[0] / 10, tgt[1] / 10, tgt[2] / 10)
            cam.eye = adsk.core.Point3D.create((tgt[0] + d[0]) / 10, (tgt[1] + d[1]) / 10, (tgt[2] + d[2]) / 10)
            cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
            cam.isFitView = False
            cam.viewExtents = 26.0
            vp.camera = cam
            vp.refresh()
            path = D + 'renders/stage14_engraved_%s.png' % name
            log.append('%s %s' % (path, vp.saveAsImageFile(path, 1600, 1000)))
    finally:
        p1.jointMotion.rotationValue = saved_p1
        for c, j, o in saved:
            c.isJointsFolderLightBulbOn = j; c.isOriginFolderLightBulbOn = o
        for o, on in vis:
            if o.isLightBulbOn != on:
                o.isLightBulbOn = on
    txt = '\n'.join(log)
    open(D + 'stage14_branding/s14_closeups_log.txt', 'w').write(txt + '\n')
    return txt
