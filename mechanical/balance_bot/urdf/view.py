"""Open the RoboCore wheel-leg bot in the MuJoCo viewer and drive it with the keyboard (v3 = rev 3 of the CAD,
by default; --v4 for the current robot, Fusion v91; --v2 for rev 1 of the v2 legs, --v1 for the first design).

    uv run --no-project --python 3.12 --with mujoco --with numpy mjpython view.py               # drive v3
    uv run --no-project --python 3.12 --with mujoco --with numpy mjpython view.py --v2          # drive v2 (rev 1)
    uv run --no-project --python 3.12 --with mujoco --with numpy mjpython view.py --v4          # drive v4 (current robot)
    uv run --no-project --python 3.12 --with mujoco --with numpy mjpython view.py --v1          # drive v1
    uv run --no-project --python 3.12 --with mujoco --with numpy mjpython view.py --no-control  # no controller: it falls
    uv run --no-project --python 3.12 --with mujoco --with numpy python view.py --test          # headless check (add --v2 / --v1)

On macOS the viewer needs mjpython (it comes with the mujoco package); the headless check runs under plain python.

Keys (click the 3D view first so it has the keyboard):
  Up / Down      faster forward / faster backward, in steps of 0.05 m/s (up to 0.30 m/s)
  Left / Right   turn left / right, in steps of 0.5 rad/s (up to 2 rad/s)
  Space          stop
  = / -          body taller / lower in 5 deg steps (v3, v4: legs -40 to +40 deg; v2: -30 to +55)
  Enter          v3, v4: park (lowers, switches the wheel motors off, tips back onto the tail skid) / stand up again
                 v2: sit down on the feet / stand up again
  Backspace      put the robot back at the start
Mouse:
  push it: double-click the body, then hold Ctrl and drag with the right mouse button
  Esc frees the camera (it follows the robot). v1 only: the hip sliders in the Control panel tilt the body.
"""
import math
import os
import sys
import time

import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = next((v for v in ('v1', 'v2', 'v4') if '--' + v in sys.argv), 'v3')
FOLDER = {'v1': 'robocore_wheel_leg', 'v2': 'robocore_wheel_leg_v2', 'v3': 'robocore_wheel_leg_v3',
          'v4': 'robocore_wheel_leg_v4'}[VERSION]
SCENE = os.path.join(HERE, FOLDER, FOLDER + '_scene.xml')
GAINS = os.path.join(HERE, FOLDER, 'balance_lqr.txt')
R_W = 0.040            # wheel radius (m)
LEAN_OFF = 0.60        # motors off beyond this lean (rad), like a firmware fall guard
LEAN_ON = 0.20         # motors back on below this lean
KEY_SPACE, KEY_BACKSPACE, KEY_RIGHT, KEY_LEFT, KEY_DOWN, KEY_UP = 32, 259, 262, 263, 264, 265   # GLFW key codes
KEY_ENTER, KEY_MINUS, KEY_EQUAL, KEY_KP_SUB, KEY_KP_ADD = 257, 45, 61, 333, 334
# leg angles (deg): stand, lowest, highest, sit/park angle, lowered-to-before-motors-off, motors back on above (stand-up)
LEG_SET = {'v2': (40.0, -30.0, 55.0, -55.0, -30.0, -40.0),     # rev 1: sits level on two feet at -55 (feet 9 mm clear at -30)
           'v3': (20.0, -40.0, 40.0, -40.0, -40.0, -90.0)}     # rev 3 (video design): parks by tipping back onto the tail skid
LEG_SET['v4'] = LEG_SET['v3']                                 # same leg geometry, new body, wheels and stiffer legs
HIP_STAND, HIP_LOW, HIP_HIGH, HIP_SIT, HIP_SIT_FROM, HIP_FEET_CLEAR = (math.radians(a) for a in LEG_SET.get(VERSION, LEG_SET['v2']))
HIP_STEP, HIP_RATE = math.radians(5.0), 0.6                                                     # rad per key press, rad/s


def load_gains():
    for line in open(GAINS):
        if line.startswith('K'):
            return np.array([float(v) for v in line.split('=', 1)[1].strip(' []\n').split(',')])
    raise RuntimeError('no K line in ' + GAINS)


