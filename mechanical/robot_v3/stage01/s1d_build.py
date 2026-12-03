import sys, importlib, traceback, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
ST = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/stage01'
for p in (V2F, ST):
    if p not in sys.path: sys.path.insert(0, p)
CELL_X, CELL_Z = (-19.8, 0.0, 19.8), 24.7
SCREWS_FLOOR = [(-18.0, -67.5), (18.0, -67.5), (-18.0, 12.5), (18.0, 12.5)]
BR_Y, BR_HOLES = (-32.0, -28.0), ((-33.0, 44.5), (-25.0, 44.5))
def run(context):
    app = adsk.core.Application.get(); mm = app.measureManager
    import rc_lib as L
    doc = next(app.documents.item(i) for i in range(app.documents.count) if app.documents.item(i).name.startswith('RoboCore V3 Robot'))
    doc.activate(); des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    out = ['start: version %s timeline %d' % (doc.dataFile.versionNumber, des.timeline.count)]
    if L.find_occurrence('Battery cassette') is not None:
        try: doc.save('Stage 01D checkpoint: before replacing the snap-fit cassette by the screw-mounted cradle'); out.append('checkpoint saved')
        except Exception as e: out.append('checkpoint: %s' % str(e)[:60])
    tray = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('Tray')); tc = tray.component
    removed = []
    try:
        for nm in ('Battery cassette', 'Cassette retainer', 'Cells 18650 (reference)', 'Bridge peg', 'Upper bridge'):
            L.delete_component(nm); removed.append('component ' + nm)
        # tray features of the superseded design (mine, at the end of the timeline): contact blocks/pockets/reliefs, peg holes
        tl = des.timeline
        for k in range(tl.count - 1, -1, -1):
            e = tl.item(k).entity
            try: nm = e.name
            except Exception: continue
            if nm.startswith(('Stage 01C contact', 'Stage 01C cut: bridge peg', 'Stage 01C bridge peg holes', 'Stage 01D')):
                try: e.deleteMe(); removed.append(nm)
                except Exception as ex: removed.append('FAILED %s: %s' % (nm, str(ex)[:40]))
        body = tc.bRepBodies.item(0); B = [body]
        out.append('tray after removals: bodies %d volume %.3f cm3' % (tc.bRepBodies.count, body.volume))
        # cradle screw holes through the floor, countersunk from below (M3 flat head)
        for (hx, hy) in SCREWS_FLOOR:
            L.cyl_z(tc, [(hx, hy)], 3.4, 9.5, 15.5, L.CUT, B, 'Stage 01D cradle screw hole')
            body = tc.bRepBodies.item(0); B = [body]
            edges = L.edges_where(body, lambda x, y, z, hx=hx, hy=hy: abs(z - 10.5) < 0.05 and abs(math.hypot(x - hx, y - hy) - 1.7) < 0.1)
            if edges: L.chamfer(tc, edges, 1.6, 'Stage 01D countersink')
        body = tc.bRepBodies.item(0); B = [body]
        # bridge screw holes through both motor walls (M3 clearance)
        for s in (-1, 1):
            xa = s * 33.7
            sk = L.sketch(tc, L.plane_yz(tc, xa), 'Stage 01D bridge screw holes %s' % ('R' if s > 0 else 'L'))
            for (hy, hz) in BR_HOLES: L.circle(sk, xa, hy, hz, 3.4)
            L.done(sk); L.extrude(tc, sk, L.all_profiles(sk), 5.0, L.CUT, (s, 0, 0), B, 'Stage 01D cut: bridge screw holes %s' % ('R' if s > 0 else 'L'))
        body = tc.bRepBodies.item(0)
        out.append('tray with the new holes: bodies %d volume %.3f cm3' % (tc.bRepBodies.count, body.volume))
        # ---------------- blue cells: copies of the holder's Battery18650 bodies at the measured positions ----------------
        holder = next(root.occurrences.item(i) for i in range(root.occurrences.count) if root.occurrences.item(i).name.startswith('BatteryHolder'))
        tbm = adsk.fusion.TemporaryBRepManager.get()
        oc = L.new_component('Battery cells (blue, from BatteryHolder3S)'); cc = oc.component
        k = 0
        for q in range(holder.childOccurrences.count):
            ch = holder.childOccurrences.item(q)
            if not ch.name.startswith('Battery18650'): continue
            nb0 = ch.component.bRepBodies.item(0); pb = nb0.createForAssemblyContext(ch); bb = pb.boundingBox
            cx0, cy0 = (bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.y + bb.maxPoint.y) / 2; zmin, zmax = bb.minPoint.z, bb.maxPoint.z
            def solid(z): return pb.pointContainment(adsk.core.Point3D.create(cx0 + 0.6, cy0, z)) == adsk.fusion.PointContainment.PointInsidePointContainment
            nipple_at_max = not solid(zmax - 0.03) and solid(zmin + 0.03)
            cp = tbm.copy(pb)
            rot = adsk.core.Matrix3D.create(); rot.setToRotation(math.radians(-90 if nipple_at_max else 90), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, 0))
            tbm.transform(cp, rot); b2 = cp.boundingBox
            tr = adsk.core.Matrix3D.create(); tr.translation = adsk.core.Vector3D.create(CELL_X[k] / 10 - (b2.minPoint.x + b2.maxPoint.x) / 2, -6.05 - b2.minPoint.y, CELL_Z / 10 - (b2.minPoint.z + b2.maxPoint.z) / 2)
            tbm.transform(cp, tr)
            bf = cc.features.baseFeatures.add(); bf.startEdit(); nb = cc.bRepBodies.add(cp, bf); bf.finishEdit()
            nb = cc.bRepBodies.item(cc.bRepBodies.count - 1); nb.name = 'Cell %d (Battery18650, %s)' % (k + 1, 'nipple to +y' if nipple_at_max else 'nipple to +y (flipped)')
            try: nb.appearance = nb0.appearance
            except Exception: pass
            b3 = nb.boundingBox
            out.append('cell %d: native length %.1f, nipple at z%s; placed x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (k + 1, (zmax - zmin) * 10, 'max' if nipple_at_max else 'min', b3.minPoint.x*10, b3.maxPoint.x*10, b3.minPoint.y*10, b3.maxPoint.y*10, b3.minPoint.z*10, b3.maxPoint.z*10))
            k += 1
        # ---------------- cradle: flush plate in the opening, two saddle ribs, end plates on the floor with contact walls and screw bosses ----------------
        L.delete_component('Battery cradle')
        occ = L.new_component('Battery cradle'); c = occ.component
        def K(): return [max((c.bRepBodies.item(q) for q in range(c.bRepBodies.count)), key=lambda b: b.volume)]
        L.box(c, -29.0, -61.3, 11.0, 29.0, 6.3, 13.5, L.NEW, None, 'Base plate')
        for cx in CELL_X: L.box(c, cx - 7.0, -40.0, 10.5, cx + 7.0, -8.0, 14.0, L.CUT, K(), 'Lightening window')
        for (ry0, ry1) in ((-52.0, -44.0), (-4.0, 4.0)): L.box(c, -29.0, ry0, 13.4, 29.0, ry1, 20.0, L.JOIN, K(), 'Saddle rib')
        for s in (-1, 1): L.box(c, min(s * 27.0, s * 29.0), -61.3, 13.4, max(s * 27.0, s * 29.0), 6.3, 18.5, L.JOIN, K(), 'Side rail')
        for (ey0, ey1) in ((-61.3, -59.0), (4.0, 6.3)): L.box(c, -29.0, ey0, 13.4, 29.0, ey1, 15.5, L.JOIN, K(), 'End bar')
        for cx in CELL_X:
            sk = L.sketch(c, L.plane_xz(c, -61.4), 'Scallop'); L.circle(sk, cx, -61.4, CELL_Z, 18.4); L.done(sk)
            L.extrude(c, sk, L.all_profiles(sk), 67.8, L.CUT, (0, 1, 0), K(), 'Scallop')
        for (py0, py1, wy0, wy1, sy0, sy1) in ((-73.0, -60.8, -73.0, -70.0, -71.7, -70.7), (4.3, 18.7, 15.7, 18.7, 15.7, 16.7)):
            L.box(c, -28.0, py0, 14.5, 28.0, py1, 17.0, L.JOIN, K(), 'End plate (on the floor)')
            L.box(c, -27.0, wy0, 16.9, 27.0, wy1, 34.0, L.JOIN, K(), 'Contact wall')
            for cx in CELL_X: L.box(c, cx - 3.6, sy0, 16.0, cx + 3.6, sy1, 34.5, L.CUT, K(), 'Contact slot')
        for (hx, hy) in SCREWS_FLOOR:
            L.cyl_z(c, [(hx, hy)], 7.0, 16.9, 21.0, L.JOIN, K(), 'Screw boss')
            L.cyl_z(c, [(hx, hy)], 2.5, 14.0, 21.5, L.CUT, K(), 'M3 pilot (thread-forming)')
        for cx in CELL_X:
            for s in (-1, 1):
                L.box(c, cx + s * 5.0 - 1.0, -61.7, 15.4, cx + s * 5.0 + 1.0, -60.5, 31.0, L.JOIN, K(), 'Axial lug rear')
                L.box(c, cx + s * 5.0 - 1.0, 4.5, 15.4, cx + s * 5.0 + 1.0, 5.7, 31.0, L.JOIN, K(), 'Axial lug front')
        cb = K()[0]; cb.name = 'Battery cradle'
        out.append('cradle: bodies %d, %.2f cm3 (%.1f g), faces %d' % (c.bRepBodies.count, cb.volume, cb.volume * 1.27, cb.faces.count))
        # ---------------- bridge: low bar with hold-down scallops, raised end pads with M3 pilots (screws from outside) ----------------
        ob = L.new_component('Upper bridge'); bc = ob.component
        def KB(): return [max((bc.bRepBodies.item(q) for q in range(bc.bRepBodies.count)), key=lambda b: b.volume)]
        L.box(bc, -34.0, BR_Y[0], 33.0, 34.0, BR_Y[1], 41.0, L.NEW, None, 'Bar')
        for s in (-1, 1): L.box(bc, min(s * 28.0, s * 34.0), -36.0, 33.0, max(s * 28.0, s * 34.0), -24.0, 48.0, L.JOIN, KB(), 'End pad')
        for cx in CELL_X:
            sk = L.sketch(bc, L.plane_xz(bc, -37.0), 'Hold-down scallop'); L.circle(sk, cx, -37.0, CELL_Z, 18.6); L.done(sk)
            L.extrude(bc, sk, L.all_profiles(sk), 14.0, L.CUT, (0, 1, 0), KB(), 'Hold-down scallop')
        L.box(bc, -20.0, BR_Y[0] - 0.5, 36.0, 20.0, BR_Y[1] + 0.5, 38.5, L.CUT, KB(), 'Cable-tie slot')
        for s in (-1, 1):
            xa = s * 33.5
            sk = L.sketch(bc, L.plane_yz(bc, xa), 'M3 pilots'); 
            for (hy, hz) in BR_HOLES: L.circle(sk, xa, hy, hz, 2.5)
            L.done(sk); L.extrude(bc, sk, L.all_profiles(sk), 6.0, L.CUT, (-s, 0, 0), KB(), 'M3 pilots (thread-forming)')
        bb_ = KB()[0]; bb_.name = 'Upper bridge'
        out.append('bridge: bodies %d, %.2f cm3 (%.1f g)' % (bc.bRepBodies.count, bb_.volume, bb_.volume * 1.27))
    except Exception:
        out.append('FAILED:\n' + traceback.format_exc()[-900:]); out.append('removed so far: %s' % removed); print('\n'.join(out)); return
    out.append('removed: %s' % removed)
    try: doc.save('Stage 01D: snap-fit cassette replaced by a screw-mounted cradle; blue cells placed; contact walls on the cradle; bridge rebuilt with hold-down scallops and M3 pads'); out.append('saved version %s' % doc.dataFile.versionNumber)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('timeline %d' % des.timeline.count)
    print('\n'.join(out))
