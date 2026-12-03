// Stand-ins for the board in the 3D view and the game: the same pose, a different shape.
// Every stand-in is built in the board model's frame, so the board's orientation applies unchanged:
//   -z = the antenna end (the nose, the robot's front), -x = the board's left edge (the left wing, the left wheel),
//   +y = out of the top face.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';

const NAVY = 0x1b2a41;
const YELLOW = 0xf2b01e;
const CREAM = 0xf7f1e3;

const solid = (color, extra = {}) => new THREE.MeshStandardMaterial({
  color, roughness: 0.55, metalness: 0.05, flatShading: true, ...extra,
});

/** A soft round glow, for LEDs and beacons. */
export function glowTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)');
  r.addColorStop(0.25, 'rgba(255,255,255,0.55)');
  r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r;
  g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** A small lamp with a glow that shows the board's RGB LED. Returns { lamp, set(rgb) }. */
function makeLamp(radius, glowSize) {
  const material = new THREE.MeshStandardMaterial({ color: 0x8c96a3, emissive: 0x000000, roughness: 0.3 });
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(radius, 12, 8), material);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTexture(), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  glow.scale.set(glowSize, glowSize, 1);
  glow.visible = false;
  lamp.add(glow);
  return {
    lamp,
    set(rgb) {
      const [r, g, b] = rgb.map((v) => Math.max(0, Math.min(255, v)) / 255);
      const lum = Math.max(r, g, b);
      material.emissive.setRGB(r, g, b);
      material.emissiveIntensity = lum > 0 ? 2.5 : 1;
      glow.material.color.setRGB(r, g, b);
      glow.material.opacity = lum * 0.9;
      glow.visible = lum > 0;
    },
  };
}

/** A wing-shaped slab: narrower and thinner at the tips, swept back and raised a little. */
function wing(span, chord, thick, { taper = 0.55, sweep = 0.05, dihedral = 0.1 } = {}) {
  const geo = new THREE.BoxGeometry(span, thick, chord, 2, 1, 1);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const k = Math.abs(p.getX(i)) / (span / 2);          // 0 at the root, 1 at the tip
    p.setZ(i, p.getZ(i) * (1 - (1 - taper) * k) + sweep * k);
    p.setY(i, p.getY(i) * (1 - 0.5 * k) + dihedral * k * (span / 2));
  }
  geo.computeVertexNormals();
  return geo;
}

/**
 * A small propeller plane in RoboCore colours, 1 unit from wing tip to wing tip.
 * Returns { group, setBeacon(rgb), update(dt, throttle) }: the beacon shows the board's RGB LED.
 */
