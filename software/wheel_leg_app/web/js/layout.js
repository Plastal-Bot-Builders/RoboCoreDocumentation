// How the app lays itself out for the window it is in. This is the one place that decides; the style sheet and the
// screens follow the classes that main.js puts on <html> from what layoutFor returns:
//   wide    tabs in a rail down the left and each screen uses the width: a phone sideways, or a computer
//   turned  the page is drawn a quarter turn round, because the phone is upright and the app is not
//   short, tiny   a phone sideways inside a browser's bars, which leave very little height
//   desk    a computer's window: room to spare
//
// A phone gets the sideways layout whichever way it is held. Held upright (its rotation locked, say) the page is
// turned, so the phone's own rotation setting does not matter.

export const PHONE_SIDE = 540;      // CSS px: a phone's short side is never longer than this
export const DESK_WIDTH = 900;      // CSS px: from here a window is laid out for a computer
export const LAYOUT_CLASSES = ['wide', 'turned', 'short', 'tiny', 'desk'];

/**
 * width, height: the window, in CSS px. touch: a finger is the main pointer (a phone or a tablet).
 * follow: on a phone, follow the way the phone is held and do not turn the page (the setting "Follow the phone").
 * Returns the flags above, plus `phone`, and the width and height the app is drawn in (swapped when turned).
 */
export function layoutFor({ width, height, touch = false, follow = false }) {
  const phone = touch && Math.min(width, height) <= PHONE_SIDE;
  const turned = phone && height > width && !follow;
  const w = turned ? height : width, h = turned ? width : height;
  const sideways = w > h && h <= PHONE_SIDE;
  const desk = !sideways && w >= DESK_WIDTH;
  return { phone, turned, width: w, height: h, wide: sideways || desk, short: sideways && h <= 350, tiny: sideways && h <= 255, desk };
}
