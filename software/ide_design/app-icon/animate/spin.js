#!/usr/bin/env node
// Geared Ring logo animation: the gear ring spins round the planet.
// Writes per-frame path data (one ink, even-odd) that a web page, the Flutter app or a video renderer can play.
//   node spin.js [out.json] [--frames 36] [--small]
// One loop = one tooth pitch (360° / teeth), so the last frame flows straight back into the first.
const path = require('path');
const fs = require('fs');
globalThis.IG = require('../geom.js');
const { CONCEPTS } = require('../concepts.js');

function spinFrames(o = {}) {
  const C = CONCEPTS.gearring;
  const base = Object.assign({}, o.small ? C.small : C.defaults);
  const frames = o.frames || 36;
  const pitch = 360 / base.n;
  // negative spin: the front teeth travel left to right across the planet
  const dir = o.reverse ? 1 : -1;
  const out = [];
  for (let i = 0; i < frames; i++) {
    const layers = C.glyph(Object.assign({}, base, { spin: dir * pitch * i / frames }));
    out.push(layers.map((l) => l.d).join(' '));
  }
  return { viewBox: [0, 0, 1024, 1024], teeth: base.n, degreesPerLoop: pitch, frames: out };
}

if (require.main === module) {
  const args = process.argv.slice(2);
  const flag = (k, d) => { const i = args.indexOf(k); return i >= 0 ? Number(args[i + 1]) : d; };
  const file = args.find((a) => a.endsWith('.json')) || path.join(__dirname, 'gearring-spin.json');
  const data = spinFrames({ frames: flag('--frames', 36), small: args.includes('--small') });
  fs.writeFileSync(file, JSON.stringify(data));
  console.log('wrote', file, data.frames.length, 'frames,', Math.round(fs.statSync(file).size / 1024), 'KB');
}
module.exports = { spinFrames };
