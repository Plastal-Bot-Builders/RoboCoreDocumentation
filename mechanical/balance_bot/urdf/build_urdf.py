"""Build the URDF (and a MuJoCo scene) of the RoboCore wheel-leg balance bot from the Fusion export.

Input : ../fusion_wl/urdf_src/massprops.json (per-body mass, CoM, inertia; CAD frame, mm, g)
        ../fusion_wl/urdf_src/<link>/*.stl    (visual meshes per occurrence, CAD world frame, mm)
Output: robocore_wheel_leg/robocore_wheel_leg.urdf, robocore_wheel_leg/meshes/<link>.stl,
        robocore_wheel_leg/robocore_wheel_leg_scene.xml (MJCF: floor, free base, servo + motor actuators, IMU)

Frames: the URDF uses ROS REP-103 (x forward, y left, z up, metres). CAD -> URDF: x_u = y_cad, y_u = -x_cad, z_u = z_cad.
Run: uv run --no-project --python 3.12 --with mujoco --with trimesh --with numpy --with scipy --with fast-simplification \
         python -I build_urdf.py
"""
import json, os, sys, math
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'fusion_wl', 'urdf_src')
OUT = os.path.join(HERE, 'robocore_wheel_leg')
NAME = 'robocore_wheel_leg'
R = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # CAD -> URDF rotation

# actuator data (see README for sources and assumptions)
HIP = dict(effort=0.20, velocity=10.5, lower=-1.57, upper=1.57, damping=0.01, friction=0.005)   # MG90S at 5.5 V
WHEEL = dict(effort=0.14, velocity=18.0, damping=0.0005, friction=0.002)                         # DG01D-E 1:48 at 5.5 V
WHEEL_ARMATURE = 3.0e-4     # reflected rotor inertia, kg m2 (estimate: ~1.3e-7 x 48^2)
HIP_KP = 2.5                # MG90S position stiffness, N m/rad (full torque at ~4.6 deg error)
DRIVER_LIMIT = 0.20         # N m: motor driver current trip (ITRIP 1.0 A vs ~0.7 A stall) caps plugging torque
MAX_FACES = {'base_link': 60000, 'leg_r': 15000, 'leg_l': 15000, 'wheel_r': 8000, 'wheel_l': 8000}
SKIP_VISUAL = ('MG90S',)    # hidden inside the frame; their 4.7 MB meshes would only slow viewers down


def log(*a):
    print(*a); LOG.write(' '.join(str(x) for x in a) + '\n')


def link_frames(joints):
    j = {k.split(' ')[0] + '_' + k.split(' ')[1]: np.array(v['origin_mm']) for k, v in joints.items()}
    return {'base_link': np.array([0.0, 0.0, 80.0]), 'leg_r': j['Hip_right'], 'leg_l': j['Hip_left'], 'wheel_r': j['Wheel_right'], 'wheel_l': j['Wheel_left']}


def aggregate(bodies, link):
    rows = [b for b in bodies if b['link'] == link]
    m = sum(b['mass_g'] for b in rows)
    c = sum(b['mass_g'] * np.array(b['com_mm']) for b in rows) / m
    I = np.zeros((3, 3))
    for b in rows:
        d = np.array(b['com_mm']) - c
        I += np.array(b['I_com_gmm2']) + b['mass_g'] * (d @ d * np.eye(3) - np.outer(d, d))
    return m, c, I, len(rows)


def fmt(v): return ' '.join('%.6g' % (0.0 if abs(x) < 1e-9 else x) for x in v)


