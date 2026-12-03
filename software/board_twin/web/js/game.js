// Ring Run: a game played by tilting the board. The plane goes where the board leans; fly it through the rings.
//
// It uses only what the test sketch already sends and accepts (no protocol change):
//   in:  tilt in degrees (from the IMU quaternion), USER (start, boost), BOOT (set level)
//   out: the RGB LED and the buzzer, through the `led` and `beep` callbacks
// The game logic runs in update(dt), so it can be stepped from the browser console: rcTwin.game.update(0.02).
import * as THREE from 'three';
import { makePlane } from './avatars.js';

const REACH_DEG = [24, 20];        // tilt (sideways, up/down) that takes the plane to the edge of the field
const FIELD = [3.3, 1.7];          // how far the plane moves from the centre, in world units (the plane is 1 across)
const GROUND_Y = -3;
const FAR = 120;                   // rings appear this far ahead
const FIRST_RING = 32;             // distance to the first ring when the run starts
const LIVES = 3;
const TILE = 40;                   // size of one ground tile
const BEST_KEY = 'rc-ring-run-best';
const SOUND_KEY = 'rc-ring-run-sound';

// Colours for the board's RGB LED. Kept dim except for the flashes: the LED is bright.
const LED = { off: [0, 0, 0], ready: [60, 40, 0], fly: [0, 20, 60], hit: [0, 255, 0], miss: [255, 0, 0], over: [80, 0, 0] };
const COUNT_LED = { 3: [80, 0, 0], 2: [80, 50, 0], 1: [0, 80, 0] };
const RING = { next: 0xf2b01e, later: 0xfdf6e3, hit: 0x30a46c, miss: 0xd4343a, edge: 0x1b2a41 };
const SKY = { ground: '#1B2A41', lines: '#E3D7BC', horizon: 0xdcebf7 };

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

export class RingRun {
  /**
   * el: the box the game fills. led(rgb) and beep(hz, ms) drive the board. onExit() is called by "Back to board test".
   */
  constructor(el, { led = () => {}, beep = () => {}, onExit = () => {} } = {}) {
    this.el = el;
    this.io = { led, beep, onExit };
    this.active = false;
    this.demo = false;
    this.state = 'ready';              // ready | countdown | play | over
    this.rand = Math.random;
    this.raw = { pitch: 0, roll: 0, user: false, boot: false };
    this.level0 = { pitch: 0, roll: 0 };   // the tilt that counts as level
    this.pos = new THREE.Vector2();
    this.rings = [];
    this.pool = [];
    this.tail = null;                  // the ring furthest away
    this.time = 0;
    this.jobs = [];                    // [{ at, fn }]: things to do later, in game time
    this.score = 0;
    this.lives = LIVES;
    this.streak = 0;
    this.passed = 0;
    this.best = +(localStorage.getItem(BEST_KEY) || 0);
    this.sound = localStorage.getItem(SOUND_KEY) !== 'off';
    this.lastLed = null;
    this._buildHud();
    this._buildScene();
    new ResizeObserver(() => this._resize()).observe(el);
  }

  // ---------------------------------------------------------------------------------------------- open, close
  open({ demo = false } = {}) {
    this.demo = demo;
    this.active = true;
    this.el.hidden = false;
    this._resize();
    this.raw = { pitch: 0, roll: 0, user: false, boot: false };
    this.level0 = { pitch: 0, roll: 0 };
    this.pos.set(0, 0);
    this.lastLed = null;
    this._toReady();
    this.clock.getDelta();
    this.renderer.setAnimationLoop(() => {
      this.update(Math.min(0.05, this.clock.getDelta()));
      this.render();
    });
  }

  close() {
    if (!this.active) return;
    this.active = false;
    this.renderer.setAnimationLoop(null);
    this.el.hidden = true;
    this.jobs = [];
    this._clearRings();
    this._led(LED.off);
  }

