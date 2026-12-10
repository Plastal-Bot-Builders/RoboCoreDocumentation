// The real robot in 3D. The shapes come from the CAD model (Fusion "RoboCore Wheel-Leg Bot v2.1", rev 5), packed into
// model.bin by tools/make_model.py. Nine rigid pieces move the way the real joints do: the body, and on each side a
// crank, a rocker, the leg plate with its motor (the "shin") and the wheel.
//
// No library: a small WebGL 1 renderer. While the model loads, or where WebGL is missing, the 2D sketch is shown.

import { theme, drawSide } from './drawing.js';
import { moved } from './util.js';

const MODEL_URL = 'model.bin';
const RAD = Math.PI / 180;
export const LINKS = ['body', 'crank_l', 'crank_r', 'rocker_l', 'rocker_r', 'shin_l', 'shin_r', 'wheel_l', 'wheel_r'];
export const STAND_HEIGHT = 132;      // mm: how high a test stand holds the body, so the wheels hang clear at any leg angle

// ------------------------------------------------------------------ small matrix kit (column-major, as WebGL wants)

export const mat = {
  move: (x, y, z) => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]),
  rotX(a) { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); },
  rotY(a) { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]); },
  rotZ(a) { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); },
  mul(a, b) {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < 4; r++) {
        o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
      }
    }
    return o;
  },
  chain: (...ms) => ms.reduce((a, b) => mat.mul(a, b)),
  point: (m, [x, y, z]) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]],
  about: (p, turn) => mat.chain(mat.move(p[0], p[1], p[2]), turn, mat.move(-p[0], -p[1], -p[2])),
  perspective(fovY, aspect, near, far) {
    const f = 1 / Math.tan(fovY / 2), n = 1 / (near - far);
    return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * n, -1, 0, 0, 2 * far * near * n, 0]);
  },
  lookAt(eye, target, up) {
    const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
    const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const unit = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
    const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    const z = unit(sub(eye, target)), x = unit(cross(up, z)), y = cross(z, x);
    return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1]);
  },
};

// ------------------------------------------------------------------ the file

/**
 * Unpacks model.bin (see tools/make_model.py for the layout).
 * Returns { frame, materials, source, triangles, links: [{ name, chunks: [{ position, normal, index }] }] }.
 * position: Int16Array, 4 per corner (x, y, z in steps of frame.unit mm, then the material number).
 * normal: Int8Array, 4 per corner (x, y, z scaled to 127, then 0). index: Uint16Array, 3 per triangle.
 */
export function decodeModel(buffer) {
  const bytes = new Uint8Array(buffer), view = new DataView(buffer);
  if (String.fromCharCode(...bytes.subarray(0, 4)) !== 'RCM1') throw new Error('Not a robot model file.');
  const headLength = view.getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(bytes.subarray(8, 8 + headLength)));
  const data = 8 + headLength;
  let triangles = 0;
  const links = head.links.map((link) => ({
    name: link.name,
    chunks: link.chunks.map(({ verts, tris, at }) => {
      let p = data + at;
      const position = new Int16Array(verts * 4), normal = new Int8Array(verts * 4);
      for (let axis = 0; axis < 3; axis++) {            // each axis is stored as steps from the corner before
        let value = 0;
        for (let i = 0; i < verts; i++, p += 2) {
          value = (value + view.getInt16(p, true)) << 16 >> 16;
          position[i * 4 + axis] = value;
        }
      }
      for (let i = 0; i < verts; i++, p++) position[i * 4 + 3] = bytes[p];
      for (let axis = 0; axis < 3; axis++) {
        for (let i = 0; i < verts; i++, p++) normal[i * 4 + axis] = view.getInt8(p);
      }
      p += p & 1;
      const index = new Uint16Array(tris * 3);
      let next = 0;                                     // corners are numbered in the order they are first used
      for (let i = 0; i < tris * 3; i++, p += 2) {
        const code = view.getUint16(p, true);
        index[i] = next - code;
        if (code === 0) next++;
      }
      triangles += tris;
      return { position, normal, index };
    }),
  }));
  return { frame: head.frame, materials: head.materials, source: head.source, triangles, links };
}

// ------------------------------------------------------------------ where each piece is

