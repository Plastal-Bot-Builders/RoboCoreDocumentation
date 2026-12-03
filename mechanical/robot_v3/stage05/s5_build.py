import sys, traceback
import adsk.core, adsk.fusion
V2F = '/Users/fred/Projects/Gypul_The_Balancing_Robot/PCB-Design/RoboCoreDesign/RoboCore_V2/mech/robot/fusion'
if V2F not in sys.path: sys.path.insert(0, V2F)
# board M2 holes (Fusion frame, from KiCad H101..H104): front L/R, rear L/R
HOLES = {'FL': (-30.5, 26.65), 'FR': (30.6, 26.25), 'RL': (-30.95, -26.8), 'RR': (30.85, -26.95)}
WALL_IN = 34.25; OVER = 34.6          # chord inner face; tab fused 0.35 mm into the wall
TABS = {'FL': (-OVER, -27.5, 18.0, 31.0, 46.0, 52.0), 'FR': (27.5, OVER, 18.0, 31.0, 46.0, 52.0),
        'RL': (-OVER, -28.5, -31.3, -22.3, 48.5, 52.0), 'RR': (28.5, OVER, -31.3, -22.3, 48.5, 52.0)}   # x0,x1,y0,y1,z0,z1
SLOTS = {'FL': (-30.6, -29.0, 19.0, 22.6), 'FR': (29.0, 30.6, 19.0, 22.6), 'RL': (-32.6, -29.0, -24.6, -23.0), 'RR': (29.0, 32.6, -24.6, -23.0)}
PILOT_D = 1.7                          # M2 thread-forming
def run(context):
  out = []
  try:
    app = adsk.core.Application.get(); doc = app.activeDocument
    import rc_lib as L
    des = adsk.fusion.Design.cast(app.activeProduct); root = des.rootComponent
    tray = L.find_occurrence('Tray'); tc = tray.component
    v0 = tc.bRepBodies.item(0).volume; out.append('start: timeline %d tray %.3f' % (des.timeline.count, v0))
    def B(): return [tc.bRepBodies.item(0)]
    for k, (x0, x1, y0, y1, z0, z1) in TABS.items():
        L.box(tc, min(x0, x1), y0, z0, max(x0, x1), y1, z1, L.JOIN, B(), 'Stage 05 member: board tab %s (on the top chord, under the PCB corner)' % k)
    for k, (hx, hy) in HOLES.items():
        z0 = TABS[k][4]
        L.cyl_z(tc, [(hx, hy)], PILOT_D, z0 - 0.5, 52.5, L.CUT, B(), 'Stage 05 cut: M2 thread-forming pilot d%.1f at PCB hole %s' % (PILOT_D, k))
    for k, (x0, x1, y0, y1) in SLOTS.items():
        z0 = TABS[k][4]
        L.box(tc, x0, y0, z0 - 0.5, x1, y1, 52.5, L.CUT, B(), 'Stage 05 cut: cable-tie slot in board tab %s' % k)
    out.append('tray: bodies %d, %.3f -> %.3f cm3 (+%.3f)' % (tc.bRepBodies.count, v0, tc.bRepBodies.item(0).volume, tc.bRepBodies.item(0).volume - v0))
    brd = L.find_occurrence('RoboCore_V2'); brd.isLightBulbOn = True; out.append('controller board shown')
    if des.snapshots.hasPendingSnapshot: des.snapshots.add()
    try: doc.save('Stage 05 build (before validation): four board tabs on the top chords, M2 pilots, tie slots; controller board shown'); out.append('saved, modified %s' % doc.isModified)
    except Exception as e: out.append('save: %s' % str(e)[:80])
    out.append('timeline %d' % des.timeline.count)
  except Exception: out.append('FAILED:\n' + traceback.format_exc()[-800:])
  print('\n'.join(out))
