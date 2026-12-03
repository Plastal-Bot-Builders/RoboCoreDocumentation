"""RoboCore V3 - Stage 10: servo lift (parallel four-bar) + geared gripper on Fred's tray copy.

Target: component "Ultrasonic housing(Mirror)" (the visible tray copy, body "Ultrasonic housing"), centred at world x -225.6.
All Stage 10 parts are new components inside "Stage 10 Lift + gripper (tray copy)", built at the theta = 0 pose
(lift links horizontal). Coordinates in mm; xr = x relative to the tray-copy centre, y forward, z up (ground z 0).
Append-only: the tray copy only gets two cut features (step_a). Run one step per call; save after each.
"""
import math
import os
import adsk.core
import adsk.fusion

XC = -225.6                      # world x of the tray-copy centreline (mm)
P1 = (64.0, 77.0)                # driven pivot (existing d5.3 bores + MR85ZZ pockets), axis along x
P2 = (64.9, 59.0)                # follower pivot (new d3.4 holes in the upright front columns)
L = 66.0                         # link length, both links (parallelogram)
H1 = (P1[0] + L, P1[1])          # head pivots at theta = 0
H2 = (P2[0] + L, P2[1])
JAW_Y = 19.0                     # jaw pivot y' (head frame, from H1)
JAW_X = 10.0                     # jaw pivots at xr +-10 (gear m1.25 z16, centre distance 20)
STEP_DIR = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot_v3/hardware/step'
PARENT_NAME = 'Stage 10 Lift + gripper (tray copy)'

VI = adsk.core.ValueInput.createByReal
FO = adsk.fusion.FeatureOperations


def des_root():
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    return app, des, des.rootComponent


def P(xr, y, z):
    return adsk.core.Point3D.create((XC + xr) / 10.0, y / 10.0, z / 10.0)


def LN1(s, n):                   # driven-link frame -> (y, z)
    return (P1[0] + s, P1[1] + n)


def LN2(s, n):                   # follower-link frame -> (y, z)
    return (P2[0] + s, P2[1] + n)


def HD(yp, zp):                  # head frame (origin H1) -> (y, z)
    return (H1[0] + yp, H1[1] + zp)


def chamf(pts, c):
    out = []
    n = len(pts)
    for i in range(n):
        p, a, b = pts[i], pts[i - 1], pts[(i + 1) % n]
        da = (a[0] - p[0], a[1] - p[1]); db = (b[0] - p[0], b[1] - p[1])
        la = math.hypot(*da); lb = math.hypot(*db)
        cc = min(c, la * 0.4, lb * 0.4)
        out.append((p[0] + da[0] / la * cc, p[1] + da[1] / la * cc))
        out.append((p[0] + db[0] / lb * cc, p[1] + db[1] / lb * cc))
    return out


def hexslot(s0, s1, nlo, nhi):
    nm = (nlo + nhi) / 2.0; t = (nhi - nlo) / 2.0
    return [(s0, nm), (s0 + t, nlo), (s1 - t, nlo), (s1, nm), (s1 - t, nhi), (s0 + t, nhi)]


# ---------------------------------------------------------------- sketch / feature helpers
AXIS_PLANE = {'x': 'yZConstructionPlane', 'y': 'xZConstructionPlane', 'z': 'xYConstructionPlane'}
AXIS_IDX = {'x': 0, 'y': 1, 'z': 2}


def axis_sign(comp, axis):
    n = getattr(comp, AXIS_PLANE[axis]).geometry.normal
    v = (n.x, n.y, n.z)[AXIS_IDX[axis]]
    return 1.0 if v > 0 else -1.0


def plane(comp, axis, coord_mm, name):
    """Construction plane normal to world axis at world coordinate coord_mm (x given as xr)."""
    base = getattr(comp, AXIS_PLANE[axis])
    w = (XC + coord_mm) if axis == 'x' else coord_mm
    pi = comp.constructionPlanes.createInput()
    pi.setByOffset(base, VI(w / 10.0 * axis_sign(comp, axis)))
    pl = comp.constructionPlanes.add(pi)
    pl.name = name
    pl.isLightBulbOn = False
    return pl


