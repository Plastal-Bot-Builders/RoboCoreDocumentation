// Small moving charts of the last few seconds.

import { fitCanvas, theme } from './drawing.js';

export class Strip {
  /**
   * series: [{ colour: a theme() key, dash: true|false }] in the order of the values given to push().
   * min, max: the range always shown; it widens when the readings go past it.
   */
  constructor(canvas, { series, min, max, seconds = 10, height = 78, digits = 1 }) {
    Object.assign(this, { canvas, series, min, max, seconds, height, digits });
    this.rows = [];
  }

  push(t, values) {
    const last = this.rows[this.rows.length - 1];
    if (last && t < last[0]) this.rows = [];           // the robot's clock started again
    this.rows.push([t, ...values]);
    while (this.rows.length && t - this.rows[0][0] > this.seconds) this.rows.shift();
  }

  clear() {
    this.rows = [];
  }

  draw() {
    const { ctx, w, h } = fitCanvas(this.canvas, this.height);
    const c = theme(), rows = this.rows;
    let lo = this.min, hi = this.max;
    for (const row of rows) {
      for (let i = 1; i < row.length; i++) {
        const v = row[i];
        if (v == null) continue;
        if (v < lo) lo = v; else if (v > hi) hi = v;
      }
    }
    const pad = 5, y = (v) => pad + (hi - v) / (hi - lo) * (h - 2 * pad);
    const end = rows.length ? rows[rows.length - 1][0] : 0, x = (t) => w - (end - t) / this.seconds * w;
    ctx.lineWidth = 1; ctx.strokeStyle = c.line;
    ctx.beginPath();
    for (let sec = 1; sec < this.seconds; sec++) { const gx = Math.round(w * sec / this.seconds) + 0.5; ctx.moveTo(gx, 0); ctx.lineTo(gx, h); }
    ctx.stroke();
    if (lo < 0 && hi > 0) {
      ctx.strokeStyle = c.muted;
      ctx.beginPath(); ctx.moveTo(0, Math.round(y(0)) + 0.5); ctx.lineTo(w, Math.round(y(0)) + 0.5); ctx.stroke();
    }
    ctx.lineWidth = 2; ctx.lineJoin = 'round';
    this.series.forEach((sr, i) => {
      ctx.strokeStyle = c[sr.colour]; ctx.setLineDash(sr.dash ? [5, 4] : []);
      ctx.beginPath();
      let pen = false;
      for (const row of rows) {
        const v = row[i + 1];
        if (v == null) { pen = false; continue; }
        if (pen) ctx.lineTo(x(row[0]), y(v)); else ctx.moveTo(x(row[0]), y(v));
        pen = true;
      }
      ctx.stroke();
    });
    ctx.setLineDash([]);
    ctx.fillStyle = c.muted; ctx.font = '11px system-ui, sans-serif'; ctx.textAlign = 'left';
    ctx.textBaseline = 'top'; ctx.fillText(hi.toFixed(this.digits), 5, 4);
    ctx.textBaseline = 'bottom'; ctx.fillText(lo.toFixed(this.digits), 5, h - 3);
  }
}
