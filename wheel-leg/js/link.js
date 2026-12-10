// The two ways to reach a robot. Both have the same shape: open(), send(line), close(), and they call onLine(text) for
// every line from the robot and onClose(error) if the link dies.

import { SimRobot } from './simrobot.js';

export const ROBOT_ADDRESS = '192.168.4.1';   // the board's own hotspot

/** The address to offer: the page's own host when the robot served this page, else the hotspot's. */
export function defaultHost(loc = globalThis.location) {
  const h = loc?.hostname || '';
  return /^\d+\.\d+\.\d+\.\d+$/.test(h) && h !== '127.0.0.1' ? h : ROBOT_ADDRESS;
}

/** Why this page can't reach a robot over Wi-Fi, or '' when it can. */
export function wifiBlocked(loc = globalThis.location) {
  if (loc?.protocol === 'https:') {
    return 'This copy of the app came from the internet (https), and a browser won’t let such a page talk to the ' +
      'robot’s hotspot. Use the simulated robot here. For the real robot, join the robot’s hotspot and open ' +
      `http://${ROBOT_ADDRESS}.`;
  }
  return '';
}

/** The real robot: the test program's WebSocket on the board's hotspot (v2_bringup 1.2 and later). */
export class WifiLink {
  kind = 'wifi';
  onLine = () => {};
  onClose = () => {};

  constructor(host, key) {
    this.host = host;
    this.key = key;
  }

  async open() {
    const blocked = wifiBlocked();
    if (blocked) throw new Error(blocked);
    const key = this.key;
    this.key = '';
    let socket;
    try {
      // The board listens on port 81. An address with its own port (as the pretend board for development has) keeps it.
      socket = this.socket = new WebSocket(`ws://${/:\d+$/.test(this.host) ? this.host : `${this.host}:81`}/twin`);
    } catch (e) {
      throw new Error('This browser refused to open the link to the robot.');
    }
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.close();
        reject(new Error('No answer from the robot. Is this phone or computer on the robot’s hotspot?'));
      }, 5000);
      socket.onopen = () => socket.send(`auth ${key}`);
      socket.onmessage = ({ data }) => {
        let reply;
        try { reply = JSON.parse(data); } catch { return; }
        if (reply?.type !== 'wifi-auth') return;
        clearTimeout(timer);
        if (reply.ok) resolve();
        else {
          this.close();
          reject(new Error(reply.msg || 'The robot refused the connection.'));
        }
      };
      socket.onclose = () => {
        clearTimeout(timer);
        reject(new Error('Couldn’t reach the robot. Join its hotspot (RoboCore-XXXX) in Wi-Fi settings, then try again.'));
      };
    });
    socket.onmessage = ({ data }) => {
      if (typeof data === 'string') this.onLine(data);
    };
    socket.onclose = () => {
      this.close();
      this.onClose(new Error('The Wi-Fi link to the robot closed.'));
    };
    // The board turns every output off when it hears nothing for 1.5 s.
    this.heartbeat = setInterval(() => this.send('ping'), 350);
  }

  send(line) {
    if (this.socket?.readyState === WebSocket.OPEN) this.socket.send(line);
  }

  close() {
    clearInterval(this.heartbeat);
    if (this.socket) {
      this.socket.onclose = null;
      this.socket.onmessage = null;
      try { this.socket.close(); } catch { /* already gone */ }
      this.socket = null;
    }
  }
}

/** The simulated robot, running in the page. */
export class SimLink {
  kind = 'sim';
  onLine = () => {};
  onClose = () => {};

  async open() {
    this.robot = new SimRobot();
    this.queue = [];
    this.robot.onLine = (line) => {
      // Deliver after the current call returns, as a real link would.
      this.queue.push(line);
      if (this.queue.length === 1) Promise.resolve().then(() => this.flush());
    };
    this.last = performance.now();
    this.timer = setInterval(() => {
      const now = performance.now();
      // After a long pause (a hidden tab) carry on from here instead of catching up.
      this.robot.step(Math.min(now - this.last, 200));
      this.last = now;
    }, 20);
  }

  flush() {
    const lines = this.queue;
    this.queue = [];
    if (this.robot) for (const line of lines) this.onLine(line);
  }

  send(line) {
    this.robot?.send(line);
  }

  close() {
    clearInterval(this.timer);
    this.robot = null;
  }
}
