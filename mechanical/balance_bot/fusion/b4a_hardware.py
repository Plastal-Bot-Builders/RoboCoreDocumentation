"""B4a: fasteners from the V3 STEP hardware library placed at creation (source instance at identity, then removed);
frame grounded; chassis rigid group; wheel + tyre groups; as-built revolute joints motor -> wheel.
File convention: +Z = head / entry direction, seating face at z = 0."""
import traceback, time, os
exec(open('/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/bb_common.py', encoding='utf-8').read())
LOG = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/balance_bot/fusion/logs/b4a.log'
HW = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
POSTS2 = [(38.5, 22.0), (-38.5, 22.0), (38.5, -27.5), (-38.5, -27.5)]
SCREW_SEAT_X = MOTOR_X0 + 9.9     # 41.8 gearbox outer face at the through-holes
UP = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
def PX(s): return ((0, s, 0), (0, 0, 1), (s, 0, 0))     # file +Z -> world +x*s

def build():
    out = []; t0 = time.time()
    def log(s):
        out.append(s); open(LOG, 'a', encoding='utf-8').write(s + '\n')
    open(LOG, 'w', encoding='utf-8').write('')
    try:
        d = design(); r = root()
        if app().activeDocument.name != 'RoboCore Balance Bot': raise RuntimeError('wrong document')
        if occs('Screw ISO 7380 M3x25'): raise RuntimeError('B4a already built')
        plan = [
            ('Screw_ISO7380_M3x25_button', 'Screw ISO 7380 M3x25 button (STEP; motor gearbox to frame inserts)',
             [(SCREW_SEAT_X * s, dy, HOLE_Z, PX(s)) for s in (1, -1) for dy in (HOLE_Y, -HOLE_Y)]),
            ('Insert_heatset_M3_OD4.0_L5.0', 'Heat-set insert M3 4.0x5.0 (STEP; frame pads, frame tops, post tops)',
             [(PAD_OUT * s, dy, HOLE_Z, PX(s)) for s in (1, -1) for dy in (HOLE_Y, -HOLE_Y)] +
             [(x, y, DECK_Z, UP) for (x, y) in DECK_SCREWS] + [(x, y, CRADLE_Z, UP) for (x, y) in POSTS2]),
            ('Screw_ISO7380_M3x10_button', 'Screw ISO 7380 M3x10 button (STEP; deck to frame, cradle to posts)',
             [(x, y, DECK_Z + DECK_T, UP) for (x, y) in DECK_SCREWS] + [(x, y, CRADLE_Z + 2.5, UP) for (x, y) in POSTS2]),
            ('Screw_ISO7045_M2x6_pan', 'Screw ISO 7045 M2x6 pan (STEP; board to standoffs, thread-forming)',
             [(x, y, BOARD_Z + 1.51, UP) for (x, y) in BOARD_HOLES]),
        ]
        steel = L.appearance('Hardware steel (STEP)', (205, 205, 210)); brass = L.appearance('Hardware brass (STEP)', (200, 160, 80))
        hw = []
        for fname, cname, places in plan:
            before = set(r.occurrences.item(i).entityToken for i in range(r.occurrences.count))
            opts = app().importManager.createSTEPImportOptions(os.path.join(HW, fname + '.step')); opts.isViewFit = False
            try: app().importManager.importToTarget(opts, r)
            except Exception: pass
            src = [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).entityToken not in before and r.occurrences.item(i).component.bRepBodies.count > 0][0]
            comp = src.component; comp.name = cname
            for q in range(comp.bRepBodies.count): L.paint(comp.bRepBodies.item(q), brass if 'insert' in cname else steel)
            for (x, y, z, ax) in places:
                hw.append(r.occurrences.addExistingComponent(comp, mat((x, y, z), *ax)))
            src.deleteMe()
            log('%s: %d placed' % (cname[:40], len(places)))
        save('B4a-1: fasteners placed (28)')
        # grounding, groups, joints
        fr = occ('Frame'); fr.isGrounded = True
        def coll(lst):
            c = adsk.core.ObjectCollection.create()
            for o in lst: c.add(o)
            return c
        chassis = [fr, occ('Deck'), occ('Battery cradle'), occ('18650 cells'), occ('RoboCore V2')] + occs('XRP motor') + hw
        rg = r.rigidGroups.add(coll(chassis), True); rg.name = 'RG chassis (frame grounded; deck, cradle, cells, board, motors, fasteners)'
        wheels = sorted(occs('Wheel 80'), key=lambda o: -big(o.component).createForAssemblyContext(o).boundingBox.maxPoint.x)
        tyres = sorted(occs('Tyre 80'), key=lambda o: -big(o.component).createForAssemblyContext(o).boundingBox.maxPoint.x)
        motors = sorted(occs('XRP motor'), key=lambda o: -o.transform2.translation.x)
        for w, t, m_, side in zip(wheels, tyres, motors, ('right', 'left')):
            g = r.rigidGroups.add(coll([w, t]), True); g.name = 'RG wheel %s (wheel + tyre)' % side
            wb = big(w.component).createForAssemblyContext(w)
            hub = max((f for f in wb.faces if isinstance(f.geometry, adsk.core.Cylinder) and abs(f.geometry.radius * 10 - 7.0) < 0.05), key=lambda f: f.area)
            ji = r.asBuiltJoints.createInput(m_, w, adsk.fusion.JointGeometry.createByNonPlanarFace(hub, adsk.fusion.JointKeyPointTypes.MiddleKeyPoint))
            ji.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
            j = r.asBuiltJoints.add(ji); j.name = 'Wheel %s revolute (on the motor shaft)' % side
            ax = j.geometry.primaryAxisVector; org = j.geometry.origin
            log('%s joint: axis (%.2f, %.2f, %.2f) through (%.1f, %.1f, %.1f)' % (j.name, ax.x, ax.y, ax.z, org.x * 10, org.y * 10, org.z * 10))
        save('B4a-2: frame grounded, chassis rigid group, wheel groups and revolute joints')
        # test a wheel turn and the chassis staying put
        j = r.asBuiltJoints.item(0); jm = adsk.fusion.RevoluteJointMotion.cast(j.jointMotion)
        b0 = bbox(big(occ('Deck').component).createForAssemblyContext(occ('Deck')))
        jm.rotationValue = math.radians(45); adsk.doEvents()
        b1 = bbox(big(occ('Deck').component).createForAssemblyContext(occ('Deck')))
        jm.rotationValue = 0.0; adsk.doEvents()
        log('wheel turned 45 deg: value read back %.1f; deck box unchanged: %s' % (math.degrees(jm.rotationValue), b0 == b1))
        log('done in %.0f s; timeline %d; rigid groups %d; joints %d' % (time.time() - t0, d.timeline.count, r.rigidGroups.count, r.asBuiltJoints.count))
    except Exception:
        log('FAILED:\n' + traceback.format_exc()[-1500:])
    return '\n'.join(out)