def main():
    os.makedirs(os.path.join(OUT, 'meshes'), exist_ok=True)
    mp = json.load(open(os.path.join(SRC, 'massprops.json')))
    man = json.load(open(os.path.join(SRC, 'meshes.json')))
    tfs = json.load(open(os.path.join(SRC, 'transforms.json')))   # Fusion exports occurrence STLs in component coordinates
    frames = link_frames(mp['joints'])
    log('link frames (CAD mm):', {k: v.round(3).tolist() for k, v in frames.items()})
    inertial = {}
    for lk in frames:
        m, c, I, n = aggregate(mp['bodies'], lk)
        cu = R @ (c - frames[lk]) / 1000.0
        Iu = R @ I @ R.T * 1e-9
        ev = np.linalg.eigvalsh(Iu)
        ok = ev.min() > 0 and all(ev[i] + ev[j] >= ev[k] - 1e-12 for i, j, k in ((0, 1, 2), (0, 2, 1), (1, 2, 0)))
        inertial[lk] = (m / 1000.0, cu, Iu)
        log('%-9s %3d bodies  m %.4f kg  com_u %s m  I diag %s kg m2  principal %s  valid %s' % (lk, n, m / 1000, cu.round(5).tolist(), np.diag(Iu).round(8).tolist(), ev.round(8).tolist(), ok))
    tot = sum(v[0] for v in inertial.values()); log('total mass %.4f kg (Fusion %.4f)' % (tot, mp['total_g'] / 1000))
    # ---- visual meshes per link
    for lk, o in frames.items():
        parts = []
        for e in man:
            if e['link'] != lk or e['occ'].startswith(SKIP_VISUAL): continue
            t = trimesh.load(os.path.join(SRC, e['stl']), force='mesh')
            t.apply_transform(np.array(tfs[e['occ']]))
            bb = e['bbox_mm']; tb = t.bounds
            if tb[0][0] < bb[0] - 0.6 or tb[1][0] > bb[1] + 0.6 or tb[0][2] < bb[4] - 0.6 or tb[1][2] > bb[5] + 0.6:
                log('  WARNING %s: STL bounds %s outside the Fusion bbox %s' % (e['occ'], tb.round(2).tolist(), bb))
            parts.append(t)
        mesh = trimesh.util.concatenate(parts)
        n0 = len(mesh.faces)
        if n0 > MAX_FACES[lk]:
            try: mesh = mesh.simplify_quadric_decimation(face_count=MAX_FACES[lk])
            except Exception as ex: log('  decimation skipped for %s: %s' % (lk, ex))
        v = (R @ (mesh.vertices - o).T).T / 1000.0
        mesh = trimesh.Trimesh(vertices=v, faces=mesh.faces, process=False)
        mesh.export(os.path.join(OUT, 'meshes', lk + '.stl'))
        log('  mesh %-9s %d parts, %d -> %d faces, %d kB' % (lk, len(parts), n0, len(mesh.faces), os.path.getsize(os.path.join(OUT, 'meshes', lk + '.stl')) // 1024))
    # ---- collision primitives (URDF frame, relative to each link origin)
    def rel(p_cad, lk): return R @ (np.array(p_cad, float) - frames[lk]) / 1000.0
    def size(dx_cad, dy_cad, dz_cad): return np.array([dy_cad, dx_cad, dz_cad]) / 1000.0
    col = {
        'base_link': [('box', rel((0, 0, 88.5), 'base_link'), size(70.5, 92.0, 61.0), (0, 0, 0)),      # frame + deck
                      ('box', rel((0.74, 0, 131.0), 'base_link'), size(69.5, 60.0, 12.0), (0, 0, 0)),    # board and connectors
                      ('box', rel((0, 40.5, 45.25), 'base_link'), size(20.0, 9.0, 25.5), (0, 0, 0)),     # front foot (tip z 32.5)
                      ('box', rel((0, -40.5, 45.25), 'base_link'), size(20.0, 9.0, 25.5), (0, 0, 0))],   # rear foot
    }
    for s, lk in ((1, 'leg_r'), (-1, 'leg_l')):
        col[lk] = [('box', rel((s * 59.25, 0, 64.0), lk), size(27.8, 25.0, 80.0), (0, 0, 0)),             # red motor
                   ('box', rel((s * 40.2, 0, 66.0), lk), size(9.3, 40.0, 60.0), (0, 0, 0))]                # printed leg
    for s, lk in ((1, 'wheel_r'), (-1, 'wheel_l')):
        col[lk] = [('cylinder', np.zeros(3), (0.040, 0.0085), (math.pi / 2, 0, 0))]                        # tyre, axis along y
    # ---- URDF
    jdef = [('hip_r', 'revolute', 'base_link', 'leg_r', HIP), ('hip_l', 'revolute', 'base_link', 'leg_l', HIP),
            ('wheel_r_joint', 'continuous', 'leg_r', 'wheel_r', WHEEL), ('wheel_l_joint', 'continuous', 'leg_l', 'wheel_l', WHEEL)]
    colour = {'base_link': '0.91 0.53 0.16 1', 'leg_r': '0.20 0.22 0.24 1', 'leg_l': '0.20 0.22 0.24 1', 'wheel_r': '0.11 0.11 0.12 1', 'wheel_l': '0.11 0.11 0.12 1'}
    x = ['<?xml version="1.0"?>',
         '<!-- RoboCore wheel-leg balance bot. Generated by build_urdf.py from the Fusion document "RoboCore Wheel-Leg Bot".',
         '     REP-103 frame: x forward, y left, z up. base_link origin = midpoint of the hip (servo) axes, 0.080 m above the',
         '     ground in the stance pose (legs vertical). Masses of bought parts are assumptions; weigh and update. -->',
         '<robot name="%s">' % NAME]
    for lk in frames:
        m, cu, Iu = inertial[lk]
        x += ['  <link name="%s">' % lk,
              '    <inertial>', '      <origin xyz="%s" rpy="0 0 0"/>' % fmt(cu), '      <mass value="%.6g"/>' % m,
              '      <inertia ixx="%.6g" ixy="%.6g" ixz="%.6g" iyy="%.6g" iyz="%.6g" izz="%.6g"/>' % tuple(0.0 if abs(q) < 1e-12 else q for q in (Iu[0, 0], Iu[0, 1], Iu[0, 2], Iu[1, 1], Iu[1, 2], Iu[2, 2])),
              '    </inertial>',
              '    <visual>', '      <origin xyz="0 0 0" rpy="0 0 0"/>', '      <geometry><mesh filename="meshes/%s.stl"/></geometry>' % lk,
              '      <material name="%s_mat"><color rgba="%s"/></material>' % (lk, colour[lk]), '    </visual>']
        for kind, p, sz, rpy in col[lk]:
            g = '<box size="%s"/>' % fmt(sz) if kind == 'box' else '<cylinder radius="%.6g" length="%.6g"/>' % sz
            x += ['    <collision>', '      <origin xyz="%s" rpy="%s"/>' % (fmt(p), fmt(rpy)), '      <geometry>%s</geometry>' % g, '    </collision>']
        x += ['  </link>']
    for nm, kind, parent, child, a in jdef:
        o = R @ (frames[child] - frames[parent]) / 1000.0
        x += ['  <joint name="%s" type="%s">' % (nm, kind), '    <parent link="%s"/>' % parent, '    <child link="%s"/>' % child,
              '    <origin xyz="%s" rpy="0 0 0"/>' % fmt(o), '    <axis xyz="0 1 0"/>']
        if kind == 'revolute': x += ['    <limit lower="%g" upper="%g" effort="%g" velocity="%g"/>' % (a['lower'], a['upper'], a['effort'], a['velocity'])]
        else: x += ['    <limit effort="%g" velocity="%g"/>' % (a['effort'], a['velocity'])]
        x += ['    <dynamics damping="%g" friction="%g"/>' % (a['damping'], a['friction']), '  </joint>']
    x += ['</robot>', '']
    urdf = os.path.join(OUT, NAME + '.urdf'); open(urdf, 'w').write('\n'.join(x))
    log('wrote', os.path.relpath(urdf, HERE))
    return urdf, inertial


def mujoco_checks(urdf, inertial):
    import mujoco
    from scipy.linalg import solve_discrete_are
    spec = mujoco.MjSpec.from_file(urdf)          # MuJoCo drops URDF visuals; they are re-added below as non-colliding geoms
    spec.option.timestep = 0.001
    spec.compiler.discardvisual = False             # the URDF importer turns it on, which would also drop the visual meshes added here
    spec.visual.global_.offwidth = 1280; spec.visual.global_.offheight = 960
    rgba = {'base_link': [0.91, 0.53, 0.16, 1], 'leg_r': [0.2, 0.22, 0.24, 1], 'leg_l': [0.2, 0.22, 0.24, 1], 'wheel_r': [0.11, 0.11, 0.12, 1], 'wheel_l': [0.11, 0.11, 0.12, 1]}
    for lk, c in rgba.items():
        spec.add_mesh(name=lk + '_visual', file='meshes/%s.stl' % lk)
        spec.body(lk).add_geom(name=lk + '_visual', type=mujoco.mjtGeom.mjGEOM_MESH, meshname=lk + '_visual', contype=0, conaffinity=0, group=2, rgba=c)
    base = spec.body('base_link'); base.add_freejoint(name='root')
    spec.add_texture(name='grid', type=mujoco.mjtTexture.mjTEXTURE_2D, builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER, rgb1=[0.82, 0.84, 0.86], rgb2=[0.72, 0.74, 0.77], width=300, height=300)
    spec.add_material(name='grid', textures=['', 'grid'], texrepeat=[8, 8], reflectance=0.05)
    spec.worldbody.add_geom(name='floor', type=mujoco.mjtGeom.mjGEOM_PLANE, size=[2, 2, 0.05], material='grid')
    spec.worldbody.add_light(name='sun', pos=[0, 0, 1.5], dir=[0, 0, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL)
    base.pos = [0, 0, 0.0805]
    for side in ('r', 'l'):
        spec.joint('wheel_%s_joint' % side).armature = WHEEL_ARMATURE
        a = spec.add_actuator(name='hip_%s_servo' % side, target='hip_%s' % side, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        a.set_to_position(kp=HIP_KP, kv=0.02); a.forcerange = [-HIP['effort'], HIP['effort']]; a.forcelimited = True; a.ctrlrange = [HIP['lower'], HIP['upper']]; a.ctrllimited = True
    for side in ('r', 'l'):     # DC motor: ctrl = PWM duty (-1..1); torque = stall*duty - (stall/no_load_speed)*speed (back-EMF)
        a = spec.add_actuator(name='wheel_%s_motor' % side, target='wheel_%s_joint' % side, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        a.gaintype = mujoco.mjtGain.mjGAIN_FIXED; a.gainprm[0] = WHEEL['effort']
        a.biastype = mujoco.mjtBias.mjBIAS_AFFINE; a.biasprm[1] = 0.0; a.biasprm[2] = -WHEEL['effort'] / WHEEL['velocity']
        a.ctrlrange = [-1.0, 1.0]; a.ctrllimited = True
        a.forcerange = [-DRIVER_LIMIT, DRIVER_LIMIT]; a.forcelimited = True
    imu = base.add_site(name='imu', pos=[0.0, 0.0, 0.047])     # board centre, U202 is near it (IMU X = board antenna edge)
    for t, n in ((mujoco.mjtSensor.mjSENS_GYRO, 'imu_gyro'), (mujoco.mjtSensor.mjSENS_ACCELEROMETER, 'imu_accel'), (mujoco.mjtSensor.mjSENS_FRAMEQUAT, 'imu_quat')):
        s = spec.add_sensor(name=n, type=t, objtype=mujoco.mjtObj.mjOBJ_SITE, objname='imu')
    for jn in ('hip_r', 'hip_l', 'wheel_r_joint', 'wheel_l_joint'):
        spec.add_sensor(name=jn + '_pos', type=mujoco.mjtSensor.mjSENS_JOINTPOS, objtype=mujoco.mjtObj.mjOBJ_JOINT, objname=jn)
        spec.add_sensor(name=jn + '_vel', type=mujoco.mjtSensor.mjSENS_JOINTVEL, objtype=mujoco.mjtObj.mjOBJ_JOINT, objname=jn)
    for g in spec.geoms:
        if g.name != 'floor' and not g.name.endswith('_visual'): g.friction = [1.0, 0.005, 0.0001]; g.group = 3   # collision primitives, hidden by default
    model = spec.compile(); data = mujoco.MjData(model)
    scene = os.path.join(OUT, NAME + '_scene.xml')
    xml = spec.to_xml().replace('meshdir=""', '')
    open(scene, 'w').write(xml)
    log('wrote', os.path.relpath(scene, HERE), '| nq %d nv %d nu %d nbody %d ngeom %d' % (model.nq, model.nv, model.nu, model.nbody, model.ngeom))
    for lk, (m, cu, Iu) in inertial.items():
        b = model.body(lk)
        log('  mujoco %-9s mass %.4f (urdf %.4f)  inertia %s' % (lk, b.mass[0], m, b.inertia.round(8).tolist()))
    # ---- settle on the wheels with the servos holding the stance, then LQR balance on the wheel torques
    mujoco.mj_resetData(model, data); mujoco.mj_forward(model, data)
    qpos0 = data.qpos.copy()
    # equilibrium: find the small base pitch that puts the CG over the axle (bisection on the gravity torque sign)
    def pitch_q(th):
        q = qpos0.copy(); q[3:7] = [math.cos(th / 2), 0, math.sin(th / 2), 0]; return q
    def settle_residual(th):
        data.qpos[:] = pitch_q(th); data.qvel[:] = 0; data.ctrl[:] = 0; mujoco.mj_forward(model, data)
        return data.subtree_com[1][0] - data.xpos[model.body('wheel_r').id][0]
    lo, hi = -0.2, 0.2
    for _ in range(50):
        mid = (lo + hi) / 2
        if settle_residual(lo) * settle_residual(mid) <= 0: hi = mid
        else: lo = mid
    th0 = (lo + hi) / 2
    q_eq = pitch_q(th0)
    # base height so the tyres just touch the floor at that pitch
    data.qpos[:] = q_eq; mujoco.mj_forward(model, data)
    wz = data.xpos[model.body('wheel_r').id][2]; q_eq[2] += 0.040 - wz + 0.0002
    data.qpos[:] = q_eq; data.qvel[:] = 0; mujoco.mj_forward(model, data)
    log('equilibrium base pitch %.4f rad (%.2f deg), base z %.4f m' % (th0, math.degrees(th0), q_eq[2]))
    # ---- LQR on the planar wheeled-inverted-pendulum model built from the URDF inertials (what the firmware would run)
    from scipy.linalg import solve_continuous_are
    r_w = 0.040
    m_w = inertial['wheel_r'][0] + inertial['wheel_l'][0]
    I_w = inertial['wheel_r'][2][1, 1] + inertial['wheel_l'][2][1, 1]
    J_a = 2 * WHEEL_ARMATURE
    mb = {k: inertial[k][0] for k in ('base_link', 'leg_r', 'leg_l')}
    zc = {'base_link': 0.080 + inertial['base_link'][1][2], 'leg_r': 0.080 + inertial['leg_r'][1][2], 'leg_l': 0.080 + inertial['leg_l'][1][2]}
    xc = {k: inertial[k][1][0] for k in mb}
    M = sum(mb.values()); zb = sum(mb[k] * zc[k] for k in mb) / M; xb = sum(mb[k] * xc[k] for k in mb) / M
    l = zb - r_w
    I_b = sum(inertial[k][2][1, 1] + mb[k] * ((zc[k] - zb) ** 2 + (xc[k] - xb) ** 2) for k in mb)
    g0 = 9.81
    Mm = np.array([[m_w + M + I_w / r_w ** 2 + J_a / r_w ** 2, M * l - J_a / r_w], [M * l - J_a / r_w, M * l ** 2 + I_b + J_a]])
    Mi = np.linalg.inv(Mm)
    Ac = np.zeros((4, 4)); Ac[0, 2] = Ac[1, 3] = 1.0
    Ac[2:, 1] = Mi @ np.array([0.0, M * g0 * l])
    Bc = np.zeros((4, 1)); Bc[2:, 0] = Mi @ np.array([1.0 / r_w, -1.0])
    Qc = np.diag([10.0, 100.0, 2.0, 1.0]); Rc = np.array([[40.0]])
    P = solve_continuous_are(Ac, Bc, Qc, Rc); K = (np.linalg.inv(Rc) @ Bc.T @ P).ravel()
    pole = np.linalg.eigvals(Ac)
    log('pendulum model: body %.4f kg, CG %.1f mm above the axle, I_b %.3g kg m2, wheels %.4f kg, I_w %.3g, armature %.3g; open-loop poles %s' % (M, l * 1000, I_b, m_w, I_w, J_a, np.round(pole, 2).tolist()))
    log('fall time constant %.0f ms; LQR gain on [x, pitch, vx, pitch rate] (total wheel torque): %s' % (1000 / max(pole.real), np.round(K, 4).tolist()))
    dwr = model.joint('wheel_r_joint').dofadr[0]; dwl = model.joint('wheel_l_joint').dofadr[0]
    wr, wl = model.body('wheel_r').id, model.body('wheel_l').id
    HMAX = [0.0]; DMAX = [0.0]
    def run(seconds, push=None, init_tilt=0.03):
        data.qpos[:] = pitch_q(th0 + init_tilt); data.qpos[2] = q_eq[2]; data.qvel[:] = 0; data.ctrl[:] = 0; mujoco.mj_forward(model, data)
        maxp = 0.0; tmax = 0.0; t0 = data.time; fell = False; x0 = None; pitch = 0.0; HMAX[0] = 0.0; DMAX[0] = 0.0
        while data.time - t0 < seconds:
            w, x1, y1, z1 = data.qpos[3:7]
            pitch = math.asin(max(-1, min(1, 2 * (w * y1 - z1 * x1)))) - th0
            prate = data.qvel[4]
            xw = 0.5 * (data.xpos[wr][0] + data.xpos[wl][0])
            if x0 is None: x0 = xw
            vx = r_w * (prate + 0.5 * (data.qvel[dwr] + data.qvel[dwl]))
            u = -float(K @ np.array([xw - x0, pitch, vx, prate]))
            data.ctrl[0:2] = 0.0
            tau = np.clip(0.5 * u, -WHEEL['effort'], WHEEL['effort'])
            wv = np.array([data.qvel[dwr], data.qvel[dwl]])
            data.ctrl[2:4] = np.clip((tau + WHEEL['effort'] / WHEEL['velocity'] * wv) / WHEEL['effort'], -1.0, 1.0)
            on = push and push[0] <= data.time - t0 < push[0] + push[2]
            data.xfrc_applied[model.body('base_link').id][0] = push[1] if on else 0.0
            mujoco.mj_step(model, data)
            maxp = max(maxp, abs(pitch)); tmax = max(tmax, float(np.max(np.abs(data.actuator_force[2:4])))); DMAX[0] = max(DMAX[0], float(np.max(np.abs(data.ctrl[2:4])))); HMAX[0] = max(HMAX[0], float(np.max(np.abs(data.actuator_force[0:2]))))
            if abs(pitch) > 0.6: fell = True; break
        data.xfrc_applied[:] = 0
        return fell, maxp, tmax, 0.5 * (data.xpos[wr][0] + data.xpos[wl][0]) - x0, pitch
    fell, maxp, tmax, x_end, p_end = run(5.0)
    log('LQR balance, 0.03 rad initial tilt, 5 s: fell %s, max |pitch| %.3f rad, max wheel torque %.3f N m, end x %.3f m, end pitch %.4f' % (fell, maxp, tmax, x_end, p_end))
    for F in (0.5, 1.0, 1.5, 2.0):
        fell, maxp, tmax, x_end, p_end = run(5.0, push=(1.0, F, 0.1))
        log('LQR balance + %.1f N push for 0.1 s at t=1 s: fell %s, max |pitch| %.3f rad, max wheel torque %.3f N m (duty %.2f), max hip servo torque %.3f N m (limit %.2f), end x %.3f m' % (F, fell, maxp, tmax, DMAX[0], HMAX[0], HIP['effort'], x_end))
    # passive: no control, servos hold the stance -> it must fall over and come to rest on a foot/body without blowing up
    data.qpos[:] = pitch_q(th0 + 0.02); data.qpos[2] = q_eq[2]; data.qvel[:] = 0; data.ctrl[:] = 0; mujoco.mj_forward(model, data)
    for _ in range(3000): mujoco.mj_step(model, data)
    w, x1, y1, z1 = data.qpos[3:7]
    log('passive 3 s: base z %.3f m, pitch %.2f rad, finite %s' % (data.qpos[2], math.asin(max(-1, min(1, 2 * (w * y1 - z1 * x1)))), bool(np.all(np.isfinite(data.qpos)))))
    # sit pose: both legs swung forward by the servo targets (wheels move forward relative to the body)
    data.qpos[:] = q_eq; data.qvel[:] = 0; mujoco.mj_forward(model, data)
    data.ctrl[:] = 0; data.ctrl[0] = data.ctrl[1] = -1.38           # negative hip angle = wheels forward (axis +y)
    for _ in range(4000): mujoco.mj_step(model, data)
    w, x1, y1, z1 = data.qpos[3:7]
    hq = [data.qpos[model.joint(n).qposadr[0]] for n in ('hip_r', 'hip_l')]
    log('sit command (hips -1.38 rad, no wheel torque) 4 s: base z %.3f m, pitch %.3f rad, hips %s' % (data.qpos[2], math.asin(max(-1, min(1, 2 * (w * y1 - z1 * x1)))), [round(q, 3) for q in hq]))
    open(os.path.join(OUT, 'balance_lqr.txt'), 'w').write(
        'Reference balance controller (LQR on the planar wheeled-inverted-pendulum model of this URDF)\n'
        'state  = [x (m, wheel centre forward), pitch (rad, + = leaning forward, from the balance point %.4f rad), vx (m/s), pitch rate (rad/s)]\n'
        'torque = -K . state  (N m, total for both wheels; half to each wheel, + = drive forward)\n'
        'duty   = (torque_per_wheel + %.4f * wheel_speed_rad_s) / %.2f   (back-EMF compensation; MJCF wheel actuators take duty -1..1)\n'
        'K      = %s\n' % (th0, WHEEL['effort'] / WHEEL['velocity'], WHEEL['effort'], np.round(K, 5).tolist()))
    # worst case for the hips: wheels jammed at full duty (body may only slide vertically, so it cannot roll or pitch)
    for mu in (0.6, 1.0):
        sj = mujoco.MjSpec.from_file(scene); sj.delete(sj.joint('root'))
        sj.body('base_link').add_joint(name='z_only', type=mujoco.mjtJoint.mjJNT_SLIDE, axis=[0, 0, 1])
        for g in sj.geoms:
            if not g.name.endswith('_visual'): g.friction = [mu, 0.005, 0.0001]
        mj = sj.compile(); dj = mujoco.MjData(mj); hmax = 0.0
        for k in range(3000):
            dj.ctrl[:] = 0; dj.ctrl[2] = dj.ctrl[3] = 1.0 if k > 1000 else 0.0
            mujoco.mj_step(mj, dj)
            if k > 1100: hmax = max(hmax, abs(dj.actuator_force[0]))
        log('jammed wheels at full duty, friction %.1f: max hip servo torque %.3f N m (limit %.2f), leg pushed %.1f deg, wheel slip speed %.1f rad/s' % (
            mu, hmax, HIP['effort'], math.degrees(abs(dj.qpos[mj.joint('hip_r').qposadr[0]])), abs(dj.qvel[mj.joint('wheel_r_joint').dofadr[0]])))
    # standalone scene load + snapshots (offscreen rendering may be unavailable; skipped if so)
    m2 = mujoco.MjModel.from_xml_path(scene); log('scene loads standalone: nq %d nu %d nsensor %d' % (m2.nq, m2.nu, m2.nsensor))
    try:
        rend = mujoco.Renderer(model, 720, 960)
        mujoco.mj_resetData(model, data)
        cam = mujoco.MjvCamera(); cam.lookat[:] = [0.0, 0.0, 0.07]; cam.distance = 0.55; cam.elevation = -18
        shots = []
        for nm, hips, az in (('stance', 0.0, 135), ('sit', -1.38, 135), ('stance_side', 0.0, 90), ('lean_legs_back', 0.6, 135)):
            data.qpos[:] = q_eq; data.qvel[:] = 0
            for n in ('hip_r', 'hip_l'): data.qpos[model.joint(n).qposadr[0]] = hips
            if hips != 0.0:
                mujoco.mj_forward(model, data)
                wz = data.xpos[wr][2]; data.qpos[2] += 0.040 - wz
            mujoco.mj_forward(model, data)
            cam.azimuth = az; rend.update_scene(data, cam); img = rend.render()
            import PIL.Image as PI
            fn = os.path.join(OUT, 'sim_%s.png' % nm); PI.fromarray(img).save(fn); shots.append(os.path.basename(fn))
        log('snapshots: %s' % shots)
    except Exception as ex:
        log('snapshots skipped: %s' % str(ex).splitlines()[0][:160])
    return model


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    LOG = open(os.path.join(HERE, 'build_log.txt'), 'w')
    urdf, inertial = main()
    try: mujoco_checks(urdf, inertial)
    except Exception as ex:
        import traceback; log('MuJoCo check failed:\n' + traceback.format_exc())
    LOG.close()
