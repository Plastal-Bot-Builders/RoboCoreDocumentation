// Small helpers shared by the screens.

export const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

/** A phone held sideways: wide and not tall. The style sheet lays the screens out for it with the same test. */
export const SIDEWAYS = '(orientation: landscape) and (max-height: 540px)';
export const sideways = () => typeof matchMedia === 'function' && matchMedia(SIDEWAYS).matches;

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

/** el('button', { class: 'primary', onclick: fn }, 'Text', child) */
export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else if (k === 'html') node.innerHTML = v;
    else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
    else if (k === 'dataset') Object.assign(node.dataset, v);
    else node.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children.flat()) {
    if (c == null || c === false) continue;
    node.append(c.nodeType ? c : document.createTextNode(String(c)));
  }
  return node;
}

/** World-up seen in the board frame, from the board's quaternion [w, x, y, z]. Level: about [0, 0, 1]. */
export function upInBoard([w, x, y, z]) {
  return [2 * (x * z - w * y), 2 * (y * z + w * x), w * w - x * x - y * y + z * z];
}

/**
 * Tilt in degrees from the board's quaternion. The board sits on the robot with X forward, Y left, Z up.
 * pitch: + = nose down. roll: + = left side up.
 */
export function tiltFromQuat(q) {
  const [ux, uy, uz] = upInBoard(q);
  return {
    pitch: Math.asin(clamp(-ux, -1, 1)) * 180 / Math.PI,
    roll: Math.atan2(uy, uz) * 180 / Math.PI,
  };
}

/** A rough charge level for one lithium cell (the robot's pack is cells in parallel). */
export function batteryLevel(volts) {
  return clamp((volts - 3.3) / (4.15 - 3.3), 0, 1);
}

export function fmt(v, digits = 0) {
  if (v == null || !Number.isFinite(v)) return '–';
  const s = v.toFixed(digits);
  return Object.is(Number(s), -0) ? (0).toFixed(digits) : s;
}

/** "+3.2" / "-0.4" / "0.0": a signed number for readings that have a direction. */
export function signed(v, digits = 1) {
  if (v == null || !Number.isFinite(v)) return '–';
  const s = fmt(v, digits);
  return Number(s) > 0 ? `+${s}` : s;
}

export function clock(date = new Date()) {
  return date.toTimeString().slice(0, 8);
}

/** Saves text as a file from the browser. Works on a plain http page, as the robot serves. */
export function download(name, text, type = 'text/plain') {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = el('a', { href: url, download: name });
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
