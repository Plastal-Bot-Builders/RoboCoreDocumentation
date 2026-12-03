// The board on screen: the KiCad model (models/board.glb), turned by the IMU's quaternion, with parts that light up.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { PARTS, TAGS, SERVO_REFS, MOTOR_REFS } from './parts.js';
import { AVATARS, glowTexture } from './avatars.js';

// The model is in KiCad's GLB frame: x right, y up out of the top face, z towards the bottom edge (KiCad's y), metres.
// The board frame (the arrows printed beside the IMU) is X towards the antenna end, Y towards the left edge, Z up:
// board X = -z, board Y = -x, board Z = +y. The IMU's world frame is Z up; the scene is y up, so world -> scene is
// the inverse of the same rotation. Then a board quaternion q shows as  scene = W2S * q * M2B.
const M2B = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().set(
  0, 0, -1, 0,
  -1, 0, 0, 0,
  0, 1, 0, 0,
  0, 0, 0, 1));
const W2S = M2B.clone().invert();
const WORLD_Z = new THREE.Vector3(0, 0, 1);

const VIEWS = {            // camera directions from the board centre; the distance fits the board to the view
  iso: [0, 0.65, 0.76],
  top: [0, 1, 0.0001],
  front: [0, 0.19, 0.98],
};
const PRESS_DEPTH = 0.00025;  // how far a held button moves down on the model

export class Board3D {
  constructor(el, { onHover = () => {}, onPress = () => {} } = {}) {
    this.el = el;
    this.onHover = onHover;
    this.onPress = onPress;
    this.parts = {};
    this.tags = {};
    this.pressable = new Set();
    this.target = new THREE.Quaternion().copy(W2S).multiply(M2B);
    this.yaw0 = 0;
    this.lastQ = null;
    this.rings = [];
    this.beepUntil = 0;
    this.faultOn = false;
    this.avatars = {};               // stand-ins for the board, made when first shown (avatars.js)
    this.avatarLoads = {};           // the ones being made (the robot is a model that loads)
    this.avatar = null;              // the one on show, or null for the board itself
    this.avatarName = 'board';       // the one wanted
    this.shownName = 'board';        // the one on show; differs from the wanted one only while that loads
    this.led = [0, 0, 0];
    this.enc = [0, 0];
    this.bootDown = false;
    this.userDown = false;

    const r = this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    r.setPixelRatio(Math.min(devicePixelRatio, 2));
    r.toneMapping = THREE.NeutralToneMapping;
    r.toneMappingExposure = 1.05;
    el.appendChild(r.domElement);
    this.labels = new CSS2DRenderer();
    this.labels.domElement.className = 'tag-layer';
    el.appendChild(this.labels.domElement);

    this.scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(r);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.9;
    const key = new THREE.DirectionalLight(0xffffff, 1.6);
    key.position.set(-0.3, 0.6, 0.4);
    this.scene.add(key);

    this.camera = new THREE.PerspectiveCamera(30, 1, 0.005, 5);
    this.camera.position.set(...VIEWS.iso).multiplyScalar(0.18);
    this.radius = 0.043;      // half the board's diagonal; set properly once the model loads
    this.controls = new OrbitControls(this.camera, r.domElement);
    this.controls.enableDamping = true;
    this.controls.minDistance = 0.05;
    this.controls.maxDistance = 0.6;
    this.controls.enablePan = false;

    // A fixed floor grid, so a tilt reads as a tilt.
    const grid = new THREE.GridHelper(0.3, 30, 0x8a94a3, 0x8a94a3);
    grid.position.y = -0.03;
    grid.material.transparent = true;
    grid.material.opacity = 0.22;
    grid.material.depthWrite = false;
    this.scene.add(grid);

    this.pivot = new THREE.Group();            // turned by the IMU
    this.pivot.quaternion.copy(this.target);
    this.scene.add(this.pivot);

    this.ray = new THREE.Raycaster();
    this.pointer = new THREE.Vector2();
    this.pressed = null;
    const dom = r.domElement;
    dom.addEventListener('pointermove', (e) => this._hover(e));
    dom.addEventListener('pointerleave', () => this.onHover(null));
    dom.addEventListener('pointerdown', (e) => this._down(e), { capture: true });
    window.addEventListener('pointerup', () => this._up());
    window.addEventListener('pointercancel', () => this._up());

    new ResizeObserver(() => this._resize()).observe(el);
    this._resize();
    this.clock = new THREE.Clock();
    r.setAnimationLoop(() => this._frame());
  }

