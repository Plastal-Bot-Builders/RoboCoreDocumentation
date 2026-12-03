"""Stage 10 rev 3 (Fred, 2026-10-31): lift servo moved 3 mm towards the right (drive) joint; links slimmed.

* Lift servo, horn, horn screws, horn centre screw, cradle tab screws: +3 mm in x (proxy transforms + snapshot).
* Cradle: U-plate / tab pilots / gusset window planes +3 mm; base block right edge 6.75 -> 9.75 (left edge and the
  two M3 holes stay, so the tray-copy pilot holes are unchanged).
* Drive hub rebuilt 3 mm shorter: lever x 18.8..22.8 (0.7 to the upright), horn screws in d4.4 x 1.7 counterbores.
* All four links (Lift arm L/R, Lift link L/R): lugs r 6.0 -> 5.5, bars 9 -> 8 mm wide (in-plane clearance at the
  -50 deg floor pose 0.38 -> ~1.4 mm; links would now touch only at ~-55.6 deg, after the jaws reach the floor).
Exec after s10_build.py and s10_rev2.py in the same namespace.
"""
import math
import adsk.core
import adsk.fusion

DX = 3.0


def build_hub3(parent, dx):
    c = new_part(parent, 'Stage 10 Lift drive hub (PETG; servo horn -> R bearing -> arm R)')
    x0 = 15.8 + dx
    s = Sk(c, 'x', x0, 'Stage 10 hub sk: horn lever')
    s.poly([LN1(*p) for p in chamf([(0, -4.0), (16.0, -4.0), (16.0, 4.0), (0, 4.0)], 1.5)])
    s.circle(*P1, 5.5)
    s.extrude(x0 + 4.0, FO.NewBodyFeatureOperation, name='Stage 10 hub: horn lever (x %.1f..%.1f)' % (x0, x0 + 4))
    body0(c).name = 'Lift drive hub'
    s = Sk(c, 'x', x0 + 3.9, 'Stage 10 hub sk: journal + key')
    s.circle(*P1, 2.5)
    s.extrude(31.9, FO.JoinFeatureOperation, body0(c), 'Stage 10 hub: d5.0 journal (R bearing) + key to x 31.9')
    s = Sk(c, 'x', 28.0, 'Stage 10 hub sk: D flat')
    s.poly([LN1(*p) for p in [(-3.5, D_FLAT), (3.5, D_FLAT), (3.5, 3.5), (-3.5, 3.5)]])
    s.extrude(32.0, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: D flat at 2.0 (x 28..32)')
    s = Sk(c, 'x', 31.9, 'Stage 10 hub sk: retaining pilot')
    s.circle(*P1, 0.85)
    s.extrude(23.9 + dx * 0.5, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: M2 pilot d1.7 (retaining screw)')
    s = Sk(c, 'x', x0 - 0.1, 'Stage 10 hub sk: horn centre screw pocket')
    s.circle(*P1, 2.3)
    s.extrude(x0 + 1.8, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: pocket d4.6 for the horn centre screw head')
    s = Sk(c, 'x', x0 - 0.1, 'Stage 10 hub sk: horn screw holes')
    for r in (9.0, 13.0):
        s.circle(*LN1(r, 0), 1.1)
    s.extrude(x0 + 4.1, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: horn screw holes d2.2')
    s = Sk(c, 'x', x0 + 4.1, 'Stage 10 hub sk: horn screw counterbores')
    for r in (9.0, 13.0):
        s.circle(*LN1(r, 0), 2.2)
    s.extrude(x0 + 4.0 - 1.7, FO.CutFeatureOperation, body0(c), 'Stage 10 hub cut: counterbores d4.4 x 1.7 (horn screw heads)')


def move_points(sk, pick, dmodel):
    """Move the sketch points selected by pick(model_point) by the model-space vector dmodel (mm)."""
    n = 0
    for sp in sk.sketchPoints:
        if sp.connectedEntities is None or sp.connectedEntities.count == 0:
            continue
        mp = sk.sketchToModelSpace(sp.geometry)
        if not pick(mp):
            continue
        tgt = adsk.core.Point3D.create(mp.x + dmodel[0] / 10, mp.y + dmodel[1] / 10, mp.z + dmodel[2] / 10)
        a = sk.modelToSketchSpace(mp); b = sk.modelToSketchSpace(tgt)
        sp.move(a.vectorTo(b))
        n += 1
    return n


def step_e1():
    app, des, root = des_root()
    parent = find_parent(root)
    occs = parent.occurrences
    # links: slimmer bars and lugs
    for prefix, zc in (('Stage 10 Lift arm L', P1[1]), ('Stage 10 Lift arm R', P1[1]),
                       ('Stage 10 Lift link L', P2[1]), ('Stage 10 Lift link R', P2[1])):
        c = next(o.component for o in occs if o.component.name.startswith(prefix))
        sk = next(s for s in c.sketches if s.name.endswith('sk: outline'))
        sk.isComputeDeferred = True
        for ci in sk.sketchCurves.sketchCircles:
            ci.radius = 0.55
        up = move_points(sk, lambda mp: abs(mp.z * 10 - (zc + 4.5)) < 0.05, (0, 0, -0.5))
        dn = move_points(sk, lambda mp: abs(mp.z * 10 - (zc - 4.5)) < 0.05, (0, 0, 0.5))
        sk.isComputeDeferred = False
        print('%-22s points moved %d/%d, volume %.3f cm3, bodies %d' % (prefix, up, dn, c.bRepBodies.item(0).volume, c.bRepBodies.count))
    # cradle: tab plate planes +DX, base block right edge +DX
    cr = next(o.component for o in occs if o.component.name.startswith('Stage 10 Lift servo cradle'))
    sg = axis_sign(cr, 'x')
    for pname in ('Stage 10 cradle sk: U-plate (servo tabs) (plane)', 'Stage 10 cradle sk: tab pilots (plane)',
                  'Stage 10 cradle sk: gusset window (plane)'):
        pl = cr.constructionPlanes.itemByName(pname)
        prm = pl.definition.offset
        prm.value = prm.value + DX / 10.0 * sg
    sk = cr.sketches.itemByName('Stage 10 cradle sk: base block')
    sk.isComputeDeferred = True
    nb = move_points(sk, lambda mp: mp.x * 10 - XC > 5.0, (DX, 0, 0))
    sk.isComputeDeferred = False
    bb = cr.bRepBodies.item(0).boundingBox
    print('cradle: base points moved %d, volume %.3f cm3, bodies %d, x %.2f..%.2f' % (nb, cr.bRepBodies.item(0).volume,
          cr.bRepBodies.count, bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC))
    # drive hub: rebuild shorter
    old = next(o for o in occs if o.component.name.startswith('Stage 10 Lift drive hub'))
    old.deleteMe()
    build_hub3(parent, DX)
    tl = des.timeline
    bad = [tl.item(i).name for i in range(2300, tl.count)
           if tl.item(i).healthState not in (adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState, 5)]
    print('timeline', tl.count, 'unhealthy since 2300:', bad)
    report(parent)


def step_e2():
    app, des, root = des_root()
    po = next(o for o in root.occurrences if o.component.name == PARENT_NAME)
    occs = po.component.occurrences
    moved = []
    for o in occs:
        cn = o.component.name
        bb = o.boundingBox
        xc = (bb.minPoint.x + bb.maxPoint.x) * 5 - XC
        yc = (bb.minPoint.y + bb.maxPoint.y) * 5
        dx = None
        if o.name == 'MG90S:3':
            dx = DX
        elif cn.startswith('Shoulder horn') and yc < 100:
            dx = DX
        elif 'M2x4' in cn and yc < 100:                                   # lift horn centre screw
            dx = DX
        elif 'M2x6' in cn and yc < 100 and 10 < xc < 25:                  # horn screws: heads drop into the 1.7 counterbores
            dx = DX - 1.7
        elif 'M2x6' in cn and yc < 100 and xc < 10:                       # cradle tab screws
            dx = DX
        if dx is None:
            continue
        p = o.createForAssemblyContext(po)
        m = p.transform2.copy(); t = m.translation; t.x += dx / 10.0; m.translation = t
        p.transform2 = m
        moved.append(p)
    des.snapshots.add()
    for p in moved:
        bb = p.boundingBox
        print('%-50s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (p.name[:50], bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC,
              bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
    print('moved', len(moved))