class Sk:
    def __init__(self, comp, axis, coord, name):
        self.comp, self.axis, self.coord = comp, axis, coord
        self.pl = plane(comp, axis, coord, name + ' (plane)')
        self.sk = comp.sketches.add(self.pl)
        self.sk.name = name
        self.sk.isComputeDeferred = True

    def p3(self, a, b):
        if self.axis == 'x':
            return P(self.coord, a, b)          # (y, z)
        if self.axis == 'z':
            return P(a, b, self.coord)          # (xr, y)
        return P(a, self.coord, b)              # (xr, z)

    def poly(self, pts):
        sp = [self.sk.modelToSketchSpace(self.p3(*p)) for p in pts]
        lines = self.sk.sketchCurves.sketchLines
        first = lines.addByTwoPoints(sp[0], sp[1]); prev = first
        for q in sp[2:]:
            prev = lines.addByTwoPoints(prev.endSketchPoint, q)
        lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)

    def circle(self, a, b, r):
        self.sk.sketchCurves.sketchCircles.addByCenterRadius(self.sk.modelToSketchSpace(self.p3(a, b)), r / 10.0)

    def done(self):
        self.sk.isComputeDeferred = False
        return self

    def profiles(self):
        oc = adsk.core.ObjectCollection.create()
        for pr in self.sk.profiles:
            oc.add(pr)
        return oc

    def extrude(self, to_coord, op, body=None, name=None):
        self.done()
        comp = self.comp
        ei = comp.features.extrudeFeatures.createInput(self.profiles(), op)
        ei.setDistanceExtent(False, VI((to_coord - self.coord) / 10.0 * axis_sign(comp, self.axis)))
        if body is not None:
            ei.participantBodies = [body]
        f = comp.features.extrudeFeatures.add(ei)
        if name:
            f.name = name
        return f

    def cut_through(self, half_mm, body, name):
        self.done()
        comp = self.comp
        ei = comp.features.extrudeFeatures.createInput(self.profiles(), FO.CutFeatureOperation)
        ei.setSymmetricExtent(VI(2 * half_mm / 10.0), True)
        ei.participantBodies = [body]
        f = comp.features.extrudeFeatures.add(ei)
        f.name = name
        return f


def new_part(parent, name):
    occ = parent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ.component


def body0(comp):
    return comp.bRepBodies.item(0)


def find_parent(root):
    for o in root.occurrences:
        if o.component.name == PARENT_NAME:
            return o.component
    raise RuntimeError('Stage 10 parent component not found')


def tray_occ(root):
    for o in root.occurrences:
        if o.name.startswith('Ultrasonic housing(Mirror)'):
            return o
    raise RuntimeError('tray copy occurrence not found')


# ---------------------------------------------------------------- step A: two cuts on the tray copy
def step_a():
    app, des, root = des_root()
    occ = tray_occ(root)
    comp = occ.component
    body = comp.bRepBodies.item(0)
    v0 = body.volume * 1000
    inv = occ.transform2.copy(); inv.invert()

    def C(xr, y, z):
        p = P(xr, y, z); p.transformBy(inv); return p

    sk = comp.sketches.add(comp.yZConstructionPlane)
    sk.name = 'Stage 10a sk: lift follower pivots d3.4 at (y 64.9, z 59)'
    sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(C(0, P2[0], P2[1])), 0.17)
    ei = comp.features.extrudeFeatures.createInput(sk.profiles.item(0), FO.CutFeatureOperation)
    ei.setSymmetricExtent(VI(7.0), True)
    ei.participantBodies = [body]
    f = comp.features.extrudeFeatures.add(ei)
    f.name = 'Stage 10a cut: lift follower pivot holes d3.4 (both uprights, M3x14 + nyloc)'
    body = comp.bRepBodies.item(0); v1 = body.volume * 1000

    zc = C(0, 52.0, 64.73).z
    pi = comp.constructionPlanes.createInput(); pi.setByOffset(comp.xYConstructionPlane, VI(zc))
    pl = comp.constructionPlanes.add(pi)
    pl.name = 'Stage 10a plane: platform top z 64.73'; pl.isLightBulbOn = False
    sk2 = comp.sketches.add(pl)
    sk2.name = 'Stage 10a sk: lift cradle pilots d2.5'
    for xr in (-13.0, -4.0):
        sk2.sketchCurves.sketchCircles.addByCenterRadius(sk2.modelToSketchSpace(C(xr, 52.0, 64.73)), 0.125)
    oc = adsk.core.ObjectCollection.create()
    for pr in sk2.profiles:
        oc.add(pr)
    wn = pl.geometry.normal.copy(); wn.transformBy(occ.transform2)
    ei = comp.features.extrudeFeatures.createInput(oc, FO.CutFeatureOperation)
    ei.setDistanceExtent(False, VI(0.8 if wn.z < 0 else -0.8))
    ei.participantBodies = [body]
    f2 = comp.features.extrudeFeatures.add(ei)
    f2.name = 'Stage 10a cut: lift cradle pilot holes d2.5 x 8 (M3x10 thread-forming)'
    body = comp.bRepBodies.item(0); v2 = body.volume * 1000
    pb = occ.bRepBodies.item(0)
    probes = {'P2 hole L': P(-25.5, P2[0], P2[1]), 'P2 hole R': P(25.5, P2[0], P2[1]),
              'pilot -13': P(-13, 52, 60), 'pilot -4': P(-4, 52, 60), 'solid beside pilot': P(-8.5, 52, 60)}
    res = {k: pb.pointContainment(v) for k, v in probes.items()}
    print('vol %.1f -> %.1f (-%.1f, expect 72.6) -> %.1f (-%.1f, expect 78.5)' % (v0, v1, v0 - v1, v2, v1 - v2))
    print('containment (0 inside, 2 outside):', res)