  async load(url, onProgress = () => {}) {
    const draco = new DRACOLoader().setDecoderPath(new URL('../vendor/three/addons/libs/draco/', import.meta.url).href);
    const gltf = await new GLTFLoader().setDRACOLoader(draco).loadAsync(url, (e) => e.total && onProgress(e.loaded / e.total));
    draco.dispose();
    const model = gltf.scene;
    const box = new THREE.Box3().setFromObject(model);
    const centre = box.getCenter(new THREE.Vector3());
    model.position.sub(centre);                     // turn about the middle of the board
    model.visible = this.shownName === 'board';
    this.pivot.add(model);
    this.model = model;
    this.size = box.getSize(new THREE.Vector3());
    this.radius = Math.hypot(this.size.x, this.size.z) / 2;
    this._resize();

    model.traverse((o) => {
      if (o.name && PARTS[o.name] !== undefined) this.parts[o.name] = o;
      else if (o.name && /^(SW|J|D|U|BZ|L|Q|F|C|R)\d+$/.test(o.name)) this.parts[o.name] = o;
    });
    // Parts that light up get their own materials, so the highlight stays on that part.
    for (const ref of ['SW202', 'SW203', 'D201', 'BZ201', 'U301', 'U202', ...SERVO_REFS, ...MOTOR_REFS, 'J102', 'J403', 'J404']) {
      const p = this.parts[ref];
      if (!p) continue;
      p.userData.restY = p.position.y;
      p.traverse((m) => {
        if (!m.isMesh) return;
        m.material = m.material.clone();
        m.userData.emissive0 = m.material.emissive.clone();
      });
    }
    this._addLed();
    this._addBuzzer();
    this._addAxes();
    for (const t of TAGS) this._addTag(t);
    return this;
  }

  // --- orientation ----------------------------------------------------------------------------------------
  /** q = [w, x, y, z] from the board, board frame -> world frame. */
  setOrientation(q) {
    if (!q || q.length !== 4) return;
    const qb = new THREE.Quaternion(q[1], q[2], q[3], q[0]).normalize();
    this.lastQ = qb.clone();
    const zero = new THREE.Quaternion().setFromAxisAngle(WORLD_Z, -this.yaw0);
    this.target.copy(W2S).multiply(zero).multiply(qb).multiply(M2B);
  }

  /** Heading of the board's X axis around the world's vertical, radians. */
  static heading(qb) {
    const x = new THREE.Vector3(1, 0, 0).applyQuaternion(qb);
    return Math.atan2(x.y, x.x);
  }

  /** Takes the current heading as straight ahead (the IMU has no compass, so heading drifts slowly). */
  recentre() {
    this.yaw0 = this.lastQ ? Board3D.heading(this.lastQ) : 0;
    if (this.lastQ) this.setOrientation([this.lastQ.w, this.lastQ.x, this.lastQ.y, this.lastQ.z]);
  }

  /** Back to flat, e.g. when the stream restarts (the board resets its orientation on `stream on`). */
  resetOrientation() {
    this.yaw0 = 0;
    this.lastQ = null;
    this.target.copy(W2S).multiply(M2B);
  }

