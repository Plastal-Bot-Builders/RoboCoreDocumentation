"""Build the URDF and MuJoCo scene of the RoboCore wheel-leg bot v4 = the robot as it is now: Fusion document "RoboCore Wheel-Leg Bot v2.1",
version 91 (R5 open frame, side plates on screws, M2/M3 inserts, two-part wheels, blue metal gear motors, stiffer R7 legs).
Copy of build_urdf_v3.py; the v3 model stays as it was. Same names, order, axes, signs, sensors and keyframes, so the same code runs on both.

What is new against v3
  weights      real slicer weights, metal gear motors, 35E cells: see ../fusion_wl2/urdf_src_v91/weights.txt (from wl91_source.py)
  legs         pivots, link length 45 mm and spacing 22 mm unchanged; leg plate, motor and wheel 1 mm further out
  wheel frame  now in the middle of the tyre (+-86.5 mm, 173 mm apart). In v3 it sat on the motor shaft at +-81.8 mm, 3.7 mm inside the tyre, so the
               contact cylinders stood 164 mm apart instead of 171 mm.

Input : ../fusion_wl2/urdf_src_v91/massprops.json, meshes.json, transforms.json (solids: ../../design_sheets/data_wl91, robot coordinates, mm, g)
Output: robocore_wheel_leg_v4/robocore_wheel_leg_v4.urdf, meshes/<link>.stl, robocore_wheel_leg_v4_scene.xml,
        balance_lqr.txt, sim_*.png; build log in build_log_v4.txt

Each leg is a parallelogram in the real robot; URDF cannot hold the closed loop, so it is written as a tree with mimic joints (rocker = hip,
knee = -hip); the MuJoCo scene adds the same couplings as joint equality constraints.
Frames: REP-103 (x forward, y left, z up, metres). CAD -> URDF: x_u = y_cad, y_u = -x_cad, z_u = z_cad. base_link origin: body centre at the
hip-axis height (CAD (0, 0, 66) mm). Positive hip = links' front ends down = body up.
Run: uv run --offline --no-project --python 3.12 --with mujoco==4.0.0 --with trimesh --with numpy --with scipy --with networkx \
         --with manifold3d --with pillow python -I build_urdf_v4.py
"""
import json, os, math
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'fusion_wl2', 'urdf_src_v91')
NAME = 'robocore_wheel_leg_v4'
OUT = os.path.join(HERE, NAME)
R = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # CAD -> URDF rotation
BASE_ORIGIN = np.array([0.0, 0.0, 66.0])                                # CAD mm
L_LINK, D_LINK = 45.0, 22.0                                             # mm (CAD design values)

HIP = dict(effort=0.20, velocity=10.5, lower=math.radians(-40.0), upper=math.radians(40.0), damping=0.01, friction=0.005)   # MG90S
PASSIVE = dict(damping=0.002, friction=0.0)
DRIVER_LIMIT = 0.20                   # N m: motor-driver current limit, caps the plugging (braking) torque above the stall torque
WHEEL_STALL = 0.14                    # N m: DG01D-E 1:48 stall torque at full duty (the DC-motor model's gain)
WHEEL = dict(effort=DRIVER_LIMIT, velocity=18.0, damping=0.0005, friction=0.002)   # URDF limit = the driver cap, not the stall torque
WHEEL_ARMATURE = 3.0e-4
HIP_KP = 2.5
STAND = math.radians(20.0)            # nominal standing pose for the reference controller
HIGH = math.radians(40.0)
LOW = math.radians(-40.0)             # lowest pose; the rear skid only touches after a ~32 deg backward lean
SIT = HIP['lower']
SKIP_VISUAL = ('Assembly Micro Servo',)   # inside the body; 4.7 MB meshes each


def log(*a):
    print(*a); LOG.write(' '.join(str(x) for x in a) + '\n'); LOG.flush()


def fmt(v): return ' '.join('%.6g' % (0.0 if abs(x) < 1e-9 else x) for x in v)


def thin(t):
    """The design sheet solids are very finely meshed: drop triangles that move the surface less than 0.05 to 0.2 mm (MuJoCo takes 200000 a file)."""
    import manifold3d as M
    m = M.Manifold(M.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
    if m.num_tri() == 0: return t
    for tol in (0.05, 0.1, 0.2):
        q = m.simplify(tol)
        if q.num_tri() < 6000: break
    q = q.to_mesh(); return trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)


def link_frames(joints):
    g = lambda n: np.array(joints[n]['origin_mm'])
    f = {'base_link': BASE_ORIGIN}
    for s, S in (('r', 'R'), ('l', 'L')):
        f['crank_' + s] = g('Hip O1 %s (servo, crank)' % S)
        f['rocker_' + s] = g('Hip O2 %s (rocker, 683ZZ)' % S)
        f['shin_' + s] = g('Knee K1 %s (leg plate on crank, 683ZZ)' % S)
        f['wheel_' + s] = g('Wheel %s (motor shaft)' % S)
    return f


