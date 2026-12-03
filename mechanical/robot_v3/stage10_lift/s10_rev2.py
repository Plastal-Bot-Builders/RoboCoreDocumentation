"""Stage 10 rev 2 (Fred, 2026-10-31): driven arm moved OUTSIDE the uprights so it matches the follower links.

Replaces the inside yoke + shoulder sleeve + M2x20 with: two plain outer links "Lift arm L/R (driven)" in the same plane
as the followers (xr +-28..32), and a printed "Lift drive hub": lever screwed to the servo horn (inside), d5 journal
through the right MR85ZZ, D-key into Lift arm R, retained by M2x6 + DIN 9021 washer. Left arm runs on the 5x10 dowel in
the left bearing. Head: right H1 spacer boss removed, H1 screws now from outside like H2.
Exec after s10_build.py in the same namespace (runner does both).
"""
import math
import os
import adsk.core
import adsk.fusion

D_FLAT = 2.0                     # D-key: d5.0 with a flat at 2.0 from the axis (link hole: r 2.55, flat 2.05)


def build_arm(parent, sg):
    side = 'R' if sg > 0 else 'L'
    c = new_part(parent, 'Stage 10 Lift arm %s (driven, PETG)' % side)
    x0, x1 = (28.0, 32.0) if sg > 0 else (-28.0, -32.0)
    s = Sk(c, 'x', x0, 'Stage 10 arm %s sk: outline' % side)
    s.poly([LN1(*p) for p in [(2, -4.5), (64, -4.5), (64, 4.5), (2, 4.5)]])
    s.circle(*P1, 6.0)
    s.circle(*H1, 6.0)
    s.extrude(x1, FO.NewBodyFeatureOperation, name='Stage 10 arm %s: plate' % side)
    body0(c).name = 'Lift arm %s' % side
    s = Sk(c, 'x', x0, 'Stage 10 arm %s sk: pivots + window' % side)
    s.circle(*H1, 1.65)
    s.poly([LN1(*p) for p in chamf(hexslot(12, 54, -1.8, 1.8), 0.6)])
    if sg < 0:
        s.circle(*P1, 2.45)                                  # dowel press bore d4.9
        what = 'dowel press bore d4.9'
    else:
        r = 2.55; ff = 2.05; a0 = math.asin(ff / r)
        pts = []
        for i in range(25):                                  # big arc from the flat's left end round the bottom
            a = (math.pi - a0) + (2 * math.pi - (math.pi - 2 * a0)) * i / 24.0
            pts.append(LN1(r * math.cos(a), r * math.sin(a)))
        s.poly(pts)
        what = 'D-hole r2.55 flat 2.05 (drive hub key)'
    s.cut_through(8, body0(c), 'Stage 10 arm %s cut: H1 pivot d3.3 + window + %s' % (side, what))