export function makePlane() {
  const group = new THREE.Group();
  const navy = solid(NAVY);
  const yellow = solid(YELLOW);
  const cream = solid(CREAM);
  const add = (geo, material, x = 0, y = 0, z = 0) => {
    const m = new THREE.Mesh(geo, material);
    m.position.set(x, y, z);
    group.add(m);
    return m;
  };

  // Fuselage: a profile (radius, position along the body) turned round the body's axis.
  const profile = [[0, -0.43], [0.05, -0.43], [0.085, -0.34], [0.1, -0.2], [0.1, 0], [0.086, 0.18], [0.052, 0.36], [0.022, 0.46], [0, 0.47]];
  const body = new THREE.LatheGeometry(profile.map(([r, z]) => new THREE.Vector2(r, z)), 12);
  body.rotateX(Math.PI / 2);                              // the profile's axis (y) becomes z
  add(body, cream);

  add(wing(1, 0.2, 0.022), yellow, 0, -0.03, -0.08);
  add(wing(0.38, 0.12, 0.014, { taper: 0.6, sweep: 0.03, dihedral: 0.04 }), yellow, 0, 0.02, 0.38);

  const fin = new THREE.BoxGeometry(0.014, 0.17, 0.15);
  const fp = fin.attributes.position;
  for (let i = 0; i < fp.count; i++) {
    if (fp.getY(i) > 0) fp.setZ(i, fp.getZ(i) * 0.5 + 0.06);        // the top is shorter and further back
  }
  fin.computeVertexNormals();
  add(fin, yellow, 0, 0.1, 0.36);

  const canopy = new THREE.SphereGeometry(0.07, 10, 8);
  canopy.scale(1, 0.8, 1.9);
  add(canopy, solid(0x0f1828, { roughness: 0.15, metalness: 0.3, flatShading: false }), 0, 0.075, -0.1);

  const spinner = new THREE.ConeGeometry(0.05, 0.085, 12);
  spinner.rotateX(-Math.PI / 2);                          // the tip points forward (-z)
  add(spinner, navy, 0, 0, -0.47);

  for (const side of [-1, 1]) {                           // landing gear
    const strut = new THREE.BoxGeometry(0.014, 0.11, 0.03);
    add(strut, navy, side * 0.13, -0.09, -0.1).rotation.z = side * 0.25;
    const wheel = new THREE.CylinderGeometry(0.04, 0.04, 0.022, 12);
    wheel.rotateZ(Math.PI / 2);
    add(wheel, navy, side * 0.145, -0.15, -0.1);
  }

  const prop = new THREE.Group();
  prop.position.set(0, 0, -0.465);
  prop.add(new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.034, 0.008), solid(0x0f1828)));
  const blur = new THREE.Mesh(
    new THREE.CircleGeometry(0.17, 32),
    new THREE.MeshBasicMaterial({ color: NAVY, transparent: true, opacity: 0.1, depthWrite: false, side: THREE.DoubleSide }));
  prop.add(blur);
  group.add(prop);

  // The beacon on the fin shows the board's RGB LED.
  const beacon = makeLamp(0.02, 0.22);
  beacon.lamp.position.set(0, 0.2, 0.41);
  group.add(beacon.lamp);

  return {
    group,
    radius: 0.57,              // how far the plane reaches from its middle: the 3D view is fitted to this
    setBeacon: beacon.set,
    /** Turns the propeller; `throttle` 1 = cruising. */
    update(dt, throttle = 1) {
      prop.rotation.z -= dt * 34 * throttle;
    },
  };
}

// The robot's wheels follow the encoder counts. The test sketch counts every edge of both channels: 585 counts for one
// turn of an XRP motor's wheel. Motor 1 is the left wheel; the right motor is mounted mirrored, so its counts fall while
// the robot drives forward. These are the RoboCore library's defaults, not yet checked on the robot: if a wheel turns
// the wrong way on screen, change its sign in `forward`.
const WHEELS = { countsPerTurn: 585, forward: [1, -1] };
// The board's buttons move the robot on screen: BOOT raises the lift while it is held, USER closes the gripper.
// Only the picture moves; no servo command is sent.
const LIFT_UP = THREE.MathUtils.degToRad(40);       // the lift's top, from level (its limit in the design)
const JAW_CLOSED = THREE.MathUtils.degToRad(20);    // used when the model doesn't say (`close_deg` on `lift_head`)
const LIFT_PACE = 7;                                // how quickly the lift and the jaws follow a button, per second
const JAW_PACE = 16;
// The ultrasonic sensor's beam (the Sonar test's, in 3D): about 15° either side, drawn to a shortened scale (square
// root of the distance, as in the Sonar test's beam view) so a wall 2 m away still fits the picture; the label gives
// the real distance. Zone colours as in sonar.js.
const BEAM_HALF = THREE.MathUtils.degToRad(15);
const BEAM_MAX_CM = 200;
const ZONE_COLOURS = { near: 0xe5484d, mid: 0xf2b01e, far: 0x30a46c };
const ROBOT_URL = new URL('../models/robot.glb', import.meta.url).href;
const DRACO_URL = new URL('../vendor/three/addons/libs/draco/', import.meta.url).href;

/**
 * The ultrasonic beam from the robot's sensor: a cone along -z (the robot's front) and, at the distance read, a disc
 * across it in the zone's colour with the distance written above. `reach` is how long the beam is drawn at 2 m.
 * Returns { group, set(cm or null), update(dt) }.
 */
