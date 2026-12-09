// The 3D model file and the way its pieces move. Run: node --test tests/*.test.mjs
// These read web/model.bin, the real file made by tools/make_model.py from the Fusion design.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { decodeModel, linkMatrices, mat, LINKS, STAND_HEIGHT } from '../web/js/model3d.js';
import { MODEL, tailRestPitch, frontRestPitch } from '../web/js/physics.js';

const file = readFileSync(new URL('../web/model.bin', import.meta.url));
const model = decodeModel(file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength));
const { frame } = model;
const near = (a, b, within, what) => assert.ok(Math.abs(a - b) <= within, `${what}: ${a} is not within ${within} of ${b}`);

/** Every corner of a piece, in mm, moved by a matrix. */
function* corners(name, matrix) {
  for (const chunk of model.links.find((l) => l.name === name).chunks) {
    for (let i = 0; i < chunk.position.length; i += 4) {
      const p = [chunk.position[i] * frame.unit, chunk.position[i + 1] * frame.unit, chunk.position[i + 2] * frame.unit];
      yield matrix ? mat.point(matrix, p) : p;
    }
  }
}
const lowest = (places, names = LINKS) => {
  let low = Infinity;
  for (const name of names) for (const p of corners(name, places[name])) low = Math.min(low, p[2]);
  return low;
};

test('the file holds the nine pieces of the robot, complete', () => {
  assert.deepEqual(model.links.map((l) => l.name), LINKS);
  assert.equal(model.triangles, model.source.triangles);
  assert.ok(model.triangles > 50000, 'a real CAD model, not a placeholder');
  assert.ok(model.materials.length <= 31, 'number 31 is kept for the test stand');
  assert.match(model.source.document, /Wheel-Leg Bot/);
  for (const link of model.links) {
    for (const chunk of link.chunks) {
      const count = chunk.position.length / 4;
      assert.ok(count <= 65535 && chunk.index.length % 3 === 0);
      let highest = -1;
      for (const i of chunk.index) { assert.ok(i < count, `${link.name}: an index points past its corners`); if (i > highest) highest = i; }
      assert.equal(highest, count - 1, `${link.name}: every corner is used`);
      for (let i = 0; i < chunk.position.length; i += 4) assert.ok(chunk.position[i + 3] < model.materials.length);
      for (let i = 0; i < chunk.normal.length; i += 4) {
        near(Math.hypot(chunk.normal[i], chunk.normal[i + 1], chunk.normal[i + 2]), 127, 3, `${link.name}: surface direction length`);
      }
    }
  }
});

test('the shapes have the sizes of the design', () => {
  // Tyres are 80 mm across and turn about the axle.
  for (const s of ['l', 'r']) {
    let reach = 0;
    for (const p of corners(`wheel_${s}`)) reach = Math.max(reach, Math.hypot(p[1] - frame.axle[s][1], p[2] - frame.axle[s][2]));
    near(reach, 40, 0.1, `wheel ${s} radius`);
  }
  near(frame.axle.r[0] - frame.axle.l[0], 163.6, 0.01, 'track');
  assert.equal(frame.link, 45);
  assert.deepEqual([frame.hipMin, frame.hipMax], [-40, 40]);
  // Left and right are mirror images, so they hold the same number of triangles to within a few.
  const tris = (name) => model.links.find((l) => l.name === name).chunks.reduce((n, c) => n + c.index.length / 3, 0);
  for (const part of ['crank', 'rocker', 'shin', 'wheel']) near(tris(`${part}_l`), tris(`${part}_r`), 20, `${part} triangles`);
  // The pieces are on their own sides.
  for (const p of corners('wheel_l')) assert.ok(p[0] < -60);
  for (const p of corners('shin_r')) assert.ok(p[0] > 40);
});

test('standing, both tyres touch the floor at every height', () => {
  for (const hip of [-40, -20, 0, 20, 40]) {
    for (const pitch of [0, 6, -9]) {
      const places = linkMatrices(frame, { pitch, hip: [hip, hip] });
      for (const s of ['l', 'r']) near(mat.point(places[`wheel_${s}`], frame.axle[s])[2], 40, 1e-3, `axle height, hip ${hip}`);
      near(lowest(places, ['wheel_l', 'wheel_r']), 0, 0.05, `tyres on the floor, hip ${hip} pitch ${pitch}`);
      assert.ok(lowest(places, ['body']) > 15, 'the body is clear of the floor');
    }
  }
});

test('the body rises by link x sin(leg angle)', () => {
  const level = frame.rest[2] - frame.axle.r[2] + frame.wheelRadius;       // underside over the floor with the links level
  for (const hip of [-40, -20, 0, 20, 40]) {
    const places = linkMatrices(frame, { hip: [hip, hip] });
    near(mat.point(places.body, frame.rest)[2], level + frame.link * Math.sin(hip * Math.PI / 180), 1e-3, `underside at leg angle ${hip}`);
  }
});

