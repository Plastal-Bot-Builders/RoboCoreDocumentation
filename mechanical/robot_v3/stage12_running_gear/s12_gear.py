"""Stage 12 (Fred, 2026-11-01): remaining parts on the tray copy - drive motors with encoders + inserts + screws,
wheels + tyres, line sensor + screws, HC-SR04 in the integrated housing, front caster bridge / rear caster saddle
+ 1/2" balls + hardware - then their joints (wheel axles, caster balls) and rigid groups.

Instances of the original V3 parts, placed by translation XC = -225.6 mm (mounts verified identical on the copy).
World positions are checked against source + XC and repaired (proxy transform2 / re-add with offset) because
Fusion mis-places some instances (xref built-in offsets, CopyPaste quirks). Exec after stage10_lift/s10_build.py.
"""
import math
import adsk.core
import adsk.fusion

PARENT12 = 'Stage 12 Running gear + sensors (tray copy)'
SOURCES = ['DG01D-E motor with encoder:1', 'DG01D-E motor with encoder:2', 'Wheel (3):1', 'Wheel (3):2', 'Tyre (2):1',
           'Tyre (2):2', 'RoboCore_LineSensor:1', 'HCSR04 Ultrasonic Sensor:1', 'Front caster bridge:1',
           'Rear caster saddle:1']
HW_KEYS = ('Ball steel 12.7', 'M3x25 button (STEP; motor gearbox', 'line sensor to floor pilots',
           'M3x8 button (STEP; uprights to bridge pads')


def _bb(o):
    b = o.boundingBox
    return (b.minPoint.x * 10, b.minPoint.y * 10, b.minPoint.z * 10, b.maxPoint.x * 10, b.maxPoint.y * 10, b.maxPoint.z * 10)


def sources(root):
    out = [root.occurrences.itemByName(n) for n in SOURCES]
    for o in root.occurrences:
        n = o.name
        bb = _bb(o)
        yc = (bb[1] + bb[4]) / 2
        if any(k in n for k in HW_KEYS):
            out.append(o)
        elif 'Heat-set insert M3 4.0x5.0 (STEP; bridge pads)' in n and o.isValid:
            out.append(o)                                          # motor-wall (y -20) and caster-bridge (y 67/79) inserts
        elif 'M3x10 button' in n and 'rear saddle' in n and yc < -70:
            out.append(o)                                          # rear saddle screws
    return [o for o in out if o is not None]


def step_m1():
    app, des, root = des_root()
    po = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    par = po.component; par.name = PARENT12
    pairs = []
    for s in sources(root):
        m = s.transform2.copy(); t = m.translation; t.x += XC / 10.0; m.translation = t
        n = par.occurrences.addExistingComponent(s.component, m)
        pairs.append((s.name, n.name))
    print('added', len(pairs))
    import json
    json.dump(pairs, open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage12_running_gear/s12_pairs.json', 'w'))


def step_m2():
    """Repair world positions: compare each new instance's world bbox with source bbox + XC."""
    import json
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT12)
    pairs = json.load(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage12_running_gear/s12_pairs.json'))
    bad = []
    for sname, nname in pairs:
        s = root.occurrences.itemByName(sname)
        o = po.component.occurrences.itemByName(nname)
        p = o.createForAssemblyContext(po)
        sb = _bb(s); nb = _bb(p)
        err = [nb[i] - sb[i] - (XC if i in (0, 3) else 0.0) for i in range(6)]
        if max(abs(e) for e in err) > 0.05:
            bad.append((nname, [round(e, 2) for e in err]))
            p.transform2 = o.transform2.copy()
    if bad:
        des.snapshots.add()
    print('repaired by proxy:', bad)
    still = []
    for sname, nname in pairs:
        s = root.occurrences.itemByName(sname)
        p = po.component.occurrences.itemByName(nname).createForAssemblyContext(po)
        sb = _bb(s); nb = _bb(p)
        err = [nb[i] - sb[i] - (XC if i in (0, 3) else 0.0) for i in range(6)]
        if max(abs(e) for e in err) > 0.05:
            still.append((sname, nname, [round(e, 2) for e in err]))
        if not p.isLightBulbOn:
            p.isLightBulbOn = True
    print('still off after repair:', still)
    json.dump(still, open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage12_running_gear/s12_still_off.json', 'w'))


def step_m3():
    """Re-add instances that ignore proxy transforms (xref built-in offsets): delete, add with the offset removed."""
    import json
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT12)
    still = json.load(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage12_running_gear/s12_still_off.json'))
    out = []
    for sname, nname, err in still:
        s = root.occurrences.itemByName(sname)
        o = po.component.occurrences.itemByName(nname)
        m = o.transform2.copy() if False else s.transform2.copy()
        t = m.translation
        t.x += (XC - err[0]) / 10.0; t.y -= err[1] / 10.0; t.z -= err[2] / 10.0
        m.translation = t
        o.deleteMe()
        n = po.component.occurrences.addExistingComponent(s.component, m)
        n.createForAssemblyContext(po).isLightBulbOn = True
        out.append((sname, n.name))
    print('re-added', out)


def step_m4():
    """HC-SR04 clearances in the copy's integrated housing: crystal slot + top-centre relief (front wall, from the pocket)."""
    app, des, root = des_root()
    tocc = tray_occ(root)
    tcomp = tocc.component
    inv = tocc.transform2.copy(); inv.invert()

    def C(xr, y, z):
        p = P(xr, y, z); p.transformBy(inv); return p
    base = tcomp.xZConstructionPlane
    sg = 1.0 if base.geometry.normal.y > 0 else -1.0
    body = tcomp.bRepBodies.item(0)
    v0 = body.volume * 1000
    for nm, x, z0, z1, y0, y1 in (('crystal slot', 5.4, 22.2, 29.1, 73.9, 78.6), ('top-centre relief', 5.3, 40.2, 43.2, 73.9, 75.6)):
        pi = tcomp.constructionPlanes.createInput()
        pi.setByOffset(base, VI(C(0, y0, 0).y * sg))
        pl = tcomp.constructionPlanes.add(pi); pl.isLightBulbOn = False
        pl.name = 'Stage 12 plane: HC-SR04 %s (y %.1f)' % (nm, y0)
        sk = tcomp.sketches.add(pl); sk.name = 'Stage 12 sk: HC-SR04 %s' % nm
        pts = [sk.modelToSketchSpace(C(a, y0, b)) for a, b in ((-x, z0), (x, z0), (x, z1), (-x, z1))]
        L = sk.sketchCurves.sketchLines
        l1 = L.addByTwoPoints(pts[0], pts[1]); l2 = L.addByTwoPoints(l1.endSketchPoint, pts[2])
        l3 = L.addByTwoPoints(l2.endSketchPoint, pts[3]); L.addByTwoPoints(l3.endSketchPoint, l1.startSketchPoint)
        ei = tcomp.features.extrudeFeatures.createInput(sk.profiles.item(0), FO.CutFeatureOperation)
        ei.setDistanceExtent(False, VI((C(0, y1, 0).y - C(0, y0, 0).y) * sg))
        ei.participantBodies = [tcomp.bRepBodies.item(0)]
        f = tcomp.features.extrudeFeatures.add(ei)
        f.name = 'Stage 12 cut: HC-SR04 %s (x +-%.1f, y %.1f..%.1f, z %.1f..%.1f)' % (nm, x, y0, y1, z0, z1)
    body = tcomp.bRepBodies.item(0)
    print('tray bodies %d, volume %.1f -> %.1f mm3' % (tcomp.bRepBodies.count, v0, body.volume * 1000))