class Driver:
    """Balance with the reference LQR and follow speed, turn-rate and (v2) height commands.

    LQR state: [wheel travel - travel reference, lean of the centre of mass over the axle, forward speed - speed
    reference, pitch rate]. The centre-of-mass lean keeps the balance point right at any leg pose. Turning adds a torque
    difference between the wheels from a yaw-rate PI loop on the gyro. v2: the driver also sets the two hip servos
    (rate-limited) and runs the sit / stand sequence."""

    V_STEP, V_MAX, ACCEL = 0.05, 0.30, 0.5          # m/s, m/s, m/s^2
    W_STEP, W_MAX, YAW_ACCEL = 0.5, 2.0, 5.0        # rad/s, rad/s, rad/s^2
    K_YAW, KI_YAW = 0.01, 0.05                      # yaw-rate loop: N m per rad/s of error, N m per rad of summed error
    DIFF_MAX = 0.05                                 # N m, cap on the torque difference between the wheels
    X_ERR_MAX = 0.05                                # m, travel error the controller may see (anti-windup)

    def __init__(self, m):
        self.K = load_gains()
        self.v2 = any(m.joint(i).name == 'knee_r' for i in range(m.njnt))
        self.base = m.body('base_link').id
        self.wr, self.wl = m.body('wheel_r').id, m.body('wheel_l').id
        self.q = {n: m.joint(n).qposadr[0] for n in ('hip_r', 'hip_l', 'wheel_r_joint', 'wheel_l_joint')}
        self.v = {n: m.joint(n).dofadr[0] for n in self.q}
        self.root_v = m.joint('root').dofadr[0]
        self.act = [m.actuator('wheel_r_motor').id, m.actuator('wheel_l_motor').id]
        self.hip_act = [m.actuator('hip_r_servo').id, m.actuator('hip_l_servo').id]
        self.kt = float(m.actuator_gainprm[self.act[0], 0])          # stall torque per unit duty
        self.kb = float(-m.actuator_biasprm[self.act[0], 2])         # back-EMF torque per rad/s
        self.reset_request = False
        self.restart()

    def restart(self):
        self.on, self.x_ref, self.t_last = True, None, -1.0
        self.v_cmd = self.w_cmd = self.v_ref = self.w_ref = self.yaw_int = 0.0
        self.lean = self.vx = self.yaw_rate = self.hip = 0.0
        self.mode, self.h_cmd, self.h_ref = 'balance', HIP_STAND, None

    def key(self, code):                                             # runs on the viewer's thread: only set numbers
        if code == KEY_UP:
            self.v_cmd = min(round(self.v_cmd + self.V_STEP, 2), self.V_MAX)
        elif code == KEY_DOWN:
            self.v_cmd = max(round(self.v_cmd - self.V_STEP, 2), -self.V_MAX)
        elif code == KEY_LEFT:
            self.w_cmd = min(round(self.w_cmd + self.W_STEP, 2), self.W_MAX)
        elif code == KEY_RIGHT:
            self.w_cmd = max(round(self.w_cmd - self.W_STEP, 2), -self.W_MAX)
        elif code == KEY_SPACE:
            self.v_cmd = self.w_cmd = 0.0
        elif code == KEY_BACKSPACE:
            self.reset_request = True
        elif self.v2 and code in (KEY_EQUAL, KEY_KP_ADD) and self.mode == 'balance':
            self.h_cmd = min(self.h_cmd + HIP_STEP, HIP_HIGH)
        elif self.v2 and code in (KEY_MINUS, KEY_KP_SUB) and self.mode == 'balance':
            self.h_cmd = max(self.h_cmd - HIP_STEP, HIP_LOW)
        elif self.v2 and code == KEY_ENTER:
            if self.mode == 'balance':
                self.mode = 'sitting'; self.v_cmd = self.w_cmd = 0.0
            elif self.mode == 'sat':
                self.mode = 'standing'

    def legs(self, d, dt):
        """v2 leg modes; returns whether the wheel motors may run."""
        self.hip = 0.5 * (d.qpos[self.q['hip_r']] + d.qpos[self.q['hip_l']])
        if self.h_ref is None: self.h_ref = self.hip
        motors = True
        if self.mode == 'sitting':
            target = HIP_SIT_FROM
            if abs(self.hip - HIP_SIT_FROM) < 0.03 and abs(self.h_ref - HIP_SIT_FROM) < 1e-6: self.mode = 'sat'
        if self.mode == 'sat':
            target = HIP_SIT; motors = False
        elif self.mode == 'standing':
            target = HIP_STAND; motors = self.hip > HIP_FEET_CLEAR
            if motors: self.mode, self.h_cmd, self.x_ref, self.on = 'balance', HIP_STAND, None, True
        elif self.mode == 'balance':
            target = self.h_cmd
        self.h_ref += float(np.clip(target - self.h_ref, -HIP_RATE * dt, HIP_RATE * dt))
        d.ctrl[self.hip_act] = self.h_ref
        return motors

    def __call__(self, m, d):
        if d.time < self.t_last:                                     # the data was reset
            self.restart()
        self.t_last = d.time
        dt = m.opt.timestep
        R = d.xmat[self.base].reshape(3, 3)
        fwd = R[:, 0].copy(); fwd[2] = 0.0; fwd /= max(np.linalg.norm(fwd), 1e-9)
        axle = 0.5 * (d.xpos[self.wr] + d.xpos[self.wl])
        rel = d.subtree_com[self.base] - axle
        lean = math.atan2(float(rel @ fwd), float(rel[2]))
        pitch = math.asin(max(-1.0, min(1.0, -R[2, 0])))
        w_body = d.qvel[self.root_v + 3:self.root_v + 6]
        prate = float(w_body[1])                                     # body-frame pitch rate
        yaw_rate = float((R @ w_body)[2])                            # gyro yaw rate in the world, + = turning left
        wv = np.array([d.qvel[self.v['wheel_r_joint']], d.qvel[self.v['wheel_l_joint']]])
        wheel = 0.5 * (d.qpos[self.q['wheel_r_joint']] + d.qpos[self.q['wheel_l_joint']])
        if self.v2:          # parallelogram: the shin stays parallel to the body, so the wheel's absolute angle is pitch + wheel
            x = R_W * (pitch + wheel); vx = R_W * (prate + wv.mean())
            motors = self.legs(d, dt)
        else:                # v1: the wheel turns with the leg as well
            hip = 0.5 * (d.qpos[self.q['hip_r']] + d.qpos[self.q['hip_l']])
            hip_v = 0.5 * (d.qvel[self.v['hip_r']] + d.qvel[self.v['hip_l']])
            x = R_W * (pitch + hip + wheel); vx = R_W * (prate + hip_v + wv.mean()); motors = True
        self.lean, self.vx, self.yaw_rate = lean, vx, yaw_rate
        if self.on and abs(lean) > LEAN_OFF:
            self.on = False
        elif not self.on and abs(lean) < LEAN_ON and motors:
            self.on, self.x_ref = True, None
        if not (self.on and motors):
            self.v_ref = self.w_ref = self.yaw_int = 0.0; self.x_ref = None
            d.ctrl[self.act] = 0.0
            return
        self.v_ref += float(np.clip(self.v_cmd - self.v_ref, -self.ACCEL * dt, self.ACCEL * dt))
        self.w_ref += float(np.clip(self.w_cmd - self.w_ref, -self.YAW_ACCEL * dt, self.YAW_ACCEL * dt))
        self.x_ref = x if self.x_ref is None else self.x_ref + self.v_ref * dt
        ex = float(np.clip(x - self.x_ref, -self.X_ERR_MAX, self.X_ERR_MAX))
        self.x_ref = x - ex
        u = -float(self.K @ np.array([ex, lean, vx - self.v_ref, prate]))   # total wheel torque for balance and speed
        e_yaw = self.w_ref - yaw_rate
        lim = 0.5 * self.DIFF_MAX / self.KI_YAW
        self.yaw_int = float(np.clip(self.yaw_int + e_yaw * dt, -lim, lim))
        diff = float(np.clip(self.K_YAW * e_yaw + self.KI_YAW * self.yaw_int, -self.DIFF_MAX, self.DIFF_MAX))
        tau = np.clip(0.5 * u + np.array([diff, -diff]), -self.kt, self.kt)  # right wheel forward = turn left
        d.ctrl[self.act] = np.clip((tau + self.kb * wv) / self.kt, -1.0, 1.0)

    def status(self):
        legs = '\nlegs   %+.0f deg (%s)' % (math.degrees(self.hip), self.mode) if self.v2 else ''
        help_ = 'Up/Down speed   Left/Right turn\nSpace stop   Backspace reset\nCtrl + right-drag pushes'
        if self.v2: help_ += '\n= / - height   Enter sit/stand'
        if not self.on:
            return 'motors off (fallen or sitting)' + legs, 'Enter stands up (v2), Backspace resets'
        return ('speed  %+.2f m/s  (set %+.2f)\nturn   %+.1f rad/s (set %+.1f)\nlean   %+.1f deg%s'
                % (self.vx, self.v_cmd, self.yaw_rate, self.w_cmd, math.degrees(self.lean), legs), help_)