# ---------------------------------------------------------------- step B1: cradle, yoke, follower links
def build_cradle(parent):
    c = new_part(parent, 'Stage 10 Lift servo cradle (PETG)')
    s = Sk(c, 'z', 64.75, 'Stage 10 cradle sk: base block')
    s.poly(chamf([(-18.0, 47.6), (6.75, 47.6), (6.75, 56.3), (-18.0, 56.3)], 1.0))
    s.extrude(70.75, FO.NewBodyFeatureOperation, name='Stage 10 cradle: base block on the platform top')
    b = body0(c); b.name = 'Lift servo cradle'
    s = Sk(c, 'x', 2.75, 'Stage 10 cradle sk: U-plate (servo tabs)')
    s.poly([(40.4, 64.75), (60.0, 64.75), (70.31, 55.0), (70.31, 52.05), (76.4, 52.05), (76.4, 84.0), (74.9, 85.5),
            (70.31, 85.5), (70.31, 70.7), (46.71, 70.7), (46.71, 85.5), (41.9, 85.5), (40.4, 84.0)])
    s.extrude(6.75, FO.JoinFeatureOperation, body0(c), 'Stage 10 cradle: U-plate, front post on the housing top')
    s = Sk(c, 'z', 64.75, 'Stage 10 cradle sk: M3 holes')
    for xr in (-13.0, -4.0):
        s.circle(xr, 52.0, 1.7)
    s.extrude(70.8, FO.CutFeatureOperation, body0(c), 'Stage 10 cradle cut: M3 clearance d3.4')
    s = Sk(c, 'z', 67.0, 'Stage 10 cradle sk: M3 counterbores')
    for xr in (-13.0, -4.0):
        s.circle(xr, 52.0, 3.2)
    s.extrude(70.8, FO.CutFeatureOperation, body0(c), 'Stage 10 cradle cut: counterbores d6.4 for M3x10 button')
    s = Sk(c, 'x', 2.75, 'Stage 10 cradle sk: tab pilots')
    for y in (44.5, 72.5):
        s.circle(y, 77.0, 0.85)
    s.extrude(6.8, FO.CutFeatureOperation, body0(c), 'Stage 10 cradle cut: M2 thread-forming pilots d1.7 (servo tabs)')
    s = Sk(c, 'x', 2.75, 'Stage 10 cradle sk: gusset window')
    s.poly(chamf([(62.0, 63.4), (68.9, 63.4), (68.9, 57.2)], 0.8))
    s.extrude(6.8, FO.CutFeatureOperation, body0(c), 'Stage 10 cradle cut: gusset window')


CHEEK = [(2, -5.6), (18, -4.0), (45, -3.0), (63, -5.0), (63, 5.0), (45, 7.0), (18, 7.0), (2, 5.6)]


def build_yoke(parent):
    c = new_part(parent, 'Stage 10 Lift arm (driven yoke, PETG)')
    s = Sk(c, 'x', -19.5, 'Stage 10 yoke sk: cross-member')
    s.poly(chamf([LN1(30, 1.5), LN1(37, 1.5), LN1(37, 7.0), LN1(30, 7.0)], 1.0))
    s.extrude(16.3, FO.NewBodyFeatureOperation, name='Stage 10 yoke: cross-member s 30..37')
    body0(c).name = 'Lift arm (driven yoke)'
    for x0, x1, nm in ((-23.0, -19.0, 'left (dowel) cheek'), (15.8, 19.8, 'right (horn) cheek')):
        s = Sk(c, 'x', x0, 'Stage 10 yoke sk: ' + nm)
        s.poly([LN1(*p) for p in CHEEK])
        s.circle(*P1, 6.5)
        s.circle(*H1, 6.0)
        s.extrude(x1, FO.JoinFeatureOperation, body0(c), 'Stage 10 yoke: ' + nm)
    s = Sk(c, 'x', -23.0, 'Stage 10 yoke sk: dowel bore')
    s.circle(*P1, 2.45)
    s.extrude(-19.0, FO.CutFeatureOperation, body0(c), 'Stage 10 yoke cut: dowel press bore d4.9 (left)')
    s = Sk(c, 'x', 15.8, 'Stage 10 yoke sk: spline screw + horn screws')
    s.circle(*P1, 1.2)
    for r in (9.0, 13.0):
        s.circle(*LN1(r, 0), 1.1)
    s.extrude(19.8, FO.CutFeatureOperation, body0(c), 'Stage 10 yoke cut: M2x20 pass d2.4 + horn screws d2.2 (right)')
    s = Sk(c, 'x', 0.0, 'Stage 10 yoke sk: head pivot + windows')
    s.circle(*H1, 1.65)
    s.poly([LN1(*p) for p in chamf(hexslot(17, 28, -1.0, 4.0), 0.6)])
    s.poly([LN1(*p) for p in chamf(hexslot(40, 58, -0.5, 3.0), 0.6)])
    s.cut_through(30, body0(c), 'Stage 10 yoke cut: H1 pivot d3.3 + cheek windows')