  // --- the board or a stand-in ---------------------------------------------------------------------------
  /**
   * Shows the board ('board') or a stand-in from avatars.js ('plane', 'robot') that follows the same orientation.
   * Resolves when it is on show; rejects when its model can't be loaded (what was on show stays).
   */
  async setAvatar(name) {
    if (name !== 'board' && !AVATARS[name]) return;
    this.avatarName = name;                               // a later choice wins over one that is still loading
    if (name !== 'board' && !this.avatars[name]) {
      this.avatarLoads[name] ??= Promise.resolve().then(() => AVATARS[name]());
      let made;
      try {
        made = await this.avatarLoads[name];
      } catch (error) {
        delete this.avatarLoads[name];                    // so it can be tried again
        if (this.avatarName === name) this.avatarName = this.shownName;
        throw error;
      }
      if (!this.avatars[name]) {
        made.group.scale.setScalar(this.radius / made.radius);   // it reaches as far as the board's corners: the view fits both
        made.group.visible = false;
        this.pivot.add(made.group);
        this.avatars[name] = made;
      }
    }
    const show = this.avatarName;
    if (show !== 'board' && !this.avatars[show]) return;  // another stand-in was chosen meanwhile and still loads
    this.shownName = show;
    if (this.model) this.model.visible = show === 'board';
    for (const [key, made] of Object.entries(this.avatars)) made.group.visible = key === show;
    this.avatar = this.avatars[show] || null;
    this.avatar?.setBeacon(this.led);
    this.avatar?.setWheels?.(this.enc);
    this.avatar?.setButtons?.(this.userDown, this.bootDown);
    this.avatar?.setSonar?.(this.sonarCm ?? null);
    this.onHover(null);
  }

  /** Encoder counts [motor 1, motor 2]: a stand-in with wheels (the robot) turns them. */
  setWheels(counts) {
    this.enc = counts;
    this.avatar?.setWheels?.(counts);
  }

  /** The ultrasonic reading in cm (null: no echo or no sensor): the robot stand-in draws its sensor's beam. */
  setSonar(cm) {
    this.sonarCm = cm ?? null;
    this.avatar?.setSonar?.(this.sonarCm);
  }

  /** Stops drawing while something else covers the view (the game), and starts again. */
  pause(on) {
    this.clock.getDelta();
    this.renderer.setAnimationLoop(on ? null : () => this._frame());
  }

  // --- parts ----------------------------------------------------------------------------------------------
  _glow(ref, color, intensity) {
    const p = this.parts[ref];
    if (!p) return;
    p.traverse((m) => {
      if (!m.isMesh || !m.userData.emissive0) return;
      if (color == null) m.material.emissive.copy(m.userData.emissive0);
      else m.material.emissive.set(color);
      m.material.emissiveIntensity = color == null ? 1 : intensity;
    });
  }

  setButton(ref, down) {
    if (ref === 'SW203') this.userDown = down;      // a stand-in answers the buttons too: the plane's propeller,
    if (ref === 'SW202') this.bootDown = down;      // the robot's gripper (USER) and lift (BOOT)
    this.avatar?.setButtons?.(this.userDown, this.bootDown);
    const p = this.parts[ref];
    if (!p || p.userData.restY === undefined) return;
    p.position.y = p.userData.restY - (down ? PRESS_DEPTH : 0);
    this._glow(ref, down ? 0xf2b01e : null, 0.9);
    this._tagState(ref === 'SW203' ? 'user' : 'boot', down ? 'on' : '');
  }

  setLed(rgb) {
    this.led = rgb;
    this.avatar?.setBeacon(rgb);
    const [r, g, b] = rgb.map((v) => Math.max(0, Math.min(255, v)) / 255);
    const lum = Math.max(r, g, b);
    const c = new THREE.Color(r, g, b);
    if (this.ledDie) {
      for (const m of this.ledDie) {
        m.material.emissive.copy(lum > 0 ? c : m.userData.emissive0);
        m.material.emissiveIntensity = lum > 0 ? 2.5 : 1;
      }
    }
    if (this.ledGlow) {
      this.ledGlow.material.color.copy(c);
      this.ledGlow.material.opacity = lum * 0.9;
      this.ledGlow.visible = lum > 0;
      this.ledLight.color.copy(c);
      this.ledLight.intensity = lum * 0.02;
    }
    this._tagState('rgb', lum > 0 ? 'on' : '', lum > 0 ? `#${c.getHexString()}` : '');
  }

  beep(ms) {
    this.beepStart = performance.now();
    this.beepUntil = this.beepStart + Math.max(ms, 250);
    this._tagState('buzzer', 'on');
  }