def build_hub(parent):
    c = new_part(parent, 'Stage 10 Lift drive hub (PETG; servo horn -> R bearing -> arm R)')
    s = Sk(c, 'x', 15.8, 'Stage 10 hub sk: horn lever')
    s.poly([LN1(*p) for p in chamf([(0, -4.0), (16.0, -4.0), (16.0, 4.0), (0, 4.0)], 1.5)])
    s.circle(*P1, 5.5)
    s.extrude(19.8, FO.NewBodyFeatureOperation, name='Stage 10 hub: horn lever (x 15.8..19.8)')
    body0(c).name = 'Lift drive hub'
    s = Sk(c, 'x', 19.7, 'Stage 10 hub sk: journal + key')
    s.circle(*P1, 2.5)
    s.extrude(31.9, FO.JoinFeatureOperation, body0(c), 'Stage 10 hub: d5.0 journal (R bearing) + key to x 31.9')
    s = Sk(c, 'x', 28.0, 'Stage 10 hub sk: D flat')
    s.poly([LN1(*p) for p in [(-3.5, D_FLAT), (3.5, D_FLAT), (3.5, 3.5), (-3.5, 3.5)]])
    s.extrude(32.0, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: D flat at 2.0 (x 28..32)')
    s = Sk(c, 'x', 31.9, 'Stage 10 hub sk: retaining pilot')
    s.circle(*P1, 0.85)
    s.extrude(23.9, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: M2 pilot d1.7 x 8 (retaining screw)')
    s = Sk(c, 'x', 15.7, 'Stage 10 hub sk: horn centre screw pocket')
    s.circle(*P1, 2.3)
    s.extrude(17.6, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: pocket d4.6 for the horn centre screw head')
    s = Sk(c, 'x', 15.7, 'Stage 10 hub sk: horn screw holes')
    for r in (9.0, 13.0):
        s.circle(*LN1(r, 0), 1.1)
    s.extrude(19.9, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: horn screw holes d2.2')


def step_d1():
    app, des, root = des_root()
    parent = find_parent(root)
    occs = parent.occurrences
    gone = []
    for o in list(occs):
        nm = o.component.name
        if nm.startswith('Stage 10 Lift arm (driven yoke') or nm.startswith('Shoulder sleeve R') or 'M2x20' in nm \
                or nm.startswith('Screw ISO 7380 M3x18'):
            gone.append(o.name)
            o.deleteMe()
    print('deleted occurrences:', gone)
    head = next(o.component for o in occs if o.component.name.startswith('Stage 10 Gripper head'))
    f = head.features.extrudeFeatures.itemByName('Stage 10 head: right H1 spacer boss')
    if f:
        f.deleteMe()
    sk = head.sketches.itemByName('Stage 10 head sk: right H1 boss')
    if sk:
        sk.deleteMe()
    pl = head.constructionPlanes.itemByName('Stage 10 head sk: right H1 boss (plane)')
    if pl:
        pl.deleteMe()
    print('head: right H1 boss removed, volume now %.2f cm3' % head.bRepBodies.item(0).volume)
    build_arm(parent, -1)
    build_arm(parent, +1)
    build_hub(parent)
    report(parent)


def step_d2():
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT_NAME)
    parent = po.component
    occs = parent.occurrences

    def comp(prefix):
        return next(o.component for o in occs if o.component.name.startswith(prefix))

    def find(prefix, near):
        best, bd = None, 1e9
        for o in occs:
            if not o.component.name.startswith(prefix):
                continue
            bb = o.boundingBox
            c = ((bb.minPoint.x + bb.maxPoint.x) * 5 - XC, (bb.minPoint.y + bb.maxPoint.y) * 5, (bb.minPoint.z + bb.maxPoint.z) * 5)
            d = sum((c[i] - near[i]) ** 2 for i in range(3))
            if d < bd:
                best, bd = o, d
        return best.createForAssemblyContext(po), math.sqrt(bd)
    m14 = comp('Screw ISO 7380 M3x14')
    m2x6 = comp('Screw ISO 7045 M2x6')
    m2x4 = comp('Screw ISO 7045 M2x4')
    wname = 'Washer DIN 9021 M2 (STEP; Stage 10: drive hub retaining screw)'
    wo = next((o for o in occs if o.component.name == wname), None)
    if wo is None:
        before = set(o.name for o in occs)
        opts = app.importManager.createSTEPImportOptions(os.path.join(STEP_DIR, 'Washer_DIN9021_M2.step'))
        try:
            app.importManager.importToTarget(opts, parent)
        except RuntimeError as e:
            if 'results' not in str(e):
                raise
        wo = [o for o in occs if o.name not in before][0]
        wo.component.name = wname
    wcomp = wo.component
    added = [occs.addExistingComponent(m14, frame(32.0, H1[0], H1[1], (1, 0, 0))),
             occs.addExistingComponent(m2x4, frame(15.55, P1[0], P1[1], (1, 0, 0))),
             occs.addExistingComponent(m2x6, frame(32.8, P1[0], P1[1], (1, 0, 0))),
             occs.addExistingComponent(wcomp, frame(32.0, P1[0], P1[1], (1, 0, 0)))]
    wo.deleteMe()
    moves = []
    p, d = find('Dowel ISO 2338', (-23.5, P1[0], P1[1]))
    moves.append((p, frame(-32.0, P1[0], P1[1], (1, 0, 0)), 'dowel', d))
    p, d = find('Screw ISO 7380 M3x14', (-21.4, H1[0], H1[1]))
    moves.append((p, frame(-32.0, H1[0], H1[1], (-1, 0, 0)), 'H1 screw L', d))
    p, d = find('Nut ISO 10511', (-17.0, H1[0], H1[1]))
    moves.append((p, frame(-23.6, H1[0], H1[1], (1, 0, 0)), 'H1 nyloc L', d))
    p, d = find('Nut ISO 10511', (13.8, H1[0], H1[1]))
    moves.append((p, frame(23.6, H1[0], H1[1], (-1, 0, 0)), 'H1 nyloc R', d))
    for p, m, what, d in moves:
        if d > 3.0:
            print('could not identify %s (nearest %.1f mm) - left as is' % (what, d))
            continue
        p.transform2 = m
    des.snapshots.add()
    for p, m, what, d in moves:
        bb = p.boundingBox
        print('%-12s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (what, bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC,
              bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
    for o in added:
        bb = o.boundingBox
        print('%-48s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (o.component.name[:48], bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC,
              bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