  // ---------------------------------------------------------------------------------------------- input
  /** The board's tilt in degrees (antenna end up +, left edge up +) and its two buttons. */
  input(pitch, roll, user, boot) {
    if (!this.active) return;
    const r = this.raw;
    const userPressed = user && !r.user;
    const bootPressed = boot && !r.boot;
    Object.assign(r, { pitch, roll, user: !!user, boot: !!boot });
    if (userPressed) this.start();
    if (bootPressed) this.setLevel();
  }

  /** Takes the way the board is held now as level. */
  setLevel() {
    this.level0 = { pitch: clamp(this.raw.pitch, -30, 30), roll: clamp(this.raw.roll, -30, 30) };
    this._pop('Level set');
  }

  /** USER or the Start button: begins a run from the start screen or the game-over screen. */
  start() {
    if (this.state === 'ready' || (this.state === 'over' && this.time > this.againAt)) this._toCountdown();
  }

  // ---------------------------------------------------------------------------------------------- states
  _toReady() {
    this.state = 'ready';
    this._clearRings();
    this.h.count.hidden = true;
    this._card('Ring Run', 'Tilt the board to fly the plane through the rings.', this.demo
      ? 'This is the demo board: the arrow keys tilt it, and U is its USER button.'
      : 'Hold the board flat with the antenna end pointing at the screen. Press USER on the board to start.', 'Start');
    this._hint();
    this._led(LED.ready);
    this._hud();
  }

  _toCountdown() {
    this.state = 'countdown';
    this.stateT = 0;
    this.shown = null;
    this.levelSum = { pitch: 0, roll: 0, n: 0 };
    this.score = 0;
    this.lives = LIVES;
    this.streak = 0;
    this.passed = 0;
    this._clearRings();
    this.h.card.hidden = true;
    this._hud();
  }

  _toPlay() {
    this.state = 'play';
    const s = this.levelSum;
    if (s.n) this.level0 = { pitch: clamp(s.pitch / s.n, -25, 25), roll: clamp(s.roll / s.n, -25, 25) };
    this.tail = null;
    this._fillRings();
    this._led(LED.fly);
    this._hint();
  }

  _toOver() {
    this.state = 'over';
    this.againAt = this.time + 1.2;      // USER may still be held from a boost
    const record = this.score > this.best;
    if (record) {
      this.best = this.score;
      localStorage.setItem(BEST_KEY, String(this.best));
    }
    for (const ring of this.rings) {
      if (!ring.done) { ring.done = true; ring.fx = 'gone'; ring.fxT = 0; }
    }
    this._card('Game over', record ? `You scored ${this.score}. That is a new best!` : `You scored ${this.score}. The best is ${this.best}.`,
      this.demo ? 'Press U or Play again.' : 'Press USER on the board to play again.', 'Play again');
    this._led(LED.over);
    this.ledBackAt = 0;
    this._after(0.3, () => this._beep(600, 500));
    this._after(1.6, () => { if (this.state === 'over') this._led(LED.ready); });
    this._hud();
  }

  get level() {
    return Math.floor(this.passed / 6);
  }

  get speed() {
    return this.state === 'play' ? Math.min(22, 10 + 0.9 * this.level) : 8;
  }