  setServo(i, on, us) {
    const ref = SERVO_REFS[i];
    this._glow(ref, on ? 0x3b82f6 : null, 0.8);
    this._tagState(`servo${i + 1}`, on ? 'on' : '', on && us ? `${us} µs` : '');
  }

  setMotor(i, active, text) {
    this._glow(MOTOR_REFS[i], active ? 0xf2b01e : null, 0.9);
    this._tagState(`motor${i + 1}`, active ? 'on' : '', text || '');
  }

  setFault(on) {
    this.faultOn = on;
    if (!on) this._glow('U301', null);
  }

  setTag(key, text, state) {
    this._tagState(key, state ?? this.tags[key]?.state ?? '', text);
  }

  showTags(on) {
    for (const t of Object.values(this.tags)) t.obj.visible = on;
  }

  showAxes(on) {
    if (this.axes) this.axes.visible = on;
  }

  setPressable(refs) {
    this.pressable = new Set(refs);
  }

  /** Camera distance at which the whole board fits the view, with a margin for the tags. */
  fitDistance() {
    const v = THREE.MathUtils.degToRad(this.camera.fov) / 2;
    const h = Math.atan(Math.tan(v) * this.camera.aspect);
    return (this.radius * 1.02) / Math.sin(Math.min(v, h));
  }

  view(name) {
    const to = new THREE.Vector3(...(VIEWS[name] || VIEWS.iso)).normalize().multiplyScalar(this.fitDistance());
    const from = this.camera.position.clone();
    const t0 = performance.now();
    this.controls.target.set(0, 0, 0);
    this.anim = (now) => {
      const k = Math.min(1, (now - t0) / 450);
      const e = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
      this.camera.position.lerpVectors(from, to, e);
      if (k >= 1) this.anim = null;
    };
  }