def aggregate(bodies, link):
    rows = [b for b in bodies if b['link'] == link]
    m = sum(b['mass_g'] for b in rows)
    c = sum(b['mass_g'] * np.array(b['com_mm']) for b in rows) / m
    I = np.zeros((3, 3))
    for b in rows:
        d = np.array(b['com_mm']) - c
        I += np.array(b['I_com_gmm2']) + b['mass_g'] * (d @ d * np.eye(3) - np.outer(d, d))
    return m, c, I, len(rows)


def main():
    os.makedirs(os.path.join(OUT, 'meshes'), exist_ok=True)
    mp = json.load(open(os.path.join(SRC, 'massprops.json')))
    man = json.load(open(os.path.join(SRC, 'meshes.json')))
    tfs = json.load(open(os.path.join(SRC, 'transforms.json')))
    frames = link_frames(mp['joints'])
    log('link frames (CAD mm):', {k: v.round(2).tolist() for k, v in frames.items()})
    log(open(os.path.join(SRC, 'weights.txt')).read())
    inertial = {}
    for lk in frames:
        m, c, I, n = aggregate(mp['bodies'], lk)
        cu = R @ (c - frames[lk]) / 1000.0
        Iu = R @ I @ R.T * 1e-9
        ev = np.linalg.eigvalsh(Iu)
        ok = ev.min() > 0 and all(ev[i] + ev[j] >= ev[k] - 1e-12 for i, j, k in ((0, 1, 2), (0, 2, 1), (1, 2, 0)))
        inertial[lk] = (m / 1000.0, cu, Iu)
        log('%-9s %3d bodies  m %.4f kg  com_u %s m  principal %s  valid %s' % (lk, n, m / 1000, cu.round(5).tolist(), ev.round(9).tolist(), ok))
    tot = sum(v[0] for v in inertial.values()); log('total mass %.4f kg (Fusion %.4f)' % (tot, mp['total_g'] / 1000))
    # ---- visual meshes per link (occurrence STLs are in component coordinates -> transforms.json)
    for lk, o in frames.items():
        parts = []
        for e in man:
            if e['link'] != lk or e['occ'].startswith(SKIP_VISUAL): continue
            t = trimesh.load(os.path.join(SRC, e['stl']), force='mesh'); t.merge_vertices()
            t.apply_transform(np.array(tfs[e['stl']]))
            bb = e['bbox_mm']; tb = t.bounds
            if tb[0][0] < bb[0] - 0.6 or tb[1][0] > bb[1] + 0.6 or tb[0][2] < bb[4] - 0.6 or tb[1][2] > bb[5] + 0.6:
                log('  WARNING %s: STL bounds %s outside the Fusion bbox %s' % (e['occ'], tb.round(2).tolist(), bb))
            parts.append(thin(t))
        mesh = trimesh.util.concatenate(parts)
        v = (R @ (mesh.vertices - o).T).T / 1000.0
        trimesh.Trimesh(vertices=v, faces=mesh.faces, process=False).export(os.path.join(OUT, 'meshes', lk + '.stl'))
        log('  mesh %-9s %d solids, %d faces' % (lk, len(parts), len(mesh.faces))); assert len(mesh.faces) < 200000
    # ---- collision primitives (link frame, URDF axes)
    def rel(p_cad, lk): return R @ (np.array(p_cad, float) - frames[lk]) / 1000.0
    def size(dx_cad, dy_cad, dz_cad): return np.array([dy_cad, dx_cad, dz_cad]) / 1000.0
    col = {'base_link': [('box', rel((0, 0, 68.5), 'base_link'), size(70.5, 105.0, 68.0)),        # frame + deck
                         ('box', rel((0.74, 0, 113.65), 'base_link'), size(69.5, 60.0, 12.3)),   # board and connectors
                         ('box', rel((0, -55.0, 10.0), 'base_link'), size(24.0, 8.0, 8.0))]}    # tail skid tip (lowest point y -55, z 6)
    for s, sd in ((1, 'r'), (-1, 'l')):
        col['crank_' + sd] = []; col['rocker_' + sd] = []                                       # never reach the floor
        col['shin_' + sd] = [('box', rel((s * 63.6, -6.0, 14.65), 'shin_' + sd), size(29.4, 30.4, 82.7))]   # motor box + motor, centred on the motor axis (axle y -6, z -8)
        col['wheel_' + sd] = [('cylinder', np.zeros(3), (0.040, 0.0085))]
    colour = {'base_link': '0.91 0.53 0.16 1'}
    for sd in ('r', 'l'):
        colour.update({'crank_' + sd: '0.35 0.36 0.38 1', 'rocker_' + sd: '0.35 0.36 0.38 1', 'shin_' + sd: '0.35 0.36 0.38 1', 'wheel_' + sd: '0.91 0.53 0.16 1'})
    jdef = []
    for sd in ('r', 'l'):
        jdef += [('hip_' + sd, 'revolute', 'base_link', 'crank_' + sd, HIP, None),
                 ('rocker_%s_joint' % sd, 'revolute', 'base_link', 'rocker_' + sd, dict(HIP, **PASSIVE, effort=0.0), ('hip_' + sd, 1.0)),
                 ('knee_' + sd, 'revolute', 'crank_' + sd, 'shin_' + sd, dict(HIP, **PASSIVE, effort=0.0, lower=-HIP['upper'], upper=-HIP['lower']), ('hip_' + sd, -1.0)),
                 ('wheel_%s_joint' % sd, 'continuous', 'shin_' + sd, 'wheel_' + sd, WHEEL, None)]
    x = ['<?xml version="1.0"?>',
         '<!-- RoboCore wheel-leg bot v4 (Fusion version 91, stiffer R7 legs). Generated by build_urdf_v4.py from the',
         '     Fusion document "RoboCore Wheel-Leg Bot v2.1". REP-103: x forward, y left, z up. base_link origin = body centre at the',
         '     hip-axis height, 0.114 m above the ground with all joints at 0 (links level). The parallelogram is written as',
         '     a tree: rocker_x_joint mimics hip_x (x1), knee_x mimics hip_x (x-1, keeps the leg plate level). The links point back',
         '     from the hips, so hip/rocker/knee axes are -y: positive hip = body up. shin_x = leg plate + motor box + motor.',
         '     Printed parts: slicer weights. Bought parts: see fusion_wl2/urdf_src_v91/weights.txt; weigh and update. -->',
         '<robot name="%s">' % NAME]
    for lk in frames:
        m, cu, Iu = inertial[lk]
        x += ['  <link name="%s">' % lk, '    <inertial>', '      <origin xyz="%s" rpy="0 0 0"/>' % fmt(cu), '      <mass value="%.6g"/>' % m,
              '      <inertia ixx="%.6g" ixy="%.6g" ixz="%.6g" iyy="%.6g" iyz="%.6g" izz="%.6g"/>' % tuple(0.0 if abs(q) < 1e-13 else q for q in (Iu[0, 0], Iu[0, 1], Iu[0, 2], Iu[1, 1], Iu[1, 2], Iu[2, 2])),
              '    </inertial>', '    <visual>', '      <origin xyz="0 0 0" rpy="0 0 0"/>', '      <geometry><mesh filename="meshes/%s.stl"/></geometry>' % lk,
              '      <material name="%s_mat"><color rgba="%s"/></material>' % (lk, colour[lk]), '    </visual>']
        for kind, p, sz in col[lk]:
            g = '<box size="%s"/>' % fmt(sz) if kind == 'box' else '<cylinder radius="%.6g" length="%.6g"/>' % sz
            rpy = '0 0 0' if kind == 'box' else '%.6g 0 0' % (math.pi / 2)
            x += ['    <collision>', '      <origin xyz="%s" rpy="%s"/>' % (fmt(p), rpy), '      <geometry>%s</geometry>' % g, '    </collision>']
        x += ['  </link>']
    for nm, kind, parent, child, a, mim in jdef:
        o = R @ (frames[child] - frames[parent]) / 1000.0
        x += ['  <joint name="%s" type="%s">' % (nm, kind), '    <parent link="%s"/>' % parent, '    <child link="%s"/>' % child,
              '    <origin xyz="%s" rpy="0 0 0"/>' % fmt(o), '    <axis xyz="%s"/>' % ('0 1 0' if kind == 'continuous' else '0 -1 0')]
        if kind == 'revolute': x += ['    <limit lower="%.6g" upper="%.6g" effort="%g" velocity="%g"/>' % (a['lower'], a['upper'], a['effort'], a['velocity'])]
        else: x += ['    <limit effort="%g" velocity="%g"/>' % (a['effort'], a['velocity'])]
        if mim: x += ['    <mimic joint="%s" multiplier="%g" offset="0"/>' % mim]
        x += ['    <dynamics damping="%g" friction="%g"/>' % (a['damping'], a['friction']), '  </joint>']
    x += ['</robot>', '']
    urdf = os.path.join(OUT, NAME + '.urdf'); open(urdf, 'w').write('\n'.join(x))
    log('wrote', os.path.relpath(urdf, HERE))
    return urdf, inertial, frames