  // ---------------------------------------------------------------------------------------------- one step
  update(dt) {
    this.time += dt;
    while (this.jobs.length && this.jobs[0].at <= this.time) this.jobs.shift().fn();
    if (this.ledBackAt && this.time >= this.ledBackAt) {
      this.ledBackAt = 0;
      if (this.state === 'play') this._led(LED.fly);
    }

    // The plane goes where the board leans, and leans the way the board does.
    const r = this.raw;
    const dRoll = r.roll - this.level0.roll;
    const dPitch = r.pitch - this.level0.pitch;
    const k = 1 - Math.exp(-dt * 7);
    this.pos.x += (clamp(dRoll / REACH_DEG[0], -1, 1) * FIELD[0] - this.pos.x) * k;
    this.pos.y += (clamp(dPitch / REACH_DEG[1], -1, 1) * FIELD[1] - this.pos.y) * k;
    this.plane.group.position.set(this.pos.x, this.pos.y, 0);
    this.plane.group.rotation.set(THREE.MathUtils.degToRad(clamp(dPitch, -45, 45)), 0, -THREE.MathUtils.degToRad(clamp(dRoll, -60, 60)));

    const boosting = this.state === 'play' && r.user;
    const v = this.speed * (boosting ? 1.5 : 1);
    this.plane.update(dt, boosting ? 2.2 : 1);
    if (boosting !== this.boosting) {
      this.boosting = boosting;
      this.h.boost.hidden = !boosting;
    }

    if (this.state === 'countdown') {
      this.stateT += dt;
      const n = 3 - Math.floor(this.stateT);
      if (this.stateT > 2) {            // the last second of the countdown sets what counts as level
        this.levelSum.pitch += r.pitch;
        this.levelSum.roll += r.roll;
        this.levelSum.n++;
      }
      if (n !== this.shown) {
        this.shown = n;
        this.h.count.hidden = false;
        this.h.count.textContent = n > 0 ? String(n) : 'Go!';
        if (n > 0) {
          this._beep(2000, 90);
          this._led(COUNT_LED[n]);
        } else {
          this._beep(3000, 260);
          this._toPlay();
          this._after(0.7, () => { this.h.count.hidden = true; });
        }
      }
    }

    // Rings come towards the plane. A ring is judged as it passes the plane.
    for (const ring of this.rings) {
      ring.z += v * dt;
      if (!ring.done && ring.z >= 0) {
        ring.done = true;
        if (Math.hypot(ring.x - this.pos.x, ring.y - this.pos.y) <= ring.r) this._hit(ring, boosting);
        else this._miss(ring);
      }
    }
    if (this.state === 'play') this._fillRings();
    this._drawRings(dt);

    // The world going by.
    this.groundMap.offset.y += (v * dt) / TILE;
    for (const cloud of this.clouds) {
      cloud.position.z += v * dt * 0.5;
      if (cloud.position.z > 10) this._placeCloud(cloud, -FAR);
    }
    this.shadow.position.set(this.pos.x, GROUND_Y + 0.02, 0.1);
    this.shadow.scale.setScalar(1 - (this.pos.y + FIELD[1]) * 0.09);

    const cam = this.camera;
    const ck = 1 - Math.exp(-dt * 5);
    // The camera stays behind and a little above the plane, so a ring the plane is lined up with shows just above it.
    cam.position.x += (this.pos.x * 0.9 - cam.position.x) * ck;
    cam.position.y += (1.1 + this.pos.y * 0.9 - cam.position.y) * ck;
    this.look.x += (this.pos.x * 0.95 - this.look.x) * ck;
    this.look.y += (0.3 + this.pos.y * 0.95 - this.look.y) * ck;
    cam.lookAt(this.look);
    const fov = boosting ? 62 : 55;
    if (Math.abs(cam.fov - fov) > 0.05) {
      cam.fov += (fov - cam.fov) * ck;
      cam.updateProjectionMatrix();
    }
  }

  render() {
    this.renderer.render(this.scene, this.camera);
  }

  // ---------------------------------------------------------------------------------------------- rings
  _hit(ring, boosting) {
    this.streak++;
    this.passed++;
    const gained = (10 + 5 * Math.min(this.streak - 1, 8)) * (boosting ? 2 : 1);
    this.score += gained;
    ring.fx = 'hit';
    ring.fxT = 0;
    this._pop(`+${gained}`);
    this._beep(Math.min(3600, 1800 + 150 * this.streak), 70);
    this._flash(LED.hit, 0.16);
    this._hud();
  }

  _miss(ring) {
    ring.fx = 'miss';
    ring.fxT = 0;
    if (this.state !== 'play') return;
    this.streak = 0;
    this.lives--;
    this._pop('Missed');
    this._beep(900, 220);
    this._flash(LED.miss, 0.45);
    this._hud();
    if (this.lives <= 0) this._toOver();
  }