def build_follower(parent, sg):
    side = 'R' if sg > 0 else 'L'
    c = new_part(parent, 'Stage 10 Lift link %s (follower, PETG)' % side)
    x0, x1 = (28.0, 32.0) if sg > 0 else (-28.0, -32.0)
    s = Sk(c, 'x', x0, 'Stage 10 link %s sk: outline' % side)
    s.poly([LN2(*p) for p in [(2, -4.5), (64, -4.5), (64, 4.5), (2, 4.5)]])
    s.circle(*P2, 6.0)
    s.circle(*H2, 6.0)
    s.extrude(x1, FO.NewBodyFeatureOperation, name='Stage 10 link %s: plate' % side)
    body0(c).name = 'Lift link %s' % side
    s = Sk(c, 'x', x0, 'Stage 10 link %s sk: pivots + window' % side)
    s.circle(*P2, 1.65)
    s.circle(*H2, 1.65)
    s.poly([LN2(*p) for p in chamf(hexslot(12, 54, -1.8, 1.8), 0.6)])
    s.cut_through(8, body0(c), 'Stage 10 link %s cut: pivots d3.3 + window' % side)


def step_b1():
    app, des, root = des_root()
    po = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    parent = po.component
    parent.name = PARENT_NAME
    build_cradle(parent)
    build_yoke(parent)
    build_follower(parent, -1)
    build_follower(parent, +1)
    report(parent)


