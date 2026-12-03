"""Read-only: for the new pack-cut hardware instances, compare the reported transform (proxy transform2) with the
actual body position (proxy body bounding box vs the native body box moved by transform2), and show the shared lift
parts in all three lift instances (ball-caster :1, Stage 15/17, Stage 18) in their own robot coordinates."""
import adsk.core, adsk.fusion, traceback, math

OUT = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage19_pack_cut/run_19b_diag_log.txt'
LIFT = 'Stage 10 Lift + gripper (tray copy):1'
S11 = 'Stage 11 Back: battery, controller PCB, upper bridge (tray copy):1'
S12 = 'Stage 12 Running gear + sensors (tray copy):1'
SPEC = {LIFT: [('brg', 'Bearing 683ZZ', -29.0, 64.0, 77.0), ('m314', 'Screw ISO 7380 M3x14', -32.0, 64.0, 77.0), ('nyl', 'Nut ISO 10511', -23.5, 64.0, 77.0),
               ('stubLlo', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', -10.0, 141.77, 84.84), ('stubR', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', 10.0, 141.77, 84.84),
               ('stubLup', 'Screw ISO 7380 M3x10 button (STEP; Stage 11', -10.0, 141.8, 117.5), ('horn', 'Screw MG90S kit horn', 27.4, 64.0, 77.0),
               ('tabLf', 'Screw MG90S kit tab', 12.0, 44.7, 77.0), ('tabLr', 'Screw MG90S kit tab', 12.0, 72.5, 77.0), ('tabGf', 'Screw MG90S kit tab', 10.0, 133.3, 126.7),
               ('tabGr', 'Screw MG90S kit tab', 10.0, 161.1, 126.7), ('hs1', 'Screw 2 mm self-tapper', 15.66, 148.76, 112.64), ('hs2', 'Screw 2 mm self-tapper', 18.18, 151.87, 112.64)],
        S11: [('pcb1', 'Screw ISO 7045 M2x6', 30.85, -26.95, 53.5), ('pcb2', 'Screw ISO 7045 M2x6', -30.95, -26.8, 53.5)],
        S12: [('ls1', 'Screw ISO 7380 M3x10', 25.8, 40.1, 10.5), ('cb1', 'Screw ISO 7380 M3x10', 44.0, 67.0, 10.5)]}
OFF = {'bc': (225.6, 0.0), 's17': (451.2, 0.0), 's18': (676.8, 4.5)}     # robot = world + (dx, 0, dz)


def w(line):
    with open(OUT, 'a') as f:
        f.write(line + '\n')


def wpos(o, dx=225.6, dz=0.0):
    t = o.transform2.translation
    return (t.x * 10 + dx, t.y * 10, t.z * 10 + dz)


def centre(bb):
    return ((bb.minPoint.x + bb.maxPoint.x) * 5, (bb.minPoint.y + bb.maxPoint.y) * 5, (bb.minPoint.z + bb.maxPoint.z) * 5)


def run(_context: str):
    open(OUT, 'w').write('')
    try:
        app = adsk.core.Application.get()
        des = adsk.fusion.Design.cast(app.activeProduct)
        root = des.rootComponent
        lifts = [o for o in root.allOccurrences if o.component.name == 'Stage 10 Lift + gripper (tray copy)']
        w('lift instances: %s' % [(o.fullPathName[:70], [round(v, 2) for v in wpos(o, 0, 0)]) for o in lifts])
        for pname, items in SPEC.items():
            P = root.occurrences.itemByName(pname)
            kids = list(P.childOccurrences)
            for key, pref, x, y, z in items:
                c = min((k for k in kids if k.component.name.startswith(pref)), key=lambda k: math.dist(wpos(k), (x, y, z)))
                body = c.bRepBodies.item(0) if c.bRepBodies.count else None
                nb = c.component.bRepBodies.item(0) if c.component.bRepBodies.count else None
                if body is None or nb is None:
                    w('%-8s no body' % key)
                    continue
                actual = centre(body.boundingBox)
                pts = [adsk.core.Point3D.create(px, py, pz) for px in (nb.boundingBox.minPoint.x, nb.boundingBox.maxPoint.x)
                       for py in (nb.boundingBox.minPoint.y, nb.boundingBox.maxPoint.y) for pz in (nb.boundingBox.minPoint.z, nb.boundingBox.maxPoint.z)]
                for p in pts:
                    p.transformBy(c.transform2)
                exp = ((min(p.x for p in pts) + max(p.x for p in pts)) * 5, (min(p.y for p in pts) + max(p.y for p in pts)) * 5,
                       (min(p.z for p in pts) + max(p.z for p in pts)) * 5)
                w('%-8s transform2 %s | body centre vs transform2-predicted: %.3f mm' % (key, tuple(round(v, 2) for v in wpos(c)), math.dist(actual, exp)))
                if pname == LIFT and c.nativeObject:
                    nat = c.nativeObject
                    t = nat.transform2.translation
                    w('         native (component) translation %.2f %.2f %.2f' % (t.x * 10, t.y * 10, t.z * 10))
                    for L in lifts:
                        robot = 'bc' if L.fullPathName == LIFT else ('s18' if 'Stage 18' in L.fullPathName else 's17')
                        px = nat.createForAssemblyContext(L)
                        dx, dz = OFF[robot]
                        b = px.bRepBodies.item(0) if px.bRepBodies.count else None
                        cb = centre(b.boundingBox) if b else (0, 0, 0)
                        w('         %-4s transform2 %s body centre %s' % (robot, tuple(round(v, 2) for v in wpos(px, dx, dz)),
                                                                    tuple(round(v, 2) for v in (cb[0] + dx, cb[1], cb[2] + dz))))
    except Exception:
        w('FAILED ' + traceback.format_exc())
    w('DONE')
    print(open(OUT).read())