  /** Keeps rings coming up to the far distance, each a reachable step from the one before. */
  _fillRings() {
    const lvl = this.level;
    const gap = Math.max(13, 16 - 0.3 * lvl);
    for (;;) {
      const z = this.tail ? this.tail.z - gap : -FIRST_RING;
      if (z < -FAR) break;
      const last = this.tail || { x: 0, y: 0 };
      const dx = Math.min(3.2, 1.5 + 0.22 * lvl);
      const dy = Math.min(1.5, 0.7 + 0.1 * lvl);
      const ring = this.pool.pop() || this._makeRing();
      ring.x = clamp(last.x + (this.rand() * 2 - 1) * dx, -FIELD[0] * 0.85, FIELD[0] * 0.85);
      ring.y = clamp(last.y + (this.rand() * 2 - 1) * dy, -FIELD[1] * 0.8, FIELD[1] * 0.8);
      ring.z = z;
      ring.r = Math.max(0.62, 0.95 - 0.035 * lvl);
      ring.done = false;
      ring.fx = '';
      ring.fxT = 0;
      ring.group.visible = true;
      this.rings.push(ring);
      this.tail = ring;
    }
  }

  _makeRing() {
    const group = new THREE.Group();
    const face = new THREE.Mesh(this.ringGeo, new THREE.MeshBasicMaterial({ color: RING.later, transparent: true }));
    const edge = new THREE.Mesh(this.edgeGeo, new THREE.MeshBasicMaterial({ color: RING.edge, transparent: true, side: THREE.DoubleSide }));
    edge.position.z = -0.09;                         // a flat navy band just behind the ring, so it reads against the sky
    group.add(edge, face);
    this.scene.add(group);
    return { group, face, edge };
  }

  _drawRings(dt) {
    const next = this.rings.find((ring) => !ring.done);
    for (let i = this.rings.length - 1; i >= 0; i--) {
      const ring = this.rings[i];
      let scale = ring.r;
      let opacity = 1;
      if (ring.fx) {
        ring.fxT += dt;
        const life = ring.fx === 'hit' ? 0.35 : 0.6;
        const k = Math.min(1, ring.fxT / life);
        if (ring.fx === 'hit') scale *= 1 + 0.7 * k;
        opacity = 1 - k;
        ring.face.material.color.set(ring.fx === 'hit' ? RING.hit : ring.fx === 'miss' ? RING.miss : RING.later);
        if (k >= 1 || ring.z > 5) {
          ring.group.visible = false;
          if (this.tail === ring) this.tail = null;
          this.rings.splice(i, 1);
          this.pool.push(ring);
          continue;
        }
      } else {
        ring.face.material.color.set(ring === next ? RING.next : RING.later);
        if (ring === next) scale *= 1 + 0.04 * Math.sin(this.time * 9);
      }
      ring.face.material.opacity = opacity;
      ring.edge.material.opacity = opacity;
      ring.group.position.set(ring.x, ring.y, ring.z);
      ring.group.scale.setScalar(scale);
    }
  }

  _clearRings() {
    for (const ring of this.rings) {
      ring.group.visible = false;
      this.pool.push(ring);
    }
    this.rings = [];
    this.tail = null;
  }

  // ---------------------------------------------------------------------------------------------- board outputs
  _led(rgb) {
    if (this.lastLed && rgb.every((v, i) => v === this.lastLed[i])) return;
    this.lastLed = rgb;
    this.plane.setBeacon(rgb);
    this.io.led(rgb);
  }

  _flash(rgb, secs) {
    this._led(rgb);
    this.ledBackAt = this.time + secs;
  }