# ---------------------------------------------------------------- step B2: gripper head, jaws, pads
def build_head(parent):
    c = new_part(parent, 'Stage 10 Gripper head (PETG)')
    zt = HD(0, 14.0)[1]
    s = Sk(c, 'z', zt, 'Stage 10 head sk: top plate')
    s.poly([(x, HD(yp, 0)[0]) for x, yp in chamf([(-27.6, -1.0), (27.6, -1.0), (27.6, 15.0), (19.5, 15.0), (19.5, 42.0),
                                                  (2.0, 42.0), (-5.0, 27.0), (-16.0, 27.0), (-16.0, 15.0), (-27.6, 15.0)], 1.5)])
    s.extrude(HD(0, 17.0)[1], FO.NewBodyFeatureOperation, name='Stage 10 head: top plate (servo deck)')
    body0(c).name = 'Gripper head'
    side_pts = chamf([(-6, 0), (-6, 5), (-3, 17), (15, 17), (15, -24), (0.9, -24), (-5.1, -18)], 1.5)
    for x0, x1, nm in ((-27.6, -23.6, 'left'), (23.6, 27.6, 'right')):
        s = Sk(c, 'x', x0, 'Stage 10 head sk: %s side plate' % nm)
        s.poly([HD(*p) for p in side_pts])
        s.circle(*H1, 6.0)
        s.circle(*HD(0.9, -18.0), 6.0)
        s.extrude(x1, FO.JoinFeatureOperation, body0(c), 'Stage 10 head: %s side plate' % nm)
    s = Sk(c, 'x', 20.2, 'Stage 10 head sk: right H1 boss')
    s.circle(*H1, 6.0)
    s.extrude(23.8, FO.JoinFeatureOperation, body0(c), 'Stage 10 head: right H1 spacer boss')
    zb = HD(0, -24.0)[1]
    s = Sk(c, 'z', zb, 'Stage 10 head sk: bottom plate')
    s.poly([(x, HD(yp, 0)[0]) for x, yp in chamf([(-27.6, 6.0), (27.6, 6.0), (27.6, 15.0), (-27.6, 15.0)], 1.5)])
    s.poly([(x, HD(yp, 0)[0]) for x, yp in [(-14.0, 14.0), (14.0, 14.0), (14.0, JAW_Y), (-14.0, JAW_Y)]])
    for sg in (-1, 1):
        s.circle(sg * JAW_X, HD(JAW_Y, 0)[0], 7.0)
    s.extrude(HD(0, -20.5)[1], FO.JoinFeatureOperation, body0(c), 'Stage 10 head: bottom plate (jaw pivots)')
    yb = HD(4.0, 0)[0]
    s = Sk(c, 'y', yb, 'Stage 10 head sk: back wall')
    s.poly([(x, HD(0, zp)[1]) for x, zp in chamf([(-18.4, -21.0), (15.2, -21.0), (15.2, 14.5), (-18.4, 14.5)], 1.0)])
    s.extrude(HD(7.0, 0)[0], FO.JoinFeatureOperation, body0(c), 'Stage 10 head: back wall')
    s = Sk(c, 'z', HD(0, 4.4)[1], 'Stage 10 head sk: left pivot boss')
    s.circle(-JAW_X, HD(JAW_Y, 0)[0], 4.5)
    s.extrude(HD(0, 14.2)[1], FO.JoinFeatureOperation, body0(c), 'Stage 10 head: left jaw pivot boss')
    # holes and windows
    s = Sk(c, 'x', 0.0, 'Stage 10 head sk: H1/H2 pivots')
    s.circle(*H1, 1.65)
    s.circle(*HD(0.9, -18.0), 1.65)
    s.cut_through(30, body0(c), 'Stage 10 head cut: H1/H2 pivots d3.3')
    wins = [chamf([(5.0, 12.5), (12.5, 12.5), (12.5, 4.0)], 1.0), chamf([(8.0, -3.0), (12.5, -3.0), (12.5, -19.5), (8.0, -14.0)], 1.0)]
    for x0, x1, nm in ((23.0, 28.2, 'right'), (-23.0, -28.2, 'left')):
        s = Sk(c, 'x', x0, 'Stage 10 head sk: %s side windows' % nm)
        for w in wins:
            s.poly([HD(*p) for p in w])
        s.extrude(x1, FO.CutFeatureOperation, body0(c), 'Stage 10 head cut: %s side plate windows' % nm)
    zt2 = HD(0, 17.1)[1]
    s = Sk(c, 'z', zt2, 'Stage 10 head sk: deck cut-outs')
    s.poly([(x, HD(yp, 0)[0]) for x, yp in [(3.7, 12.9), (16.3, 12.9), (16.3, 36.1), (3.7, 36.1)]])
    s.poly([(x, HD(yp, 0)[0]) for x, yp in chamf([(-22.5, 1.5), (-4.0, 1.5), (-4.0, 11.5), (-22.5, 11.5)], 2.0)])
    s.poly([(x, HD(yp, 0)[0]) for x, yp in chamf([(1.0, 1.5), (20.5, 1.5), (20.5, 7.8), (1.0, 7.8)], 2.0)])
    for yp in (10.5, 38.5):
        s.circle(JAW_X, HD(yp, 0)[0], 0.85)
    s.extrude(HD(0, 13.95)[1], FO.CutFeatureOperation, body0(c), 'Stage 10 head cut: servo slot, deck windows, M2 tab pilots')
    s = Sk(c, 'z', zt2, 'Stage 10 head sk: left pivot (deck)')
    s.circle(-JAW_X, HD(JAW_Y, 0)[0], 1.65)
    s.extrude(HD(0, 4.3)[1], FO.CutFeatureOperation, body0(c), 'Stage 10 head cut: left pivot d3.3 through deck + boss')
    s = Sk(c, 'z', zt2, 'Stage 10 head sk: nut pocket')
    r6 = 5.7 / math.sqrt(3.0)
    cx, cy = -JAW_X, HD(JAW_Y, 0)[0]
    s.poly([(cx + r6 * math.cos(math.radians(30 + 60 * k)), cy + r6 * math.sin(math.radians(30 + 60 * k))) for k in range(6)])
    s.extrude(HD(0, 14.5)[1], FO.CutFeatureOperation, body0(c), 'Stage 10 head cut: M3 nut pocket (left pivot, top)')
    zb0 = HD(0, -24.1)[1]
    s = Sk(c, 'z', zb0, 'Stage 10 head sk: bottom plate holes')
    s.circle(-JAW_X, HD(JAW_Y, 0)[0], 1.65)
    s.circle(JAW_X, HD(JAW_Y, 0)[0], 2.5)
    s.extrude(HD(0, -20.4)[1], FO.CutFeatureOperation, body0(c), 'Stage 10 head cut: left pivot d3.3 + right driver access d5')
    s = Sk(c, 'z', zb0, 'Stage 10 head sk: counterbore')
    s.circle(-JAW_X, HD(JAW_Y, 0)[0], 3.1)
    s.extrude(HD(0, -22.2)[1], FO.CutFeatureOperation, body0(c), 'Stage 10 head cut: counterbore d6.2 (M3x40 button from below)')
    s = Sk(c, 'y', HD(3.9, 0)[0], 'Stage 10 head sk: back wall window')
    s.poly([(x, HD(0, zp)[1]) for x, zp in chamf([(-13.4, -15.5), (10.2, -15.5), (10.2, 9.0), (-13.4, 9.0)], 2.5)])
    s.extrude(HD(7.1, 0)[0], FO.CutFeatureOperation, body0(c), 'Stage 10 head cut: back wall window')


def gear_pts(cx, cy, phase, m=1.25, z=16, pa=20.0, bl=0.08, nf=6):
    rp = m * z / 2.0; rb = rp * math.cos(math.radians(pa)); ra = rp + m; rf = rp - 1.25 * m
    inv = lambda a: math.tan(a) - a
    ap = math.radians(pa)
    psi_p = math.pi / (2 * z) - bl / rp

    def psi(r):
        return psi_p + inv(ap) - inv(math.acos(min(1.0, rb / r)))
    pts = []
    pitch = 2 * math.pi / z
    for k in range(z):
        th = phase + k * pitch
        prb = psi(rb)
        pts.append((rf, th - prb))
        for i in range(nf + 1):
            r = rb + (ra - rb) * i / nf
            pts.append((r, th - psi(r)))
        pts.append((ra, th))
        for i in range(nf, -1, -1):
            r = rb + (ra - rb) * i / nf
            pts.append((r, th + psi(r)))
        pts.append((rf, th + prb))
        a0 = th + prb; a1 = th + pitch - prb
        for j in (1, 2):
            pts.append((rf, a0 + (a1 - a0) * j / 3.0))
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for (r, a) in pts]