def load():
    m = mujoco.MjModel.from_xml_path(SCENE)
    d = mujoco.MjData(m)
    m.stat.center[:] = [0.0, 0.0, 0.07]
    m.stat.extent = 0.25
    m.vis.global_.azimuth = 140.0
    m.vis.global_.elevation = -15.0
    reset(m, d)
    return m, d


def reset(m, d):
    """Start from the balanced 'stand' keyframe when the scene has one (v2), else from the model's zero pose."""
    if any(m.key(i).name == 'stand' for i in range(m.nkey)): mujoco.mj_resetDataKeyframe(m, d, m.key('stand').id)
    else: mujoco.mj_resetData(m, d)
    mujoco.mj_forward(m, d)


def test():
    m, d = load()
    ctl = Driver(m)
    mujoco.set_mjcb_control(ctl)
    base = m.body('base_link').id

    def run(label, sec, keys=(), push=0.0):
        for k in keys:
            ctl.key(k)
        t0 = d.time; worst = duty = 0.0; vs, ws = [], []
        while d.time - t0 < sec:
            t = d.time - t0
            fwd = d.xmat[base].reshape(3, 3)[:, 0].copy(); fwd[2] = 0.0; fwd /= np.linalg.norm(fwd)   # push along the robot's heading
            d.xfrc_applied[base, 0:3] = push * fwd if 1.0 <= t < 1.1 else 0.0
            mujoco.mj_step(m, d)
            worst = max(worst, abs(ctl.lean)); duty = max(duty, float(np.max(np.abs(d.ctrl[ctl.act]))))
            if t > sec - 1.0:
                vs.append(ctl.vx); ws.append(ctl.yaw_rate)
        d.xfrc_applied[:] = 0.0
        pitch = math.asin(max(-1.0, min(1.0, -d.xmat[base].reshape(3, 3)[2, 0])))
        legs = ' legs %+3.0f deg (%s)' % (math.degrees(ctl.hip), ctl.mode) if ctl.v2 else ''
        print('%-30s max lean %.3f, max duty %.2f, motors on %-5s | last 1 s: speed %+.3f (set %+.2f), turn %+.2f (set %+.1f) | '
              'base z %.1f mm, pitch %+.1f deg%s' % (label, worst, duty, ctl.on, np.mean(vs), ctl.v_cmd, np.mean(ws), ctl.w_cmd,
                                                    d.qpos[2] * 1000, math.degrees(pitch), legs))

    print('model %s (%s)' % (VERSION, os.path.relpath(SCENE, HERE)))
    run('stand 4 s', 4.0)
    run('push 1.5 N for 0.1 s', 4.0, push=1.5)
    run('Up x4 (0.20 m/s)', 5.0, keys=[KEY_UP] * 4)
    run('Left x3 (turn 1.5 rad/s)', 4.0, keys=[KEY_LEFT] * 3)
    run('Up x2, Left x1 (0.30, 2.0)', 4.0, keys=[KEY_UP] * 2 + [KEY_LEFT])
    run('Space (stop)', 4.0, keys=[KEY_SPACE])
    run('Down x4 (back 0.20 m/s)', 5.0, keys=[KEY_DOWN] * 4)
    run('Space (stop)', 4.0, keys=[KEY_SPACE])
    if ctl.v2:
        run('- x14 (lowest, -30 deg)', 5.0, keys=[KEY_MINUS] * 14)
        run('Up x4 while low (0.20 m/s)', 4.0, keys=[KEY_UP] * 4)
        run('Space, = x17 (highest, +55)', 5.0, keys=[KEY_SPACE] + [KEY_EQUAL] * 17)
        run('Up x4 while high (0.20 m/s)', 4.0, keys=[KEY_UP] * 4)
        run('Space, - x3 (+40)', 4.0, keys=[KEY_SPACE] + [KEY_MINUS] * 3)
        run('Enter (sit down)', 6.0, keys=[KEY_ENTER])
        run('Enter (stand up)', 6.0, keys=[KEY_ENTER])
        run('push 1.5 N after standing up', 4.0, push=1.5)
    mujoco.set_mjcb_control(None)