function makeSonarBeam(reach) {
  const group = new THREE.Group();
  group.visible = false;
  const cone = new THREE.Mesh(
    new THREE.ConeGeometry(Math.tan(BEAM_HALF), 1, 40, 1, true),
    new THREE.MeshBasicMaterial({ color: 0xf2b01e, transparent: true, opacity: 0.22, depthWrite: false, depthTest: false, side: THREE.DoubleSide }),
  );
  cone.geometry.translate(0, -0.5, 0).rotateX(Math.PI / 2);   // tip at the sensor, a base 1 long ahead (-z)
  // Drawn over the robot's parts (the sensor sits behind the gripper), like an X-ray, so the beam always shows.
  const disc = new THREE.Mesh(
    new THREE.CircleGeometry(1, 48),
    new THREE.MeshBasicMaterial({ color: ZONE_COLOURS.far, transparent: true, opacity: 0.4, depthWrite: false, depthTest: false, side: THREE.DoubleSide }),
  );
  const rim = new THREE.Mesh(
    new THREE.RingGeometry(0.88, 1, 48),
    new THREE.MeshBasicMaterial({ color: ZONE_COLOURS.far, transparent: true, depthTest: false, side: THREE.DoubleSide }),
  );
  cone.renderOrder = disc.renderOrder = rim.renderOrder = 1;
  disc.add(rim);
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 96;
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  const label = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, depthTest: false, transparent: true }));
  label.renderOrder = 2;
  group.add(cone, disc, label);
  let cm = null, shown = null, text = '';
  const length = (v) => reach * Math.sqrt(Math.min(v, BEAM_MAX_CM) / BEAM_MAX_CM);
  const write = (s) => {
    if (s === text) return;
    text = s;
    const g = canvas.getContext('2d');
    g.clearRect(0, 0, 256, 96);
    g.fillStyle = 'rgba(27, 42, 65, 0.9)';
    g.beginPath();
    g.roundRect(28, 14, 200, 68, 14);
    g.fill();
    g.fillStyle = '#F7F1E3';
    g.font = '700 44px "Barlow Condensed", Barlow, system-ui, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(s, 128, 50);
    texture.needsUpdate = true;
  };
  return {
    group,
    /** The latest reading in cm; null (no echo, or no sensor) hides the beam. */
    set(v) {
      cm = v == null || Number.isNaN(+v) ? null : +v;
      group.visible = cm != null;
      if (cm != null && shown == null) shown = cm;
    },
    update(dt) {
      if (cm == null) return;
      shown += (cm - shown) * (1 - Math.exp(-dt * 12));           // the readings come 5 times a second: glide between
      const L = Math.max(0.002, length(shown));
      cone.scale.setScalar(L);
      const r = L * Math.tan(BEAM_HALF) * 1.15;
      disc.position.set(0, 0, -L);
      disc.scale.setScalar(r);
      const colour = ZONE_COLOURS[cm < 15 ? 'near' : cm < 40 ? 'mid' : 'far'];
      disc.material.color.setHex(colour);
      rim.material.color.setHex(colour);
      label.position.set(0, r + reach * 0.06, -L);
      label.scale.set(reach * 0.32, reach * 0.12, 1);
      write(cm < 100 ? `${cm.toFixed(0)} cm` : `${(cm / 100).toFixed(2)} m`);
    },
  };
}

/**
 * The RoboCore robot (models/robot.glb, made by tools/make_robot_glb.py), loaded when first shown.
 * The file is in the board model's frame: the robot on screen lies as the real one does when the board is in it.
 * Returns a promise of { group, radius, setBeacon(rgb), setWheels(counts), setButtons(user, boot), setSonar(cm),
 * update(dt) }.
 */
