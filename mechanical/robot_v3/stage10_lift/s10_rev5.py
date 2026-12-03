"""Stage 10 rev 5 (Fred, 2026-11-01): framed look on both uprights - 1 mm recess inside a 3 mm rim.

Fred drew a -3 mm offset of the left upright outline (Sketch124) and tried two through-cuts (Extrude51/52, failing
"No target body"). Those two cuts are deleted. The rim is instead computed exactly: s10_panels.py takes the outer-face
loops of each upright (read from Fusion), shrinks the face by 3 mm (shapely buffer -3, mitred) so a 3 mm rim stays round
the outline, every window, the bearing pocket / drive hole and the P2 hole, and writes upright_panels.json. Here those
panels are drawn on each outer face (tray-copy component) and cut 1 mm deep. Exec after s10_build.py.
"""
import json
import os
import adsk.core
import adsk.fusion

PANELS = os.path.join('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage10_lift',
                      'upright_panels.json')
DEPTH = 1.0


def step_h():
    app, des, root = des_root()
    tocc = tray_occ(root)
    tcomp = tocc.component
    gone = []
    for nm in ('Extrude51', 'Extrude52'):
        f = tcomp.features.extrudeFeatures.itemByName(nm)
        if f:
            f.deleteMe(); gone.append(nm)
    print('deleted', gone)
    sk124 = root.sketches.itemByName('Sketch124')
    if sk124:
        sk124.isVisible = False
    body = tcomp.bRepBodies.item(0)
    inv = tocc.transform2.copy(); inv.invert()

    def C(xr, y, z):
        p = P(xr, y, z); p.transformBy(inv); return p
    sgn = 1.0 if tcomp.yZConstructionPlane.geometry.normal.x > 0 else -1.0
    panels = json.load(open(PANELS))
    for side, xface, xin in (('L', -27.5, -27.5 + DEPTH), ('R', 27.5, 27.5 - DEPTH)):
        v0 = body.volume * 1000
        xc0 = C(xface, 0, 0).x
        pi = tcomp.constructionPlanes.createInput()
        pi.setByOffset(tcomp.yZConstructionPlane, VI(xc0 * sgn))
        pl = tcomp.constructionPlanes.add(pi)
        pl.name = 'Stage 10 rev5 plane: %s upright outer face' % side; pl.isLightBulbOn = False
        sk = tcomp.sketches.add(pl)
        sk.name = 'Stage 10 rev5 sk: %s upright 3 mm rim / panel' % side
        sk.isComputeDeferred = True
        lines = sk.sketchCurves.sketchLines
        targets = []
        for pnl in panels[side]:
            targets.append(pnl['area'])
            for loop in [pnl['ext']] + pnl['ints']:
                sp = [sk.modelToSketchSpace(C(xface, y, z)) for (y, z) in loop]
                first = lines.addByTwoPoints(sp[0], sp[1]); prev = first
                for q in sp[2:]:
                    prev = lines.addByTwoPoints(prev.endSketchPoint, q)
                lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)
        sk.isComputeDeferred = False
        oc = adsk.core.ObjectCollection.create()
        picked = []
        for pr in sk.profiles:
            a = pr.areaProperties().area * 100
            if any(abs(a - t) < 0.02 * t for t in targets):
                oc.add(pr); picked.append(round(a, 1))
        if oc.count != len(targets):
            raise RuntimeError('%s: matched %d of %d panels (profile areas %s)' % (
                side, oc.count, len(targets), [round(p.areaProperties().area * 100, 1) for p in sk.profiles]))
        ei = tcomp.features.extrudeFeatures.createInput(oc, FO.CutFeatureOperation)
        ei.setDistanceExtent(False, VI((C(xin, 0, 0).x - xc0) * sgn))
        ei.participantBodies = [body]
        f = tcomp.features.extrudeFeatures.add(ei)
        f.name = 'Stage 10 rev5 cut: %s upright 1 mm recess inside a 3 mm rim' % side
        body = tcomp.bRepBodies.item(0)
        print('%s: panels %s, removed %.1f mm3 (expect %.1f)' % (side, picked, v0 - body.volume * 1000, sum(targets) * DEPTH))