/**
 * The place of each of the nine pieces for a pose, as matrices from CAD millimetres (x right, y forward, z up) to the
 * scene (the floor is z = 0, the robot stands over the origin).
 * pose: pitch deg (+ nose down), roll deg (+ left side up; used on the stand), hip [left, right] deg (+ lifts the
 * body), wheel [left, right] rad (+ rolls forward), heading rad (+ turns left), onStand.
 * Also returns `top`, the height of the highest point of the body, for aiming the camera.
 */
export function linkMatrices(frame, pose = {}) {
  const pitch = (pose.pitch || 0) * RAD, roll = (pose.roll || 0) * RAD;
  const hip = [pose.hip?.[0] ?? 0, pose.hip?.[1] ?? pose.hip?.[0] ?? 0].map((deg) => deg * RAD);
  const wheel = pose.wheel ?? [0, 0];
  // The two links are equal and parallel, so the leg plate only slides: back-and-down as the links swing down.
  const slide = hip.map((a) => [0, frame.link * (1 - Math.cos(a)), -frame.link * Math.sin(a)]);
  const sides = ['l', 'r'];
  const axle = sides.map((s, i) => frame.axle[s].map((v, k) => v + slide[i][k]));

  let body;
  if (pose.onStand) {
    body = mat.chain(mat.move(0, 0, STAND_HEIGHT), mat.rotY(roll), mat.rotX(-pitch), mat.move(-frame.rest[0], -frame.rest[1], -frame.rest[2]));
  } else {
    // On the floor the robot leans about its axles. If the two legs differ, it also rolls until both wheels touch.
    const lean = mat.rotX(-pitch);
    const [l, r] = axle.map((p) => mat.point(lean, p));
    const level = mat.rotY(Math.atan2(r[2] - l[2], r[0] - l[0]));
    const mid = mat.point(mat.mul(level, lean), axle[0].map((v, k) => (v + axle[1][k]) / 2));
    body = mat.chain(mat.move(-mid[0], -mid[1], frame.wheelRadius - mid[2]), level, lean);
    // Lying on its tail or its front, the body rests on the floor: never draw it below.
    let low = 0;
    for (const [y, z] of frame.hull ?? []) {
      for (const x of [-frame.halfWidth, frame.halfWidth]) low = Math.min(low, mat.point(body, [x, y, z])[2]);
    }
    if (low < 0) body = mat.mul(mat.move(0, 0, -low), body);
  }
  if (pose.heading) body = mat.mul(mat.rotZ(pose.heading), body);

  const out = { body, top: mat.point(body, frame.top)[2] };
  sides.forEach((s, i) => {
    const swing = mat.rotX(hip[i]);
    out[`crank_${s}`] = mat.mul(body, mat.about(frame.o1[s], swing));
    out[`rocker_${s}`] = mat.mul(body, mat.about(frame.o2[s], swing));
    out[`shin_${s}`] = mat.mul(body, mat.move(...slide[i]));
    out[`wheel_${s}`] = mat.chain(body, mat.move(...slide[i]), mat.about(frame.axle[s], mat.rotX(-wheel[i])));
  });
  return out;
}

// ------------------------------------------------------------------ loading

let model = null, state = 'idle';      // idle | loading | ready | failed
const waiting = new Set();

function load() {
  if (state !== 'idle') return;
  state = 'loading';
  fetch(MODEL_URL)
    .then((reply) => (reply.ok ? reply.arrayBuffer() : Promise.reject(new Error(`model.bin: ${reply.status}`))))
    .then((buffer) => { model = decodeModel(buffer); state = 'ready'; })
    .catch((error) => { state = 'failed'; console.warn('The 3D model did not load; showing the sketch.', error); })
    .finally(() => { waiting.forEach((again) => again()); waiting.clear(); });
}

// ------------------------------------------------------------------ drawing