def mujoco_checks(urdf, inertial, frames):
    import mujoco
    from scipy.linalg import solve_continuous_are
    spec = mujoco.MjSpec.from_file(urdf)
    spec.option.timestep = 0.001
    spec.compiler.discardvisual = False
    spec.visual.global_.offwidth = 1280; spec.visual.global_.offheight = 960
    log('URDF import: %d equality constraints from the mimic tags' % len(spec.equalities))
    for e in spec.equalities:
        e.solref = [float(os.environ.get('EQ_TC', '0.005')), 1.0]   # stiffer than the default 0.02 s (which lets the joints drift ~0.5 deg)
    for lk in frames:
        rgba = [float(q) for q in ('0.91 0.53 0.16 1' if lk == 'base_link' or lk.startswith('wheel') else '0.35 0.36 0.38 1').split()]
        spec.add_mesh(name=lk + '_visual', file='meshes/%s.stl' % lk)
        spec.body(lk).add_geom(name=lk + '_visual', type=mujoco.mjtGeom.mjGEOM_MESH, meshname=lk + '_visual', contype=0, conaffinity=0, group=2, rgba=rgba)
    base = spec.body('base_link'); base.add_freejoint(name='root')
    spec.add_texture(name='grid', type=mujoco.mjtTexture.mjTEXTURE_2D, builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER, rgb1=[0.82, 0.84, 0.86], rgb2=[0.72, 0.74, 0.77], width=300, height=300)
    spec.add_material(name='grid', textures=['', 'grid'], texrepeat=[8, 8], reflectance=0.05)
    spec.worldbody.add_geom(name='floor', type=mujoco.mjtGeom.mjGEOM_PLANE, size=[2, 2, 0.05], material='grid')
    spec.worldbody.add_light(name='sun', pos=[0, 0, 1.5], dir=[0, 0, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL)
    base.pos = [0, 0, 0.1145]
    if len(spec.equalities) == 0:      # parallelogram couplings
        for sd in ('r', 'l'):
            for jn, k in (('rocker_%s_joint' % sd, 1.0), ('knee_' + sd, -1.0)):
                e = spec.add_equality(); e.type = mujoco.mjtEq.mjEQ_JOINT; e.objtype = mujoco.mjtObj.mjOBJ_JOINT
                e.name1 = jn; e.name2 = 'hip_' + sd; e.data[:5] = [0.0, k, 0.0, 0.0, 0.0]; e.solref = [0.004, 1.0]
                e.name = 'parallelogram_%s_%s' % (sd, jn.split('_')[0])
    for sd in ('r', 'l'):
        spec.joint('wheel_%s_joint' % sd).armature = WHEEL_ARMATURE
        spec.joint('wheel_%s_joint' % sd).actfrcrange = [-DRIVER_LIMIT, DRIVER_LIMIT]   # the URDF effort becomes a joint clamp: keep it at the driver cap
        a = spec.add_actuator(name='hip_%s_servo' % sd, target='hip_' + sd, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        a.set_to_position(kp=HIP_KP, kv=0.02); a.forcerange = [-HIP['effort'], HIP['effort']]; a.forcelimited = True
        a.ctrlrange = [HIP['lower'], HIP['upper']]; a.ctrllimited = True
    for sd in ('r', 'l'):
        a = spec.add_actuator(name='wheel_%s_motor' % sd, target='wheel_%s_joint' % sd, trntype=mujoco.mjtTrn.mjTRN_JOINT)
        a.gaintype = mujoco.mjtGain.mjGAIN_FIXED; a.gainprm[0] = WHEEL_STALL
        a.biastype = mujoco.mjtBias.mjBIAS_AFFINE; a.biasprm[1] = 0.0; a.biasprm[2] = -WHEEL_STALL / WHEEL['velocity']
        a.ctrlrange = [-1.0, 1.0]; a.ctrllimited = True; a.forcerange = [-DRIVER_LIMIT, DRIVER_LIMIT]; a.forcelimited = True
    imu = base.add_site(name='imu', pos=list(R @ (np.array([0.0, 0.0, 108.3]) - BASE_ORIGIN) / 1000.0))   # board centre
    for t, n in ((mujoco.mjtSensor.mjSENS_GYRO, 'imu_gyro'), (mujoco.mjtSensor.mjSENS_ACCELEROMETER, 'imu_accel'), (mujoco.mjtSensor.mjSENS_FRAMEQUAT, 'imu_quat')):
        spec.add_sensor(name=n, type=t, objtype=mujoco.mjtObj.mjOBJ_SITE, objname='imu')
    for jn in ('hip_r', 'hip_l', 'wheel_r_joint', 'wheel_l_joint'):
        spec.add_sensor(name=jn + '_pos', type=mujoco.mjtSensor.mjSENS_JOINTPOS, objtype=mujoco.mjtObj.mjOBJ_JOINT, objname=jn)
        spec.add_sensor(name=jn + '_vel', type=mujoco.mjtSensor.mjSENS_JOINTVEL, objtype=mujoco.mjtObj.mjOBJ_JOINT, objname=jn)
    for g in spec.geoms:
        if g.name != 'floor' and not g.name.endswith('_visual'):
            g.friction = [1.0, 0.005, 0.0001]; g.group = 3; g.contype = 1; g.conaffinity = 0   # robot touches the floor only
    model = spec.compile(); data = mujoco.MjData(model)
    scene = os.path.join(OUT, NAME + '_scene.xml')
    open(scene, 'w').write(spec.to_xml().replace('meshdir=""', ''))
    log('wrote', os.path.relpath(scene, HERE), '| nq %d nv %d nu %d neq %d nbody %d' % (model.nq, model.nv, model.nu, model.neq, model.nbody))
    for lk, (m, cu, Iu) in inertial.items():
        log('  mujoco %-9s mass %.4f (urdf %.4f)' % (lk, model.body(lk).mass[0], m))
    J = {n: model.joint(n) for n in ('hip_r', 'hip_l', 'rocker_r_joint', 'rocker_l_joint', 'knee_r', 'knee_l', 'wheel_r_joint', 'wheel_l_joint')}
    qa = {n: j.qposadr[0] for n, j in J.items()}; va = {n: j.dofadr[0] for n, j in J.items()}
    wr, wl, bid = model.body('wheel_r').id, model.body('wheel_l').id, model.body('base_link').id
    hip_act = [model.actuator('hip_r_servo').id, model.actuator('hip_l_servo').id]; wh_act = [model.actuator('wheel_r_motor').id, model.actuator('wheel_l_motor').id]
    def legs(q, th):
        for sd in ('r', 'l'):
            q[qa['hip_' + sd]] = th; q[qa['rocker_%s_joint' % sd]] = th; q[qa['knee_' + sd]] = -th
    def pose_qpos(th, pitch=0.0):
        """Joint and base state with the legs at th, base pitched by pitch, tyres touching the floor."""
        q = model.qpos0.copy(); legs(q, th); q[3:7] = [math.cos(pitch / 2), 0, math.sin(pitch / 2), 0]
        data.qpos[:] = q; data.qvel[:] = 0; mujoco.mj_forward(model, data)
        q[2] += 0.040 - 0.5 * (data.xpos[wr][2] + data.xpos[wl][2]) + 0.0002
        return q
    def balance_pitch(th):
        """Base pitch (+ = nose down) that puts the robot's centre of mass straight over the axle at leg angle th."""
        p = 0.0
        for _ in range(40):
            data.qpos[:] = pose_qpos(th, p); mujoco.mj_forward(model, data)
            rel = data.subtree_com[bid] - 0.5 * (data.xpos[wr] + data.xpos[wl])
            lean = math.atan2(rel[0], rel[2])
            if abs(lean) < 1e-7: break
            p -= lean
        return p
    bal = {deg: balance_pitch(math.radians(deg)) for deg in (-40, -30, -20, 0, 20, 40)}
    log('balance pitch by leg angle (deg -> body pitch deg, + = nose down): %s' % {k: round(math.degrees(v), 1) for k, v in bal.items()})
    # park pose: lowest legs, motors off, the robot tips back onto the rear skid (settled in a short simulation)
    data.qpos[:] = pose_qpos(LOW, bal[-40] - 0.05); data.qvel[:] = 0; data.ctrl[:] = 0
    hip_ids = [model.actuator('hip_r_servo').id, model.actuator('hip_l_servo').id]
    for _ in range(4000):
        data.ctrl[hip_ids] = LOW; mujoco.mj_step(model, data)
    park_q = data.qpos.copy(); w_, x_, y_, z_ = park_q[3:7]
    log('park settle (legs -40 deg, motors off, 4 s): body pitch %.1f deg (- = nose up), base height %.1f mm, speed %.1e' % (
        math.degrees(math.asin(max(-1, min(1, 2 * (w_ * y_ - z_ * x_))))), park_q[2] * 1000, float(np.abs(data.qvel).max())))
    # keyframes for viewers and RL resets: balanced stand (+20), mid, highest, lowest, and parked on the skid (motors off)
    for nm, th, pitch in (('stand', STAND, bal[20]), ('mid', 0.0, bal[0]), ('high', HIGH, bal[40]), ('low', LOW, bal[-40])):
        spec.add_key(name=nm, qpos=pose_qpos(th, pitch).tolist(), ctrl=[th, th, 0.0, 0.0])
    spec.add_key(name='park', qpos=park_q.tolist(), ctrl=[LOW, LOW, 0.0, 0.0])
    model = spec.compile(); data = mujoco.MjData(model)
    open(scene, 'w').write(spec.to_xml().replace('meshdir=""', ''))
    log('keyframes: %s' % [model.key(i).name for i in range(model.nkey)])
    # ---- 1. kinematics: shin motion and loop closure against the CAD parallelogram
    worst = 0.0; rows = []
    for deg in (-40, -20, 0, 20, 40):
        th = math.radians(deg); q = model.qpos0.copy(); q[2] = 0.5; legs(q, th); data.qpos[:] = q; mujoco.mj_kinematics(model, data)
        base_p = data.xpos[bid]; Rb = data.xmat[bid].reshape(3, 3)
        sid, rid = model.body('shin_r').id, model.body('rocker_r').id
        sh = Rb.T @ (data.xpos[sid] - base_p) * 1000; sh0 = R @ (frames['shin_r'] - BASE_ORIGIN)
        rk_tip = data.xpos[rid] + data.xmat[rid].reshape(3, 3) @ (R @ (frames['shin_r'] + np.array([0, 0, -D_LINK]) - frames['rocker_r']) / 1000.0)
        k2 = data.xpos[sid] + data.xmat[sid].reshape(3, 3) @ (R @ np.array([0.0, 0.0, -D_LINK]) / 1000.0)
        err = np.linalg.norm(rk_tip - k2) * 1000; worst = max(worst, err)
        Rs = data.xmat[sid].reshape(3, 3); tilt = math.degrees(math.atan2(Rs[2, 0], Rs[0, 0]))
        rows.append('%+d deg: shin moved fwd %+.2f up %+.2f mm (CAD %+.2f %+.2f), shin tilt %.3f deg, loop gap %.3f mm' % (
            deg, sh[0] - sh0[0], sh[2] - sh0[2], L_LINK * (1 - math.cos(th)), -L_LINK * math.sin(th), tilt, err))
    for r_ in rows: log('  kinematics ' + r_)
    log('kinematics: parallelogram reproduced by the mimic joints, worst loop gap %.3f mm' % worst)
    # ---- 2. planar wheeled-pendulum model at a leg pose -> LQR (state [x, CoM lean, vx, pitch rate], input total wheel torque)
    def planar(th):
        data.qpos[:] = pose_qpos(th); mujoco.mj_forward(model, data)
        ids = [b for b in range(1, model.nbody) if b not in (wr, wl)]
        M = sum(model.body_mass[b] for b in ids); c = sum(model.body_mass[b] * data.xipos[b] for b in ids) / M
        ax = 0.5 * (data.xpos[wr] + data.xpos[wl]); l = c[2] - ax[2]; off = c[0] - ax[0]
        Ib = 0.0
        for b in ids:
            Rg = data.ximat[b].reshape(3, 3); Ig = Rg @ np.diag(model.body_inertia[b]) @ Rg.T; d = data.xipos[b] - c
            Ib += Ig[1, 1] + model.body_mass[b] * (d[0] ** 2 + d[2] ** 2)
        m_w = model.body_mass[wr] + model.body_mass[wl]; I_w = model.body_inertia[wr][1] + model.body_inertia[wl][1]
        return M, l, off, Ib, m_w, I_w
    def lqr(th):
        M, l, off, I_b, m_w, I_w = planar(th); r_w = 0.040; J_a = 2 * WHEEL_ARMATURE; g0 = 9.81
        Mm = np.array([[m_w + M + I_w / r_w ** 2 + J_a / r_w ** 2, M * l - J_a / r_w], [M * l - J_a / r_w, M * l ** 2 + I_b + J_a]])
        Mi = np.linalg.inv(Mm); Ac = np.zeros((4, 4)); Ac[0, 2] = Ac[1, 3] = 1.0; Ac[2:, 1] = Mi @ np.array([0.0, M * g0 * l])
        Bc = np.zeros((4, 1)); Bc[2:, 0] = Mi @ np.array([1.0 / r_w, -1.0])
        P = solve_continuous_are(Ac, Bc, np.diag([10.0, 100.0, 2.0, 1.0]), np.array([[40.0]])); K = (Bc.T @ P).ravel() / 40.0
        pole = max(np.linalg.eigvals(Ac).real)
        log('planar model at hip %+.0f deg: body %.4f kg, CoM %.1f mm above the axle and %+.1f mm ahead of it, I_b %.3g kg m2, fall time constant %.0f ms, K %s' % (
            math.degrees(th), M, l * 1000, off * 1000, I_b, 1000 / pole, np.round(K, 4).tolist()))
        return K
    K = lqr(STAND); lqr(0.0); lqr(LOW)
    kt, kb = WHEEL_STALL, WHEEL_STALL / WHEEL['velocity']
    st = {'x0': None}
    def control(hip_target):
        Rb = data.xmat[bid].reshape(3, 3); fwd = Rb[:, 0].copy(); fwd[2] = 0; fwd /= np.linalg.norm(fwd)
        ax = 0.5 * (data.xpos[wr] + data.xpos[wl]); rel = data.subtree_com[bid] - ax
        lean = math.atan2(float(rel @ fwd), float(rel[2])); pitch = math.asin(max(-1, min(1, -Rb[2, 0]))); prate = data.qvel[4]
        wv = np.array([data.qvel[va['wheel_r_joint']], data.qvel[va['wheel_l_joint']]])
        wpos = 0.5 * (data.qpos[qa['wheel_r_joint']] + data.qpos[qa['wheel_l_joint']])
        x = 0.040 * (pitch + wpos); vx = 0.040 * (prate + wv.mean())        # wheel absolute angle = pitch + hip + knee + wheel = pitch + wheel
        if st['x0'] is None: st['x0'] = x
        u = -float(K @ np.array([x - st['x0'], lean, vx, prate]))
        tau = np.clip(0.5 * u, -kt, kt)
        data.ctrl[wh_act] = np.clip((tau + kb * wv) / kt, -1, 1); data.ctrl[hip_act] = hip_target
        return lean, pitch
    def run(seconds, hip=lambda t: STAND, push=None, tilt=0.03, start=STAND, fresh=True):
        if fresh:      # start tilted by `tilt` from the balanced pitch of the starting leg angle
            data.qpos[:] = pose_qpos(start, balance_pitch(start) + tilt); data.qvel[:] = 0; data.ctrl[:] = 0; data.ctrl[hip_act] = start; st['x0'] = None; mujoco.mj_forward(model, data)
        t0 = data.time; res = dict(lean=0.0, pitch=0.0, hip=0.0, duty=0.0, eq=0.0, zmin=9, zmax=-9, fell=False)
        while data.time - t0 < seconds:
            t = data.time - t0; lean, pitch = control(hip(t))
            on = push and push[0] <= t < push[0] + push[2]; data.xfrc_applied[bid][0] = push[1] if on else 0.0
            mujoco.mj_step(model, data)
            res['lean'] = max(res['lean'], abs(lean)); res['pitch'] = max(res['pitch'], abs(pitch))
            res['hip'] = max(res['hip'], float(np.max(np.abs(data.actuator_force[hip_act])))); res['duty'] = max(res['duty'], float(np.max(np.abs(data.ctrl[wh_act]))))
            for sd in ('r', 'l'):
                res['eq'] = max(res['eq'], abs(data.qpos[qa['rocker_%s_joint' % sd]] - data.qpos[qa['hip_' + sd]]), abs(data.qpos[qa['knee_' + sd]] + data.qpos[qa['hip_' + sd]]))
            res['zmin'] = min(res['zmin'], data.qpos[2]); res['zmax'] = max(res['zmax'], data.qpos[2])
            if abs(lean) > 0.6: res['fell'] = True; break
        data.xfrc_applied[:] = 0
        return res
    r_ = run(5.0)
    log('balance at the standing pose (hip +20 deg) from 0.03 rad tilt, 5 s: fell %s, max lean %.3f rad, max duty %.2f, max hip servo %.3f N m (limit %.2f), parallelogram constraint error %.1e rad' % (
        r_['fell'], r_['lean'], r_['duty'], r_['hip'], HIP['effort'], r_['eq']))
    for F in (0.5, 1.0, 1.5, 2.0, 2.5):
        r_ = run(4.0, push=(1.0, F, 0.1))
        log('push %.1f N for 0.1 s at the standing pose: fell %s, max lean %.3f rad, max duty %.2f, max hip servo %.3f N m' % (F, r_['fell'], r_['lean'], r_['duty'], r_['hip']))
    def ramp(a, b, t0, t1):
        return lambda t: a + (b - a) * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    r_ = run(7.0, hip=lambda t: STAND if t < 1 else (ramp(STAND, LOW, 1, 3)(t) if t < 4 else ramp(LOW, HIGH, 4, 6)(t)))
    log('height change while balancing, 2 s ramps (hips +20 -> -40 -> +40 deg): fell %s, base height %.1f..%.1f mm, max body pitch %.1f deg, max lean %.3f rad, max hip servo %.3f N m, max duty %.2f' % (
        r_['fell'], r_['zmin'] * 1000, r_['zmax'] * 1000, math.degrees(r_['pitch']), r_['lean'], r_['hip'], r_['duty']))
    r_ = run(10.0, hip=lambda t: STAND if t < 1 else (ramp(STAND, LOW, 1, 4)(t) if t < 5 else ramp(LOW, HIGH, 5, 8)(t)))
    log('height change while balancing, 3 s ramps (about 20 mm/s): fell %s, base height %.1f..%.1f mm, max body pitch %.1f deg, max lean %.3f rad, max hip servo %.3f N m, max duty %.2f' % (
        r_['fell'], r_['zmin'] * 1000, r_['zmax'] * 1000, math.degrees(r_['pitch']), r_['lean'], r_['hip'], r_['duty']))
    for deg in (40, 20, 0, -20, -30, -40):
        th = math.radians(deg); r_ = run(3.0, hip=lambda t, th=th: th, start=th, tilt=0.0)
        Rb = data.xmat[bid].reshape(3, 3); feet = min(data.geom_xpos[g][2] for g in range(model.ngeom) if model.geom_bodyid[g] == bid and model.geom_group[g] == 3 and abs(model.geom_size[g][2] - 0.004) < 1e-4) - 0.004
        log('holding the body at hip %+d deg while balancing: base height %.1f mm, body pitch %+.1f deg (CoM over the axle), skid tip %.1f mm above the floor, max hip servo %.3f N m (limit %.2f), fell %s' % (
            deg, data.qpos[2] * 1000, math.degrees(math.asin(max(-1, min(1, -Rb[2, 0])))), feet * 1000, r_['hip'], HIP['effort'], r_['fell']))
    # park: lower while balancing to the lowest pose, then wheel motors off; the robot should tip back onto the skid
    run(3.5, hip=ramp(STAND, LOW, 0.5, 3.0))
    for k in range(3000):
        data.ctrl[wh_act] = 0.0; data.ctrl[hip_act] = LOW; mujoco.mj_step(model, data)
    w, x1, y1, z1 = data.qpos[3:7]
    log('park (balance down to -40 deg, motors off) 3 s: base height %.1f mm, pitch %.1f deg (- = nose up; tail tip touches near -24.5 in the park study), still moving %.1e' % (
        data.qpos[2] * 1000, math.degrees(math.asin(max(-1, min(1, 2 * (w * y1 - z1 * x1))))), float(np.abs(data.qvel).max())))
    # passive: servos hold the stand pose, no wheel control
    data.qpos[:] = pose_qpos(STAND, 0.02); data.qvel[:] = 0; data.ctrl[:] = 0; data.ctrl[hip_act] = STAND
    for _ in range(3000): mujoco.mj_step(model, data)
    log('passive 3 s: base height %.1f mm, finite %s' % (data.qpos[2] * 1000, bool(np.all(np.isfinite(data.qpos)))))
    # jammed wheels at full duty (body on a vertical slide: cannot roll or pitch)
    for deg in (40, 0):
        sj = mujoco.MjSpec.from_file(scene)
        for k_ in list(sj.keys): sj.delete(k_)          # keyframes hold the free joint's 7 numbers
        sj.delete(sj.joint('root'))
        sj.body('base_link').add_joint(name='z_only', type=mujoco.mjtJoint.mjJNT_SLIDE, axis=[0, 0, 1])
        mj = sj.compile(); dj = mujoco.MjData(mj); th = math.radians(deg)
        for sd in ('r', 'l'):
            dj.qpos[mj.joint('hip_' + sd).qposadr[0]] = th; dj.qpos[mj.joint('rocker_%s_joint' % sd).qposadr[0]] = th; dj.qpos[mj.joint('knee_' + sd).qposadr[0]] = -th
        mujoco.mj_forward(mj, dj); dj.qpos[mj.joint('z_only').qposadr[0]] = 0.040 - 0.5 * (dj.xpos[mj.body('wheel_r').id][2] + dj.xpos[mj.body('wheel_l').id][2]) + 0.0002
        ha = [mj.actuator('hip_r_servo').id, mj.actuator('hip_l_servo').id]; wa = [mj.actuator('wheel_r_motor').id, mj.actuator('wheel_l_motor').id]
        h_hold = 0.0; h_jam = 0.0
        for k in range(3000):
            dj.ctrl[ha] = th; dj.ctrl[wa] = 1.0 if k > 1500 else 0.0; mujoco.mj_step(mj, dj)
            if 1000 < k < 1500: h_hold = max(h_hold, float(np.max(np.abs(dj.actuator_force[ha]))))
            if k > 1600: h_jam = max(h_jam, float(np.max(np.abs(dj.actuator_force[ha]))))
        log('wheels jammed at full duty, hip %+d deg: hip servo %.3f N m holding -> %.3f N m with the wheels pushing (limit %.2f), leg moved %.1f deg' % (
            deg, h_hold, h_jam, HIP['effort'], math.degrees(dj.qpos[mj.joint('hip_r').qposadr[0]] - th)))
    open(os.path.join(OUT, 'balance_lqr.txt'), 'w').write(
        'Reference balance controller for v4 (LQR on the planar wheeled-inverted-pendulum model at the standing pose, hip +20 deg)\n'
        'state  = [x (m, wheel travel = 0.040 * (base pitch + mean wheel angle)), lean (rad, angle of the centre of mass over the axle,\n'
        '          + = forward; works at any leg height), vx (m/s), base pitch rate (rad/s)]\n'
        'torque = -K . state  (N m, total for both wheels; half to each wheel, + = drive forward)\n'
        'duty   = (torque_per_wheel + %.4f * wheel_speed_rad_s) / %.2f   (back-EMF compensation; MJCF wheel actuators take duty -1..1)\n'
        'K      = %s\n' % (kb, kt, np.round(K, 5).tolist()))
    m2 = mujoco.MjModel.from_xml_path(scene); log('scene loads standalone: nq %d nu %d neq %d nsensor %d' % (m2.nq, m2.nu, m2.neq, m2.nsensor))
    try:
        import PIL.Image as PI
        rend = mujoco.Renderer(model, 720, 960); cam = mujoco.MjvCamera(); cam.distance = 0.55; cam.elevation = -15
        shots = []
        for nm, th, az in (('stand', STAND, 135), ('mid', 0.0, 135), ('low', LOW, 135), ('high', HIGH, 135), ('stand_side', STAND, 90), ('low_side', LOW, 90)):
            data.qpos[:] = pose_qpos(th); mujoco.mj_forward(model, data)
            cam.lookat[:] = [0.0, 0.0, data.qpos[2] + 0.005]; cam.azimuth = az; rend.update_scene(data, cam)
            fn = os.path.join(OUT, 'sim_%s.png' % nm); PI.fromarray(rend.render()).save(fn); shots.append(os.path.basename(fn))
        log('snapshots: %s' % shots)
    except Exception as ex:
        log('snapshots skipped: %s' % str(ex).splitlines()[0][:160])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    LOG = open(os.path.join(HERE, 'build_log_v4.txt'), 'w')
    urdf, inertial, frames = main()
    try: mujoco_checks(urdf, inertial, frames)
    except Exception:
        import traceback; log('MuJoCo check failed:\n' + traceback.format_exc())
    LOG.close()
