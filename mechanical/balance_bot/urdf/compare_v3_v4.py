"""Checks that code written for the v3 model runs on v4: same names, order, joint axes, ranges, actuators, sensors, site, keyframes and kinds of
collision shape. Prints what differs. Run: uv run --offline --no-project --python 3.12 --with mujoco==4.0.0 --with numpy python compare_v3_v4.py"""
import os, mujoco, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: mujoco.MjModel.from_xml_path('%s/%s/%s_scene.xml' % (H, n, n)); a, b = L('robocore_wheel_leg_v3'), L('robocore_wheel_leg_v4'); bad = 0
def same(what, x, y):
    global bad; ok = (np.shape(x) == np.shape(y) and np.allclose(x, y, atol=1e-6)) if isinstance(x, np.ndarray) else x == y; bad += not ok; print('%-42s %s' % (what, 'same' if ok else 'DIFFERENT\n   v3 %s\n   v4 %s' % (x, y)))
for k, n in (('body', 'nbody'), ('joint', 'njnt'), ('geom', 'ngeom'), ('site', 'nsite'), ('actuator', 'nu'), ('sensor', 'nsensor'), ('key', 'nkey'), ('equality', 'neq')):
    same(k + ' names and order', [getattr(a, k)(i).name for i in range(getattr(a, n))], [getattr(b, k)(i).name for i in range(getattr(b, n))])
for f in ('jnt_axis', 'jnt_type', 'jnt_range', 'jnt_bodyid', 'jnt_actfrcrange', 'dof_armature', 'dof_damping', 'dof_frictionloss', 'actuator_gainprm', 'actuator_biasprm', 'actuator_forcerange', 'actuator_ctrlrange', 'actuator_trnid', 'sensor_type', 'sensor_objid', 'site_pos',
          'eq_data', 'eq_solref', 'geom_type', 'geom_size', 'geom_friction', 'geom_bodyid', 'geom_contype', 'body_parentid'):
    x, y = getattr(a, f), getattr(b, f)
    if f == 'geom_size': m = a.geom_type != mujoco.mjtGeom.mjGEOM_MESH; x, y = x[m], y[m]
    same(f, x, y)
same('time step', a.opt.timestep, b.opt.timestep)
print('\nwhat should differ'); d = [mujoco.MjData(m) for m in (a, b)]
for i in range(a.nbody):
    if np.abs(a.body_pos[i] - b.body_pos[i]).max() > 1e-6: print('  %-9s place in parent (mm) v3 %s  v4 %s' % (a.body(i).name, (a.body_pos[i] * 1e3).round(2), (b.body_pos[i] * 1e3).round(2)))
for i in range(a.ngeom):
    if a.geom_type[i] != mujoco.mjtGeom.mjGEOM_MESH and np.abs(a.geom_pos[i] - b.geom_pos[i]).max() > 1e-6: print('  collision shape on %s (mm) v3 %s  v4 %s' % (a.body(a.geom_bodyid[i]).name, (a.geom_pos[i] * 1e3).round(2), (b.geom_pos[i] * 1e3).round(2)))
for nm, m, q in (('v3', a, d[0]), ('v4', b, d[1])):
    mujoco.mj_resetData(m, q); q.qpos[2] = .5; mujoco.mj_forward(m, q); ax = (q.xpos[m.body('wheel_r').id] + q.xpos[m.body('wheel_l').id]) / 2; B = m.body('base_link').id; c = q.subtree_com[B] - ax
    print('  %s: %.1f g, legs level: balance point %.1f mm above the axle, %+.1f mm ahead; wheels %.1f mm apart' % (nm, m.body_subtreemass[B] * 1e3, c[2] * 1e3, c[0] * 1e3, abs(q.xpos[m.body('wheel_r').id][1] - q.xpos[m.body('wheel_l').id][1]) * 1e3))
for k in range(a.nkey): print('  key %-6s base height %.1f -> %.1f mm' % (a.key(k).name, a.key_qpos[k][2] * 1e3, b.key_qpos[k][2] * 1e3))
print('\nDIFFERENCES THAT WOULD BREAK CODE:', bad)