const SOLID_VS = `
attribute vec4 aPos; attribute vec3 aNormal;
uniform mat4 uModel, uView; uniform float uUnit; uniform vec4 uPaint[32]; uniform vec3 uEye;
varying vec3 vNormal, vToEye; varying vec4 vPaint;
void main() {
  vec4 world = uModel * vec4(aPos.xyz * uUnit, 1.0);
  vNormal = mat3(uModel) * aNormal;
  vToEye = uEye - world.xyz;
  vPaint = uPaint[int(aPos.w + 0.5)];
  gl_Position = uView * world;
}`;
const SOLID_FS = `
precision mediump float;
varying vec3 vNormal, vToEye; varying vec4 vPaint;
uniform vec3 uKey, uFill, uSky, uFloor;
void main() {
  vec3 n = normalize(vNormal), v = normalize(vToEye);
  if (dot(n, v) < 0.0) n = -n;
  float gloss = fract(vPaint.a), metal = floor(vPaint.a);
  float key = max(dot(n, uKey), 0.0), fill = max(dot(n, uFill), 0.0);
  vec3 light = mix(uFloor, uSky, 0.5 + 0.5 * n.z) + 0.95 * key + 0.22 * fill;
  float shine = pow(max(dot(n, normalize(uKey + v)), 0.0), mix(10.0, 80.0, gloss)) * mix(0.05, 0.7, gloss);
  float edge = pow(1.0 - max(dot(n, v), 0.0), 3.0);
  vec3 colour = max(vPaint.rgb, 0.017) * light + shine * mix(vec3(1.0), vPaint.rgb * 2.0, metal) + edge * mix(0.05, 0.12, gloss);
  gl_FragColor = vec4(pow(min(colour, 1.0), vec3(0.4545)), 1.0);
}`;
const FLAT_VS = `
attribute vec4 aPos;
uniform mat4 uModel, uView; uniform float uUnit;
varying vec2 vAt;
void main() {
  vec4 world = uModel * vec4(aPos.xyz * uUnit, 1.0);
  vAt = world.xy;
  gl_Position = uView * world;
}`;
const FLAT_FS = `
precision mediump float;
uniform vec4 uColour; uniform float uFade;
varying vec2 vAt;
// The distance is worked out per pixel: taken at a line's two far ends it would fade the whole line away.
void main() { gl_FragColor = uColour * clamp(1.0 - length(vAt) / uFade, 0.0, 1.0); }`;

const hex = (text) => {
  const m = /^#?([0-9a-f]{6})$/i.exec(text.trim());
  const n = m ? parseInt(m[1], 16) : 0x808080;
  return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255];
};
const linear = (c) => c.map((v) => v ** 2.2);

class Scene {
  constructor() {
    this.canvas = document.createElement('canvas');
    this.canvas.className = 'robot3d';
    const gl = this.canvas.getContext('webgl', { antialias: true, alpha: true, stencil: true, premultipliedAlpha: true });
    if (!gl) throw new Error('No WebGL here.');
    this.gl = gl;
    this.solid = this.program(SOLID_VS, SOLID_FS);
    this.flat = this.program(FLAT_VS, FLAT_FS);
    this.links = model.links.map((link) => ({
      name: link.name,
      chunks: link.chunks.map((chunk) => ({
        position: this.buffer(gl.ARRAY_BUFFER, chunk.position),
        normal: this.buffer(gl.ARRAY_BUFFER, chunk.normal),
        index: this.buffer(gl.ELEMENT_ARRAY_BUFFER, chunk.index),
        count: chunk.index.length,
      })),
    }));
    // A plain block for the test stand, and a buffer for the floor lines.
    const stand = this.block([[-20, -22, STAND_HEIGHT], [20, 22, STAND_HEIGHT]], [[-30, -42, 0], [30, 42, 0]]);
    this.stand = { position: this.buffer(gl.ARRAY_BUFFER, stand.position), normal: this.buffer(gl.ARRAY_BUFFER, stand.normal), count: stand.count };
    this.lines = gl.createBuffer();
    this.lost = false;
    // If the phone takes the 3D context away, the sketch shows; when it gives it back, the next picture builds a new scene.
    this.canvas.addEventListener('webglcontextlost', (event) => { event.preventDefault(); this.lost = true; });
    this.canvas.addEventListener('webglcontextrestored', () => { if (scene === this) scene = null; this.canvas.remove(); });
  }