  /** The board's buzzer, and the same note an octave lower from the computer. */
  _beep(hz, ms) {
    this.io.beep(hz, ms);
    if (!this.sound) return;
    try {
      this.audio ??= new AudioContext();
      const t = this.audio.currentTime;
      const osc = this.audio.createOscillator();
      const gain = this.audio.createGain();
      osc.type = 'triangle';
      osc.frequency.value = hz / 2;
      gain.gain.setValueAtTime(0.0001, t);
      gain.gain.exponentialRampToValueAtTime(0.14, t + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, t + ms / 1000);
      osc.connect(gain).connect(this.audio.destination);
      osc.start(t);
      osc.stop(t + ms / 1000 + 0.02);
    } catch (e) {
      /* no sound in this browser: the board still beeps */
    }
  }

  _after(secs, fn) {
    this.jobs.push({ at: this.time + secs, fn });
    this.jobs.sort((a, b) => a.at - b.at);
  }

  // ---------------------------------------------------------------------------------------------- the screen
  _buildHud() {
    this.el.innerHTML = `
      <canvas class="game-canvas"></canvas>
      <div class="game-hud">
        <div class="game-top">
          <div class="game-stat"><small>Score</small><b data-g="score">0</b></div>
          <div class="game-stat"><small>Best</small><b data-g="best">0</b></div>
          <span class="game-chip" data-g="streak" hidden></span>
          <span class="game-chip boost" data-g="boost" hidden>Boost: double points</span>
          <div class="game-lives" data-g="lives" role="img"></div>
        </div>
        <div class="game-pop" data-g="pop" aria-hidden="true"></div>
        <div class="game-count" data-g="count" hidden></div>
        <div class="game-card" data-g="card" role="status">
          <h3 data-g="title"></h3>
          <p data-g="text"></p>
          <p class="game-how" data-g="how"></p>
          <button class="primary" data-g="start" type="button"></button>
        </div>
        <div class="game-foot">
          <span data-g="hint"></span>
          <button data-g="level" type="button" title="Use the way the board is held now as level">Set level</button>
          <button data-g="sound" type="button"></button>
          <button data-g="exit" type="button">Back to board test</button>
        </div>
      </div>`;
    this.h = {};
    for (const node of this.el.querySelectorAll('[data-g]')) this.h[node.dataset.g] = node;
    this.h.start.onclick = () => this.start();
    this.h.level.onclick = () => this.setLevel();
    this.h.exit.onclick = () => this.io.onExit();
    const showSound = () => {
      this.h.sound.textContent = this.sound ? 'Sound on' : 'Sound off';
      this.h.sound.setAttribute('aria-pressed', this.sound);
    };
    this.h.sound.onclick = () => {
      this.sound = !this.sound;
      localStorage.setItem(SOUND_KEY, this.sound ? 'on' : 'off');
      showSound();
    };
    showSound();
  }

  _card(title, text, how, button) {
    this.h.title.textContent = title;
    this.h.text.textContent = text;
    this.h.how.textContent = how;
    this.h.start.textContent = button;
    this.h.card.hidden = false;
    this.h.start.focus({ preventScroll: true });     // Space or Enter starts, as well as USER
  }

  _hint() {
    const playing = this.state === 'play';
    this.h.hint.textContent = this.demo
      ? (playing ? 'Arrow keys: steer. U: boost. B: set level.' : 'Arrow keys: steer.')
      : (playing ? 'Tilt: steer. USER: boost. BOOT: set level.' : 'Tilt the board to steer.');
  }

  _hud() {
    this.h.score.textContent = this.score;
    this.h.best.textContent = Math.max(this.best, this.score);
    this.h.streak.hidden = this.streak < 2;
    this.h.streak.textContent = `${this.streak} in a row`;
    this.h.lives.setAttribute('aria-label', `${this.lives} of ${LIVES} lives left`);
    this.h.lives.innerHTML = Array.from({ length: LIVES }, (_, i) => `<i${i < this.lives ? '' : ' class="lost"'}></i>`).join('');
  }

  _pop(text) {
    const pop = this.h.pop;
    pop.textContent = text;
    pop.classList.remove('go');
    void pop.offsetWidth;              // restarts the animation
    pop.classList.add('go');
  }