JAW_R = [(7.0, 19.0), (7.0, 27.0), (17.0, 33.0), (17.0, 63.0), (18.5, 65.0), (20.0, 65.0), (21.0, 63.5), (21.0, 28.0),
         (13.0, 22.0), (13.0, 19.0)]
POCKETS = [[(34.5, -21.0), (45.5, -21.0), (34.5, 1.0)], [(37.5, 1.0), (48.5, -21.0), (48.5, 1.0)],
           [(51.5, -21.0), (60.5, -21.0), (51.5, 1.0)]]


def build_jaw(parent, sg):
    side = 'R' if sg > 0 else 'L'
    what = 'horn-driven' if sg > 0 else 'M3 pivot'
    c = new_part(parent, 'Stage 10 Jaw %s (PETG; gear m1.25 z16, %s)' % (side, what))
    px, py = sg * JAW_X, HD(JAW_Y, 0)[0]
    z0, ztop = HD(0, -24.0)[1], HD(0, 4.1)[1]
    s = Sk(c, 'z', z0, 'Stage 10 jaw %s sk: plan' % side)
    s.poly([(sg * x, HD(yp, 0)[0]) for x, yp in JAW_R])
    s.circle(px, py, 5.5)
    s.extrude(ztop, FO.NewBodyFeatureOperation, name='Stage 10 jaw %s: finger wall + hub' % side)
    body0(c).name = 'Jaw %s' % side
    s = Sk(c, 'z', HD(0, -2.0)[1], 'Stage 10 jaw %s sk: gear' % side)
    s.poly(gear_pts(px, py, math.pi if sg > 0 else math.pi / 16.0))
    s.extrude(ztop, FO.JoinFeatureOperation, body0(c), 'Stage 10 jaw %s: spur gear m1.25 z16 (backlash 0.08/flank)' % side)
    s = Sk(c, 'z', z0 - 0.5, 'Stage 10 jaw %s sk: hub relief' % side)
    s.circle(px, py, 9.0)
    s.extrude(HD(0, -20.2)[1], FO.CutFeatureOperation, body0(c), 'Stage 10 jaw %s cut: relief over the bottom plate (r 9)' % side)
    s = Sk(c, 'z', z0 - 0.5, 'Stage 10 jaw %s sk: bore' % side)
    s.circle(px, py, 2.3 if sg > 0 else 1.65)
    s.extrude(ztop + 0.5, FO.CutFeatureOperation, body0(c),
              'Stage 10 jaw %s cut: %s' % (side, 'driver/centre-screw bore d4.6' if sg > 0 else 'M3 pivot bore d3.3'))
    if sg > 0:
        s = Sk(c, 'z', ztop, 'Stage 10 jaw R sk: horn pilots')
        for r in (9.0, 13.0):
            a = math.radians(39.0)
            s.circle(px + r * math.sin(a), py + r * math.cos(a), 0.75)
        s.extrude(ztop - 6.0, FO.CutFeatureOperation, body0(c), 'Stage 10 jaw R cut: horn screw pilots d1.5 x 6')
    s = Sk(c, 'x', sg * 19.4, 'Stage 10 jaw %s sk: truss pockets' % side)
    for tri in POCKETS:
        s.poly([HD(*p) for p in chamf(tri, 0.8)])
    s.extrude(sg * 21.2, FO.CutFeatureOperation, body0(c), 'Stage 10 jaw %s cut: truss pockets 1.6 deep (outer face)' % side)


def build_pad(parent, sg):
    side = 'R' if sg > 0 else 'L'
    c = new_part(parent, 'Stage 10 Jaw pad %s (TPU 95A)' % side)
    s = Sk(c, 'x', sg * 15.0, 'Stage 10 pad %s sk' % side)
    s.poly([HD(*p) for p in chamf([(33.5, -23.0), (62.5, -23.0), (62.5, 3.0), (33.5, 3.0)], 1.5)])
    s.extrude(sg * 17.0, FO.NewBodyFeatureOperation, name='Stage 10 pad %s: 2 mm grip pad' % side)
    body0(c).name = 'Jaw pad %s' % side


def step_b2():
    app, des, root = des_root()
    parent = find_parent(root)
    build_head(parent)
    build_jaw(parent, +1)
    build_jaw(parent, -1)
    build_pad(parent, +1)
    build_pad(parent, -1)
    report(parent)


def report(parent):
    for o in parent.occurrences:
        c = o.component
        if c.bRepBodies.count == 0:
            continue
        b = c.bRepBodies.item(0)
        bb = b.boundingBox
        print('%-55s bodies %d vol %7.2f cm3  x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (
            c.name[:55], c.bRepBodies.count, b.volume, bb.minPoint.x * 10 - XC, bb.maxPoint.x * 10 - XC,
            bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))