  // --- extras on the model -------------------------------------------------------------------------------
  _addLed() {
    const p = this.parts.D201;
    if (!p) return;
    this.ledDie = [];
    p.traverse((m) => { if (m.isMesh) this.ledDie.push(m); });
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({
      map: glowTexture(), color: 0xffffff, transparent: true, opacity: 0, depthWrite: false,
      blending: THREE.AdditiveBlending,
    }));
    glow.scale.set(0.012, 0.012, 1);
    glow.position.y = 0.0012;
    glow.visible = false;
    p.add(glow);
    const light = new THREE.PointLight(0xffffff, 0, 0.04, 2);
    light.position.y = 0.003;
    p.add(light);
    this.ledGlow = glow;
    this.ledLight = light;
  }

  _addBuzzer() {
    const p = this.parts.BZ201;
    if (!p) return;
    for (let i = 0; i < 3; i++) {
      const ring = new THREE.Mesh(
        new THREE.RingGeometry(0.0036, 0.0042, 48),
        new THREE.MeshBasicMaterial({ color: 0xf2b01e, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }));
      ring.rotation.x = -Math.PI / 2;
      ring.position.y = 0.003;
      ring.visible = false;
      p.add(ring);
      this.rings.push(ring);
    }
  }

  _addAxes() {
    const p = this.parts.U202;
    if (!p || !this.model) return;
    const at = new THREE.Vector3();
    p.getWorldPosition(at);
    this.pivot.worldToLocal(at);
    const g = new THREE.Group();
    g.position.copy(at);
    g.position.y += 0.0012;
    const L = 0.016;
    const axes = [
      ['X', new THREE.Vector3(0, 0, -1), 0xff4d4f],   // board X: towards the antenna end
      ['Y', new THREE.Vector3(-1, 0, 0), 0xb4ff39],   // board Y: towards the left edge (lime: plain green vanishes on the mask)
      ['Z', new THREE.Vector3(0, 1, 0), 0x5aa9ff],    // board Z: out of the top face
    ];
    for (const [name, dir, color] of axes) {
      const a = new THREE.ArrowHelper(dir, new THREE.Vector3(), L, color, 0.0045, 0.003);
      for (const part of [a.line, a.cone]) {          // drawn last and over everything, so tall parts can't hide them
        Object.assign(part.material, { depthTest: false, depthWrite: false, transparent: true });
        part.renderOrder = 10;
      }
      g.add(a);
      const el = document.createElement('div');
      el.className = 'axis-tag';
      el.textContent = name;
      el.style.color = `#${new THREE.Color(color).getHexString()}`;
      const tag = new CSS2DObject(el);
      tag.position.copy(dir).multiplyScalar(L + 0.003);
      g.add(tag);
    }
    g.visible = false;
    this.pivot.add(g);
    this.axes = g;
  }

  _addTag({ key, ref, name }) {
    const p = this.parts[ref];
    if (!p) return;
    const el = document.createElement('div');
    el.className = 'tag';
    el.innerHTML = `<b></b><span></span>`;
    el.querySelector('b').textContent = name;
    const obj = new CSS2DObject(el);
    obj.position.set(0, 0.0022, 0);
    obj.center.set(0.5, 1);
    p.add(obj);
    this.tags[key] = { el, obj, state: '', text: '' };
  }

  _tagState(key, state, text) {
    const t = this.tags[key];
    if (!t) return;
    if (state !== t.state) {
      t.el.classList.toggle('on', state === 'on');
      t.el.classList.toggle('warn', state === 'warn');
      t.state = state;
    }
    if (text !== undefined && text !== t.text) {
      t.el.querySelector('span').textContent = text;
      t.text = text;
    }
  }

  // --- pointer --------------------------------------------------------------------------------------------
  _pick(e) {
    if (!this.model?.visible) return null;          // a stand-in is on show: no parts to point at
    const rect = this.renderer.domElement.getBoundingClientRect();
    this.pointer.set(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
    this.ray.setFromCamera(this.pointer, this.camera);
    const hit = this.ray.intersectObject(this.model, true).find((h) => h.object.isMesh);
    if (!hit) return null;
    for (let o = hit.object; o && o !== this.model; o = o.parent) {
      if (this.parts[o.name] === o) return o.name;
    }
    return null;
  }

  _hover(e) {
    if (this.pressed) return;
    const ref = this._pick(e);
    this.renderer.domElement.style.cursor = ref && this.pressable.has(ref) ? 'pointer' : '';
    this.onHover(ref ? { ref, name: PARTS[ref] || '', x: e.clientX, y: e.clientY } : null);
  }

  _down(e) {
    const ref = this._pick(e);
    if (ref && this.pressable.has(ref)) {
      this.controls.enabled = false;      // a press, not an orbit
      this.pressed = ref;
      this.onPress(ref, true);
    }
  }

  _up() {
    if (!this.pressed) return;
    this.onPress(this.pressed, false);
    this.pressed = null;
    this.controls.enabled = true;
  }

  // --- loop -----------------------------------------------------------------------------------------------
  _resize() {
    const w = this.el.clientWidth || 1;
    const h = this.el.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    this.renderer.domElement.style.width = `${w}px`;
    this.renderer.domElement.style.height = `${h}px`;
    this.labels.setSize(w, h);
    const before = this.fit;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.fit = this.fitDistance();
    // keep the board filling the view as the window changes, and any zoom the user chose
    const zoom = before ? this.camera.position.length() / before : 1;
    this.camera.position.setLength(this.fit * zoom);
  }

  _frame() {
    const dt = Math.min(0.1, this.clock.getDelta());
    const now = performance.now();
    this.pivot.quaternion.slerp(this.target, 1 - Math.exp(-dt * 22));
    if (this.anim) this.anim(now);
    this.controls.update();
    this.avatar?.update(dt, this.userDown ? 2.4 : 1);

    const beeping = now < this.beepUntil;
    this.rings.forEach((ring, i) => {
      ring.visible = beeping;
      if (!beeping) return;
      const k = (((now - this.beepStart) / 700) + i / 3) % 1;
      ring.scale.setScalar(1 + k * 2.4);
      ring.material.opacity = (1 - k) * 0.9;
    });
    if (!beeping && this.tags.buzzer?.state === 'on') this._tagState('buzzer', '');

    if (this.faultOn) {
      const k = 0.5 + 0.5 * Math.sin(now / 160);
      this._glow('U301', 0xe5484d, 0.4 + 1.2 * k);
    }
    this.renderer.render(this.scene, this.camera);
    this.labels.render(this.scene, this.camera);
  }
}