  program(vs, fs) {
    const gl = this.gl, program = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
      gl.attachShader(program, shader);
    }
    gl.bindAttribLocation(program, 0, 'aPos');
    gl.bindAttribLocation(program, 1, 'aNormal');
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
    const uniform = {};
    for (let i = 0; i < gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS); i++) {
      const name = gl.getActiveUniform(program, i).name.replace('[0]', '');
      uniform[name] = gl.getUniformLocation(program, name);
    }
    return { program, uniform };
  }

  buffer(target, data) {
    const gl = this.gl, buffer = gl.createBuffer();
    gl.bindBuffer(target, buffer);
    gl.bufferData(target, data, gl.STATIC_DRAW);
    return buffer;
  }

  /** A block with a small top and a wide foot, as loose triangles in model steps (the paint number is 31). */
  block([a, b], [c, d]) {
    const unit = model.frame.unit;
    const top = [[a[0], a[1]], [b[0], a[1]], [b[0], b[1]], [a[0], b[1]]].map(([x, y]) => [x, y, a[2]]);
    const foot = [[c[0], c[1]], [d[0], c[1]], [d[0], d[1]], [c[0], d[1]]].map(([x, y]) => [x, y, c[2]]);
    const quads = [top, ...[0, 1, 2, 3].map((i) => [foot[i], foot[(i + 1) % 4], top[(i + 1) % 4], top[i]])];
    const position = [], normal = [];
    for (const q of quads) {
      const u = q[1].map((v, k) => v - q[0][k]), w = q[3].map((v, k) => v - q[0][k]);
      const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
      const length = Math.hypot(...n);
      for (const i of [0, 1, 2, 0, 2, 3]) {
        position.push(...q[i].map((v) => Math.round(v / unit)), 31);
        normal.push(...n.map((v) => Math.round(v / length * 127)), 0);
      }
    }
    return { position: new Int16Array(position), normal: new Int8Array(normal), count: position.length / 4 };
  }

  attributes(position, normal) {
    const gl = this.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, position);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 4, gl.SHORT, false, 0, 0);
    if (normal) {
      gl.bindBuffer(gl.ARRAY_BUFFER, normal);
      gl.enableVertexAttribArray(1);
      gl.vertexAttribPointer(1, 3, gl.BYTE, true, 4, 0);
    } else {
      gl.disableVertexAttribArray(1);
    }
  }

  parts(program, places, onStand) {
    const gl = this.gl;
    for (const link of this.links) {
      gl.uniformMatrix4fv(program.uniform.uModel, false, places[link.name]);
      for (const chunk of link.chunks) {
        this.attributes(chunk.position, program === this.solid ? chunk.normal : null);
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, chunk.index);
        gl.drawElements(gl.TRIANGLES, chunk.count, gl.UNSIGNED_SHORT, 0);
      }
    }
    if (onStand) {
      gl.uniformMatrix4fv(program.uniform.uModel, false, mat.move(0, 0, 0));
      this.attributes(this.stand.position, program === this.solid ? this.stand.normal : null);
      gl.drawArrays(gl.TRIANGLES, 0, this.stand.count);
    }
  }

  /** Draws one picture. look: { turn, tilt } of the camera in degrees; floor: [x, y] mm the floor has slid by. */
  draw(width, height, pose, look, floor = [0, 0]) {
    const gl = this.gl, canvas = this.canvas, frame = model.frame, c = theme();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.round(width * dpr)), h = Math.max(1, Math.round(height * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    canvas.style.height = `${height}px`;
    const dark = matchMedia('(prefers-color-scheme: dark)').matches;

    const places = linkMatrices(frame, pose);
    // Aim at the middle of what there is to see, from far enough for all of it to fit.
    const turn = look.turn * RAD, tilt = look.tilt * RAD;
    const topZ = Math.max(places.top, 150) + 6, wide = 108;           // mm: how tall, and how far out the wheels go
    const halfHigh = topZ / 2 * Math.cos(tilt) + wide * Math.abs(Math.sin(tilt)), halfWide = wide + 6;
    const fov = 24 * RAD, aspect = w / h;
    const shift = look.shift || 0;                                    // the robot sits this far off centre (−1 is the left edge)
    const far = Math.max(halfHigh / Math.tan(fov / 2), halfWide / (Math.tan(fov / 2) * aspect * (1 - Math.abs(shift)))) * 1.07;
    const target = [0, 0, topZ / 2];
    const eye = [target[0] + far * Math.cos(tilt) * Math.sin(turn), target[1] - far * Math.cos(tilt) * Math.cos(turn), target[2] + far * Math.sin(tilt)];
    const view = mat.chain(mat.move(shift, 0, 0), mat.perspective(fov, aspect, far * 0.25, far * 4), mat.lookAt(eye, target, [0, 0, 1]));
    const norm = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
    // The lamp stays up and to one side of the camera, so the side you look at is always lit.
    const key = norm([Math.sin(turn - 0.7) * 0.75, -Math.cos(turn - 0.7) * 0.75, 1.0]);
    const fill = norm([Math.sin(turn + 1.3), -Math.cos(turn + 1.3), 0.25]);

    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 0);
    gl.clearStencil(0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

    // 1. the floor: lines that slide as the robot drives, then one even shadow
    gl.useProgram(this.flat.program);
    gl.disable(gl.DEPTH_TEST);
    gl.uniformMatrix4fv(this.flat.uniform.uView, false, view);
    gl.uniform1f(this.flat.uniform.uFade, 420);
    const step = 50, reach = 450, points = [];
    const ox = ((floor[0] % step) + step) % step, oy = ((floor[1] % step) + step) % step;
    for (let v = -reach; v <= reach; v += step) {
      points.push(v - ox, -reach, 0, 0, v - ox, reach, 0, 0, -reach, v - oy, 0, 0, reach, v - oy, 0, 0);
    }
    gl.bindBuffer(gl.ARRAY_BUFFER, this.lines);
    gl.bufferData(gl.ARRAY_BUFFER, new Int16Array(points), gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 4, gl.SHORT, false, 0, 0);
    gl.disableVertexAttribArray(1);
    gl.uniform1f(this.flat.uniform.uUnit, 1);
    gl.uniformMatrix4fv(this.flat.uniform.uModel, false, mat.rotZ(floor[2] || 0));
    const line = hex(c.muted), la = dark ? 0.5 : 0.42;
    gl.uniform4f(this.flat.uniform.uColour, line[0] * la, line[1] * la, line[2] * la, la);
    gl.drawArrays(gl.LINES, 0, points.length / 4);

    // Flatten everything onto the floor along the lamp's rays. The stencil keeps overlapping pieces from adding up.
    const flatten = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, -key[0] / key[2], -key[1] / key[2], 0, 0, 0, 0, 0, 1]);
    const shadows = {};
    for (const name of LINKS) shadows[name] = mat.mul(flatten, places[name]);
    gl.enable(gl.STENCIL_TEST);
    gl.stencilFunc(gl.EQUAL, 0, 0xff);
    gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR);
    gl.uniform1f(this.flat.uniform.uUnit, frame.unit);
    gl.uniform1f(this.flat.uniform.uFade, 100000);
    const shade = dark ? 0.34 : 0.17;
    gl.uniform4f(this.flat.uniform.uColour, 0, 0, 0, shade);
    this.parts(this.flat, shadows, false);
    if (pose.onStand) {
      gl.uniformMatrix4fv(this.flat.uniform.uModel, false, flatten);
      this.attributes(this.stand.position, null);
      gl.drawArrays(gl.TRIANGLES, 0, this.stand.count);
    }
    gl.disable(gl.STENCIL_TEST);

    // 2. the robot
    gl.useProgram(this.solid.program);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.BLEND);
    const u = this.solid.uniform;
    gl.uniformMatrix4fv(u.uView, false, view);
    gl.uniform1f(u.uUnit, frame.unit);
    gl.uniform3fv(u.uEye, eye);
    gl.uniform3fv(u.uKey, key);
    gl.uniform3fv(u.uFill, fill);
    gl.uniform3fv(u.uSky, dark ? [0.36, 0.38, 0.42] : [0.42, 0.43, 0.45]);
    gl.uniform3fv(u.uFloor, dark ? [0.14, 0.15, 0.17] : [0.2, 0.2, 0.2]);
    const paint = new Float32Array(128);
    model.materials.forEach((m, i) => paint.set([...linear(m.rgb.map((v) => v / 255)), (m.metal ? 1 : 0) + Math.min(m.gloss, 0.99)], i * 4));
    paint.set([...linear(hex(c.line)), 0.1], 124);     // number 31, the stand, takes the page's line colour
    gl.uniform4fv(u.uPaint, paint);
    this.parts(this.solid, places, pose.onStand);
  }
}