# ---------------------------------------------------------------- step C: hardware (bought parts, STEP library)
V3 = adsk.core.Vector3D.create
HORN_ALPHA = math.atan2(1.96, 8.78)     # the V2 'Shoulder horn' model's arm is tilted 12.58 deg from +y


def frame(xr, y, z, zdir, xdir=None):
    """STEP-library part placement: local +Z (head / entry side) along zdir, local origin (seat face) at (xr, y, z)."""
    zv = V3(*zdir); zv.normalize()
    if xdir is None:
        ref = V3(1, 0, 0) if abs(zv.x) < 0.9 else V3(0, 1, 0)
        xv = ref.crossProduct(zv)
    else:
        xv = V3(*xdir)
    xv.normalize()
    yv = zv.crossProduct(xv); yv.normalize()
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P(xr, y, z), xv, yv, zv)
    return m


def translated(m, dx_mm):
    m2 = m.copy(); t = m2.translation; t.x += dx_mm / 10.0; m2.translation = t
    return m2


def rot_about_x(angle, y, z):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(angle, V3(1, 0, 0), adsk.core.Point3D.create(0, y / 10.0, z / 10.0))
    return m


def map_matrix(e1, e2, e3, p0_mm, t_mm):
    """Rigid map sending old-frame point p0 to t (both mm, t in world incl. XC) with axis images e1, e2, e3."""
    rp = [p0_mm[0] * e1[k] + p0_mm[1] * e2[k] + p0_mm[2] * e3[k] for k in range(3)]
    o = adsk.core.Point3D.create((t_mm[0] - rp[0]) / 10.0, (t_mm[1] - rp[1]) / 10.0, (t_mm[2] - rp[2]) / 10.0)
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(o, V3(*e1), V3(*e2), V3(*e3))
    return m


NEW_STEP = {   # file -> component name
    'Screw_ISO7045_M2x6_pan': 'Screw ISO 7045 M2x6 pan (STEP; Stage 10: horn screws, servo tabs)',
    'Screw_ISO7045_M2x4_pan': 'Screw ISO 7045 M2x4 pan (STEP; Stage 10: gripper horn centre screw)',
    'Screw_ISO7380_M3x10_button': 'Screw ISO 7380 M3x10 button (STEP; Stage 10: cradle to platform, thread-forming)',
    'Screw_ISO7380_M3x14_button': 'Screw ISO 7380 M3x14 button (STEP; Stage 10: lift pivots P2 / H1 left / H2)',
    'Screw_ISO7380_M3x18_button': 'Screw ISO 7380 M3x18 button (STEP; Stage 10: H1 right pivot)',
    'Screw_ISO7380_M3x40_button': 'Screw ISO 7380 M3x40 button (STEP; Stage 10: left jaw axle, from below)',
    'Nut_ISO10511_M3_nyloc': 'Nut ISO 10511 M3 nyloc (STEP; Stage 10 pivots)',
    'Nut_ISO4032_M3': 'Nut ISO 4032 M3 (STEP; Stage 10: left jaw axle, top pocket)',
}


def import_step(app, parent, fname):
    im = app.importManager
    before = set(o.name for o in parent.occurrences)
    opts = im.createSTEPImportOptions(os.path.join(STEP_DIR, fname + '.step'))
    try:
        im.importToTarget(opts, parent)
    except RuntimeError as e:
        if 'results' not in str(e):
            raise
    new = [o for o in parent.occurrences if o.name not in before]
    if len(new) != 1:
        raise RuntimeError('import of %s produced %d occurrences' % (fname, len(new)))
    return new[0]