export async function makeRobot() {
  const draco = new DRACOLoader().setDecoderPath(DRACO_URL);
  let gltf;
  try {
    gltf = await new GLTFLoader().setDRACOLoader(draco).loadAsync(ROBOT_URL);
  } finally {
    draco.dispose();
  }
  const model = gltf.scene;
  model.position.copy(new THREE.Box3().setFromObject(model).getCenter(new THREE.Vector3())).negate();
  const group = new THREE.Group();          // turns about the middle of the robot; in metres
  group.add(model);

  // The RGB LED, where it is on the robot's board (the `led` node), drawn a little larger than life so it reads.
  const beacon = makeLamp(0.0022, 0.05);
  const led = model.getObjectByName('led');
  if (led) {
    beacon.lamp.position.y = 0.0012;
    led.add(beacon.lamp);
  }

  const wheels = ['wheel_L', 'wheel_R'].map((name) => model.getObjectByName(name));
  const turns = [0, 0];        // the angle each wheel is drawn at, in turns
  let counts = [0, 0];

  // The lift is a parallel four-bar: the arms and the links turn about their pivots on the frame (their own origins),
  // and the head keeps level, carried round the links' pivot. The jaws are children of the head and turn about y.
  const arm = model.getObjectByName('lift_arm');
  const link = model.getObjectByName('lift_link');
  const head = model.getObjectByName('lift_head');
  const jaws = ['jaw_L', 'jaw_R'].map((name) => model.getObjectByName(name));
  const reach = head && link ? head.position.clone().sub(link.position) : null;    // links' pivot to the head's, level
  const closed = head?.userData.close_deg ? THREE.MathUtils.degToRad(head.userData.close_deg) : JAW_CLOSED;
  const ACROSS = new THREE.Vector3(1, 0, 0);
  const shown = { lift: 0, grip: 0 };      // 0 = level and open, 1 = raised and closed
  const wanted = { lift: 0, grip: 0 };
  const pose = () => {
    const up = shown.lift * LIFT_UP;
    if (arm) arm.rotation.x = up;
    if (link) link.rotation.x = up;
    if (reach) head.position.copy(reach).applyAxisAngle(ACROSS, up).add(link.position);
    const grip = shown.grip * closed;
    if (jaws[0]) jaws[0].rotation.y = -grip;                   // the left jaw's finger swings to the right
    if (jaws[1]) jaws[1].rotation.y = grip;
  };

  // How far the robot reaches from its middle, with the lift level and raised: the 3D view is fitted to this, so no
  // part leaves the picture however the board is turned.
  const farthest = () => {
    group.updateMatrixWorld(true);
    const v = new THREE.Vector3();
    let far = 0;
    model.traverse((o) => {
      const at = o.isMesh && o.geometry.attributes.position;
      for (let i = 0; at && i < at.count; i++) far = Math.max(far, v.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld).lengthSq());
    });
    return Math.sqrt(far);
  };
  shown.lift = 1;
  pose();
  const raised = farthest();
  shown.lift = 0;
  pose();
  const radius = Math.max(raised, farthest());

  // The ultrasonic sensor (the `sonar` node, facing the front): its beam and what it hears. Added after the robot's
  // reach is measured, so the view stays fitted to the robot itself.
  const sonarNode = model.getObjectByName('sonar');
  const beam = sonarNode ? makeSonarBeam(radius * 1.3) : null;
  if (beam) sonarNode.add(beam.group);

  return {
    group,
    radius,
    setBeacon: beacon.set,
    /** Encoder counts [motor 1, motor 2]: the wheels on screen turn as the real ones do. */
    setWheels(c) {
      if (c?.length >= 2) counts = c;
    },
    /** The board's buttons: USER held closes the gripper, BOOT held raises the lift. */
    setButtons(user, boot) {
      wanted.grip = user ? 1 : 0;
      wanted.lift = boot ? 1 : 0;
    },
    /** The ultrasonic reading in cm (null: no echo or no sensor): the beam ahead of the robot and the wall it hears. */
    setSonar(cm) {
      beam?.set(cm);
    },
    update(dt) {
      beam?.update(dt);
      shown.lift += (wanted.lift - shown.lift) * (1 - Math.exp(-dt * LIFT_PACE));
      shown.grip += (wanted.grip - shown.grip) * (1 - Math.exp(-dt * JAW_PACE));
      pose();
      const ease = 1 - Math.exp(-dt * 18);
      wheels.forEach((wheel, i) => {
        if (!wheel) return;
        const target = WHEELS.forward[i] * counts[i] / WHEELS.countsPerTurn;
        // a count that jumps (the board restarted) is taken at once, not spun through
        turns[i] = Math.abs(target - turns[i]) > 3 ? target : turns[i] + (target - turns[i]) * ease;
        wheel.rotation.x = -turns[i] * 2 * Math.PI;            // forward: the top of the wheel moves to the front (-z)
      });
    },
  };
}

/** The stand-ins the 3D view can show instead of the board. A maker may return a promise (a model that loads). */
export const AVATARS = { plane: makePlane, robot: makeRobot };