def main():
    if '--test' in sys.argv:
        return test()
    import mujoco.viewer
    m, d = load()
    ctl = None if '--no-control' in sys.argv else Driver(m)
    mujoco.set_mjcb_control(ctl)
    try:
        viewer = mujoco.viewer.launch_passive(m, d, key_callback=ctl.key if ctl else None)
    except RuntimeError as e:
        sys.exit('%s\nStart it with mjpython instead of python (see the top of view.py).' % e)
    print(__doc__)
    with viewer as v:
        v.cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING                 # follow the robot; Esc frees the camera
        v.cam.trackbodyid = m.body('base_link').id
        v.cam.distance, v.cam.azimuth, v.cam.elevation = 0.75, 140.0, -15.0
        wall0, sim0 = time.perf_counter(), d.time
        while v.is_running():
            with v.lock():
                if ctl and ctl.reset_request:
                    ctl.reset_request = False
                    reset(m, d)
                if d.time < sim0:                                       # reset from the viewer or the key
                    wall0, sim0 = time.perf_counter(), d.time
                target = sim0 + (time.perf_counter() - wall0)
                n = 0
                while d.time < target and n < 40:
                    mujoco.mj_step(m, d); n += 1
                if d.time < target - 0.05:                              # cannot keep up: run slower than real time
                    wall0, sim0 = time.perf_counter(), d.time
            v.sync()
            if ctl:
                v.set_texts([(None, mujoco.mjtGridPos.mjGRID_BOTTOMLEFT, *ctl.status())])
            time.sleep(0.002)


if __name__ == '__main__':
    main()