def step_c():
    app, des, root = des_root()
    parent = find_parent(root)
    occs = parent.occurrences
    # 1) imports first (memory: transforms set between imports get lost), keep the components, drop the import occurrences
    comps, tmp = {}, []
    for fname, cname in NEW_STEP.items():     # resumable: reuse an import left by an interrupted run
        o = next((x for x in parent.occurrences if x.component.name == cname), None)
        if o is None and fname == 'Nut_ISO4032_M3':
            o = next((x for x in parent.occurrences if x.component.name.startswith('Open CASCADE STEP translator')), None)
        if o is None:
            o = import_step(app, parent, fname)
        if o.component.name != cname:
            o.component.name = cname
        comps[fname] = o.component
        tmp.append(o)
    print('imports ready:', len(tmp))

    def old(name):
        o = root.occurrences.itemByName(name)
        if o is None:
            raise RuntimeError('missing ' + name)
        return o
    placed = []

    def add(comp, m, what):
        o = occs.addExistingComponent(comp, m)
        placed.append((what, o))
        return o
    # 2) lift side: copies of the Stage 07/09 parts, same xr layout as on the original tray
    for nm, what in (('MG90S:1', 'lift servo'), ('Bearing MR85ZZ 5x8x2.5 (STEP):1', 'bearing R'),
                     ('Bearing MR85ZZ 5x8x2.5 (STEP):2', 'bearing L'),
                     ('Dowel ISO 2338 5 m6 x 10 (STEP; pressed in the arm left cheek):1', 'dowel'),
                     ('Shoulder sleeve R (printed PETG, Stage 09):1', 'sleeve R'),
                     ('Screw ISO 7045 M2x20 pan (STEP; shoulder sleeve into the MG90S spline):1', 'M2x20 spline screw')):
        o = old(nm)
        add(o.component, translated(o.transform2, XC), what)
    horn = old('Shoulder horn:1').component
    spin = rot_about_x(-HORN_ALPHA, P1[0], P1[1])
    m = spin.copy(); m.transformBy(translated(adsk.core.Matrix3D.create(), XC))
    add(horn, m, 'lift horn (arm along the yoke)')
    m2x6, m2x4 = comps['Screw_ISO7045_M2x6_pan'], comps['Screw_ISO7045_M2x4_pan']
    for r in (9.0, 13.0):
        add(m2x6, frame(19.8, P1[0] + r, P1[1], (1, 0, 0)), 'horn screw r%.0f' % r)
    for y in (44.5, 72.5):
        add(m2x6, frame(0.0, y, 77.0, (-1, 0, 0)), 'cradle tab screw')
    for xr in (-13.0, -4.0):
        add(comps['Screw_ISO7380_M3x10_button'], frame(xr, 52.0, 67.0, (0, 0, 1)), 'cradle screw')
    m14, m18 = comps['Screw_ISO7380_M3x14_button'], comps['Screw_ISO7380_M3x18_button']
    nyl = comps['Nut_ISO10511_M3_nyloc']
    for sg in (-1, 1):
        add(m14, frame(sg * 32.0, P2[0], P2[1], (sg, 0, 0)), 'P2 pivot screw')
        add(nyl, frame(sg * 23.5, P2[0], P2[1], (-sg, 0, 0)), 'P2 nyloc')
        add(m14, frame(sg * 32.0, H2[0], H2[1], (sg, 0, 0)), 'H2 pivot screw')
        add(nyl, frame(sg * 23.6, H2[0], H2[1], (-sg, 0, 0)), 'H2 nyloc')
    add(m14, frame(-27.6, H1[0], H1[1], (-1, 0, 0)), 'H1 pivot screw L')
    add(nyl, frame(-19.0, H1[0], H1[1], (1, 0, 0)), 'H1 nyloc L')
    add(m18, frame(27.6, H1[0], H1[1], (1, 0, 0)), 'H1 pivot screw R')
    add(nyl, frame(15.8, H1[0], H1[1], (-1, 0, 0)), 'H1 nyloc R')
    # 3) gripper: second MG90S inverted on the deck (shaft down on the right jaw axis, long end forward)
    jy = HD(JAW_Y, 0)[0]
    zs0 = HD(0, 19.65)[1]                       # servo s = 0 (old frame x = 0) lands here
    tgt = (XC + JAW_X, jy, zs0)
    servo_map = map_matrix((0, 0, -1), (0, -1, 0), (-1, 0, 0), (0.0, P1[0], P1[1]), tgt)
    o = old('MG90S:1')
    m = o.transform2.copy(); m.transformBy(servo_map)
    add(o.component, m, 'gripper servo')
    a = math.radians(39.0)
    horn_map = map_matrix((0, 0, -1), (math.sin(a), math.cos(a), 0), (math.cos(a), -math.sin(a), 0), (0.0, P1[0], P1[1]), tgt)
    m = rot_about_x(-HORN_ALPHA, P1[0], P1[1]); m.transformBy(horn_map)
    add(horn, m, 'gripper horn')
    zarm = HD(0, 5.6)[1]
    for r in (9.0, 13.0):
        add(m2x6, frame(JAW_X + r * math.sin(a), jy + r * math.cos(a), zarm, (0, 0, 1)), 'gripper horn screw')
    add(m2x4, frame(JAW_X, jy, HD(0, 4.1)[1], (0, 0, -1)), 'gripper horn centre screw')
    for yp in (10.5, 38.5):
        add(m2x6, frame(JAW_X, HD(yp, 0)[0], HD(0, 19.5)[1], (0, 0, 1)), 'gripper servo tab screw')
    add(comps['Screw_ISO7380_M3x40_button'], frame(-JAW_X, jy, HD(0, -22.2)[1], (0, 0, -1)), 'left jaw axle')
    add(comps['Nut_ISO4032_M3'], frame(-JAW_X, jy, HD(0, 14.6)[1], (0, 0, 1)), 'left jaw axle nut')
    for o in tmp:
        o.deleteMe()
    for what, o in placed:
        bb = o.boundingBox
        print('%-34s %-48s x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (what, o.component.name[:48], bb.minPoint.x * 10 - XC,
              bb.maxPoint.x * 10 - XC, bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