  _buildScene() {
    const canvas = this.el.querySelector('canvas');
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    r.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.clock = new THREE.Clock();
    this.scene = new THREE.Scene();
    this.scene.fog = new THREE.Fog(SKY.horizon, 30, FAR - 5);
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0xe8dcc0, 1.3));
    const sun = new THREE.DirectionalLight(0xffffff, 1.7);
    sun.position.set(-3, 6, 4);
    this.scene.add(sun);

    this.camera = new THREE.PerspectiveCamera(55, 1, 0.1, 400);
    this.camera.position.set(0, 1.1, 5);
    this.look = new THREE.Vector3(0, 0.3, -14);

    this.plane = makePlane();
    this.plane.group.scale.setScalar(1.25);
    this.scene.add(this.plane.group);

    this.ringGeo = new THREE.TorusGeometry(1, 0.075, 8, 48);
    this.edgeGeo = new THREE.RingGeometry(0.86, 1.14, 48);

    this.groundMap = this._groundTexture(280 / TILE);
    this.groundMap.anisotropy = r.capabilities.getMaxAnisotropy();
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(280, 280), new THREE.MeshBasicMaterial({ map: this.groundMap }));
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(0, GROUND_Y, -110);
    this.scene.add(ground);

    this.shadow = new THREE.Mesh(
      new THREE.CircleGeometry(0.55, 24),
      new THREE.MeshBasicMaterial({ color: 0x0b1220, transparent: true, opacity: 0.45, depthWrite: false }));
    this.shadow.rotation.x = -Math.PI / 2;
    this.scene.add(this.shadow);

    this.clouds = [];
    const puff = new THREE.IcosahedronGeometry(1, 0);
    const white = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.92 });
    for (let i = 0; i < 10; i++) {
      const cloud = new THREE.Group();
      for (let j = 0; j < 4; j++) {
        const blob = new THREE.Mesh(puff, white);
        blob.position.set((j - 1.5) * 1.1, Math.sin(j * 2.1) * 0.3, Math.cos(j * 1.7) * 0.4);
        blob.scale.set(1.2 + (j % 2) * 0.5, 0.7 + (j % 3) * 0.15, 1);
        cloud.add(blob);
      }
      this._placeCloud(cloud, -FAR * (i / 10));
      this.scene.add(cloud);
      this.clouds.push(cloud);
    }
  }

  _placeCloud(cloud, z) {
    const side = Math.random() < 0.5 ? -1 : 1;
    cloud.position.set(side * (9 + Math.random() * 22), 2 + Math.random() * 9, z - Math.random() * 12);
    cloud.scale.setScalar(0.8 + Math.random() * 1.2);
  }

  /** The ground: the Copperbelt's contour lines (brand/copperbelt-contours.svg), mirrored so the tiles join. */
  _groundTexture(repeat) {
    const c = document.createElement('canvas');
    c.width = c.height = 1024;
    const g = c.getContext('2d');
    g.fillStyle = SKY.ground;
    g.fillRect(0, 0, 1024, 1024);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = tex.wrapT = THREE.MirroredRepeatWrapping;
    tex.repeat.set(repeat, repeat);
    const img = new Image();
    img.onload = () => {
      const lines = document.createElement('canvas');
      lines.width = lines.height = 1024;
      const lg = lines.getContext('2d');
      lg.drawImage(img, 0, 0, 1024, 1024);
      lg.globalCompositeOperation = 'source-in';      // keep the lines' shape, change their colour
      lg.fillStyle = SKY.lines;
      lg.fillRect(0, 0, 1024, 1024);
      g.globalAlpha = 0.7;                             // quiet lines, as on the page's header bar
      g.drawImage(lines, 0, 0);
      g.globalAlpha = 1;
      tex.needsUpdate = true;
    };
    img.src = new URL('../brand/copperbelt-contours.svg', import.meta.url).href;
    return tex;
  }

  _resize() {
    const w = this.el.clientWidth || 1;
    const h = this.el.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }
}