test('the two links stay joined to the leg plate (a parallelogram)', () => {
  for (const hip of [-40, -13, 0, 27, 40]) {
    const places = linkMatrices(frame, { pitch: 4, hip: [hip, -hip], wheel: [1, 2], heading: 0.4 });
    for (const [s, angle] of [['l', hip], ['r', -hip]]) {
      const knee1 = [frame.o1[s][0], frame.o1[s][1] - frame.link, frame.o1[s][2]];
      const knee2 = [frame.o2[s][0], frame.o2[s][1] - frame.link, frame.o2[s][2]];
      const a = mat.point(places[`crank_${s}`], knee1), b = mat.point(places[`shin_${s}`], knee1);
      const c = mat.point(places[`rocker_${s}`], knee2), d = mat.point(places[`shin_${s}`], knee2);
      for (let k = 0; k < 3; k++) { near(a[k], b[k], 1e-3, `crank knee ${s} at ${angle}`); near(c[k], d[k], 1e-3, `rocker knee ${s} at ${angle}`); }
      // The hip pivots do not move on the body.
      const o = mat.point(places[`crank_${s}`], frame.o1[s]), o0 = mat.point(places.body, frame.o1[s]);
      for (let k = 0; k < 3; k++) near(o[k], o0[k], 1e-3, 'hip pivot');
    }
  }
});

test('with one leg longer the robot rolls and both tyres stay down', () => {
  const places = linkMatrices(frame, { hip: [35, -10] });
  for (const s of ['l', 'r']) near(mat.point(places[`wheel_${s}`], frame.axle[s])[2], 40, 1e-3, `axle ${s}`);
  const left = mat.point(places.body, [-40, 0, 100])[2], right = mat.point(places.body, [40, 0, 100])[2];
  assert.ok(left > right + 10, 'the side with the longer leg is higher');
});

test('signs: pitch + is nose down, wheel + rolls forward, heading + turns left', () => {
  const level = linkMatrices(frame, { hip: [20, 20] }), down = linkMatrices(frame, { pitch: 10, hip: [20, 20] });
  const nose = [0, 50, 100];
  assert.ok(mat.point(down.body, nose)[2] < mat.point(level.body, nose)[2] - 5);
  const top = [frame.axle.r[0], frame.axle.r[1], frame.axle.r[2] + 40];
  const rolled = linkMatrices(frame, { hip: [20, 20], wheel: [0.3, 0.3] });
  assert.ok(mat.point(rolled.wheel_r, top)[1] > mat.point(level.wheel_r, top)[1] + 5, 'the top of the tyre goes forward');
  const turned = linkMatrices(frame, { hip: [20, 20], heading: 0.5 });
  assert.ok(mat.point(turned.body, nose)[0] < mat.point(level.body, nose)[0] - 10, 'the nose swings to the left (−x)');
});

test('on the stand the wheels hang clear at every leg angle', () => {
  for (const hip of [-40, 0, 40]) {
    const places = linkMatrices(frame, { hip: [hip, hip], onStand: true, pitch: 7, roll: 5 });   // tilted as far as a stand lets it
    assert.ok(lowest(places, ['wheel_l', 'wheel_r']) > 4, `wheels clear at ${hip}`);
  }
  near(mat.point(linkMatrices(frame, { onStand: true }).body, frame.rest)[2], STAND_HEIGHT, 1e-3, 'stand height');
});

test('lying down, nothing is drawn below the floor', () => {
  for (const pitch of [MODEL.parkPitch, -40, -90, 72, 90, 120]) {
    for (const hip of [MODEL.hipMin, MODEL.standHip]) {
      const places = linkMatrices(frame, { pitch, hip: [hip, hip] });
      assert.ok(lowest(places, ['body']) > -1.5, `body above the floor at pitch ${pitch}, leg angle ${hip}`);
    }
  }
});

test("the simulator's resting angles are those of the design", () => {
  // Lean the model until its outline first touches the floor, and compare with the simulator's tables.
  const bare = { ...frame, hull: [] };
  const touch = (hip, way) => {
    for (let pitch = 0; Math.abs(pitch) < 170; pitch += way * 0.05) {
      const places = linkMatrices(bare, { pitch, hip: [hip, hip] });
      if (frame.hull.some(([y, z]) => mat.point(places.body, [0, y, z])[2] <= 0)) return pitch;
    }
    return NaN;
  };
  for (const hip of [-40, -38, -25, 0, 20, 40]) {
    near(tailRestPitch(hip), touch(hip, -1), 1.5, `resting on the tail, leg angle ${hip}`);
    near(frontRestPitch(hip), touch(hip, 1), 1.5, `resting on the front, leg angle ${hip}`);
  }
  near(MODEL.parkPitch, touch(MODEL.hipMin, -1), 0.5, 'the parking angle is where the skid meets the floor with the legs down');
  // Parked like that, the drawn skid sits on the floor: nothing floats and nothing sinks.
  const parked = linkMatrices(frame, { pitch: MODEL.parkPitch, hip: [MODEL.hipMin, MODEL.hipMin] });
  near(lowest(parked, ['body']), 0, 1.5, 'the skid on the floor when parked');
  near(lowest(parked, ['wheel_l', 'wheel_r']), 0, 1.5, 'the tyres on the floor when parked');
});
