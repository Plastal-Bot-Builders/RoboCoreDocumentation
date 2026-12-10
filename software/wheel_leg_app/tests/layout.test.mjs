// How the app lays itself out: `layoutFor` in web/js/layout.js.
import test from 'node:test';
import assert from 'node:assert/strict';
import { layoutFor, LAYOUT_CLASSES, PHONE_SIDE, DESK_WIDTH } from '../web/js/layout.js';

const phone = (width, height, more = {}) => layoutFor({ width, height, touch: true, ...more });
const computer = (width, height) => layoutFor({ width, height });

test('a phone held upright shows the app sideways: the page is turned', () => {
  const l = phone(390, 664);
  assert.equal(l.phone, true);
  assert.equal(l.turned, true);
  assert.equal(l.wide, true);
  assert.equal(l.desk, false);
  assert.deepEqual([l.width, l.height], [664, 390], 'the app is as wide as the phone is tall');
});

test('a phone already on its side is not turned again', () => {
  const l = phone(844, 390);
  assert.equal(l.turned, false);
  assert.equal(l.wide, true);
  assert.equal(l.desk, false);
  assert.deepEqual([l.width, l.height], [844, 390]);
});

test('"Follow the phone" keeps an upright phone upright', () => {
  const l = phone(390, 664, { follow: true });
  assert.equal(l.phone, true);
  assert.equal(l.turned, false);
  assert.equal(l.wide, false);
  assert.deepEqual([l.width, l.height], [390, 664]);
  assert.equal(phone(844, 390, { follow: true }).wide, true, 'and it still goes sideways when the phone does');
});

test('short and tiny follow the height the app really has', () => {
  assert.equal(phone(844, 390).short, false);
  assert.equal(phone(732, 262).short, true, 'a browser with its bars showing');
  assert.equal(phone(732, 262).tiny, false);
  assert.equal(phone(667, 240).tiny, true);
  assert.equal(phone(320, 568).short, true, 'a small phone upright: turned, it is only 320 high');
  assert.equal(phone(320, 568).turned, true);
});

test('a computer is never turned, whatever the shape of its window', () => {
  for (const [w, h] of [[1440, 900], [480, 800], [1200, 500], [360, 640], [900, 1400]]) {
    const l = computer(w, h);
    assert.equal(l.turned, false, `${w}x${h}`);
    assert.equal(l.phone, false, `${w}x${h}`);
    assert.deepEqual([l.width, l.height], [w, h]);
  }
});

test('a computer window from 900 px wide gets the desk layout', () => {
  assert.equal(computer(1440, 900).desk, true);
  assert.equal(computer(1440, 900).wide, true);
  assert.equal(computer(DESK_WIDTH, 700).desk, true);
  assert.equal(computer(DESK_WIDTH - 1, 700).desk, false);
  assert.equal(computer(DESK_WIDTH - 1, 700).wide, false, 'narrower: the upright column');
  assert.equal(computer(1440, 900).short, false, 'short and tiny are for phones on their side');
});

test('a narrow computer window gets the upright column', () => {
  const l = computer(480, 800);
  assert.equal(l.wide, false);
  assert.equal(l.desk, false);
});

test('a low, wide computer window gets the rail without the desk extras', () => {
  const l = computer(1200, 500);
  assert.equal(l.wide, true);
  assert.equal(l.desk, false);
});

test('a tablet is not a phone: upright column, or the desk layout on its side', () => {
  const up = phone(768, 1024);
  assert.equal(up.phone, false);
  assert.equal(up.turned, false);
  assert.equal(up.wide, false);
  const side = phone(1024, 768);
  assert.equal(side.desk, true);
  assert.equal(side.turned, false);
});

test('the phone limit is the screen\'s short side', () => {
  assert.equal(phone(PHONE_SIDE, 900).turned, true);
  assert.equal(phone(PHONE_SIDE + 1, 900).turned, false);
});

test('every class the page can carry is a yes or a no in the answer', () => {
  const l = phone(390, 664);
  for (const k of LAYOUT_CLASSES) assert.equal(typeof l[k], 'boolean', k);
});
