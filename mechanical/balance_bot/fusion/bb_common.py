"""Shared helpers for the balance-bot Fusion build scripts (run through a script add-in with a loader that exec()s
the stage file). World frame: x right, y forward, z up, ground z = 0, axle on the x axis at z = AXLE_Z. Units mm."""
import sys, math
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
import rc_lib as L

WHEEL_D = 80.0
AXLE_Z = WHEEL_D / 2
MOTOR_X0 = 31.9          # world |x| of the motor's local z = 0 plane; its case rim (local z 10.9) lands at |x| 21.0
RIM_X = MOTOR_X0 - 10.9  # 21.0  case rim, most inboard part of the gearbox shell
BOSS_X = MOTOR_X0 - 8.4  # 23.5  gearbox boss face around the two through-holes
CASE_OUT_X = MOTOR_X0 + 11.9   # 43.8 outer case face (wheel side)
SHAFT_TIP_X = MOTOR_X0 + 18.8  # 50.7
HOLE_Y, HOLE_Z = 8.5, AXLE_Z + 20.5   # gearbox through-holes (Ø3.24), along x
PLATE_IN, PLATE_OUT = 16.7, 20.7      # side plate |x| (0.3 clear of the case rim)
PAD_OUT = BOSS_X - 0.2                # 23.3 pads reach the boss faces with 0.2 clearance
PLATE_Y = 20.0
FRAME_Z0, BRACE_T = AXLE_Z - 14.0, 4.0
DECK_Z, DECK_T = AXLE_Z + 66.0, 3.0   # deck underside on the plate tops (motor top at AXLE_Z + 62.3)
STANDOFF_H = 5.0
BOARD_Z = DECK_Z + DECK_T + STANDOFF_H
BOARD_HOLES = [(-30.95, -26.8), (-30.5, 26.65), (30.6, 26.25), (30.85, -26.95)]   # from the KiCad STEP
DECK_SCREWS = [(18.7, 14.0), (-18.7, 14.0), (18.7, -14.0), (-18.7, -14.0)]
POSTS = [(38.5, 15.0), (-38.5, 15.0), (38.5, -15.0), (-38.5, -15.0)]
CRADLE_Z = AXLE_Z + 100.0

FO = adsk.fusion.FeatureOperations
NEW, JOIN, CUT = FO.NewBodyFeatureOperation, FO.JoinFeatureOperation, FO.CutFeatureOperation
P3 = adsk.core.Point3D.create
V3 = adsk.core.Vector3D.create

def app(): return adsk.core.Application.get()
def design(): return adsk.fusion.Design.cast(app().activeProduct)
def root(): return design().rootComponent
def occ(prefix):
    r = root()
    return next((r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).name.startswith(prefix)), None)
def occs(prefix):
    r = root()
    return [r.occurrences.item(i) for i in range(r.occurrences.count) if r.occurrences.item(i).name.startswith(prefix)]
def big(comp): return max((comp.bRepBodies.item(q) for q in range(comp.bRepBodies.count)), key=lambda b: b.volume)
def mat(origin, xa=(1, 0, 0), ya=(0, 1, 0), za=(0, 0, 1)):
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P3(origin[0] / 10, origin[1] / 10, origin[2] / 10), V3(*xa), V3(*ya), V3(*za))
    return m
def motor_matrix(side):
    """side +1 right, -1 left. Motor local z (shaft axis, wheel on -z) -> world -x*side; local y (body length,
    rear end -y) -> world -z; local x -> world +y*side; shaft axis (local x 0, y 7.5) on the world axle."""
    s = side
    return mat((s * MOTOR_X0, 0.0, AXLE_Z + 7.5), (0, s, 0), (0, 0, -1), (-s, 0, 0))
def box(comp, x0, y0, z0, x1, y1, z1, op, bodies=None, name=None):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return L.box(comp, x0, y0, z0, x1, y1, z1, op, bodies, name)
def cyl_x(comp, x0, x1, y, z, d, op, bodies=None, name=None):
    x0, x1 = sorted((x0, x1))
    sk = L.sketch(comp, L.plane_yz(comp, x0), (name or 'cyl') + ' sk'); L.circle(sk, x0, y, z, d); L.done(sk)
    return L.extrude(comp, sk, L.all_profiles(sk), x1 - x0, op, (1, 0, 0), bodies, name)
def cyl_z(comp, pts, d, z0, z1, op, bodies=None, name=None):
    z0, z1 = sorted((z0, z1))
    return L.cyl_z(comp, pts, d, z0, z1, op, bodies, name)
def all_bodies(o):
    res = []
    def walk(oc):
        try: c = oc.component
        except Exception: return
        for q in range(c.bRepBodies.count):
            b = c.bRepBodies.item(q).createForAssemblyContext(oc)
            try:
                if b.volume > 0.0002: res.append(b)
            except Exception: pass
        for q in range(oc.childOccurrences.count): walk(oc.childOccurrences.item(q))
    walk(o); return res
def dist(a, b): return app().measureManager.measureMinimumDistance(a, b).value * 10
def inter(list_a, list_b):
    """Interference volume (mm3) between two lists of bodies, analysed pair by pair. (Token matching on one big
    analysis is unreliable: Fusion reports assembly proxies and native bodies with different tokens.)"""
    vol = 0.0
    for a in list_a:
        for b in list_b:
            c = adsk.core.ObjectCollection.create(); c.add(a); c.add(b)
            r = design().analyzeInterference(design().createInterferenceInput(c))
            if r: vol += sum(r.item(k).interferenceBody.volume for k in range(r.count))
    return vol * 1000
def save(label):
    d = design()
    if d.snapshots.hasPendingSnapshot: d.snapshots.add()
    return app().activeDocument.save(label)
def bbox(b):
    bb = b.boundingBox
    return tuple(round(v, 2) for v in (bb.minPoint.x * 10, bb.maxPoint.x * 10, bb.minPoint.y * 10, bb.maxPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.z * 10))