let scene = null, sceneFailed = false;

/**
 * A place in the page for the robot's picture. It shows the sketch until the 3D model is there (or for good, where
 * WebGL is missing), then the model. One WebGL canvas is shared: it moves to whichever picture drew last, so the page
 * never holds more than one 3D context however often a screen is rebuilt.
 *
 * label: for screen readers. height: CSS pixels. turn, tilt: where the camera starts, in degrees (turn 0 is from
 * behind, 180 from the front; + goes round to the robot's right). shift: how far off centre the robot sits, to leave
 * room for something beside it (−1 is the left edge, 1 the right).
 * On a phone a sideways drag walks round the robot and an up-down drag scrolls the page as usual.
 * Returns { element, draw(pose, floor) }; pose is as for linkMatrices, with `travel` (m) for the sketch.
 */
export function robotPicture({ label, height = 170, turn = -150, tilt = 14, shift = 0 }) {
  // height and shift may be functions, for a picture whose box changes with the layout (a phone turned sideways).
  const sketch = document.createElement('canvas');
  sketch.setAttribute('aria-label', label);
  const element = document.createElement('div');
  element.className = 'robot-picture';
  element.append(sketch);
  const look = { turn, tilt, shift: 0 }, home = { turn, tilt };
  const tall = () => Math.max(60, Math.round(typeof height === 'function' ? height(element) : height));
  let last = null;

  function draw(pose, floor) {
    last = [pose, floor];
    look.shift = typeof shift === 'function' ? shift() : shift;
    if (state === 'idle') load();
    if (state === 'loading') waiting.add(() => { if (element.isConnected && last) draw(...last); });
    if (state === 'ready' && !scene && !sceneFailed) {
      try { scene = new Scene(); hookDrag(scene.canvas); } catch (error) { sceneFailed = true; console.warn(error); }
    }
    if (!scene || scene.lost) {
      sketch.hidden = false;
      if (scene?.canvas.parentNode === element) scene.canvas.remove();
      drawSide(sketch, {
        pitch: pose.pitch, hip: pose.hip?.[0], onStand: pose.onStand, turn: pose.wheel?.[0] ?? 0, travel: pose.travel ?? 0,
      }, tall());
      return;
    }
    if (scene.canvas.parentNode !== element) {
      element.append(scene.canvas);
      scene.canvas.setAttribute('aria-label', label);
      scene.owner = { look, home, again: () => last && draw(...last) };
    }
    sketch.hidden = true;
    scene.draw(element.clientWidth || 300, tall(), pose, look, floor);
  }
  return { element, draw };
}

/** Drag sideways to walk round the robot, up and down to look from higher or lower; double tap to go back. */
function hookDrag(canvas) {
  let from = null;
  canvas.addEventListener('pointerdown', (event) => {
    from = { x: event.clientX, y: event.clientY, id: event.pointerId };
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', (event) => {
    if (!from || event.pointerId !== from.id || !scene.owner) return;
    const { look, again } = scene.owner;
    const [right, down] = moved(event.clientX - from.x, event.clientY - from.y);
    look.turn -= right * 0.6;
    look.tilt = Math.max(-4, Math.min(70, look.tilt + down * 0.4));
    from.x = event.clientX; from.y = event.clientY;
    again();
  });
  const end = (event) => { if (from && event.pointerId === from.id) from = null; };
  canvas.addEventListener('pointerup', end);
  canvas.addEventListener('pointercancel', end);
  canvas.addEventListener('dblclick', () => {
    if (!scene.owner) return;
    Object.assign(scene.owner.look, scene.owner.home);
    scene.owner.again();
  });
}

/** For the page to say what it is showing: 'model', 'sketch' or 'loading'. */
export const pictureKind = () => (scene && !scene.lost ? 'model' : state === 'loading' || state === 'idle' ? 'loading' : 'sketch');
/** Where the model came from, once it is loaded. */
export const modelSource = () => model?.source ?? null;
